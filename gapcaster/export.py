"""Script exports: SRT, WebVTT (kind="descriptions" text track), plain-text script."""


def ts(t: float, sep=","):
    ms = int(round(max(0.0, t) * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{ms:03d}"


def write_all(doc, out):
    from .zh import is_zh
    lines = [r for r in doc["lines"] if r.get("audio")]
    if is_zh((doc.get("settings") or {}).get("lang")):
        from .zh import to_tw     # a zh-TW run: no Simplified character reaches the SRT, VTT or script
        say = lambda r: to_tw(r["text"])   # noqa: E731
    else:
        say = lambda r: r["text"]          # noqa: E731
    srt, vtt, txt = [], ["WEBVTT", "Kind: descriptions", ""], []
    for k, r in enumerate(lines, 1):
        a, b = r["start"], r["start"] + r["duration"]
        srt += [str(k), f"{ts(a)} --> {ts(b)}", say(r), ""]
        vtt += [r["id"], f"{ts(a, '.')} --> {ts(b, '.')}", say(r), ""]
        txt.append(f"[{ts(a, '.')}] {say(r)}")
    enc = {"encoding": "utf-8"} if is_zh((doc.get("settings") or {}).get("lang")) else {}
    (out / "ad.srt").write_text("\n".join(srt), **enc)
    (out / "ad.vtt").write_text("\n".join(vtt), **enc)
    (out / "ad_script.txt").write_text("\n".join(txt) + "\n", **enc)
