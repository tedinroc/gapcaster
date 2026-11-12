"""Content canary in the OpenAI-compatible client (gapcaster/llm.py) and scripts/vllm-watchdog.sh,
against a fake server.

The fake answers like a vLLM XPU server in the '!!!' failure (vllm-project/vllm#53480): one '!'
per generated token up to max_tokens, finish_reason "length". It can give one bad reply, answer
every request that way until a restart, break only real requests while the probe passes, drop
connections, answer slowly, or be unavailable for a while.
"""
import json
import os
import shutil
import socket
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
import requests

from gapcaster import llm

CLEAN = "A man walks across the bridge."
WATCHDOG = Path(__file__).resolve().parent.parent / "scripts" / "vllm-watchdog.sh"


class FakeServer:
    def __init__(self):
        # ok | bang (every reply) | bang_real (every reply but the probe's) | down (HTTP 503)
        # | refuse (drop the connection) | slow (answer after `delay` seconds)
        self.mode = "ok"
        self.bang_next = 0          # give this many ordinary requests a reply that turns into '!'
        self.bang_prompts = set()   # prompts that always get '!' while the probe stays clean
        self.after_restart = []     # [(mode, seconds), ...] the server goes through after a restart, then "ok"
        self.after_bang = []        # the same, starting right after the first bang_next reply
        self.delay = 0.0
        self.requests = self.probes = self.restarts = 0
        self.lock = threading.Lock()
        fake = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_POST(self):
                raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
                if self.path.endswith("/restart"):
                    fake.restart()
                    return self._send(200, {"restarted": True})
                body = json.loads(raw)
                content = body["messages"][-1]["content"]
                prompt = content if isinstance(content, str) else "".join(
                    p["text"] for p in content if p["type"] == "text")
                code, text, finish = fake.answer(prompt, int(body.get("max_tokens") or 16))
                if code == "refuse":
                    self.close_connection = True
                    self.connection.shutdown(socket.SHUT_RDWR)
                    return
                if code != 200:
                    return self._send(code, {"error": "unavailable" if code >= 500 else "bad request"})
                self._send(200, {"choices": [{"message": {"role": "assistant", "content": text},
                                              "finish_reason": finish}],
                                 "usage": {"prompt_tokens": 10, "completion_tokens": 5}})

            def _send(self, code, obj):
                out = json.dumps(obj).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(out)))
                self.end_headers()
                self.wfile.write(out)

        class Server(ThreadingHTTPServer):
            request_queue_size = 256       # like a real server; the default 5 drops connects under 16 threads

        self.srv = Server(("127.0.0.1", 0), Handler)
        self.srv.daemon_threads = True
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        port = self.srv.server_address[1]
        self.root = f"http://127.0.0.1:{port}"
        self.url = self.root + "/v1"
        self.restart_cmd = (f'"{sys.executable}" -c "import urllib.request; '
                            f"urllib.request.urlopen('{self.root}/restart', data=b'')\"")

    def restart(self):
        with self.lock:
            self.restarts += 1
        self.go_through(self.after_restart)

    def go_through(self, steps):
        steps = list(steps)
        with self.lock:
            self.mode = steps[0][0] if steps else "ok"

        def go():
            for mode, secs in steps:
                with self.lock:
                    self.mode = mode
                time.sleep(secs)
            with self.lock:
                self.mode = "ok"
        if steps:
            threading.Thread(target=go, daemon=True).start()

    def answer(self, prompt, max_tokens):
        with self.lock:
            probe = prompt == llm.PROBE_PROMPT
            if probe:
                self.probes += 1
            else:
                self.requests += 1
            mode, delay = self.mode, self.delay
            if prompt == "BAD REQUEST":
                return 400, None, None
            if mode == "down":
                return 503, None, None
            if mode == "refuse":
                return "refuse", None, None
            if mode == "bang" or (mode == "bang_real" and not probe):
                return 200, "!" * max_tokens, "length"
            if not probe and self.bang_next > 0:
                self.bang_next -= 1
                if self.after_bang:
                    steps, self.after_bang = self.after_bang, []
                    threading.Thread(target=self.go_through, args=(steps,), daemon=True).start()
                head = '{"subjects": ["older'
                return 200, head + "!" * (max_tokens - 5), "length"
            if not probe and prompt in self.bang_prompts:
                return 200, "!" * max_tokens, "length"
        if mode == "slow":
            time.sleep(delay)
        return 200, ("ready" if probe else CLEAN), "stop"

    def later(self, seconds, **state):
        def go():
            time.sleep(seconds)
            with self.lock:
                for k, v in state.items():
                    setattr(self, k, v)
        threading.Thread(target=go, daemon=True).start()


@pytest.fixture
def fake():
    f = FakeServer()
    yield f
    f.srv.shutdown()


def client(fake, **kw):
    kw.setdefault("recover_timeout", 5.0)
    return llm.OpenAIBackend(fake.url, "qwen", poll=0.02, backoff=0.01, log=lambda m: None, **kw)


# --- signature -------------------------------------------------------------------------------

def test_signature():
    assert llm.degenerate("!" * llm.BANG_MIN)
    assert llm.degenerate('{"subjects": ["older' + "!" * 12, "length")
    assert llm.degenerate("A man walks!!!!", "length")          # failure started late in the reply
    for ok in ("", None, "Stop!", "No!!! Not now!", "Wow" + "!" * 11, CLEAN):
        assert not llm.degenerate(ok, "stop")
    assert not llm.degenerate("Watch out!!!!", "stop")           # a finished reply may shout


def test_probe_is_long_enough_to_show_the_failure(fake):
    assert llm.PROBE_MAX_TOKENS >= 2 * llm.BANG_MIN
    m = client(fake)
    assert m._probe() == "ok"
    fake.mode = "bang"
    assert m._probe() == "bang"
    fake.mode = "down"
    assert m._probe() == "down"


# --- the client ------------------------------------------------------------------------------

def test_single_bad_reply_is_resent_without_touching_the_server(fake):
    fake.bang_next = 1
    m = client(fake)
    assert m.chat("describe") == CLEAN
    assert (fake.requests, fake.probes, fake.restarts) == (2, 0, 0)
    s = m.stats.as_dict()
    assert (s["calls"], s["degenerate_replies"], s["retried_ok"], s["server_recoveries"]) == (1, 1, 1, 0)


def test_broken_server_is_restarted_once_for_all_threads(fake):
    fake.mode = "bang"
    m = client(fake, restart_cmd=fake.restart_cmd)
    out = list(llm.pmap(m, lambda i: m.chat(f"shot {i}"), range(8), workers=8))
    assert out == [CLEAN] * 8
    assert fake.restarts == 1
    s = m.stats.as_dict()
    assert (s["server_restarts"], s["server_recoveries"], s["gave_up"]) == (1, 1, 0)
    assert s["retried_ok"] == 8 and s["calls"] == 8


def test_server_broken_at_start_survives_a_restart_that_drops_connections(fake):
    # the restart takes longer than the client's own short retries; nobody has had a clean reply yet
    fake.mode = "bang"
    fake.after_restart = [("refuse", 0.6)]
    m = client(fake, restart_cmd=fake.restart_cmd)
    out = list(llm.pmap(m, lambda i: m.chat(f"shot {i}"), range(16), workers=16))
    assert out == [CLEAN] * 16
    assert fake.restarts == 1


def test_without_restart_command_it_waits_for_the_watchdog(fake):
    fake.mode = "bang"
    fake.later(0.5, mode="ok")
    m = client(fake)
    assert m.chat("describe") == CLEAN
    s = m.stats.as_dict()
    assert (s["server_restarts"], s["server_recoveries"]) == (0, 1)
    assert s["recovery_seconds"] >= 0.3


def test_failed_restart_command_is_counted_and_the_external_restart_still_counts(fake):
    fake.mode = "bang"
    fake.later(0.5, mode="ok")
    m = client(fake, restart_cmd=f'"{sys.executable}" -c "raise SystemExit(3)"')
    assert m.chat("describe") == CLEAN
    s = m.stats.as_dict()
    assert (s["server_restarts"], s["restart_failures"], s["server_recoveries"]) == (0, 1, 1)


def test_unreachable_server_does_not_run_the_restart_command(fake):
    m = client(fake, restart_cmd=fake.restart_cmd)
    assert m.chat("first") == CLEAN
    fake.mode = "down"
    fake.later(0.5, mode="ok")
    assert m.chat("second") == CLEAN
    s = m.stats.as_dict()
    assert fake.restarts == 0 and s["server_recoveries"] == 1
    assert (s["resent_after_error"], s["retried_ok"]) == (1, 0)


def test_server_that_stays_broken_stops_the_run_and_later_calls_fail_at_once(fake):
    fake.mode = "bang"
    m = client(fake, recover_timeout=0.3)
    with pytest.raises(llm.LLMServerError):
        m.chat("describe")
    before = fake.requests
    t = time.time()
    with pytest.raises(llm.LLMServerError):
        m.chat("another")
    assert time.time() - t < 0.2 and fake.requests == before


def test_reply_that_stays_bad_on_a_healthy_server_becomes_no_answer(fake):
    fake.bang_prompts = {"cursed"}
    m = client(fake)
    assert m.chat("cursed") == ""
    assert fake.requests == m.MAX_ATTEMPTS and fake.restarts == 0
    s = m.stats.as_dict()
    assert (s["gave_up"], s["server_recoveries"], s["calls"]) == (1, 0, 1)
    assert m.chat("fine") == CLEAN          # the client is still usable


def test_every_request_bad_while_the_probe_passes_stops_the_run_without_restart_command(fake):
    fake.mode = "bang_real"
    m = client(fake)
    assert m.chat("a") == "" and m.chat("b") == ""
    with pytest.raises(llm.LLMServerError):
        m.chat("c")                         # third call in a row without an answer


def test_every_request_bad_while_the_probe_passes_is_restarted_with_restart_command(fake):
    fake.mode = "bang_real"
    fake.after_restart = [("down", 0.3)]
    m = client(fake, restart_cmd=fake.restart_cmd)
    assert m.chat("a") == "" and m.chat("b") == ""
    assert m.chat("c") == CLEAN             # forced restart on the third
    assert fake.restarts == 1


def test_failed_restart_command_in_a_forced_recovery_stops_the_run_at_once(fake):
    fake.mode = "bang_real"
    m = client(fake, restart_cmd=f'"{sys.executable}" -c "raise SystemExit(1)"')
    assert m.chat("a") == "" and m.chat("b") == ""
    t = time.time()
    with pytest.raises(llm.LLMServerError, match="restart command failed"):
        m.chat("c")
    assert time.time() - t < 2 and m.stats.as_dict()["server_recoveries"] == 0


def test_a_server_reached_once_is_waited_for_even_before_a_clean_reply(fake):
    # the only reply so far was garbled; then the server drops connections for a while
    fake.bang_next = 1
    fake.after_bang = [("refuse", 0.5)]
    m = client(fake)
    assert m.chat("describe") == CLEAN
    assert m.stats.as_dict()["server_recoveries"] == 1


def test_outage_alone_never_runs_the_restart_command(fake):
    m = client(fake, restart_cmd=fake.restart_cmd)
    m.RESTART_EVERY = 0.1
    assert m.chat("first") == CLEAN
    fake.mode = "down"
    fake.later(0.8, mode="ok")
    assert m.chat("second") == CLEAN
    assert fake.restarts == 0


def test_restart_is_repeated_when_the_server_comes_back_broken(fake):
    fake.mode = "bang"
    fake.after_restart = [("down", 0.1), ("bang", 0.6)]
    m = client(fake, restart_cmd=fake.restart_cmd)
    m.RESTART_EVERY = 0.2
    assert m.chat("describe") == CLEAN
    assert fake.restarts >= 2 and m.stats.as_dict()["server_recoveries"] == 1


def test_review_page_builds_when_the_injected_test_was_stopped(tmp_path):
    from gapcaster import review
    src = Path(__file__).resolve().parent.parent / "samples" / "tears-of-steel-0-140"
    run = tmp_path / "run"
    shutil.copytree(src, run)
    doc = json.loads((run / "script.json").read_text())
    doc["metrics"]["injected_error_test"] = {"error": "LLMServerError: model server failed"}
    doc["metrics"]["llm_with_injected_test"] = dict(doc["metrics"].get("llm") or {}, degenerate_replies=3, server_recoveries=1)
    (run / "script.json").write_text(json.dumps(doc))
    review.build(run)
    page = (run / "review.html").read_text()
    assert "injected-error test (model server failed)" in page and "server recoveries" in page


def test_unreachable_server_before_any_reply_fails_fast():
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()
    m = llm.OpenAIBackend(f"http://127.0.0.1:{port}/v1", "qwen", poll=0.02, backoff=0.01, log=lambda m: None)
    t = time.time()
    with pytest.raises(requests.ConnectionError):
        m.chat("describe")
    assert time.time() - t < 3


def test_stalled_request_goes_to_recovery_instead_of_retrying_the_timeout(fake):
    m = client(fake, request_timeout=0.3, probe_timeout=0.3)
    assert m.chat("first") == CLEAN
    fake.mode, fake.delay = "slow", 2.0
    fake.later(0.8, mode="ok")
    assert m.chat("second") == CLEAN
    assert m.stats.as_dict()["server_recoveries"] == 1


def test_bad_request_is_not_retried(fake):
    m = client(fake)
    assert m.chat("first") == CLEAN
    with pytest.raises(requests.HTTPError):
        m.chat("BAD REQUEST")
    assert fake.requests == 2 and fake.probes == 0


def test_recovery_limit_per_run(fake):
    m = client(fake, restart_cmd=fake.restart_cmd)
    m.MAX_RECOVERIES = 1
    fake.mode = "bang"
    assert m.chat("one") == CLEAN           # first break: restarted
    fake.mode = "bang"
    with pytest.raises(llm.LLMServerError):
        m.chat("two")                       # second break: over the limit
    assert fake.restarts == 1


# --- the watchdog ----------------------------------------------------------------------------

def run_watchdog(fake, tmp_path, seconds, until=None, docker_state="running", until_text=None):
    """Run scripts/vllm-watchdog.sh against the fake for `seconds`, or until `until()` holds or
    `until_text` appears in its output (each probe starts python3, which can be slow on a busy machine)."""
    if not (shutil.which("bash") and shutil.which("curl") and shutil.which("python3")):
        pytest.skip("needs bash, curl and python3")
    docker = tmp_path / "docker"
    docker.write_text("#!/bin/sh\ncase \"$1\" in\n"
                      f"  restart|start) curl -s -X POST -d '' '{fake.root}/restart' >/dev/null ;;\n"
                      f"  inspect) echo {docker_state} ;;\nesac\n")
    docker.chmod(0o755)
    env = dict(os.environ, URL=fake.url, DOCKER=str(docker), INTERVAL="0.1", STARTUP_LIMIT="5")
    p = subprocess.Popen(["bash", str(WATCHDOG)], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    out = []
    reader = threading.Thread(target=lambda: out.extend(iter(p.stdout.readline, "")), daemon=True)
    reader.start()
    t = time.time()
    while (time.time() - t < seconds and not (until and until()) and p.poll() is None
           and not (until_text and until_text in "".join(out))):
        time.sleep(0.05)
    if until and until():
        time.sleep(1.0)                   # let it log what follows the event
    if p.poll() is None:
        p.terminate()
    p.wait(timeout=5)
    reader.join(timeout=5)
    return "".join(out)


def test_watchdog_restarts_a_server_that_answers_bangs(fake, tmp_path):
    fake.mode = "bang"
    fake.after_restart = [("down", 0.4)]
    out = run_watchdog(fake, tmp_path, 8, until=lambda: fake.restarts > 0)
    assert fake.restarts == 1 and fake.mode == "ok", out
    assert "first probe: BANG" in out and "restart #1" in out and "healthy again" in out


def test_watchdog_leaves_an_unreachable_server_alone(fake, tmp_path):
    fake.mode = "down"
    out = run_watchdog(fake, tmp_path, 3)
    assert fake.restarts == 0, out
    assert "first probe: ERR" in out


def test_watchdog_does_not_start_a_container_it_never_saw_healthy(fake, tmp_path):
    fake.mode = "down"
    out = run_watchdog(fake, tmp_path, 10, docker_state="exited", until_text="was not seen healthy")
    assert fake.restarts == 0, out
    assert "was not seen healthy" in out


def test_watchdog_stops_when_the_url_is_not_served_by_the_container(fake, tmp_path):
    fake.mode = "bang"                     # the stub's restart brings the URL back at once: wrong container
    out = run_watchdog(fake, tmp_path, 4)
    assert "not served by this container" in out, out
