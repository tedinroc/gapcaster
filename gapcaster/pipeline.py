"""End-to-end run: shots -> dialogue gaps -> shot facts -> write -> fit loop -> verify -> mix."""
import json
import math
import re
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf
import yaml

from . import config, gapmap, llm, media, prompts, scenes, styleguard, zh
from .config import Settings
from .tts import TTS, TTSPool


FRAME_WORKERS = min(16, os.cpu_count() or 4)     # keyframe grabs at once (ffmpeg processes)

CREDITS = re.compile(r"\b(?:supported by|film fund|foundation presents|copyright|produced by|directed by|music by|"
                     r"screenplay by|written by|render farm|end credits|credits)\b|\bpresents\.?$|©|www\.|\.(?:org|com)\b", re.I)
# production credits read out in a Chinese line
CREDITS_ZH = re.compile(r"導演[:：]|編劇[:：]|製片[:：]|監製[:：]|配樂[:：]|出品|贊助|版權所有|特別感謝|製作名單|演職員|片尾名單")


def clean(reply: str, lang: str = "en", verbatim=()) -> str:
    """Normalise a model reply to one line of narration; '' when it is unusable (empty, SKIP, reasoning only).
    zh-TW: also put in Traditional Chinese, Taiwan usage (zh.clean: OpenCC s2tw on Simplified text only, plus a
    curated word list); a reply without Chinese is dropped unless it is exactly one of `verbatim`, the slot's
    unread on-screen texts (EXIT). English ignores `verbatim`."""
    if zh.is_zh(lang):
        return zh.clean(reply, verbatim)
    t = reply.rsplit("</think>", 1)[-1] if "</think>" in reply else reply
    if "<think>" in t:
        return ""
    t = t.strip().strip('"').strip()
    if not t or re.fullmatch(r"skip\W*", t, re.I) or not re.search(r"[A-Za-z]{2,}", t):
        return ""
    return t


def portable(value):
    """Settings for script.json without local filesystem paths."""
    if isinstance(value, str) and value.startswith(("/", "~")):
        return Path(value).name
    return value


class Beside:
    """Runs one stage on a daemon thread beside the main thread. result() waits and re-raises its error.
    A daemon thread, so a run that fails in the main thread exits without waiting for it."""

    def __init__(self, fn):
        self._value, self._error = None, None
        self._thread = threading.Thread(target=self._go, args=(fn,), daemon=True)
        self._thread.start()

    def _go(self, fn):
        try:
            self._value = fn()
        except BaseException as e:  # noqa: BLE001 - handed to result()
            self._error = e

    def result(self):
        self._thread.join()
        if self._error is not None:
            raise self._error
        return self._value


class Timer:
    def __init__(self):
        self.stages = {}

    def __call__(self, name):
        timer = self

        class _T:
            def __enter__(self):
                self.t = time.time()

            def __exit__(self, *a):
                timer.stages[name] = round(timer.stages.get(name, 0) + time.time() - self.t, 2)
        return _T()


def cast_text(cast, t: float | None = None, lang: str = "en"):
    """Cast sheet as prompt text. Before an entry's `named_from` time the film has not
    introduced the name yet, so the writer is told to use the look instead (AD practice).
    zh-TW: an entry's optional `name_zh` (e.g. 希莉亞) is the name to say; the English name is
    kept beside it because the shot facts are in English."""
    if zh.is_zh(lang):
        return cast_text_zh(cast, t)
    rows = []
    for c in cast:
        nf = c.get("named_from")
        if t is not None and nf is not None and t < float(nf):
            rows.append(f"{c['look']} (not named yet: describe by look, do not say '{c['name']}')")
        else:
            rows.append(f"{c['name']}: {c['look']}")
    return "; ".join(rows) or "none provided"


def cast_text_zh(cast, t: float | None = None):
    rows = []
    for c in cast:
        name, nz = c["name"], c.get("name_zh")
        say = nz or name
        nf = c.get("named_from")
        if t is not None and nf is not None and t < float(nf):
            rows.append(f"{c['look']}（還沒介紹名字：用外觀描述，不要說「{say}」）")
        elif nz:
            rows.append(f"{nz}（英文事實裡的 {name}）：{c['look']}")
        else:
            rows.append(f"{name}：{c['look']}")
    return "；".join(rows) or "（無）"


def facts_text(shots_by_id, ids):
    rows = []
    for i in ids:
        f = shots_by_id[i].get("facts") or {}
        sh = shots_by_id[i]
        rows.append(f"- {i} ({sh['start']:.1f}-{sh['end']:.1f}s): who={f.get('who','?')}; where={f.get('where','?')}; "
                    f"action={f.get('action','?')}; text={f.get('text','')}; key={f.get('key','')}")
    return "\n".join(rows)


def dialogue_near(spans, t0, t1, before=True):
    if before:
        prev = [s for s in spans if s["end"] <= t0 + 0.05]
        return prev[-1]["text"][-160:] if prev else ""
    nxt = [s for s in spans if s["start"] >= t1 - 0.05]
    return nxt[0]["text"][:160] if nxt else ""


def build_slots(gaps, shots, s: Settings):
    slots = []
    for g in gaps:
        cuts = [g["start"]]
        if g["end"] - g["start"] > s.max_slot:
            for sh in shots:
                if g["start"] + 2.0 < sh["start"] < g["end"] - 2.0 and sh["start"] - cuts[-1] >= 2.5:
                    cuts.append(sh["start"])
        cuts.append(g["end"])
        for a, b in zip(cuts, cuts[1:]):
            now = [sh["id"] for sh in shots if gapmap.overlap(a, b, sh["start"], sh["end"]) > 0.2]
            # the shot that cut away just before the silence: only its unread on-screen text may still be read
            prev = [sh["id"] for sh in shots if sh["id"] not in now and a - 2.5 < sh["end"] <= a + 0.2]
            slots.append({"start": round(a, 3), "end": round(b, 3), "shots": now, "prev": prev})
    return slots


def screen_text(shot) -> str:
    return str((shot.get("facts") or {}).get("text", "") or "").strip()


def chains(slots, breath: float):
    """Split the slots into runs that depend on each other. A placed line never outlasts its slot
    (it fits the room left in it), so a slot that starts at least `breath` after every earlier slot
    has ended always starts at its own start: nothing written before it can push it back.
    Such a slot opens a new chain; chains can then be written at the same time."""
    out, edge = [], None
    for sl in slots:
        if out and sl["start"] < edge + breath:
            out[-1].append(sl)
        else:
            out.append([sl])
        edge = sl["end"] if edge is None else max(edge, sl["end"])
    return out


def text_owners(groups, by_id, min_slot: float):
    """On-screen text is read once, in the first slot that offers it. For each chain, the texts it may
    read: those not offered by an earlier chain (judged by each slot's own length, which is exact for
    the first slot of a chain; a later slot pushed below min_slot by the line before it is the one
    case where the serial loop could still hand the text to a later chain)."""
    owned, seen = [set() for _ in groups], set()
    for c, group in enumerate(groups):
        for sl in group:
            if sl["end"] - sl["start"] < min_slot or not sl["shots"]:
                continue
            for i in sl.get("prev", []) + sl["shots"]:
                t = screen_text(by_id[i])
                k = t.lower()
                if len(t) >= 3 and k not in seen and not CREDITS.search(t):
                    seen.add(k)
                    owned[c].add(k)
    return owned


class Narration:
    """What changes with the narration language: the prompts, the budget unit (words or characters)
    and the deterministic checks. English keeps the original behaviour exactly."""

    def __init__(self, s: Settings):
        self.s, self.lang, self.zh = s, s.lang, zh.is_zh(s.lang)
        p = prompts
        self.WRITE, self.SHORTEN, self.RESTYLE, self.READ_TEXT = (
            (p.WRITE_ZH, p.SHORTEN_ZH, p.RESTYLE_ZH, p.READ_TEXT_ZH) if self.zh else (p.WRITE, p.SHORTEN, p.RESTYLE, p.READ_TEXT))
        # reply tokens for a line and for a shortened line (a Chinese character is about one token or more)
        self.max_tokens, self.short_tokens = (120, 90) if self.zh else (80, 60)

    def budget(self, avail: float) -> int:
        if self.zh:
            return zh.budget(avail, self.s.chars_per_sec)
        return max(3, min(18, math.floor(avail * self.s.words_per_sec)))

    def clean(self, reply: str, verbatim=()) -> str:
        return clean(reply, self.lang, verbatim)

    def text_note(self, unread) -> str:
        if self.zh:
            return zh.text_note(unread)
        return ("On-screen text not read yet (read the story-relevant part, e.g. a headline): "
                + " | ".join(f'"{u}"' for u in unread)) if unread else ""

    def reads_text(self, story, text: str) -> bool:
        if self.zh:
            return zh.reads_text(story, text)
        return any(styleguard.content_words(u) & styleguard.content_words(text) for u in story)

    def credits(self, text: str) -> bool:
        return bool(CREDITS.search(text) or (self.zh and CREDITS_ZH.search(text)))

    def problems(self, hard) -> str:
        return "、".join(styleguard.ZH_PROBLEMS.get(h, h) for h in hard) if self.zh else ", ".join(hard)

    def shorten_target(self, text: str, avail: float, spoken: float) -> int:
        if self.zh:
            return max(zh.BUDGET_MIN, math.floor(zh.length(text) * avail / spoken * 0.9))
        return max(2, math.floor(len(text.split()) * avail / spoken * 0.9))


class Writer:
    """Writes, gates and fits the lines for a run of consecutive slots (one chain, or the whole film)."""

    def __init__(self, model, tts, by_id, spans, cast, start: float, s: Settings, tts_lock=None, log=None):
        self.model, self.tts, self.by_id, self.spans, self.cast, self.start, self.s = model, tts, by_id, spans, cast, start, s
        self.tts_lock, self.log = tts_lock, log
        self.L = Narration(s)
        self.stop = threading.Event()   # set when another chain failed: finish the current slot, then stop

    def synth(self, text, speed):
        if self.tts_lock is None:
            return self.tts.synth(text, speed)
        with self.tts_lock:     # one TTS model in this process: lines from different chains take turns
            return self.tts.synth(text, speed)

    def offer(self, slot, read_text, allowed=None):
        """On-screen text this slot should read: not read yet (and owned by this chain, when given)."""
        unread = []
        for i in slot.get("prev", []) + slot["shots"]:
            t = screen_text(self.by_id[i])
            k = t.lower()
            if len(t) >= 3 and k not in read_text and not CREDITS.search(t) and (allowed is None or k in allowed):
                unread.append(t[:90])
                read_text.add(k)
        return unread

    def run(self, slots, recent=(), allowed=None):
        """The writing loop over consecutive slots. Returns ([(line, audio or None)], skipped repeats).
        `recent` seeds the lines placed just before the first slot."""
        s, model, by_id, spans, cast, start, L = self.s, self.model, self.by_id, self.spans, self.cast, self.start, self.L
        items, recent, prev_end, read_text, skipped_repeats = [], list(recent), -1.0, set(), 0
        for slot in slots:
            if self.stop.is_set():
                break
            begin = max(slot["start"], prev_end + s.breath)
            avail = slot["end"] - begin
            if avail < s.min_slot or not slot["shots"]:
                continue
            budget = L.budget(avail)
            facts = facts_text(by_id, slot["shots"])
            unread = self.offer(slot, read_text, allowed)
            text_note = L.text_note(unread)
            text = L.clean(model.chat(L.WRITE.format(text_note=text_note,
                cast=cast_text(cast, start + slot["start"], s.lang), recent=" | ".join(recent[-3:]) or "(none)",
                before=dialogue_near(spans, slot["start"], slot["end"], True),
                after=dialogue_near(spans, slot["start"], slot["end"], False),
                facts=facts, avail=avail, budget=budget), max_tokens=L.max_tokens), unread)
            if not text:
                continue
            if not s.fit:
                # model-only baseline: the model's first line, as written, at the start of its silence; no
                # repeat filter, text gate, style gate, speed-up or rewrite. Measured, and placed even if too long.
                a, d = self.synth(text, 1.0)
                over = d > avail + 1e-6
                rec = {"start": round(begin, 2), "window_end": slot["end"], "avail": round(avail, 2), "text": text,
                       "duration": round(d, 2), "speed": 1.0, "budget_words": budget,
                       "attempts": [{"text": text, "seconds": round(d, 2), "fit": not over, "speed": 1.0,
                                     "reason": "baseline: placed as written"}],
                       "status": "overflow" if over else "fit", "shots": slot["shots"], "text_read": unread,
                       "verify": {}, "flags": ["baseline: placed as written, not fitted"]
                       + ([f"overflows its silence by {d - avail:.1f}s"] if over else []), "review": "pending"}
                if L.zh:
                    rec["budget_unit"] = "chars"
                prev_end = begin + d
                recent.append(text)
                items.append((rec, a))
                if self.log:
                    self.log(f"  {begin:7.1f}s [baseline {'over' if over else 'fits'}] {text}")
                continue
            if styleguard.is_repeat(text, recent, lang=s.lang):
                skipped_repeats += 1
                continue
            attempts, status, audio, dur, speed = [], "overflow", None, 0.0, 1.0
            # text gate: story text on screen must be read (deterministic check, model rewrite)
            story = unread
            if story and not L.reads_text(story, text):
                attempts.append({"text": text, "seconds": None, "fit": False, "reason": "text gate: on-screen text not read"})
                text = L.clean(model.chat(L.READ_TEXT.format(text=" | ".join(story), budget=budget, line=text),
                                          max_tokens=L.max_tokens), unread) or text
            for k in range(s.max_rewrites + 1):
                hard, soft = styleguard.check(text, budget, exempt=unread, lang=s.lang)
                if L.credits(text):
                    hard.append("credits")
                if hard:
                    attempts.append({"text": text, "seconds": None, "fit": False, "reason": "style: " + ", ".join(hard)})
                    if k == s.max_rewrites:
                        status = "style"
                        break
                    text = L.clean(model.chat(L.RESTYLE.format(problems=L.problems(hard), budget=budget, line=text),
                                              max_tokens=L.max_tokens), unread) or text
                    continue
                fit = False
                for sp in s.speeds:
                    a, d = self.synth(text, sp)
                    if sp == s.speeds[0]:
                        d1 = d
                    if d <= avail:
                        audio, dur, speed, fit = a, d, sp, True
                        break
                attempts.append({"text": text, "seconds": round(d1, 2), "fit": fit, "speed": speed if fit else None,
                                 "reason": "fits" if fit else f"overflow {d1:.1f}s > {avail:.1f}s"})
                if fit:
                    status = "fit"
                    break
                if k == s.max_rewrites:
                    break
                target = L.shorten_target(text, avail, d1)
                shorter = L.clean(model.chat(L.SHORTEN.format(dur=d1, avail=avail, target=target, line=text),
                                             max_tokens=L.short_tokens), unread)
                if not shorter:
                    break
                text = shorter
            hard, soft = styleguard.check(text, budget, exempt=unread, lang=s.lang)
            conf = min([float((by_id[i].get("facts") or {}).get("confidence", 0.5) or 0.5) for i in slot["shots"]])
            flags = list(soft)
            if conf < 0.6:
                flags.append(f"low vision confidence {conf:.2f}")
            if L.zh:
                spelled = zh.spelled_words(text)
                if spelled:     # an English word the Chinese voice can only spell (add name_zh to the cast sheet)
                    flags.append("spelled out letter by letter by the TTS: " + ", ".join(spelled))
            if status == "style":
                last = attempts[-1]["reason"] if attempts else "style"
                flags.append(f"held by the style gate ({last.replace('style: ', '')}); describer decides")
            elif status != "fit":
                flags.append("does not fit: needs extended AD (pause) or a cut")
            rec = {"start": round(begin, 2), "window_end": slot["end"], "avail": round(avail, 2),
                   "text": text, "duration": round(dur, 2) if audio is not None else None, "speed": speed,
                   "budget_words": budget, "attempts": attempts, "status": status, "shots": slot["shots"],
                   "text_read": unread, "verify": {}, "flags": flags, "review": "pending"}
            if L.zh:
                rec["budget_unit"] = "chars"     # budget_words holds characters for a Chinese line
            if audio is not None:
                prev_end = begin + dur
                recent.append(text)
            items.append((rec, audio))
            if self.log:
                self.log(f"  {begin:7.1f}s [{status}] {text}")
        return items, skipped_repeats


# settings that shape the facts and the dialogue map: a run may reuse another run's facts only if they agree
FACT_SETTINGS = ("dialogue_lang", "merge_pause", "lead", "tail", "min_slot", "max_slot", "asr_backend",
                 "asr_ov_model", "whisper_model", "vlm_model", "llm_model_name")


def write_facts(out, video, start, total, shot_list, spans, asr_spans, vad_spans, gaps, s: Settings):
    """facts.json: everything a second run of the same film needs to skip straight to writing (Bilingual)."""
    doc = {"version": 1, "source": {"file": Path(video).name, "start": start, "end": start + total},
           "clip_seconds": total, "settings": {k: portable(getattr(s, k)) for k in FACT_SETTINGS},
           "shots": [dict(sh, frames=[os.path.relpath(f, out) for f in sh["frames"]]) for sh in shot_list],
           "dialogue": spans, "dialogue_asr": asr_spans, "speech_vad": vad_spans, "gaps": gaps}
    tmp = Path(out) / ".facts.json.tmp"
    tmp.write_text(json.dumps(doc, ensure_ascii=False))
    os.replace(tmp, Path(out) / "facts.json")      # appears whole or not at all


def wait_for_facts(src_dir, s: Settings, timeout: float = 3600.0, poll: float = 2.0, log=print) -> dict:
    """The facts.json of another run of the same film; waits while that run is still reading the film."""
    path, t0, said = Path(src_dir) / "facts.json", time.time(), False
    while not path.exists():
        if time.time() - t0 > timeout:
            raise RuntimeError(f"{path} did not appear within {timeout:.0f} s (did that run fail?)")
        if not said:
            log(f"waiting for {path.parent.name}/facts.json")
            said = True
        time.sleep(poll)
    doc = json.loads(path.read_text())
    mine = {k: portable(getattr(s, k)) for k in FACT_SETTINGS}
    differ = {k: (doc["settings"].get(k), v) for k, v in mine.items() if doc["settings"].get(k) != v}
    if differ:
        raise ValueError(f"cannot reuse {path}: it was made with different settings {differ}")
    return doc


def make_writer(model, tts, by_id, spans, cast, start, s: Settings, log=None):
    """(writer, parallel). Chains run in parallel only against a server that batches requests;
    in-process MLX stays serial. In parallel, Kokoro gets a TTSPool: s.tts_workers pipelines on the CPU
    (one shared model), one on the XPU, each on its own thread. Any other TTS is shared behind a lock."""
    # the baseline places lines that outlast their silence, so chains could push each other: serial only
    parallel = s.write_parallel and s.fit and s.concurrency > 1 and not isinstance(model, llm.MLXBackend)
    if parallel and getattr(tts, "backend", "") == "kokoro":
        size = max(1, s.tts_workers) if getattr(tts, "device", "") == "cpu" else 1
        return Writer(model, TTSPool(tts, size), by_id, spans, cast, start, s, log=log), parallel
    return Writer(model, tts, by_id, spans, cast, start, s, tts_lock=threading.Lock() if parallel else None, log=log), parallel


def needs_context(items, recent, lang: str = "en") -> bool:
    """A chain is written without the lines placed just before it. The serial loop would have
    compared its first drafts with those lines and skipped a repeat; True when that would happen."""
    if not recent:
        return False
    local = []
    for rec, audio in items:
        if len(local) >= 2:         # is_repeat looks at the last two placed lines only
            break
        if styleguard.is_repeat(rec["attempts"][0]["text"], recent + local, lang=lang):
            return True
        if audio is not None:
            local.append(rec["text"])
    return False


def write_lines(writer: Writer, slots, s: Settings, parallel: bool):
    """All lines in film order: [(line, audio or None)], skipped repeats, and how they were written.
    Parallel: independent chains are written at the same time (up to s.write_workers), then joined in
    order; a chain whose first drafts repeat the lines just before it is written again with them."""
    if not parallel:
        items, repeats = writer.run(slots)
        return items, repeats, {"write_mode": "serial"}
    from concurrent.futures import FIRST_EXCEPTION, wait
    groups = chains(slots, s.breath)
    owned = text_owners(groups, writer.by_id, s.min_slot)
    order = sorted(range(len(groups)), key=lambda c: -len(groups[c]))    # longest chains first
    ex = ThreadPoolExecutor(max_workers=max(1, min(s.concurrency, s.write_workers)))
    try:
        futures = {ex.submit(writer.run, groups[c], (), owned[c]): c for c in order}
        finished, _ = wait(futures, return_when=FIRST_EXCEPTION)
        for f in finished:
            if f.exception() is not None:
                raise f.exception()
        done = {c: f.result() for f, c in futures.items()}
    except BaseException:
        # one chain failed (or Ctrl-C): the others stop after their current slot; queued ones never start
        writer.stop.set()
        ex.shutdown(wait=False, cancel_futures=True)
        raise
    ex.shutdown()
    items, repeats, recent, rewritten = [], 0, [], 0
    for c in range(len(groups)):
        got, reps = done[c]
        if needs_context(got, recent, s.lang):
            if writer.log:
                writer.log(f"  (the run of silences at {groups[c][0]['start']:.1f}s repeats the line before it: rewriting it with that line)")
            got, reps = writer.run(groups[c], recent=recent, allowed=owned[c])
            rewritten += 1
        items += got
        repeats += reps
        recent += [rec["text"] for rec, audio in got if audio is not None]
    return items, repeats, {"write_mode": "parallel chains", "write_chains": len(groups),
                            "write_chains_rewritten_with_context": rewritten}


def run(video, out_dir, start=0.0, end=None, cast_path=None, ref_srt=None, settings: Settings | None = None,
        inject: int = 0, log=print, reuse=None):
    s = settings or Settings()
    config.check(s)
    if inject and zh.is_zh(s.lang):
        raise ValueError("the injected-error test (--inject) builds English corruptions: run it with --lang en")
    out = media.ensure_dir(out_dir)
    frames_dir = media.ensure_dir(out / "frames")
    lines_dir = media.ensure_dir(out / "lines")
    T = Timer()
    cast = yaml.safe_load(open(cast_path)) if cast_path else []
    t_all = time.time()

    if reuse:
        # Bilingual: the clip, shots, keyframes, dialogue map and shot facts come from another run of the same
        # film (written to its facts.json as soon as its shot facts were done); this run only writes and voices
        src_dir = Path(reuse)
        with T("reuse_wait"):
            reused = wait_for_facts(src_dir, s, log=log)
        clip, total = src_dir / "clip.mp4", reused["clip_seconds"]
        shot_list = reused["shots"]
        for sh in shot_list:
            sh["frames"] = [str(src_dir / f) for f in sh["frames"]]
        spans, asr_spans, vad_spans, gaps = (reused[k] for k in ("dialogue", "dialogue_asr", "speech_vad", "gaps"))
        with T("load_models"):
            model = llm.make(s)
            tts = TTS(s.tts_model, s.tts_voice, s.lang, backend=s.tts_backend, device=s.tts_device or None,
                      threads=s.tts_threads)
        by_id = {sh["id"]: sh for sh in shot_list}
        log(f"reused {len(shot_list)} shots, their facts and the dialogue map from {src_dir.name}")
    else:
        with T("prepare"):
            end = end or media.duration(video)
            clip = out / "clip.mp4"
            media.cut(video, clip, start, end)
            total = media.duration(clip)
            wav16 = out / "clip16k.wav"
            media.extract_audio(clip, wav16)
        log(f"clip {total:.1f}s")

        def find_shots():
            """Shot boundaries and keyframes (CPU). Runs beside the dialogue map and model loading,
            which do not need them. Keyframes are grabbed several at a time (each ffmpeg call is
            mostly start-up and seek latency)."""
            with T("shots"):
                found = scenes.shots(clip)
                jobs = []
                for sh in found:
                    sh["frames"] = []
                    for k, t in enumerate(scenes.keyframe_times(sh)):
                        sh["frames"].append(str(frames_dir / f"{sh['id']}_{k}.jpg"))
                        jobs.append((t, sh["frames"][-1]))
                with ThreadPoolExecutor(max_workers=FRAME_WORKERS) as ex:
                    list(ex.map(lambda j: media.frame(clip, j[0], j[1]), jobs))
            return found

        shots_job = Beside(find_shots)

        with T("dialogue_map"):
            # speech recognition listens for the film's dialogue language, not the narration language
            asr_lang = zh.asr_language(s.dialogue_lang)
            if s.asr_backend == "openvino":
                words, transcript = gapmap.transcribe_openvino(wav16, s.asr_ov_model, s.asr_device, asr_lang)
            else:
                words, transcript = gapmap.transcribe(wav16, s.whisper_model, asr_lang)
            asr_spans = gapmap.speech_spans(words, s.merge_pause)
            vad_spans = gapmap.vad_speech(wav16)
            spans = gapmap.merge(asr_spans, vad_spans, s.merge_pause)
            gaps = gapmap.gaps(spans, total, s.lead, s.tail, s.min_slot)
        log(f"{len(spans)} dialogue spans (ASR {len(asr_spans)}, VAD {len(vad_spans)}), {len(gaps)} gaps, {sum(g['end'] - g['start'] for g in gaps):.1f}s usable")

        with T("load_models"):
            model = llm.make(s)
            tts = TTS(s.tts_model, s.tts_voice, s.lang, backend=s.tts_backend, device=s.tts_device or None,
                      threads=s.tts_threads)

        shot_list = shots_job.result()
        log(f"{len(shot_list)} shots")
        by_id = {sh["id"]: sh for sh in shot_list}
        with T("shot_facts"):
            def facts_for(sh):
                ctx = " ".join(x["text"] for x in spans if gapmap.overlap(sh["start"] - 3, sh["end"] + 3, x["start"], x["end"]) > 0)[:300]
                reply = model.chat(prompts.SHOT.format(cast=cast_text(cast, start + sh["start"]), ctx=ctx or "(none)", dur=sh["end"] - sh["start"]),
                                   images=sh["frames"], max_tokens=220, temperature=0.2)
                return sh, reply
            # shots are independent: an OpenAI-compatible server (vLLM) batches them; in-process MLX runs them one by one
            for sh, reply in llm.pmap(model, facts_for, shot_list, s.concurrency):
                sh["facts"] = llm.parse_json(reply) or {"key": reply[:200], "confidence": 0.3, "parse_error": True}
        log(f"shot facts done ({model.stats.calls} VLM calls)")
        write_facts(out, video, start, total, shot_list, spans, asr_spans, vad_spans, gaps, s)

    slots = build_slots(gaps, shot_list, s)
    lines = []
    with T("load_models"):
        writer, parallel = make_writer(model, tts, by_id, spans, cast, start, s, log)
    with T("write_fit_verify"):
        items, skipped_repeats, write_info = write_lines(writer, slots, s, parallel)
        for n, (rec, audio) in enumerate(items, 1):
            rec = {"id": f"AD{n:03d}", **rec}
            if audio is not None:
                p = lines_dir / f"{rec['id']}.wav"
                sf.write(p, audio, tts.sr)
                rec["audio"] = str(p.relative_to(out))
            lines.append(rec)
    if hasattr(writer.tts, "close"):
        writer.tts.close()                  # the pool's threads are done (its counters stay readable)
    log(f"{len(lines)} lines written ({write_info['write_mode']}"
        + (f", {write_info['write_chains']} runs of silences)" if parallel else ")"))

    def mix():
        """The AD track and the ducked programme mix. Needs the placed lines only, not the verdicts,
        so it runs beside the verifier."""
        with T("mix"):
            track = np.zeros(int(total * tts.sr) + tts.sr, dtype=np.float32)
            for rec in lines:
                if rec.get("audio"):
                    a, _ = sf.read(out / rec["audio"], dtype="float32")
                    i = int(rec["start"] * tts.sr)
                    track[i:i + len(a)] += a[: len(track) - i]
            sf.write(out / "ad_track.wav", track, tts.sr)
            media.mux_mix(clip, out / "ad_track.wav", out / "clip_with_ad.mp4")

    mix_job = Beside(mix)

    with T("verify"):
        # every line is checked only against the shots on screen while it plays (plus text it was asked to read)
        def check(rec):
            t1 = rec["start"] + (rec["duration"] or rec["avail"])
            ids = [sh["id"] for sh in shot_list if gapmap.overlap(rec["start"], t1, sh["start"], sh["end"]) > 0.05] or rec["shots"]
            f = facts_text(by_id, ids) + ("\nOn-screen text shown just before: " + " | ".join(rec["text_read"]) if rec["text_read"] else "")
            if zh.is_zh(s.lang):    # a Chinese line against English facts
                ask = prompts.VERIFY_ZH.format(facts=f, line=rec["text"], names=zh.cast_names(cast))
            else:
                ask = prompts.VERIFY.format(facts=f, line=rec["text"])
            v = llm.parse_json(model.chat(ask, max_tokens=160 if zh.is_zh(s.lang) else 120, temperature=0.0))
            if not isinstance(v, dict) or not isinstance(v.get("supported"), bool):
                v = {"error": "no verdict"}
            return rec, ids, v
        for rec, ids, v in llm.pmap(model, check, lines, s.concurrency):
            rec["verify"], rec["verify_shots"] = v, ids
            if "error" in v:
                rec["flags"].append("verifier: no verdict")
            elif v.get("supported") is False:
                rec["flags"].append("unsupported: " + "; ".join(v.get("unsupported", []))[:160])

    mix_job.result()
    elapsed = time.time() - t_all
    placed = [r for r in lines if r.get("audio")]
    overlap_asr = sum(gapmap.overlap(r["start"], r["start"] + r["duration"], sp["start"], sp["end"]) for r in placed for sp in spans)
    metrics = {
        "clip_seconds": round(total, 1), "shots": len(shot_list), "dialogue_spans": len(spans), "gaps": len(gaps),
        "speech_seconds_asr": round(sum(x["end"] - x["start"] for x in asr_spans), 1),
        "speech_seconds_vad": round(sum(x["end"] - x["start"] for x in vad_spans), 1),
        "speech_seconds_merged": round(sum(x["end"] - x["start"] for x in spans), 1),
        "usable_gap_seconds": round(sum(g["end"] - g["start"] for g in gaps), 1), "slots": len(slots),
        "lines": len(lines), "lines_placed": len(placed), "skipped_repeats": skipped_repeats, **write_info,
        "fit_mode": "on" if s.fit else "off (model-only baseline)",
        "overflow_lines": sum(1 for r in placed if r["duration"] > r["avail"] + 1e-6),
        "overflow_seconds": round(sum(max(0.0, r["duration"] - r["avail"]) for r in placed), 2),
        "first_try_fit": sum(1 for r in lines if r["attempts"] and r["attempts"][0]["fit"] and r["attempts"][0].get("speed") == 1.0),
        "fit_after_loop": sum(1 for r in lines if r["status"] == "fit"),
        "mean_attempts": round(sum(len(r["attempts"]) for r in lines) / max(1, len(lines)), 2),
        "rewrites": sum(max(0, len(r["attempts"]) - 1) for r in lines),
        "ad_seconds": round(sum(r["duration"] for r in placed), 1),
        "ad_overlap_with_detected_dialogue_s": round(overlap_asr, 2),
        "flagged_lines": sum(1 for r in lines if r["flags"]),
        "unsupported_flags": sum(1 for r in lines if any(f.startswith("unsupported") for f in r["flags"])),
        "rescued_by_speed": sum(1 for r in lines if r["status"] == "fit" and r["speed"] != 1.0),
        "rescued_by_rewrite": sum(1 for r in lines if r["status"] == "fit" and any(str(a.get("reason", "")).startswith("overflow") for a in r["attempts"])),
        "style_or_text_gate_rewrites": sum(1 for r in lines for a in r["attempts"] if str(a.get("reason", "")).startswith(("style", "text gate"))),
        "shots_covered": len({i for r in placed for i in r["shots"]}),
        "processing_seconds": round(elapsed, 1),
        "seconds_per_content_minute": round(elapsed / (total / 60), 1),
        "stages": T.stages, "stages_overlapped": ["shots beside dialogue_map + load_models", "mix beside verify"],
        "llm": model.stats.as_dict(), "tts": {"calls": writer.tts.calls, "audio_seconds": round(writer.tts.audio_seconds, 1),
                "device": getattr(tts, "device", tts.backend), "workers": len(getattr(writer.tts, "members", [tts]))},
    }
    try:
        import mlx.core as mx
        metrics["mlx_peak_memory_gb"] = round(mx.get_peak_memory() / 1e9, 1)
    except Exception:
        pass
    if ref_srt:
        ref = [x for x in gapmap.load_srt(ref_srt) if x["end"] > start and x["start"] < start + total]
        ref = [{"start": x["start"] - start, "end": x["end"] - start} for x in ref]
        metrics["reference_dialogue_cues"] = len(ref)
        metrics["ad_overlap_with_reference_subtitles_s"] = round(sum(
            gapmap.overlap(r["start"], r["start"] + r["duration"], x["start"], x["end"]) for r in placed for x in ref), 2)

    server_error = None
    if inject:
        from .inject import injected_error_test
        with T("injected_error_test"):
            try:
                metrics["injected_error_test"] = injected_error_test(model, lines, by_id, inject, s.concurrency)
            except Exception as e:  # noqa: BLE001 - the draft is complete: keep it, then stop loudly
                server_error = e
                metrics["injected_error_test"] = {"error": f"{type(e).__name__}: {e}"}
        # metrics["llm"] covers the drafting run only; this adds the test's calls (and any canary recoveries)
        metrics["llm_with_injected_test"] = model.stats.as_dict()

    doc = {"source": {"file": Path(video).name, "start": start, "end": start + total}, "settings": {k: portable(v) for k, v in vars(s).items() if k != "llm_restart_cmd"}
           | {"speeds": list(s.speeds), "llm_restart_cmd_set": bool(s.llm_restart_cmd)},
           "cast": cast, "shots": [{k: v for k, v in sh.items()} for sh in shot_list], "dialogue": spans,
           "dialogue_asr": asr_spans, "speech_vad": vad_spans, "gaps": gaps,
           "slots": slots, "lines": lines, "metrics": metrics}
    for sh in doc["shots"]:
        sh["frames"] = [os.path.relpath(f, out) for f in sh["frames"]]     # ../<run>/frames/... when reused
    (out / "script.json").write_text(json.dumps(doc, indent=1, ensure_ascii=False))
    from . import export
    export.write_all(doc, out)      # zh-TW: lines are already Traditional; export converts once more (no-op)
    if server_error:
        server_error.draft_written = True     # tells the CLI the script and exports above are complete
        raise server_error
    return doc
