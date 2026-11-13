"""One interface, two backends.

- MLXBackend runs the VLM in-process on Apple Silicon (Stage I laptop prototype).
- OpenAIBackend talks to any OpenAI-compatible server, e.g. vLLM / llm-scaler on an
  Intel Arc Pro B70 (Stage II target). Thinking is switched off through
  chat_template_kwargs, which vLLM forwards to the Qwen chat template.
"""
import base64
import json
import os
import re
import subprocess
import threading
import time


class Stats:
    def __init__(self):
        self.lock = threading.Lock()
        self.calls = 0
        self.seconds = 0.0
        self.prompt_tokens = 0
        self.gen_tokens = 0
        # content canary (OpenAI backend only): see degenerate() and OpenAIBackend
        self.degenerate_replies = 0      # replies rejected by the canary
        self.retried_ok = 0              # calls that got a clean reply after one or more rejected replies
        self.resent_after_error = 0      # calls that got a reply after a connection error, timeout or 5xx
        self.gave_up = 0                 # calls that returned "" because the reply stayed degenerate
        self.server_recoveries = 0       # times the server was found broken or unreachable and came back
        self.server_restarts = 0         # restart commands GapCaster ran that exited 0
        self.restart_failures = 0        # restart commands that failed or timed out
        self.recovery_seconds = 0.0      # time spent waiting for the server to come back

    def as_dict(self):
        return {"calls": self.calls, "seconds": round(self.seconds, 1),
                "prompt_tokens": self.prompt_tokens, "gen_tokens": self.gen_tokens,
                "degenerate_replies": self.degenerate_replies, "retried_ok": self.retried_ok,
                "resent_after_error": self.resent_after_error, "gave_up": self.gave_up,
                "server_recoveries": self.server_recoveries, "server_restarts": self.server_restarts,
                "restart_failures": self.restart_failures, "recovery_seconds": round(self.recovery_seconds, 1)}


# vLLM on Intel XPU can fall into a silent failure (vllm-project/vllm#53480): replies come back
# with HTTP 200 and no server-side error, but the text turns into '!' (token 0 in the Qwen
# vocabulary, one '!' per token) until max_tokens. Seen two ways on an Arc Pro B70: a single reply
# goes bad, or every reply goes bad until the server restarts. No AD line, JSON answer or verdict
# GapCaster asks for contains twelve '!' in a row, so that is the signature; a reply cut off by
# max_tokens that ends in a run of '!' is caught too (the failure can start late in a reply).
BANG_MIN = 12
BANG_RUN = re.compile("!{%d,}" % BANG_MIN)
BANG_TAIL = re.compile(r"!{4,}$")
PROBE_PROMPT = "Reply with the single word: ready"
PROBE_MAX_TOKENS = 24       # a broken server answers with PROBE_MAX_TOKENS '!', which must reach BANG_MIN
assert PROBE_MAX_TOKENS >= 2 * BANG_MIN


def degenerate(text, finish_reason=None) -> bool:
    """True when a model reply shows the '!' corruption signature."""
    t = (text or "").strip()
    return bool(BANG_RUN.search(t)) or (finish_reason == "length" and bool(BANG_TAIL.search(t)))


class LLMServerError(RuntimeError):
    """The model server stayed broken (unreachable or answering '!!!…') past the recovery limits."""


class ServerBroken(RuntimeError):
    """Raised instead of waiting for a restart when a Router can move the call to another server."""


class MLXBackend:
    def __init__(self, model_path: str):
        from mlx_vlm import load
        # repo id or local folder, as before: mlx-vlm downloads only some files of a repo, so a
        # cache-only snapshot check (hub.local) would wrongly see an incomplete snapshot
        self.path = os.path.expanduser(model_path)
        self.model, self.processor = load(self.path)
        self.stats = Stats()

    def chat(self, prompt: str, images=None, max_tokens: int = 200, temperature: float = 0.4) -> str:
        from mlx_vlm import generate
        from mlx_vlm.prompt_utils import apply_chat_template
        images = [str(i) for i in (images or [])]
        msgs = [{"role": "user", "content": prompt}]
        templ = apply_chat_template(self.processor, self.model.config, msgs, num_images=len(images),
                                    enable_thinking=False)
        t = time.time()
        out = generate(self.model, self.processor, templ, image=images or None, max_tokens=max_tokens,
                       temperature=temperature, top_p=0.8, verbose=False)
        self.stats.calls += 1
        self.stats.seconds += time.time() - t
        self.stats.prompt_tokens += int(getattr(out, "prompt_tokens", 0) or 0)
        self.stats.gen_tokens += int(getattr(out, "generation_tokens", 0) or 0)
        return (out.text if hasattr(out, "text") else str(out)).strip()


class OpenAIBackend:
    """OpenAI-compatible client with a content canary.

    Every reply is checked with degenerate(). A rejected reply is sent again at once (a single bad
    reply is usually a one-off). If the resend is bad too, a short greedy probe asks whether the
    whole server is broken. If it is, GapCaster runs `restart_cmd` when one is given (otherwise an
    external watchdog such as scripts/vllm-watchdog.sh is expected to restart the server), waits
    until the probe answers cleanly, and resends. One thread handles a recovery; the others wait
    for it and then resend. Once the server has answered at all, a server that becomes unreachable
    or stops answering is waited for (up to `recover_timeout`) instead of failing the run.
    """

    MAX_ATTEMPTS = 4          # rejected replies (or failed sends) per call while the server looks healthy
    MAX_RECOVERIES = 5        # server recoveries per run; past this the run stops with LLMServerError
    GIVE_UP_STREAK = 3        # calls in a row left without an answer -> treat the server as broken
    RESTART_EVERY = 240.0     # seconds between restart commands while a recovery is still waiting

    def __init__(self, base_url: str, model: str, restart_cmd: str = "", recover_timeout: float = 600.0,
                 request_timeout: float = 300.0, probe_timeout: float = 60.0, poll: float = 5.0,
                 backoff: float = 1.0, log=None, failover: bool = False):
        import requests
        self.requests = requests
        self.url = base_url.rstrip("/") + "/chat/completions"
        self.model = model
        self.stats = Stats()
        self.restart_cmd = restart_cmd or ""
        self.recover_timeout = float(recover_timeout)
        self.request_timeout = float(request_timeout)
        self.probe_timeout = float(probe_timeout)
        self.poll = poll
        self.backoff = backoff
        self.log = log or (lambda msg: print(msg, flush=True))
        self._lock = threading.Lock()   # one recovery at a time
        self._epoch = 0                 # bumped after every completed recovery
        self._seen_ok = False           # set on the first HTTP 200: address and model name are right
        self._fatal = None              # the LLMServerError that ended the run; later calls raise it at once
        self._give_up_streak = 0        # calls in a row that ended without an answer
        self.failover = failover        # behind a Router: raise ServerBroken instead of waiting for a restart

    @staticmethod
    def _reply(data):
        """(text, finish_reason, usage) from a chat completion; ValueError when it is not one."""
        try:
            choice = data["choices"][0]
            text = choice["message"].get("content") or ""
        except (KeyError, IndexError, TypeError, AttributeError) as e:
            raise ValueError(f"not a chat completion: {e!r}") from e
        # a server that ignores enable_thinking returns "reasoning</think>answer" (the opening tag is in the prompt)
        text = text.rsplit("</think>", 1)[-1].strip() if "</think>" in text else text.strip()
        return text, choice.get("finish_reason"), data.get("usage") or {}

    def _post(self, body):
        """One request, with short retries for refused connections, 429 and 5xx (not for timeouts)."""
        for attempt in range(4):
            try:
                r = self.requests.post(self.url, json=body, timeout=self.request_timeout)
                if r.status_code == 429 or r.status_code >= 500:
                    raise self.requests.HTTPError(f"HTTP {r.status_code}", response=r)
                r.raise_for_status()
                return self._reply(r.json())
            except (self.requests.RequestException, ValueError) as e:
                status = getattr(getattr(e, "response", None), "status_code", None)
                client_error = status is not None and 400 <= status < 500 and status != 429
                if client_error or attempt == 3 or isinstance(e, self.requests.Timeout):
                    raise
                time.sleep(self.backoff * 2 ** attempt)

    def _probe(self, timeout=None) -> str:
        """'ok', 'bang' (the server answers '!!!…') or 'down' (no usable answer)."""
        body = {"model": self.model, "messages": [{"role": "user", "content": PROBE_PROMPT}],
                "max_tokens": PROBE_MAX_TOKENS, "temperature": 0.0, "chat_template_kwargs": {"enable_thinking": False}}
        try:
            r = self.requests.post(self.url, json=body, timeout=timeout or self.probe_timeout)
            if r.status_code != 200:
                return "down"
            text, finish, _ = self._reply(r.json())
        except Exception:  # noqa: BLE001 - any failure means "no usable answer yet"
            return "down"
        return "bang" if degenerate(text, finish) or (text and not text.strip("!")) else "ok"

    def _fail(self, msg: str):
        self._fatal = LLMServerError(msg)
        raise self._fatal

    def _restart(self) -> bool:
        self.log("[canary] running the restart command")
        try:
            p = subprocess.run(self.restart_cmd, shell=True, timeout=300, capture_output=True, text=True)
            ok = p.returncode == 0
            if not ok:
                self.log(f"[canary] restart command exited {p.returncode}: {(p.stderr or p.stdout).strip()[-200:]}")
        except subprocess.TimeoutExpired:
            ok = False
            self.log("[canary] restart command timed out after 300 s")
        with self.stats.lock:
            if ok:
                self.stats.server_restarts += 1
            else:
                self.stats.restart_failures += 1
        return ok

    def _recover(self, epoch: int, why: str, force: bool = False, failover: bool = False) -> bool:
        """Make sure the server is healthy before the caller resends. One thread at a time.

        Returns True when the server had been broken or unreachable and is back (recovered here,
        or by another thread since the caller's request went out); False when it was healthy.
        force: treat the server as broken even though the probe passes (restart_cmd required).
        failover: raise ServerBroken instead of waiting (a Router moves the call to another server)."""
        with self._lock:
            if self._fatal:
                raise self._fatal
            if self._epoch != epoch:        # another thread already recovered after this request went out
                return True
            state = self._probe()
            if state == "ok" and not force:
                return False                # the failure was a one-off
            if failover:
                raise ServerBroken(f"{why}; probe: {state}")
            if self.stats.server_recoveries >= self.MAX_RECOVERIES:
                self._fail(f"model server broken again ({why}) after {self.MAX_RECOVERIES} recoveries in this run; "
                           "restart it, check its log and rerun")
            if state == "ok":               # forced: real requests keep failing although the probe passes
                if not self.restart_cmd:
                    self._fail(f"model server answers '!!!…' to {self.GIVE_UP_STREAK} requests in a row although a "
                               "short probe passes; restart it (or pass --llm-restart-cmd) and rerun")
                self.log("[canary] requests keep coming back '!!!…' although the probe passes")
            elif state == "bang":
                self.log("[canary] server answers '!!!…' to every request"
                         + ("" if self.restart_cmd else "; waiting for it to be restarted (scripts/vllm-watchdog.sh)"))
            else:
                self.log(f"[canary] server not answering ({why}); waiting for it to come back")
            t0 = last = time.time()
            forced = state == "ok"
            restarted = seen_down = False
            if self.restart_cmd and state != "down":    # an unreachable server is only waited for
                restarted = True
                if not self._restart() and forced:
                    self._fail("the restart command failed, and the model server keeps answering '!!!…' to real "
                               "requests although a short probe passes; restart it and rerun")
                last = time.time()
            while True:
                left = self.recover_timeout - (time.time() - t0)
                if left <= 0:
                    self._fail(f"model server still broken or unreachable {self.recover_timeout:.0f} s after it failed ({why})")
                time.sleep(min(self.poll, left))
                state = self._probe(timeout=max(1.0, min(self.probe_timeout, left)))
                seen_down = seen_down or state == "down"
                if state == "ok" and (seen_down or not forced):
                    break                   # a forced restart counts only once the old server has gone away
                # rerun the restart when the server came back broken, or when our own restart has left it
                # unreachable for RESTART_EVERY; never for an outage nobody restarted
                if self.restart_cmd and (state == "bang" or restarted) and time.time() - last >= self.RESTART_EVERY:
                    restarted = True
                    self._restart()
                    last = time.time()
            with self.stats.lock:
                self.stats.server_recoveries += 1
                self.stats.recovery_seconds += time.time() - t0
                self._give_up_streak = 0
            self._epoch += 1
            self.log(f"[canary] server healthy again after {time.time() - t0:.0f} s; resending")
            return True

    def chat(self, prompt: str, images=None, max_tokens: int = 200, temperature: float = 0.4,
             failover: bool | None = None) -> str:
        failover = self.failover if failover is None else failover
        content = [{"type": "text", "text": prompt}]
        for p in images or []:
            b64 = base64.b64encode(open(p, "rb").read()).decode()
            content.append({"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}})
        body = {"model": self.model, "messages": [{"role": "user", "content": content}],
                "max_tokens": max_tokens, "temperature": temperature, "top_p": 0.8,
                "chat_template_kwargs": {"enable_thinking": False}}
        t = time.time()
        bad = errors = 0                # per-call counts since the last server recovery
        rejected = errored = False
        while True:
            if self._fatal:
                raise self._fatal
            epoch = self._epoch
            try:
                text, finish, usage = self._post(body)
            except (self.requests.RequestException, ValueError) as e:
                status = getattr(getattr(e, "response", None), "status_code", None)
                client_error = status is not None and 400 <= status < 500 and status != 429
                recovering = self._lock.locked() or self._epoch != epoch   # defensive; _seen_ok covers the known cases
                errors += 1
                # fail fast on a bad request, on a server never reached, and on a healthy server that keeps failing it
                if client_error or (not self._seen_ok and not recovering) or errors >= self.MAX_ATTEMPTS:
                    raise
                errored = True
                if self._recover(epoch, type(e).__name__ + (f" {status}" if status else ""), failover=failover):
                    bad = errors = 0
                continue
            self._seen_ok = True
            with self.stats.lock:
                self.stats.prompt_tokens += usage.get("prompt_tokens", 0)
                self.stats.gen_tokens += usage.get("completion_tokens", 0)
            if not degenerate(text, finish):
                with self.stats.lock:
                    self.stats.calls += 1
                    self.stats.seconds += time.time() - t
                    self.stats.retried_ok += rejected
                    self.stats.resent_after_error += errored
                    self._give_up_streak = 0
                return text
            bad += 1
            rejected = True
            with self.stats.lock:
                self.stats.degenerate_replies += 1
            if bad >= self.MAX_ATTEMPTS:
                with self.stats.lock:
                    self._give_up_streak += 1
                    streak = self._give_up_streak
                if streak < self.GIVE_UP_STREAK:
                    break
                # several calls in a row stayed '!!!' although the probe passed: treat the server as broken
                self._recover(epoch, "degenerate", force=True, failover=failover)
                bad = errors = 0
                continue
            if bad > 1 and self._recover(epoch, "degenerate", failover=failover):   # first bad reply: resend at once
                bad = errors = 0
        # the reply stayed degenerate while the server answered the probe cleanly: give the caller an
        # empty reply, which every call site already treats as "no answer" (counted as gave_up)
        with self.stats.lock:
            self.stats.calls += 1
            self.stats.seconds += time.time() - t
            self.stats.gave_up += 1
        self.log(f"[canary] reply still '!!!…' after {self.MAX_ATTEMPTS} sends to a healthy server; treating it as no answer")
        return ""


class RouterStats:
    """The servers' counters added up, plus where the calls went."""

    def __init__(self, router):
        self.router = router

    @property
    def calls(self):
        return sum(b.stats.calls for b in self.router.backends)

    def as_dict(self):
        out = {}
        for b in self.router.backends:
            for k, v in b.stats.as_dict().items():
                out[k] = round(out.get(k, 0) + v, 1) if isinstance(v, float) else out.get(k, 0) + v
        r = self.router
        with r.lock:
            out["servers"] = [{"calls": b.stats.calls, "benched": n} for b, n in zip(r.backends, r.benched_count)]
            out["moved_to_another_server"] = r.moved
        return out


class Router:
    """Several OpenAI-compatible servers (one per card) behind one chat(). Each call goes to the server
    with the fewest calls in flight. A server that its canary finds broken (or that cannot be reached) is
    benched for `bench_seconds` and the call moves to another server; after the bench one trial call
    goes to it, and it takes its share again once that call succeeds. When every server is benched, the
    calls wait (up to the backends' recover_timeout) for the first one to answer cleanly again.
    prefer: send every call to that server while it is healthy (a Station's own card), and use the
    others only while it is benched, so a server taken offline mid-queue does not fail the film."""

    def __init__(self, backends, bench_seconds: float = 30.0, log=None, prefer: int | None = None):
        self.backends = list(backends)
        self.prefer = prefer        # Queue mode: this server first; the others only while it is benched
        for b in self.backends:
            b.failover = True
        self.bench_seconds = bench_seconds
        self.log = log or (lambda msg: print(msg, flush=True))
        self.lock = threading.Lock()
        n = len(self.backends)
        self.inflight, self.benched_until, self.trial = [0] * n, [0.0] * n, [False] * n
        self.benched_count, self.moved = [0] * n, 0
        self.recover_timeout = max(b.recover_timeout for b in self.backends)
        self.poll = min(b.poll for b in self.backends)
        self._probing = threading.Lock()
        self.stats = RouterStats(self)

    def _pick(self, skip):
        """Index of the server for the next call, or None if every server not in `skip` is benched."""
        now = time.time()
        with self.lock:
            free = []
            for i in range(len(self.backends)):
                if i in skip:
                    continue
                if self.benched_until[i] > now:
                    continue
                if self.benched_until[i] and not self.trial[i]:
                    self.trial[i] = True          # back from the bench: one trial call first
                    self.inflight[i] += 1
                    return i
                if self.trial[i]:
                    continue                      # its trial call is still out
                free.append(i)
            if not free:
                return None
            i = self.prefer if self.prefer in free else min(free, key=lambda k: self.inflight[k])
            self.inflight[i] += 1
            return i

    def _done(self, i, ok: bool, why: str = ""):
        with self.lock:
            self.inflight[i] -= 1
            if ok:
                if self.trial[i]:
                    self.log(f"[router] server {i + 1} answers again; back in rotation")
                self.trial[i], self.benched_until[i] = False, 0.0
            else:
                self.trial[i] = False
                if self.benched_until[i] <= time.time():
                    self.benched_count[i] += 1
                    self.log(f"[router] server {i + 1} benched for {self.bench_seconds:.0f} s ({why})")
                self.benched_until[i] = time.time() + self.bench_seconds

    def _wait_for_any(self, deadline: float):
        """Every server is benched: probe them in turn (one thread at a time) and put the first one that
        answers cleanly back in rotation. The host watchdogs restart broken servers."""
        if time.time() > deadline:
            raise LLMServerError(f"every model server stayed broken or unreachable for {self.recover_timeout:.0f} s")
        if self._probing.acquire(blocking=False):
            try:
                for i, b in enumerate(self.backends):
                    if b._probe(timeout=max(1.0, min(b.probe_timeout, deadline - time.time()))) == "ok":
                        with self.lock:
                            self.benched_until[i], self.trial[i] = 0.0, False
                        self.log(f"[router] server {i + 1} answers again")
                        return
            finally:
                self._probing.release()
        time.sleep(self.poll)

    def chat(self, prompt: str, images=None, max_tokens: int = 200, temperature: float = 0.4) -> str:
        import requests
        tried, deadline = set(), None
        while True:
            i = self._pick(tried)
            if i is None:
                if tried and len(tried) < len(self.backends):
                    tried = set()                 # the others are benched or on trial: look again shortly
                    time.sleep(self.poll)
                    continue
                if deadline is None:
                    deadline = time.time() + self.recover_timeout
                self._wait_for_any(deadline)
                tried = set()
                continue
            try:
                out = self.backends[i].chat(prompt, images, max_tokens, temperature)
            except ServerBroken as e:
                self._done(i, False, str(e))
            except requests.RequestException as e:
                status = getattr(getattr(e, "response", None), "status_code", None)
                if status is not None and 400 <= status < 500 and status != 429:
                    self._done(i, True)           # a bad request is not the server's fault
                    raise
                self._done(i, False, type(e).__name__)
            else:
                self._done(i, True)
                return out
            tried.add(i)
            with self.lock:
                self.moved += 1


def make(settings):
    if settings.llm_backend == "openai":
        urls = [u.strip() for u in settings.llm_base_url.split(",") if u.strip()]
        if len(urls) > 1:      # Rush: one film spread over several servers; "pin": the first, others as fallback
            return Router([OpenAIBackend(u, settings.llm_model_name, recover_timeout=settings.llm_recover_timeout)
                           for u in urls], prefer=0 if settings.llm_route == "pin" else None)
        return OpenAIBackend(settings.llm_base_url, settings.llm_model_name,
                             restart_cmd=settings.llm_restart_cmd, recover_timeout=settings.llm_recover_timeout)
    return MLXBackend(settings.vlm_model)


def parse_json(text: str):
    """Pull the first JSON object out of a model reply."""
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return None


def pmap(model, fn, items, workers: int = 1):
    """Map fn over items; concurrent only for backends that can serve parallel requests."""
    if workers <= 1 or isinstance(model, MLXBackend):
        for it in items:
            yield fn(it)
        return
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=workers) as ex:
        yield from ex.map(fn, items)
