"""Injected-error test for the verifier.

easy: absurd details appended to a finished line (a red umbrella, a white horse, ...).
hard: plausible in-film errors built from the film's own shot facts:
      a noun or verb borrowed from another shot, a swapped character, or the line
      written for a neighbouring silence (a timing error).
attribute: one small detail changed in a line that is otherwise right: a colour, a count, left/right
      or a posture (ATTRIBUTE_SWAPS, fixed word lists; the kinds are tried in a fixed rotation by line
      index, and the new word must not appear in the shot facts). Reported as a third set, so the easy
      and hard numbers stay comparable with earlier runs.
Each corrupted line is checked against the facts of the shots on screen while the
original line plays; a catch is a verdict of "not supported".
"""
import re

from . import llm, prompts

ADDS = [", holding a red umbrella", " as rain falls", " in a crowded train station", ". A sign reads EXIT", " beside a white horse"]
SWAPS = [("Thom", "Celia"), ("Celia", "Thom"), ("the sniper", "the old man"), ("the old man", "the sniper"),
         ("The sniper", "The old man"), ("The old man", "The sniper"), (" man", " woman"), (" woman", " man")]
_nlp = None


def _spacy():
    global _nlp
    if _nlp is None:
        import spacy
        _nlp = spacy.load("en_core_web_sm")
    return _nlp


def easy(text: str, i: int) -> str:
    if i % 3 == 1:
        for a, b in SWAPS:
            if a in text:
                return text.replace(a, b, 1)
    return text.rstrip(".") + ADDS[i % len(ADDS)] + "."


ABSTRACT = {"expression", "right", "left", "capital", "scene", "shot", "frame", "view", "image", "background", "foreground",
            "side", "center", "centre", "camera", "moment", "part", "area", "sense", "kind", "type", "show", "shows", "showing",
            "appears", "features", "featuring", "caption", "headline", "text", "title"}


def _pool(shots_by_id, exclude_ids, pos):
    """Words of a part of speech that appear in OTHER shots' facts."""
    nlp, out = _spacy(), []
    for sid, sh in shots_by_id.items():
        if sid in exclude_ids:
            continue
        f = sh.get("facts") or {}
        for tok in nlp(" ".join(str(f.get(k, "")) for k in ("action", "key"))):
            if tok.pos_ == pos and tok.is_alpha and len(tok.text) > 3 and tok.text.lower() not in ABSTRACT:
                out.append((tok.text, tok.tag_))
    return out


COLOURS = ["red", "blue", "green", "yellow", "white", "black", "orange", "purple", "grey", "brown", "pink", "silver"]
ATTRIBUTE_SWAPS = {
    "count": {"one": "two", "two": "three", "three": "two", "four": "two", "five": "three", "both": "neither"},
    "side": {"left": "right", "right": "left"},
    "posture": {"sits": "stands", "sit": "stand", "sitting": "standing", "seated": "standing", "stands": "sits",
                "stand": "sit", "standing": "sitting", "kneels": "stands", "kneeling": "standing", "lies": "sits",
                "lying": "sitting", "crouches": "stands", "crouching": "standing"},
}


def _swap_word(text, old, new):
    m = re.search(rf"\b{re.escape(old)}\b", text, re.I)
    if not m:
        return None
    w = m.group(0)
    new = new.capitalize() if w[0].isupper() else new
    return text[: m.start()] + new + text[m.end():]


def attribute(text: str, i: int, facts_words):
    """(kind, corrupted line) with one colour, count, side or posture word changed, or None."""
    kinds = ["colour", "count", "side", "posture"]
    for kind in kinds[i % 4:] + kinds[: i % 4]:
        if kind == "colour":
            for c in COLOURS:
                if re.search(rf"\b{c}\b", text, re.I):
                    for k in range(1, len(COLOURS)):
                        new = COLOURS[(COLOURS.index(c) + k + i) % len(COLOURS)]
                        if new != c and new not in facts_words:
                            return kind, _swap_word(text, c, new)
        else:
            for old, new in ATTRIBUTE_SWAPS[kind].items():
                if new not in facts_words and re.search(rf"\b{old}\b", text, re.I):
                    return kind, _swap_word(text, old, new)
    return None


def hard(rec, i, lines, shots_by_id, facts_words):
    """Return (kind, corrupted line) or None."""
    text, nlp = rec["text"], _spacy()
    kinds = ["noun", "verb", "character", "neighbour"]
    for kind in kinds[i % 4:] + kinds[: i % 4]:
        if kind == "character":
            for a, b in SWAPS[:6]:
                if a in text:
                    return kind, text.replace(a, b, 1)
        elif kind == "neighbour":
            placed = [r for r in lines if r.get("audio")]
            k = placed.index(rec)
            for j in (k + 2, k - 2, k + 3, k - 3):
                if 0 <= j < len(placed) and placed[j]["text"] != text:
                    return kind, placed[j]["text"]
        else:
            pos = "NOUN" if kind == "noun" else "VERB"
            doc = nlp(text)
            targets = [t for t in doc if t.pos_ == pos and t.is_alpha and len(t.text) > 3 and t.text.lower() not in ABSTRACT]
            pool = [(w, tag) for w, tag in _pool(shots_by_id, set(rec.get("verify_shots") or rec["shots"]), pos)
                    if w.lower() not in facts_words]
            for t in targets:
                same = [w for w, tag in pool if tag == t.tag_ and w.lower() != t.text.lower()]
                if same:
                    w = same[(i * 7) % len(same)]
                    return kind, text[: t.idx] + w + text[t.idx + len(t.text):]
    return None


def injected_error_test(model, lines, shots_by_id, n: int, workers: int = 1):
    from .pipeline import facts_text
    pool = [r for r in lines if r.get("audio")][:n]

    def facts_for(r):
        f = facts_text(shots_by_id, r.get("verify_shots") or r["shots"])
        if r.get("text_read"):
            f += "\nOn-screen text shown just before: " + " | ".join(r["text_read"])
        return f

    jobs = []
    for i, r in enumerate(pool):
        f = facts_for(r)
        jobs.append(("easy", "append/swap", r, f, easy(r["text"], i)))
        fw = set(re.findall(r"[a-z]+", f.lower()))
        h = hard(r, i, lines, shots_by_id, fw)
        if h:
            jobs.append(("hard", h[0], r, f, h[1]))
        at = attribute(r["text"], i, fw)
        if at:
            jobs.append(("attribute", at[0], r, f, at[1]))

    def run(job):
        level, kind, r, f, bad = job
        v = llm.parse_json(model.chat(prompts.VERIFY.format(facts=f, line=bad), max_tokens=120, temperature=0.0))
        ok = isinstance(v, dict) and isinstance(v.get("supported"), bool)
        return {"set": level, "kind": kind, "line": r["id"], "original": r["text"], "corrupted": bad,
                "caught": ok and v["supported"] is False, "verdict_missing": not ok,
                "unsupported": v.get("unsupported", []) if ok else []}

    cases = list(llm.pmap(model, run, jobs, workers))
    # "flags on unmodified lines": the verifier's own flags on lines nobody corrupted. They are not
    # all false alarms; some point at real perception errors (see the manual frame check).
    out = {"clean_lines": len(pool),
           "false_alarms_on_clean_lines": sum(1 for r in pool if (r.get("verify") or {}).get("supported") is False),
           "verdict_missing": sum(1 for c in cases if c["verdict_missing"]),
           "cases": cases}
    kinds = {"hard": ("noun", "verb", "character", "neighbour"), "attribute": ("colour", "count", "side", "posture")}
    for level in ("easy", "hard", "attribute"):
        cs = [c for c in cases if c["set"] == level]
        out[level] = {"planted": len(cs), "caught": sum(c["caught"] for c in cs),
                      "catch_rate": round(sum(c["caught"] for c in cs) / max(1, len(cs)), 2)}
        if level in kinds:
            out[level]["by_kind"] = {k: f'{sum(c["caught"] for c in cs if c["kind"] == k)}/{sum(1 for c in cs if c["kind"] == k)}'
                                     for k in kinds[level]}
    # kept for older readers of metrics.json
    out["planted"], out["caught"], out["catch_rate"] = out["easy"]["planted"], out["easy"]["caught"], out["easy"]["catch_rate"]
    return out
