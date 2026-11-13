"""Quality certificate: a one-page summary that ships with every draft (certificate.json, certificate.html).

What the describer gets (lines placed, all fitting their silence, lines flagged, lines left to them), how
well this film's own verifier caught planted errors (when the injected-error test ran), whether the model
server misbehaved, and the exact configuration (model, servers, concurrency, voice runtime). Built only
from the run's script.json, with relative paths, so it can be published as is.
"""
import html
import json
import os
from pathlib import Path


def _pct(a, b):
    return f"{a}/{b}" + (f" ({100 * a / b:.0f}%)" if b else "")


def build(run_dir) -> dict:
    run = Path(run_dir)
    doc = json.loads((run / "script.json").read_text())
    m, st, lines = doc["metrics"], doc.get("settings", {}), doc["lines"]
    placed = [r for r in lines if r.get("audio")]
    fit = [r for r in placed if r.get("duration") is not None and r["duration"] <= r["avail"] + 1e-6]
    held = [r for r in lines if not r.get("audio")]
    unsupported = [r for r in lines if any(str(f).startswith("unsupported") for f in r.get("flags", []))]
    inj = m.get("injected_error_test") or {}
    llm = m.get("llm") or {}
    cert = {
        "film": {"file": doc["source"]["file"], "from_s": doc["source"]["start"], "to_s": doc["source"]["end"],
                 "content_seconds": m.get("clip_seconds")},
        "draft": {"lines": len(lines), "placed": len(placed), "placed_and_fitting": len(fit),
                  "left_to_the_describer": len(held), "flagged": m.get("flagged_lines"),
                  "flagged_unsupported_by_the_verifier": len(unsupported), "skipped_repeats": m.get("skipped_repeats"),
                  "fit_mode": m.get("fit_mode", "on")},
        "timing": {"overlap_with_detected_dialogue_s": m.get("ad_overlap_with_detected_dialogue_s"),
                   "overlap_with_reference_subtitles_s": m.get("ad_overlap_with_reference_subtitles_s"),
                   "seconds_per_content_minute": m.get("seconds_per_content_minute"),
                   "processing_seconds": m.get("processing_seconds")},
        "verifier_on_planted_errors": {k: {"caught": inj[k].get("caught"), "planted": inj[k].get("planted"),
                                           **({"by_kind": inj[k]["by_kind"]} if "by_kind" in inj[k] else {})}
                                       for k in ("easy", "hard", "attribute") if isinstance(inj.get(k), dict)}
                                      or "not run",
        "model_server": {"replies_rejected_by_the_canary": llm.get("degenerate_replies", 0),
                         "server_recoveries": llm.get("server_recoveries", 0),
                         "servers": len(llm["servers"]) if isinstance(llm.get("servers"), list) else 1},
        "configuration": {"narration": st.get("lang", "en"), "dialogue_language": st.get("dialogue_lang", "en"),
                          "model": st.get("llm_model_name") if st.get("llm_backend") == "openai" else st.get("vlm_model"),
                          "backend": st.get("llm_backend"), "concurrency": st.get("concurrency"),
                          "write_mode": m.get("write_mode"), "speech_recognition": st.get("asr_backend"),
                          "voice": {"runtime": st.get("tts_backend"), **(m.get("tts") or {})},
                          "checkpoint": os.environ.get("GAPCASTER_CHECKPOINT", "not recorded"),
                          "image": os.environ.get("GAPCASTER_IMAGE", "not recorded"),
                          "code": os.environ.get("GAPCASTER_COMMIT", "not recorded")},
    }
    (run / "certificate.json").write_text(json.dumps(cert, indent=1, ensure_ascii=False))
    (run / "certificate.html").write_text(_html(cert))
    return cert


def _html(c) -> str:
    d, t = c["draft"], c["timing"]
    rows = [("Lines placed in silences", _pct(d["placed_and_fitting"], d["placed"]) + " fit their silence"),
            ("Lines left to the describer (not placed)", str(d["left_to_the_describer"])),
            ("Lines flagged for a closer look", str(d["flagged"])),
            ("…of which the verifier found unsupported", str(d["flagged_unsupported_by_the_verifier"])),
            ("Overlap with detected dialogue", f"{t['overlap_with_detected_dialogue_s']} s"),
            ("Overlap with reference subtitles", "not measured" if t["overlap_with_reference_subtitles_s"] is None
             else f"{t['overlap_with_reference_subtitles_s']} s"),
            ("Processing time", f"{t['seconds_per_content_minute']} s per content minute")]
    v = c["verifier_on_planted_errors"]
    if isinstance(v, dict):
        rows += [(f"Planted errors caught ({k})", _pct(x["caught"], x["planted"])) for k, x in v.items()]
    s = c["model_server"]
    rows.append(("Model server", f"{s['replies_rejected_by_the_canary']} replies rejected, {s['server_recoveries']} recoveries, "
                                 f"{s['servers']} server(s)"))
    body = "\n".join(f"<tr><th scope=row>{html.escape(a)}</th><td>{html.escape(b)}</td></tr>" for a, b in rows)
    conf = html.escape(json.dumps(c["configuration"], indent=1, ensure_ascii=False))
    f = c["film"]
    return f"""<!doctype html><html lang=en><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>GapCaster quality certificate</title><style>body{{font:16px/1.5 system-ui,sans-serif;max-width:760px;margin:2em auto;padding:0 1em}}
table{{border-collapse:collapse;width:100%}}th,td{{text-align:left;padding:.4em .6em;border-bottom:1px solid #ccc;vertical-align:top}}
th{{font-weight:600;width:55%}}pre{{background:#f4f4f4;padding:1em;overflow:auto}}</style></head><body>
<h1>Quality certificate</h1>
<p>{html.escape(f['file'])}, {f['from_s']:.0f}–{f['to_s']:.0f} s ({f['content_seconds']} s of content). A draft for a human
audio describer: every placed line was voiced and measured to fit its silence; flagged lines need a closer look.</p>
<table>{body}</table>
<h2>Configuration</h2><pre>{conf}</pre></body></html>
"""
