#!/usr/bin/env python3
"""Withhold film text that this project does not publish, and keep every number.

The rule (results/stage2-rc1/README.md, "Withheld text", 1 December 2026):

- Sintel: every narration line, shot fact, dialogue transcript and frame-check reply is withheld.
- Tears of Steel: the same text is withheld for anything after 82.08 s of the film: a shot or a
  dialogue span that ends after 82.083334 s, and a narration line that ends after it or was
  written from such a shot. The text of every planted error (the corrupted line and what it
  added) is withheld too, because a planted error can borrow from anywhere in the film.
- Violent text, in every film whose text is still published (Elephants Dream, Spring, and Tears of
  Steel before 82.08 s): a narration line, an earlier draft of a line, a shot's facts, a dialogue
  span, a planted error's text, a frame-check line, mark reason, prompt or reply, a triage reason,
  or a cast-sheet entry that describes violence (hitting, striking, attacking, lunging, weapons,
  blood or injury, fighting, threatening) is withheld. A line whose text describes violence is
  withheld whole (its drafts, flags, cues, frame check and triage reasons with it); a shot whose
  facts do has all five fact fields withheld. The candidates were found with a keyword pass and each
  was read; VIOLENT and NOT_VIOLENT below are the result, so the cut repeats exactly.

Each withheld string becomes "[withheld]". Ids, times, durations, statuses, marks, flags' presence,
parse errors, counts and every metric stay as they were, so every number of the tag can still be
recomputed. The originals are kept privately; their SHA-256 are in withheld/withheld.sha256.

Usage: python3 cut_text.py ROOT [--list OUT]
  ROOT holds attempts/ (this folder's parent, or the unpacked release archive's results/stage2-rc1);
  the recorded-*/ folders under it are cut too.
  --list OUT writes "<sha256 of the original>  <path relative to ROOT>" for every file it changed.
Running it twice changes nothing the second time.
"""
import csv
import hashlib
import io
import json
import os
import re
import sys

MARK = "[withheld]"
TOS_CUT = 82.083334  # the end of the published 0-82.08 s range (the sample clip ends at 82.083333 s)
FACT_KEYS = ("who", "where", "action", "text", "key")

# Violent text. A string is withheld when VIOLENT matches it after the NOT_VIOLENT phrases are taken out.
# Made on 1 Dec 2026 from a keyword pass over every published string of Elephants Dream, Spring and
# Tears of Steel (0-82.08 s), then a reading of each candidate: these patterns reproduce that reading.
_PERSON = r"(?:him|her|them|his|their|face|head|man|men|boy|girl|woman|person|figure|character|someone|other|young\w*|older\w*)"
VIOLENT = re.compile(r"""
  \bhit(?:s|ting)?\b(?=[^.]*\b""" + _PERSON + r"""\b)
| \b(?:slap\w*|punch\w*|smack\w*|whack\w*|pummel\w*|kick(?:s|ed|ing)?)\b
| \bstrik(?:e|es|ing)\b | \bstruck\b
| \b(?:attack\w*|assault\w*|assail\w*|tackl\w*|pounc\w*|ambush\w*|lung(?:e|es|ed|ing))\b
| \b(?:weapon\w*|guns?|gunfire|gunshots?|rifles?|pistols?|swords?|knife|knives|daggers?|spears?|bombs?|grenades?
     |bullets?|firearms?|snipers?)\b
| (?<![-\w])armed\b
| \bhammer\b[^.]*?\b(?:at|toward|towards)\s+(?:the\s+|a\s+)?(?:woman|man|boy|girl|person|him|her|them)\b
| \b(?:blood\w*|bleed\w*|wound(?:s|ed)?|injur\w*|bruis\w*|gore|gory|corpses?|murder\w*|tortur\w*|strangl\w*|kill\w*)\b
| \bdead\s+(?:body|bodies|person|man|woman|boy|girl)\b | \bor\s+dead\b
| \b(?:fight\w*|fought|combat\w*|brawl\w*|grappl\w*|scuffl\w*|tussl\w*)\b
| \bphysical(?:ly)?\s+(?:struggle|confrontation)\b
| \bfists?\s+(?:raised|up|thrust)\b | \braised\s+fists?\b | \bboxing\b
| \bviolen(?:t|ce|tly)\b
| \b(?:threat\w*|intimidat\w*|menac\w*|hostil\w*|aggress\w*)\b
| \bshoot\w*\s+(?:at|him|her|them)\b | \bstab(?:s|bed|bing)?\b
""", re.I | re.X)
NOT_VIOLENT = re.compile(r"""
  \bstrik(?:e|es|ing)\s+a\s+(?:\w+\s+)?pose\b
| \bkiller\s+robots?\b
| \bcorpse-like\b
| \bspin\w*\s+violently\b
| \bviolent\s+fire\b
| \bkick\w*\s+(?:its|his|her|their)\s+legs\b
| \breacting\s+to\s+(?:a|an)\s+(?:\w+\s+)?threat(?:\s+or\s+(?:confrontation|surprise))?(?:\s+(?:off-screen|from\s+above)[\w\s-]*)?
| \bunseen\s+threats\b
| \bthreatening\s+(?:tentacles|event)\b
""", re.I | re.X)


def film_cut(source_file):
    name = (source_file or "").lower()
    if "tears_of_steel" in name or name.startswith("tos"):
        return TOS_CUT
    if "sintel" in name:
        return float("-inf")  # nothing of Sintel is kept
    return None  # Elephants Dream, Spring: unchanged


def violent(s):
    """True when the string describes violence (see VIOLENT and NOT_VIOLENT)."""
    if not isinstance(s, str) or not s or s == MARK:
        return False
    return bool(VIOLENT.search(NOT_VIOLENT.sub(" ", s)))


def any_violent(v):
    if isinstance(v, list):
        return any(any_violent(x) for x in v)
    if isinstance(v, dict):
        return any(any_violent(x) for x in v.values())
    return violent(v)


def blank_violent(v):
    """Withhold only the violent strings of a value (a string, or a list or dict of them)."""
    if isinstance(v, list):
        return [blank_violent(x) for x in v]
    if isinstance(v, dict):
        return {k: blank_violent(x) for k, x in v.items()}
    return MARK if violent(v) else v


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def json_style(raw):
    """Find the json.dumps settings that reproduce the file byte for byte."""
    obj = json.loads(raw)
    for indent in (1, None, 2):
        for ascii_ in (False, True):
            s = json.dumps(obj, indent=indent, ensure_ascii=ascii_)
            for tail in ("", "\n"):
                if s + tail == raw:
                    return obj, (indent, ascii_, tail)
    raise SystemExit("cannot reproduce the JSON layout of a file; refusing to rewrite it")


def blank(v):
    if isinstance(v, str):
        return MARK if v else v
    if isinstance(v, list):
        return [blank(x) for x in v]
    if isinstance(v, dict):
        return {k: blank(x) for k, x in v.items()}
    return v


def end_of(line):
    dur = line.get("duration")
    if isinstance(dur, (int, float)):
        return line["start"] + dur
    return line.get("window_end", line["start"])


def withheld_sets(doc, cut):
    off = (doc.get("source") or {}).get("start") or 0.0
    shots = {s["id"] for s in doc.get("shots", []) if off + s["end"] > cut}
    lines = set()
    for ln in doc.get("lines", []):
        used = set(ln.get("shots", [])) | set(ln.get("verify_shots", []))
        if off + end_of(ln) > cut or used & shots:
            lines.add(ln["id"])
    return off, shots, lines


def cut_facts_part(doc, off, cut, shots):
    for s in doc.get("shots", []):
        if s["id"] in shots and isinstance(s.get("facts"), dict):
            f = s["facts"]
            for k in ("who", "where", "action", "text", "key"):
                if k in f:
                    f[k] = blank(f[k])
    for key in ("dialogue", "dialogue_asr"):
        for d in doc.get(key, []):
            if off + d["end"] > cut:
                d["text"] = blank(d.get("text", ""))


def cut_script(doc, cut):
    off, shots, lines = withheld_sets(doc, cut)
    cut_facts_part(doc, off, cut, shots)
    starts = set()
    for ln in doc.get("lines", []):
        if ln["id"] not in lines:
            continue
        starts.add(round(ln["start"], 2))
        ln["text"] = blank(ln.get("text", ""))
        for a in ln.get("attempts", []):
            a["text"] = blank(a.get("text"))
        ln["flags"] = blank(ln.get("flags", []))
        ln["text_read"] = blank(ln.get("text_read", []))
        if isinstance(ln.get("verify"), dict):
            ln["verify"]["unsupported"] = blank(ln["verify"].get("unsupported", []))
    # Planted errors borrow a noun, verb, character or whole line from anywhere in the film, so the
    # corrupted text and what it added are withheld for every case; the original only when its line is.
    test = (doc.get("metrics") or {}).get("injected_error_test") or {}
    for c in test.get("cases", []):
        for k in ("corrupted", "unsupported"):
            if k in c:
                c[k] = blank(c[k])
        if c.get("line") in lines and "original" in c:
            c["original"] = blank(c["original"])
    return off, shots, lines, starts


def cut_violent_facts(doc, shots):
    """facts.json and script.json: a shot whose facts describe violence has all five fact fields withheld;
    a dialogue span that does has its text withheld. Returns the ids of the shots cut here."""
    shots = set(shots)
    for s in doc.get("shots", []):
        f = s.get("facts")
        if isinstance(f, dict) and (s["id"] in shots or any(any_violent(f.get(k)) for k in FACT_KEYS)):
            if any(k in f and f[k] != blank(f[k]) for k in FACT_KEYS):
                shots.add(s["id"])
            for k in FACT_KEYS:
                if k in f:
                    f[k] = blank(f[k])
    for key in ("dialogue", "dialogue_asr"):
        for d in doc.get(key, []):
            if violent(d.get("text")):
                d["text"] = blank(d["text"])
    return shots


def cut_violent_script(doc):
    """The violent-text cut of one script.json. Returns (shots, lines, starts) of what it withheld."""
    shots = cut_violent_facts(doc, ())
    for c in doc.get("cast") or []:
        if isinstance(c, dict) and any_violent(c):
            for k, v in c.items():
                if isinstance(v, str):
                    c[k] = blank(v)
    lines, starts = set(), set()
    for ln in doc.get("lines", []):
        if violent(ln.get("text")):
            lines.add(ln["id"])
            starts.add(round(ln["start"], 2))
            ln["text"] = blank(ln.get("text", ""))
            for a in ln.get("attempts", []):
                a["text"] = blank(a.get("text"))
            ln["flags"] = blank(ln.get("flags", []))
            ln["text_read"] = blank(ln.get("text_read", []))
            if isinstance(ln.get("verify"), dict):
                ln["verify"]["unsupported"] = blank(ln["verify"].get("unsupported", []))
        else:   # an earlier draft, a flag or a verifier note may describe violence on its own
            for a in ln.get("attempts", []):
                a["text"] = blank_violent(a.get("text"))
            ln["flags"] = blank_violent(ln.get("flags", []))
            ln["text_read"] = blank_violent(ln.get("text_read", []))
            if isinstance(ln.get("verify"), dict):
                ln["verify"]["unsupported"] = blank_violent(ln["verify"].get("unsupported", []))
    test = (doc.get("metrics") or {}).get("injected_error_test") or {}
    for c in test.get("cases", []):
        if "original" in c and (c.get("line") in lines or violent(c["original"])):
            c["original"] = blank(c["original"])
        for k in ("corrupted", "unsupported"):
            if k in c:
                c[k] = blank_violent(c[k])
    return shots, lines, starts


def ts(h, m, s):
    return int(h) * 3600 + int(m) * 60 + float(s.replace(",", "."))


class Folder:
    def __init__(self, root, rel, changed):
        self.root, self.rel, self.changed = root, rel, changed

    def path(self, name):
        return os.path.join(self.root, self.rel, name)

    def write(self, name, new_text, old_bytes):
        new_bytes = new_text.encode("utf-8")
        if new_bytes != old_bytes:
            with open(self.path(name), "wb") as fh:
                fh.write(new_bytes)
            relp = os.path.normpath(os.path.join(self.rel, name)).replace(os.sep, "/")
            if relp in self.changed:    # cut twice in one run: keep the hash of the file as it was found
                self.changed[relp][1] = sha256_bytes(new_bytes)
            else:
                self.changed[relp] = [sha256_bytes(old_bytes), sha256_bytes(new_bytes)]

    def json_file(self, name, edit):
        p = self.path(name)
        if not os.path.exists(p):
            return None
        old = open(p, "rb").read()
        obj, (indent, ascii_, tail) = json_style(old.decode("utf-8"))
        result = edit(obj)
        self.write(name, json.dumps(obj, indent=indent, ensure_ascii=ascii_) + tail, old)
        return result


def cut_cues(folder, cut, off, lines, starts, line_ids_in_order, check=None):
    # ad_script.txt: "[hh:mm:ss.mmm] text"
    p = folder.path("ad_script.txt")
    if os.path.exists(p):
        old = open(p, "rb").read()
        out = []
        for row in old.decode("utf-8").split("\n"):
            m = re.match(r"^\[(\d+):(\d\d):(\d\d\.\d+)\] (.*)$", row)
            if m and (round(ts(*m.groups()[:3]), 2) in starts or off + ts(*m.groups()[:3]) > cut
                      or (check and check(m.group(4)))):
                row = "[%s:%s:%s] %s" % (m.group(1), m.group(2), m.group(3), MARK)
            out.append(row)
        folder.write("ad_script.txt", "\n".join(out), old)
    # ad.vtt: cue ids are the line ids
    p = folder.path("ad.vtt")
    if os.path.exists(p):
        old = open(p, "rb").read()
        blocks = old.decode("utf-8").split("\n\n")
        for i, b in enumerate(blocks):
            parts = b.split("\n")
            if len(parts) >= 3 and "-->" in parts[1]:
                t0 = parts[1].split("-->")[0].strip().split(":")
                start = ts(*t0) if len(t0) == 3 else ts(0, *t0)
                if (parts[0] in lines or round(start, 2) in starts or off + start > cut
                        or (check and check("\n".join(parts[2:])))):
                    blocks[i] = "\n".join(parts[:2] + [MARK])
        folder.write("ad.vtt", "\n\n".join(blocks), old)
    # ad.srt: numbered cues, matched by start time
    p = folder.path("ad.srt")
    if os.path.exists(p):
        old = open(p, "rb").read()
        blocks = old.decode("utf-8").split("\n\n")
        for i, b in enumerate(blocks):
            parts = b.split("\n")
            if len(parts) >= 3 and "-->" in parts[1]:
                start = ts(*parts[1].split("-->")[0].strip().split(":"))
                if round(start, 2) in starts or off + start > cut or (check and check("\n".join(parts[2:]))):
                    blocks[i] = "\n".join(parts[:2] + [MARK])
        folder.write("ad.srt", "\n\n".join(blocks), old)


def cut_frame_check(folder, lines, check=None):
    fc = os.path.join(folder.rel, "frame-check")
    if not os.path.isdir(os.path.join(folder.root, fc)):
        return
    sub = Folder(folder.root, fc, folder.changed)
    # marks.csv: id,mid_s,text,mark,reason
    p = sub.path("marks.csv")
    if os.path.exists(p):
        old = open(p, "rb").read()
        rows = list(csv.reader(io.StringIO(old.decode("utf-8"), newline="")))
        head = rows[0]
        for r in rows[1:]:
            if r and r[head.index("id")] in lines:
                for k in ("text", "reason"):
                    r[head.index(k)] = MARK
            elif r and check:
                for k in ("text", "reason"):
                    if check(r[head.index(k)]):
                        r[head.index(k)] = MARK
        buf = io.StringIO()
        csv.writer(buf, lineterminator="\r\n").writerows(rows)
        sub.write("marks.csv", buf.getvalue(), old)
    for name, keys in (("prompts.jsonl", ("text", "prompt")), ("frame-check.jsonl", ("prompt", "reply"))):
        p = sub.path(name)
        if os.path.exists(p):
            old = open(p, "rb").read()
            out = []
            for row in old.decode("utf-8").splitlines():
                o = json.loads(row)
                if o.get("id") in lines:
                    for k in keys:
                        if k in o:
                            o[k] = blank(o[k])
                elif check:
                    for k in keys:
                        if k in o and check(o[k]):
                            o[k] = blank(o[k])
                out.append(json.dumps(o, ensure_ascii=False) + "\n")
            sub.write(name, "".join(out), old)

    def replies(obj):
        for o in obj:
            if o.get("id") in lines or (check and check(o.get("reply"))):
                o["reply"] = blank(o.get("reply", ""))
    sub.json_file("replies.json", replies)


def run_folders(root):
    tops = [os.path.join(root, "attempts")]
    tops += sorted(os.path.join(root, d) for d in os.listdir(root)
                   if d.startswith("recorded-") and os.path.isdir(os.path.join(root, d)))
    for top in tops:
        for dirpath, dirs, files in os.walk(top):
            dirs.sort()
            if "script.json" in files:
                yield dirpath


def run(root):
    changed = {}
    withheld_by_run = {}
    for dirpath in run_folders(root):
        rel = os.path.relpath(dirpath, root)
        folder = Folder(root, rel, changed)
        doc = json.load(open(folder.path("script.json"), encoding="utf-8"))
        cut = film_cut((doc.get("source") or {}).get("file"))
        lines = set()
        if cut is not None:     # Sintel, and Tears of Steel after 82.08 s
            info = folder.json_file("script.json", lambda d: cut_script(d, cut))
            off, shots, lines, starts = info
            folder.json_file("facts.json", lambda d: cut_facts_part(d, off, cut, shots))
            cut_cues(folder, cut, off, lines, starts, None)
            cut_frame_check(folder, lines)
        if cut != float("-inf"):    # violent text, in every film whose text is still published
            shots_v, lines_v, starts_v = folder.json_file("script.json", cut_violent_script)
            folder.json_file("facts.json", lambda d: cut_violent_facts(d, shots_v))
            cut_cues(folder, float("inf"), 0.0, lines_v, starts_v, None, check=violent)
            cut_frame_check(folder, lines_v, check=violent)
            lines = set(lines) | lines_v
        withheld_by_run[rel.replace(os.sep, "/")] = lines
    # the exploratory triage of the frame check, if present in this tree
    tri = Folder(root, "frame-check-triage", changed)

    def triage(obj):
        for o in obj:
            if o.get("id") in withheld_by_run.get("attempts/" + o.get("run", ""), set()) or violent(o.get("reason")):
                o["reason"] = blank(o.get("reason", ""))
    tri.json_file("wrong-triage-judgements.json", triage)
    return [(relp, before, after) for relp, (before, after) in changed.items()]


def main():
    if len(sys.argv) not in (2, 4) or (len(sys.argv) == 4 and sys.argv[2] != "--list"):
        sys.exit(__doc__)
    root = sys.argv[1]
    if not os.path.isdir(os.path.join(root, "attempts")):
        sys.exit("no attempts/ under " + root)
    changed = run(root)
    for relp, before, after in changed:
        print("%s  %s -> %s" % (relp, before[:12], after[:12]))
    print("files changed:", len(changed))
    if len(sys.argv) == 4:
        with open(sys.argv[3], "w", encoding="utf-8") as fh:
            for relp, before, _ in sorted(changed):
                fh.write("%s  %s\n" % (before, relp))


if __name__ == "__main__":
    main()
