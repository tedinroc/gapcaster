"""Static review page for a run: timeline, every AD line with its evidence, attempts and flags."""
import base64
import html
import json
import shutil
from pathlib import Path

CSS = """
:root{--bg:#f4f5f2;--card:#fff;--ink:#1b1f1d;--muted:#5f6862;--rule:#d9ddd6;--dlg:#3d4a44;--gap:#e6ece4;--ad:#c2410c;--ok:#2f7a4b;--warn:#a16207}
@media (prefers-color-scheme:dark){:root{--bg:#121513;--card:#1a1e1c;--ink:#e8ece9;--muted:#9aa49e;--rule:#2c332f;--dlg:#8fa197;--gap:#25302a;--ad:#fb923c;--ok:#6cc392;--warn:#e2b44c}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,"Inter",system-ui,sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:28px 20px 60px;display:flex;flex-direction:column;gap:22px}
h1{margin:0;font-size:26px;letter-spacing:-.01em}h1 span{color:var(--ad)}
.sub{color:var(--muted)}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}
.kpi{background:var(--card);border:1px solid var(--rule);border-radius:10px;padding:12px 14px}
.kpi b{display:block;font-size:24px;font-variant-numeric:tabular-nums}.kpi small{color:var(--muted)}
.tl{background:var(--card);border:1px solid var(--rule);border-radius:10px;padding:14px}
.tl svg{width:100%;height:auto;display:block}
.legend{display:flex;gap:16px;font-size:13px;color:var(--muted);margin-top:6px}
.legend i{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:6px;vertical-align:-1px}
video{width:100%;border-radius:10px;background:#000}
.line{display:grid;grid-template-columns:180px 1fr 230px;gap:16px;background:var(--card);border:1px solid var(--rule);border-radius:10px;padding:14px}
.line img{width:100%;border-radius:6px;display:block}
.t{font-family:ui-monospace,Menlo,monospace;font-size:12.5px;color:var(--muted)}
.txt{font-size:17px;font-weight:600;margin:4px 0 8px}
.att{font-size:13px;color:var(--muted);border-left:2px solid var(--rule);padding-left:10px;display:flex;flex-direction:column;gap:3px}
.att .x{text-decoration:line-through}
.fit{font-family:ui-monospace,Menlo,monospace;font-size:13px}
.bar{height:8px;border-radius:4px;background:var(--gap);position:relative;margin:4px 0 10px}
.bar i{position:absolute;inset:0 auto 0 0;border-radius:4px;background:var(--ok)}
.chip{display:inline-block;font-size:12px;font-weight:600;padding:2px 8px;border-radius:999px;margin:2px 4px 2px 0;background:var(--gap)}
.chip.ok{color:var(--ok)}.chip.warn{color:var(--warn)}
.facts{font-size:12.5px;color:var(--muted)}
audio{width:100%;height:32px}
.bar2{position:sticky;top:0;z-index:5;display:flex;flex-wrap:wrap;gap:10px;align-items:center;background:var(--bg);padding:10px 0;border-bottom:1px solid var(--rule)}
.bar2 b{font-variant-numeric:tabular-nums}
button{font:inherit;font-size:13px;font-weight:600;padding:6px 12px;border-radius:8px;border:1px solid var(--rule);background:var(--card);color:var(--ink);cursor:pointer}
button:focus-visible{outline:2px solid var(--ad);outline-offset:2px}
button.ok{border-color:var(--ok);color:var(--ok)}button.no{border-color:#b91c1c;color:#b91c1c}button.primary{background:var(--ad);border-color:var(--ad);color:#fff}
.acts{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}
.line[data-state=approved]{border-color:var(--ok)}.line[data-state=edited]{border-color:var(--ad)}.line[data-state=rejected]{opacity:.55}
.state{font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}
.txt[contenteditable=true]{outline:2px dashed var(--ad);outline-offset:4px;border-radius:4px}
@media (max-width:820px){.line{grid-template-columns:1fr}}
"""

JS = r"""
const KEY='gapcaster-review:'+document.body.dataset.run;
let st={};try{st=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){}
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(st))}catch(e){}};
function paint(){let c={approved:0,edited:0,rejected:0,pending:0};
 document.querySelectorAll('.line').forEach(el=>{const id=el.dataset.id,s=st[id];const state=s?s.status:'pending';el.dataset.state=state;
  el.querySelector('.state').textContent=state;if(s&&s.text)el.querySelector('.txt').textContent=s.text;c[state]++;});
 for(const k in c)document.getElementById('n-'+k).textContent=c[k];}
function finishEdit(el){const t=el.querySelector('.txt');if(t.isContentEditable){t.contentEditable=false;el.querySelector('button[data-act=edit]').textContent='Edit';}return t.textContent.trim();}
document.addEventListener('click',e=>{const b=e.target.closest('button[data-act]');if(!b)return;const el=b.closest('.line'),id=el.dataset.id,t=el.querySelector('.txt');
 if(b.dataset.act==='approve'){const nt=finishEdit(el);st[id]={status:nt===el.dataset.orig?'approved':'edited',text:nt};}
 if(b.dataset.act==='reject'){st[id]={status:'rejected',text:finishEdit(el)};}
 if(b.dataset.act==='edit'){if(t.isContentEditable){t.contentEditable=false;b.textContent='Edit';const orig=el.dataset.orig;const nt=t.textContent.trim();st[id]={status:nt===orig?'approved':'edited',text:nt};}
  else{t.contentEditable=true;t.focus();b.textContent='Save';return;}}
 save();paint();});
function download(name,data,type){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([data],{type}));a.download=name;a.click();}
document.getElementById('dl-json').onclick=()=>{document.querySelectorAll('.line').forEach(el=>{if(el.querySelector('.txt').isContentEditable)el.querySelector('button[data-act=edit]').click();});
 const lines=[...document.querySelectorAll('.line')].map(el=>({id:el.dataset.id,status:(st[el.dataset.id]||{}).status||'pending',original:el.dataset.orig,text:(st[el.dataset.id]||{}).text||el.dataset.orig}));
 download('approved.json',JSON.stringify({run:document.body.dataset.run,lines},null,1),'application/json');};
document.getElementById('dl-vtt').onclick=()=>{let v='WEBVTT\nKind: descriptions\n\n';document.querySelectorAll('.line').forEach(el=>{const s=st[el.dataset.id];if(!s||s.status==='rejected'||s.status==='pending')return;
 v+=el.dataset.id+'\n'+el.dataset.a+' --> '+el.dataset.b+'\n'+s.text+'\n\n';});download('approved.vtt',v,'text/vtt');};
paint();
"""


def _img64(p, width=None):
    try:
        return "data:image/jpeg;base64," + base64.b64encode(Path(p).read_bytes()).decode()
    except OSError:
        return ""


def timeline_svg(doc):
    total = doc["metrics"]["clip_seconds"]
    W, H = 1000, 74
    x = lambda t: 10 + (W - 20) * t / total
    parts = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="timeline">']
    parts.append(f'<rect x="10" y="10" width="{W-20}" height="22" rx="4" fill="var(--gap)"/>')
    for s in doc["dialogue"]:
        parts.append(f'<rect x="{x(s["start"]):.1f}" y="10" width="{max(1,x(s["end"])-x(s["start"])):.1f}" height="22" fill="var(--dlg)"/>')
    for r in doc["lines"]:
        if r.get("duration"):
            parts.append(f'<rect x="{x(r["start"]):.1f}" y="38" width="{max(2,x(r["start"]+r["duration"])-x(r["start"])):.1f}" height="14" rx="3" fill="var(--ad)"><title>{html.escape(r["text"])}</title></rect>')
    for t in range(0, int(total) + 1, 10):
        parts.append(f'<text x="{x(t):.1f}" y="68" font-size="10" fill="var(--muted)" text-anchor="middle">{t}s</text>')
    parts.append("</svg>")
    return "".join(parts)


def _run_id(doc):
    """Ties a downloaded approved.json / pilot_log.json to the exact draft it was made from."""
    import hashlib
    digest = hashlib.sha1(json.dumps([(r["id"], r["start"], r["text"]) for r in doc["lines"]]).encode()).hexdigest()[:12]
    return html.escape(f'{doc["source"]["file"]}:{doc["source"]["start"]:.0f}-{doc["source"]["end"]:.0f}:{digest}')


def build(run_dir, pilot=False, ui=None, clip_id=None, round_no=None, window=None, subs=None):
    """Write review.html (the describer review page) and return its path.

    pilot=True writes review_pilot.html instead: the describer-trial page (docs/eval-protocol.md section 8.3) with session and
    per-line timers, 正確／小錯／錯 marks, added and deleted lines and a pilot_log.json download; subs adds a Traditional
    Chinese subtitle track to its videos. review.html is left untouched in that case."""
    if pilot:
        return build_pilot(run_dir, ui=ui or "zh-TW", clip_id=clip_id, round_no=round_no, window=window, subs=subs)
    if (ui not in (None, "en")) or clip_id or round_no or window or subs:
        raise ValueError("--ui, --clip-id, --round, --window and --subs are options of the trial page; add --pilot")
    run = Path(run_dir)
    doc = json.loads((run / "script.json").read_text())
    m = doc["metrics"]
    shots = {s["id"]: s for s in doc["shots"]}
    n = max(1, m["lines"])
    inj = m.get("injected_error_test")
    kpis = [(f'{m["fit_after_loop"]}/{m["lines"]}', "lines fit their silence"),
            (f'{m["first_try_fit"]}/{m["lines"]}', "fit on the first draft")]
    if "ad_overlap_with_reference_subtitles_s" in m:
        kpis.append((f'{m["ad_overlap_with_reference_subtitles_s"]:.1f} s', "AD over official subtitle cues"))
    kpis += [(f'{m["ad_overlap_with_detected_dialogue_s"]:.1f} s', "AD over detected speech"),
             (f'{m["seconds_per_content_minute"]:.0f} s', "processing per content minute"),
             (f'{m["shots"]}', "shots analysed")]
    if inj and "hard" in inj:
        kpis.append((f'{inj["easy"]["caught"]}/{inj["easy"]["planted"]} · {inj["hard"]["caught"]}/{inj["hard"]["planted"]}', "planted errors flagged (easy · hard)"))
    elif inj and "caught" in inj:
        kpis.append((f'{inj["caught"]}/{inj["planted"]}', "planted false details flagged"))
    elif inj and "error" in inj:
        kpis.append(("stopped", "injected-error test (model server failed)"))
    llm_m = m.get("llm_with_injected_test") or m.get("llm") or {}
    if llm_m.get("degenerate_replies") or llm_m.get("server_recoveries"):
        kpis.append((f'{llm_m.get("degenerate_replies", 0)} · {llm_m.get("server_recoveries", 0)}',
                     "garbled model replies rejected · server recoveries"))
    run_id = _run_id(doc)
    zh_run = str(doc.get("settings", {}).get("lang", "")).lower().startswith("zh")
    out = [f"<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>GapCaster review</title><style>{CSS}</style><body data-run=\"{run_id}\"><div class=wrap>"]
    out.append(f'<div><h1>Gap<span>Caster</span> review</h1><div class=sub>{html.escape(doc["source"]["file"])} · {doc["source"]["start"]:.0f}–{doc["source"]["end"]:.0f} s · {m["lines"]} draft lines awaiting describer approval</div></div>')
    out.append('<div class=bar2><span>Describer review:</span> <b id=n-approved>0</b> approved · <b id=n-edited>0</b> edited · <b id=n-rejected>0</b> rejected · <b id=n-pending>0</b> pending <span style="flex:1"></span>'
               '<button class=primary id=dl-json>Download approved.json</button><button id=dl-vtt>Download approved .vtt</button></div>')
    out.append('<div class=kpis>' + "".join(f'<div class=kpi><b>{a}</b><small>{b}</small></div>' for a, b in kpis) + '</div>')
    out.append(f'<div class=tl>{timeline_svg(doc)}<div class=legend><span><i style="background:var(--dlg)"></i>dialogue</span><span><i style="background:var(--gap)"></i>silence</span><span><i style="background:var(--ad)"></i>audio description</span></div></div>')
    if (run / "clip_with_ad.mp4").exists():
        poster = run / "poster.jpg"
        if not poster.exists():
            from . import media
            media.frame(run / "clip_with_ad.mp4", m["clip_seconds"] * 0.57, poster, width=1280)
        out.append('<video controls preload=none poster="poster.jpg" src="clip_with_ad.mp4"></video>')
    for r in doc["lines"]:
        sh = shots.get(r["shots"][0]) if r["shots"] else None
        img = _img64(run / sh["frames"][0]) if sh and sh.get("frames") else ""
        fit_pct = min(100, 100 * (r["duration"] or 0) / max(0.01, r["avail"]))
        atts = "".join(
            f'<div class="{"" if a["fit"] else "x"}">{html.escape(a["text"])} <span class=t>— {html.escape(a["reason"])}</span></div>'
            for a in r["attempts"][:-1]) if len(r["attempts"]) > 1 else ""
        chips = {"fit": '<span class="chip ok">fits</span>', "style": '<span class="chip warn">held by style gate</span>'}.get(r["status"], '<span class="chip warn">does not fit</span>')
        chips += "".join(f'<span class="chip warn">{html.escape(f)}</span>' for f in r["flags"])
        facts = "<br>".join(f'{i}: {html.escape(str((shots[i].get("facts") or {}).get("key", "")))}' for i in r["shots"] if i in shots)
        audio = f'<audio controls preload=none src="{html.escape(r["audio"])}"></audio>' if r.get("audio") else ""
        from .export import ts as _ts
        a_ts, b_ts = _ts(r["start"], "."), _ts(r["start"] + (r["duration"] or 0), ".")
        # a Chinese line's budget is in characters (budget_unit "chars"), shown as 字
        unit = "字" if r.get("budget_unit") == "chars" or zh_run else "words"
        budget = f' · budget {r["budget_words"]} {unit}' if r.get("budget_words") else ""
        out.append(f'''<div class=line data-id="{r["id"]}" data-orig="{html.escape(r["text"])}" data-a="{a_ts}" data-b="{b_ts}"><div>{f'<img alt="" src="{img}">' if img else ''}<div class=t>{r["id"]} · {r["start"]:.1f}s</div><div class=state>pending</div></div>
<div><div class=txt>{html.escape(r["text"])}</div>{f'<div class=att><b>Earlier drafts</b>{atts}</div>' if atts else ''}<div class=facts>Evidence · {facts}</div></div>
<div><div class=fit>{(r["duration"] or 0):.1f} s of {r["avail"]:.1f} s silence{f" · {r['speed']}×" if r.get("speed") and r["speed"] != 1.0 else ""}{budget}</div><div class=bar><i style="width:{fit_pct:.0f}%"></i></div>{chips}{audio}<div class=acts><button class=ok data-act=approve>Approve</button><button data-act=edit>Edit</button><button class=no data-act=reject>Reject</button></div></div></div>''')
    out.append(f"</div><script>{JS}</script>")
    p = run / "review.html"
    p.write_text("\n".join(out))
    return str(p)


# --- describer-trial page (docs/eval-protocol.md section 8.3) ------------------------------------------------------
# A static, offline page: nothing leaves the browser except the pilot_log.json the describer
# downloads. Progress is kept in this browser's localStorage so a reload does not lose work.
# pilot_log.json "lines" carry id/status/text like approved.json, so `gapcaster export RUN
# --approved pilot_log.json` re-mixes the describer's version (added lines are not mixed).

PILOT_SCHEMA = "gapcaster.pilot_log/1"
PILOT_PAGE = "review-pilot-1"
MARKS = ("correct", "minor_error", "wrong")
STATUSES = ("approved", "edited", "rejected", "pending")
PILOT_TOP = ("schema", "page", "participant", "round", "clip_id", "run", "mode", "ui", "window",
             "started_at", "finished_at", "exported_at", "auto_started", "active_seconds", "wall_seconds",
             "pauses", "mark_labels", "counts", "lines", "added")
PILOT_LINE = ("id", "start", "end", "avail", "original", "final", "text", "status", "mark", "edited",
              "deleted", "seconds", "visits")
PILOT_ADDED = ("id", "at", "text", "seconds", "visits")

PILOT_UI = {
    "zh-TW": {
        "html_lang": "zh-Hant-TW", "title": "GapCaster 口述影像草稿試用", "h1": "口述影像草稿修改試用",
        "sub": "{file} · {a}–{b} 秒 · {n} 句草稿", "skip": "跳到草稿句子", "bar": "計時與進度", "clock": "總計時",
        "how_h": "怎麼用",
        "how": ["在「你的資料」填參與者代號（Ted 給你的，例如 W03），確認輪次。",
                "準備好就按「開始計時」。看影片、聽草稿、查資料、修改，全部都算在時間內；要休息就按「暫停」。",
                "每一句草稿：選「正確」、「小錯」或「錯」；標「小錯」或「錯」的句子，請直接在文字框裡修改；不需要的句子按「刪除這句」。",
                "草稿漏掉的重要畫面，用「新增一句」在那個時間點補上。",
                "全部做完按「完成並下載 pilot_log.json」，再把這個檔案用 email 附件寄回給 Ted。"],
        "marks_h": "三種標記的意思",
        "marks_def": [("正確", "這句說的每件事，在這個時間點的畫面上都看得到，聽眾不會因此誤會。只想改文筆或用詞，也標「正確」，再直接修改。"),
                      ("小錯", "大致對，但有一處不精確，聽眾不會因此誤會劇情。例如顏色、數量、位置不準；同一個角色前後稱呼不一致；說得太籠統。要修改後才能用。"),
                      ("錯", "至少有一件事和畫面不符，或會讓聽眾誤會。例如畫面上沒有的東西或動作、認錯角色或性別、把誰做了什麼說反、"
                             "把畫面看不出來的事（角色心裡想什麼、接下來會怎樣）說成事實。要修改或刪除。")],
        "marks_rules": "標記只看內容和畫面對不對，不看文筆；任何一句都可以為了文筆修改。草稿漏掉的畫面，不要標在別句上，請用「新增一句」補。"
                       "時間點不對（這一頁不能改時間）請照內容標記，並在回信備註寫是第幾句。拿不準時，選比較嚴重的那一個。",
        "kbd": "全程可以只用鍵盤：Tab 鍵移到下一個控制項，空白鍵或 Enter 鍵按按鈕，方向鍵切換「正確／小錯／錯」。"
               "使用螢幕報讀軟體時，每一句都是第 3 層標題，可以用標題一句一句跳。影片和語音都不會自動播放。",
        "timing": "計時方式：總計時從按「開始計時」算到「完成」，不含暫停的時間。每一句的「本句用時」是鍵盤焦點（或最後一次點選）停在那一句裡的時間。",
        "privacy": "這個網頁不會把任何資料傳到網路上。你的進度只暫存在這台電腦的瀏覽器裡；按「完成並下載」才會產生檔案，要不要寄出由你決定。",
        "you_h": "你的資料", "pcode": "參與者代號", "pcode_hint": "Ted 給你的代號，例如 W03。請不要填真實姓名。",
        "round": "輪次", "round_pick": "（請選擇）", "round_n": "第 {n} 輪", "clip": "片段：",
        "window": "這次只請你處理 {a}–{b} 之間的句子。",
        "video_h": "影片", "v_orig": "原片（沒有口述影像）", "v_ad": "加上口述影像草稿的版本",
        "v_none": "這一頁沒有附影片，請用 Ted 另外提供的影片對照。",
        "v_hint": "每一句都有「播放這段影片」按鈕：從那一句前 1.5 秒開始播放，空檔結束後自動暫停。",
        "subs_hint": "影片附繁體中文字幕（預設開啟），可以在播放器的字幕選單關掉。",
        "v_hint2": "「播放這段影片」和「填入影片目前的時間」會用你最後操作的那支影片（一開始是加上口述影像草稿的版本）。"
                   "播放、調整播放進度、點一下影片，或在影片的控制項上按鍵，都算操作；只用 Tab 鍵經過影片不算。"
                   "一支影片或一段語音開始播放時，其他正在播放的會自動暫停。",
        "lines_h": "草稿句子（{n} 句）", "line_h": "第 {i} 句", "ctx": "（第 {i} 句）", "deleted_tag": "（已刪除）",
        "meta": "空檔 {avail} 秒 · 草稿唸完需 {dur} 秒", "meta_unplaced": "空檔 {avail} 秒 · 這句草稿比空檔長，目前沒有放進混音",
        "meta_style": "空檔 {avail} 秒 · 這句沒有通過用字檢查，還沒有配音",
        "unvoiced_hint": "這句還沒有配音。要用在核可版，請修改文字（例如改短或改寫），匯出時才會重新配音；只標「正確」而不修改，這句不會放進核可版。",
        "line_time": "本句用時", "draft": "草稿：", "audio": "第 {i} 句草稿語音", "seg": "播放這段影片",
        "legend": "第 {i} 句草稿和畫面相符嗎？", "marks": {"correct": "正確", "minor_error": "小錯", "wrong": "錯"},
        "text": "修改後的文字", "restore": "還原成草稿", "del": "刪除這句",
        "wrong_hint": "標成「小錯」或「錯」的句子請修改或刪除；只標記而不修改，這句不會用在核可版。",
        "add_h": "新增一句", "add_intro": "草稿漏掉的重要畫面，可以在片段裡任何時間點補一句。新增的句子會照時間排進上面的清單。",
        "add_intro_win": "草稿漏掉的重要畫面，可以在 {a}–{b} 之間任何時間點補一句。新增的句子會照時間排進上面的清單。",
        "add_at": "時間點（分:秒 或 秒）", "add_at_hint": "例如 1:20.5（1 分 20.5 秒）或 80.5（秒）。可以填 {a} 到 {b}。",
        "time_echo": "你填的是 {t}（第 {s} 秒）。",
        "time_bad": "看不懂這個時間。請填「分:秒」（例如 1:20.5）或秒數（例如 80.5）。",
        "add_now": "填入影片目前的時間", "add_text": "內容", "add_go": "新增這句",
        "added_h": "新增句 {i}", "ctx_added": "（新增句 {i}）", "added_text": "新增句的文字", "remove": "移除這句",
        "done_h": "完成",
        "done_intro": "全部做完後按下面的按鈕：計時會停止，並下載 pilot_log.json。請把這個檔案用 email 附件寄回給 Ted。"
                      "之後如果又修改，計時會自動繼續，記得再下載一次。",
        "export": "完成並下載 pilot_log.json", "fb_sum": "下載沒有反應？顯示記錄內容",
        "fb_label": "pilot_log.json 的內容（可以全選複製，貼在 email 內文寄回）",
        "reset_h": "換下一位（現場試用時）",
        "reset_intro": "Ted 確認收到檔案後，按這裡清除這台電腦上的暫存，下一位才不會看到你的修改。",
        "reset": "清除這台電腦上的暫存，重新開始",
        "len": "長度 {n} 個單字", "len_budget": "長度 {n} 個單字（建議上限 {max} 個）",
        "len_c": "長度 {n} 字", "len_budget_c": "長度 {n} 字（建議上限 {max} 字）",
        "phase": {"idle": "尚未開始", "running": "計時中", "paused": "暫停中", "finished": "已完成"},
        "btn_start": "開始計時", "btn_pause": "暫停", "btn_resume": "繼續計時",
        "progress": "已標記 {m}／{n} 句 · 修改 {e} 句 · 刪除 {d} 句 · 新增 {a} 句",
        "started": "已開始計時。", "auto_started": "已自動開始計時。", "paused": "已暫停計時。", "resumed": "已繼續計時。",
        "reopened": "完成後又有修改，已繼續計時。做完請再按一次「完成並下載 pilot_log.json」。",
        "deleted": "第 {i} 句已標為刪除。", "undeleted": "已取消刪除第 {i} 句。", "restored": "已還原成草稿文字。",
        "added": "已加上新增句 {i}，時間 {t}（第 {s} 秒）。", "removed": "已移除新增句 {i}。",
        "filled": "已填入「{v}」目前的時間 {t}（第 {s} 秒）。",
        "bad_time": "時間點要在 {a} 到 {b} 之間（第 {sa} 到 {sb} 秒）。", "empty_text": "請先輸入內容。",
        "need_code": "請先填寫參與者代號。", "need_round": "請先選擇輪次。",
        "confirm_unmarked": "還有 {n} 句沒有標記「正確／小錯／錯」。",
        "confirm_unfixed": "有 {n} 句標了「小錯」或「錯」但沒有修改，這些句子不會用在核可版。",
        "confirm_go": "仍要完成並下載嗎？",
        "exported": "已下載 pilot_log.json。請用 email 附件寄回給 Ted。",
        "reset_confirm": "確定要清除這台電腦上這份試用的所有暫存嗎？清除後無法復原。",
        "loaded": "已載入這台電腦上先前的進度。", "no_video": "這一頁沒有影片可以播放。",
        "play_failed": "影片無法播放，請改用影片本身的播放鍵。",
        "other_tab": "這份試用也在另一個分頁開著。兩個分頁的進度會自動同步，建議只留一個分頁。",
        "reset_elsewhere": "另一個分頁已清除這份試用的暫存，這裡也一起清空了。",
    },
    "en": {
        "html_lang": "en", "title": "GapCaster describer trial", "h1": "Audio description draft: describer trial",
        "sub": "{file} · {a}–{b} s · {n} draft lines", "skip": "Skip to the draft lines", "bar": "Timer and progress",
        "clock": "Total time", "how_h": "How to use this page",
        "how": ["Under “Your details”, enter the participant code Ted gave you (for example W03) and check the round.",
                "When you are ready, press “Start timer”. Watching, listening, looking things up and editing all count; press “Pause” for a break.",
                "For each draft line choose Correct, Minor error or Wrong; edit the text of a line marked Minor error or Wrong in its box; press “Delete this line” for lines you would drop.",
                "If the draft misses something important, add a line at that time under “Add a line”.",
                "When you are done, press “Finish and download pilot_log.json” and email that file to Ted as an attachment."],
        "marks_h": "What the three marks mean",
        "marks_def": [("Correct", "Everything this line says can be seen in the picture at this point, and it will not mislead the listener. "
                                  "If you only want to improve the wording or style, still mark it Correct, then edit it."),
                      ("Minor error", "Mostly right, but one thing is imprecise, without misleading the listener about the story: for example "
                                      "a colour, number or position is off, a character is named inconsistently, or it is too vague. "
                                      "It needs an edit before it can be used."),
                      ("Wrong", "At least one thing does not match the picture or would mislead the listener: for example something or an "
                                "action that is not in the picture, the wrong character or gender, who did what reversed, or something the "
                                "picture cannot show (what a character thinks, what happens next) stated as fact. It needs an edit or deletion.")],
        "marks_rules": "The marks judge only whether the content matches the picture, not the writing; you may edit any line for style. "
                       "If the draft misses something in the picture, do not mark it on another line: add it under “Add a line”. "
                       "If a line’s timing is wrong (this page cannot change times), mark it on its content and give its line number "
                       "in your reply email. When unsure, choose the more severe mark.",
        "kbd": "Everything works from the keyboard: Tab moves to the next control, Space or Enter presses a button, arrow keys switch between Correct, Minor error and Wrong. "
               "With a screen reader, every line is a level-3 heading, so you can jump line by line. Video and audio never play on their own.",
        "timing": "Timing: the total runs from “Start timer” to “Finish”, without paused time. A line’s “Time on this line” is the time the keyboard focus (or your last click) was inside that line.",
        "privacy": "This page sends nothing over the network. Your progress is kept only in this browser on this computer; a file is made only when you press “Finish and download”, and sending it is up to you.",
        "you_h": "Your details", "pcode": "Participant code", "pcode_hint": "The code Ted gave you, for example W03. Please do not enter your real name.",
        "round": "Round", "round_pick": "(choose)", "round_n": "Round {n}", "clip": "Clip: ",
        "window": "This time, please work only on the lines between {a} and {b}.",
        "video_h": "Video", "v_orig": "Original clip (no audio description)", "v_ad": "Clip with the draft audio description",
        "v_none": "This page has no video; please use the video Ted sent you.",
        "v_hint": "Each line has a “Play this part” button: it plays from 1.5 s before the line and pauses after its silence ends.",
        "subs_hint": "The videos have Traditional Chinese subtitles (on by default); you can turn them off in the player’s subtitle menu.",
        "v_hint2": "“Play this part” and “Use the video’s current time” use the video you last used (at first, the clip with the draft audio description). "
                   "Playing, seeking, clicking a video or pressing a key in its controls counts as using it; just tabbing past a video does not. "
                   "When a video or an audio clip starts playing, any other that is playing pauses.",
        "lines_h": "Draft lines ({n})", "line_h": "Line {i}", "ctx": " (line {i})", "deleted_tag": " (deleted)",
        "meta": "Silence {avail} s · the draft takes {dur} s to read", "meta_unplaced": "Silence {avail} s · this draft is longer than the silence and is not in the mix",
        "meta_style": "Silence {avail} s · this draft did not pass the wording check and has not been voiced",
        "unvoiced_hint": "This line has not been voiced. To use it in the approved version, edit its text (shorten or rewrite it) so it is voiced on export; marked Correct but left unchanged, it is left out.",
        "line_time": "Time on this line", "draft": "Draft:", "audio": "Line {i} draft audio", "seg": "Play this part",
        "legend": "Does line {i} match the picture?", "marks": {"correct": "Correct", "minor_error": "Minor error", "wrong": "Wrong"},
        "text": "Your text", "restore": "Restore the draft", "del": "Delete this line",
        "wrong_hint": "Please edit or delete a line marked Minor error or Wrong; a marked line left unchanged is left out of the approved version.",
        "add_h": "Add a line", "add_intro": "Add a line wherever the draft misses something important. Added lines are sorted into the list above by time.",
        "add_intro_win": "Add a line anywhere between {a} and {b} where the draft misses something important. Added lines are sorted into the list above by time.",
        "add_at": "Time (m:ss or seconds)", "add_at_hint": "For example 1:20.5 (1 min 20.5 s) or 80.5 (seconds), from {a} to {b}.",
        "time_echo": "You typed {t} ({s} s).",
        "time_bad": "This time could not be read. Type minutes:seconds (for example 1:20.5) or seconds (for example 80.5).",
        "add_now": "Use the video’s current time", "add_text": "Text", "add_go": "Add this line",
        "added_h": "Added line {i}", "ctx_added": " (added line {i})", "added_text": "Text of the added line", "remove": "Remove this line",
        "done_h": "Finish",
        "done_intro": "When you are done, press the button below: the timer stops and pilot_log.json is downloaded. Please email that file to Ted as an attachment. "
                      "If you change anything afterwards, the timer resumes; download again when you are done.",
        "export": "Finish and download pilot_log.json", "fb_sum": "Download did nothing? Show the log",
        "fb_label": "Contents of pilot_log.json (select all, copy, and paste it into an email)",
        "reset_h": "Next participant (on-site sessions)",
        "reset_intro": "Once Ted has the file, press this to clear what this computer stored, so the next person does not see your edits.",
        "reset": "Clear this computer’s copy and start over",
        "len": "Length {n} words", "len_budget": "Length {n} words (suggested maximum {max})",
        "len_c": "Length {n} characters (字)", "len_budget_c": "Length {n} characters (字; suggested maximum {max})",
        "phase": {"idle": "not started", "running": "running", "paused": "paused", "finished": "finished"},
        "btn_start": "Start timer", "btn_pause": "Pause", "btn_resume": "Resume timer",
        "progress": "Marked {m}/{n} · edited {e} · deleted {d} · added {a}",
        "started": "Timer started.", "auto_started": "Timer started automatically.", "paused": "Timer paused.", "resumed": "Timer resumed.",
        "reopened": "You changed something after finishing, so the timer resumed. Press “Finish and download pilot_log.json” again when you are done.",
        "deleted": "Line {i} marked for deletion.", "undeleted": "Line {i} is no longer deleted.", "restored": "Draft text restored.",
        "added": "Added line {i} at {t} ({s} s).", "removed": "Removed added line {i}.",
        "filled": "Filled in the current time of “{v}”: {t} ({s} s).",
        "bad_time": "The time must be between {a} and {b} ({sa} to {sb} s).", "empty_text": "Please type the text first.",
        "need_code": "Please enter your participant code first.", "need_round": "Please choose the round first.",
        "confirm_unmarked": "{n} lines have no Correct / Minor error / Wrong mark.",
        "confirm_unfixed": "{n} lines are marked Minor error or Wrong but unchanged; they are left out of the approved version.",
        "confirm_go": "Finish and download anyway?",
        "exported": "pilot_log.json downloaded. Please email it to Ted as an attachment.",
        "reset_confirm": "Clear everything this computer stored for this trial? This cannot be undone.",
        "loaded": "Loaded your earlier progress from this computer.", "no_video": "There is no video on this page.",
        "play_failed": "The video could not play; please use the video’s own play button.",
        "other_tab": "This trial is also open in another tab. Both tabs stay in sync; it is best to keep only one open.",
        "reset_elsewhere": "Another tab cleared this trial’s stored copy, so this tab was cleared too.",
    },
}

PCSS = """
:root{--bg:#f4f5f2;--card:#fff;--ink:#1b1f1d;--muted:#525b55;--rule:#c9cec6;--ad:#b13c0a;--on-ad:#fff;--ok:#2f7a4b;--bad:#b91c1c;--focus:#1d4ed8;--hl:#fff4e5}
@media (prefers-color-scheme:dark){:root{--bg:#121513;--card:#1a1e1c;--ink:#e8ece9;--muted:#a9b2ac;--rule:#3a423d;--ad:#fb923c;--on-ad:#111;--ok:#6cc392;--bad:#f87171;--focus:#93c5fd;--hl:#2a2118}}
*{box-sizing:border-box}[hidden]{display:none!important}html{scroll-padding-top:calc(var(--bar,160px) + 12px)}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 -apple-system,"PingFang TC","Noto Sans TC","Microsoft JhengHei",system-ui,sans-serif}
.skip{position:absolute;left:8px;top:-80px;background:var(--card);color:var(--ink);padding:8px 12px;border:2px solid var(--focus);border-radius:8px;z-index:20}.skip:focus{top:8px}
.sr{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;border:0}
.wrap{max-width:1280px;margin:0 auto;padding:20px 16px 64px}
h1{margin:0 0 4px;font-size:26px}h2{font-size:20px;margin:0 0 10px}h3{font-size:17px;margin:0 0 4px}
.sub,.hint,.meta,.count{color:var(--muted)}
.pbar{position:sticky;top:0;z-index:10;background:var(--bg);border-bottom:1px solid var(--rule);padding:10px 0;display:flex;flex-wrap:wrap;gap:6px 16px;align-items:center}
.pbar p{margin:0}#clock{font-size:22px;font-variant-numeric:tabular-nums}#live{flex-basis:100%;min-height:1.65em;font-weight:600}
section{margin-top:26px}
button,input,select,textarea{font:inherit;color:var(--ink)}
button{min-height:44px;padding:8px 14px;border-radius:8px;border:1px solid var(--muted);background:var(--card);cursor:pointer;font-weight:600}
button.primary{background:var(--ad);border-color:var(--ad);color:var(--on-ad)}
button[aria-pressed=true]{background:var(--bad);border-color:var(--bad);color:var(--on-ad)}
input,select,textarea{background:var(--card);border:1px solid var(--muted);border-radius:8px;padding:8px 10px}
textarea{width:100%;resize:vertical}[aria-invalid=true]{border:2px solid var(--bad)}
:focus-visible{outline:3px solid var(--focus);outline-offset:2px}
.work{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:24px;align-items:start}
.media{position:sticky;top:calc(var(--bar,150px) + 2px);max-height:calc(100vh - var(--bar,150px) - 8px);overflow-y:auto;padding:6px;margin:-6px}
@media (max-width:900px){.work{grid-template-columns:1fr}.media{position:static;max-height:none;overflow:visible}}
video{width:100%;background:#000;border-radius:8px;display:block}figure{margin:0 0 14px}figcaption{font-weight:600;margin-bottom:4px}
.cards{display:flex;flex-direction:column;gap:14px}
.card{background:var(--card);border:1px solid var(--rule);border-radius:10px;padding:14px}
.card.deleted{border:2px dashed var(--bad)}.card.deleted .orig span[lang]{text-decoration:line-through}
.card.added{border-left:5px solid var(--ok)}
.cols{display:grid;grid-template-columns:132px minmax(0,1fr);gap:14px}@media (max-width:560px){.cols{grid-template-columns:1fr}}
.thumb img{width:100%;border-radius:6px;display:block}
.orig{font-size:17px;margin:6px 0}.k{color:var(--muted);font-weight:600;margin-right:4px}.dtag{color:var(--bad);font-weight:700}
.meta,.count{margin:2px 0;font-size:14px}.lt{font-variant-numeric:tabular-nums}
audio{width:100%;margin:4px 0}.acts{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}
fieldset{border:1px solid var(--rule);border-radius:8px;margin:8px 0;padding:4px 12px 6px}legend{font-weight:600;padding:0 4px}
.marks label{display:inline-flex;align-items:center;gap:6px;margin-right:18px;min-height:44px;cursor:pointer}
.marks input{width:20px;height:20px;margin:0;accent-color:var(--ad)}
.whint{background:var(--hl);border-left:4px solid var(--bad);padding:6px 10px;margin:6px 0}
.uhint{border-left:4px solid var(--muted);padding:6px 10px;margin:6px 0;font-size:14px}
.field{margin:10px 0;display:flex;flex-direction:column;gap:4px;max-width:440px}.field p{margin:0}
dt{font-weight:700}dd{margin:0 0 6px}
.done{background:var(--card);border:1px solid var(--rule);border-radius:10px;padding:16px}
"""

# Pure session/log logic: no DOM, so tests can run it in node (see tests/test_review_pilot.py).
PILOT_LOGIC = r"""/*PILOT-LOGIC-START*/
const Pilot=(()=>{
const MARKS=['correct','minor_error','wrong'],CLOSED_MS=30000,NO_TICKS_MS=600000;
const fresh=()=>({v:1,participant:'',round:null,started:null,finished:null,auto:false,pauses:[],seen:null,closed:false,owner:null,rev:0,lines:{},added:[],seq:0});
const blank=()=>({mark:null,text:null,deleted:false,ms:0,visits:0});
const line=(s,id)=>s.lines[id]||(s.lines[id]=blank());
const item=(s,id)=>/^NEW\d+$/.test(id)?s.added.find(x=>x.id===id)||null:line(s,id);
function phase(s){if(!s.started)return 'idle';if(s.finished)return 'finished';const p=s.pauses[s.pauses.length-1];return p&&p[1]==null?'paused':'running';}
function start(s,now,auto){const ph=phase(s);
 if(ph==='idle'){s.started=now;s.auto=!!auto;}else if(ph==='paused')s.pauses[s.pauses.length-1][1]=now;
 else if(ph==='finished'){s.pauses.push([s.finished,now,'after_finish']);s.finished=null;}return ph;}
function pause(s,now){if(phase(s)==='running')s.pauses.push([now,null,'pause']);}
// A gap starts no earlier than the end of the last recorded pause, so one closed span is never taken off twice.
function gap(s,from,now,kind){if(phase(s)!=='running')return false;let a=Math.max(from,s.started);
 for(const p of s.pauses)if(p[1]!=null&&p[1]>a)a=p[1];if(!(now>a))return false;s.pauses.push([a,now,kind]);return true;}
// Page opened again, or taken over from another tab: the time since the last sign of life is a gap when the page
// was closed (over 30 s) or when nothing ticked for over 10 minutes (browser crash, computer asleep).
function resume(s,now){if(s.seen!=null){const lim=s.closed?CLOSED_MS:NO_TICKS_MS;if(now-s.seen>lim)gap(s,s.seen,now,s.closed?'page_closed':'no_ticks');}
 s.seen=now;s.closed=false;}
function tick(s,now){if(s.seen!=null&&now-s.seen>NO_TICKS_MS)gap(s,s.seen,now,'no_ticks');s.seen=now;}
function finish(s,now){const ph=phase(s);if(ph==='idle'||ph==='finished')return;if(ph==='paused')s.pauses[s.pauses.length-1][1]=now;s.finished=now;}
// Overlapping pauses (as saved by an earlier version of the page) count once.
function activeMs(s,now){if(!s.started)return 0;const end=s.finished||now;
 const iv=s.pauses.map(p=>[Math.max(p[0],s.started),Math.min(p[1]==null?end:p[1],end)]).filter(x=>x[1]>x[0]).sort((x,y)=>x[0]-y[0]);
 let t=end-s.started,reach=s.started;for(const x of iv){const a=Math.max(x[0],reach);if(x[1]>a){t-=x[1]-a;reach=x[1];}}return Math.max(0,t);}
function accrue(s,id,ms){if(phase(s)!=='running'||!(ms>0))return;const l=item(s,id);if(l)l.ms+=ms;}
function visit(s,id){if(phase(s)!=='running'||!id)return;const l=item(s,id);if(l)l.visits++;}
// The first action after idle/pause/finish starts the timer; the line that already has focus gets its visit then.
function touchStart(s,now,id){const ph=phase(s);if(ph==='running')return null;start(s,now,ph==='idle');visit(s,id);return ph;}
function addLine(s,at,text){s.seq+=1;const a={id:'NEW'+s.seq,at:Math.round(at*10)/10,text:text,ms:0,visits:0};s.added.push(a);return a;}
function removeAdded(s,id){s.added=s.added.filter(x=>x.id!==id);}
const finalText=(l,orig)=>(l.text==null?orig:l.text).trim();
// 小錯 and 錯 both need an edit: left unchanged they stay pending, so `gapcaster export` leaves them out.
function status(l,orig){const f=finalText(l,orig);if(l.deleted||!f)return 'rejected';if(f!==orig.trim())return 'edited';
 return l.mark==='correct'?'approved':'pending';}
const unfixed=(l,orig)=>(l.mark==='minor_error'||l.mark==='wrong')&&status(l,orig)==='pending';
const worth=s=>!!(s.started||String(s.participant||'').trim()||s.added.length||Object.values(s.lines).some(l=>l.mark||l.text!=null||l.deleted));
// '1:20', '1:20.5', '80', '80.5', '80,5', '1分20秒', '1 : 20', '80 秒', full-width digits -> seconds; anything else -> NaN.
// Spaces are dropped only next to ':', 分 and the unit, so '1 20' is NaN, not 120 s. A comma is a decimal point only
// before one last digit ('80,5', '1:20,5'), so '1,20' and '1，20' (slips for 1:20) are NaN, not 1.2 s.
function parseTime(x){let t=String(x==null?'':x).replace(/[\uff10-\uff19]/g,c=>String.fromCharCode(c.charCodeAt(0)-65248))
 .replace(/\uff1a/g,':').replace(/\uff0e/g,'.').trim().replace(/\s*([:分])\s*/g,'$1').replace(/\s*(秒|sec|s)$/i,'')
 .replace(/(\d)[,\uff0c](\d)$/,'$1.$2');
 if(/[\s,\uff0c]/.test(t))return NaN;
 let m=/^(\d+)分(\d+(?:\.\d+)?)?$/.exec(t)||/^(\d+):(\d+(?:\.\d+)?)$/.exec(t);
 if(m){const sec=m[2]?+m[2]:0;return sec<60?(+m[1])*60+sec:NaN;}
 m=/^(\d+):(\d+):(\d+(?:\.\d+)?)$/.exec(t);if(m)return +m[2]<60&&+m[3]<60?(+m[1])*3600+(+m[2])*60+(+m[3]):NaN;
 return /^(\d+(\.\d*)?|\.\d+)$/.test(t)?+t:NaN;}
// Length for the budget: 'chars' counts like gapcaster.zh.length (CJK characters plus one per Latin word or number;
// ASCII and full-width digits both make numbers, as Python's \d does). The ranges are written as escapes because
// an editor that normalises to NFC turns U+F900 into U+8C48, which once widened the range to Hangul and surrogates.
const CJK=/[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]/g;
function lengthOf(t,unit){t=String(t||'');const c=(t.match(CJK)||[]).length,r=t.replace(CJK,' ');
 return c+(r.match(unit==='chars'?/[A-Za-z]+(?:['’][A-Za-z]+)*|[0-9\uff10-\uff19]+(?:[.,][0-9\uff10-\uff19]+)*/g:/[A-Za-z0-9À-ɏ'’-]+/g)||[]).length;}
// Which events on a video make it the one the buttons use: playing, seeking, a click, or a key pressed in its
// controls (Space, Enter, arrows). Focus does not: a keyboard user tabbing on to the lines passes the second video.
// Tab, Escape, modifier keys and Ctrl/Alt/Cmd shortcuts only move focus or go to the browser.
const VIDEO_USE=['play','seeking','pointerdown','keydown'];
function videoUse(e){if(!e||VIDEO_USE.indexOf(e.type)<0)return false;if(e.type!=='keydown')return true;
 return !(e.ctrlKey||e.altKey||e.metaKey)&&!/^(Tab|Shift|Control|Alt|Meta|Escape|CapsLock|Unidentified)$/.test(String(e.key));}
// One browser, several tabs on the same link: only the tab the person is using (the owner) writes. Another tab
// takes over when it is used (claim): it first adopts the stored state, so nothing typed elsewhere is lost.
// A write that finds a newer revision saved by another tab adopts it instead of overwriting it.
// Whether another tab is really open is not decided here: the stored owner id stays behind after a crash, a
// force-quit or a discarded tab (no pagehide). The page asks over a BroadcastChannel instead (PILOT_DOM).
function store(ls,key,tab){const S={s:fresh(),raw:null,tab:tab};
 const read=()=>{try{return ls?ls.getItem(key):null}catch(e){return null}};
 const parse=raw=>{try{const o=JSON.parse(raw);return o&&o.v===1?Object.assign(fresh(),o):null}catch(e){return null}};
 S.own=()=>S.s.owner===tab;
 S.load=()=>{const raw=read(),o=raw==null?null:parse(raw);S.raw=o?raw:null;if(o)S.s=o;return !!o;};
 S.sync=()=>{const cur=read();if(cur===S.raw)return false;if(cur==null){S.s=fresh();S.raw=null;return 'reset';}
  const o=parse(cur);if(!o)return false;S.s=o;S.raw=cur;return true;};
 S.write=now=>{if(!S.own())return false;const cur=read();
  if(cur!=null&&cur!==S.raw){const o=parse(cur);if(o&&o.owner&&o.owner!==tab&&(o.rev||0)>=(S.s.rev||0)){S.s=o;S.raw=cur;return false;}}
  S.s.seen=now;S.s.rev=(S.s.rev||0)+1;const raw=JSON.stringify(S.s);try{if(ls){ls.setItem(key,raw);S.raw=raw;}}catch(e){}return true;};
 S.claim=(now,keep)=>{const changed=S.sync();let took=false;
  if(!S.own()||S.s.closed){resume(S.s,now);S.s.owner=tab;took=true;if(keep(S.s))S.write(now);}
  return {changed:changed,took:took};};
 S.close=(now,keep)=>{if(!S.own())return false;S.s.closed=true;return keep(S.s)?S.write(now):false;};
 return S;}
const iso=t=>t==null?null:new Date(t).toISOString(),sec=ms=>Math.round(ms/100)/10;
function buildLog(s,meta,drafts,now){
 const lines=drafts.map(d=>{const l=s.lines[d.id]||blank(),f=finalText(l,d.text);
  return {id:d.id,start:d.start,end:d.end,avail:d.avail,original:d.text,final:f,text:f,status:status(l,d.text),mark:l.mark||null,
   edited:!!f&&f!==d.text.trim(),deleted:!!l.deleted||!f,seconds:sec(l.ms),visits:l.visits};});
 const added=s.added.filter(a=>a.text.trim()).sort((x,y)=>x.at-y.at).map(a=>({id:a.id,at:a.at,text:a.text.trim(),seconds:sec(a.ms),visits:a.visits}));
 const c={lines:lines.length,marked:0,correct:0,minor_error:0,wrong:0,unmarked:0,kept_unchanged:0,edited:0,deleted:0,pending:0,added:added.length};
 for(const l of lines){if(l.mark){c.marked++;c[l.mark]++;}else c.unmarked++;if(l.deleted)c.deleted++;else if(l.edited)c.edited++;else c.kept_unchanged++;if(l.status==='pending')c.pending++;}
 return {schema:'gapcaster.pilot_log/1',page:meta.page,participant:(s.participant||'').trim(),round:s.round,clip_id:meta.clip_id,run:meta.run,
  mode:'edit_draft',ui:meta.ui,window:meta.window,started_at:iso(s.started),finished_at:iso(s.finished),exported_at:iso(now),auto_started:!!s.auto,
  active_seconds:sec(activeMs(s,now)),wall_seconds:s.started?sec((s.finished||now)-s.started):0,
  pauses:s.pauses.map(p=>({from:iso(p[0]),to:iso(p[1]),kind:p[2]||'pause'})),mark_labels:meta.mark_labels,counts:c,lines,added};}
return {MARKS,fresh,blank,line,item,phase,start,pause,gap,resume,tick,finish,activeMs,accrue,visit,touchStart,addLine,removeAdded,
 finalText,status,unfixed,worth,parseTime,lengthOf,VIDEO_USE,videoUse,store,buildLog};
})();
/*PILOT-LOGIC-END*/"""

# Page wiring: reads the cards, keeps state in localStorage, downloads pilot_log.json. No network.
PILOT_DOM = r"""
(()=>{
const T=JSON.parse(document.getElementById('pilot-text').textContent),B=document.body.dataset;
const $=(q,r)=>(r||document).querySelector(q),$$=(q,r)=>[...(r||document).querySelectorAll(q)];
const tf=(m,o)=>m.replace(/\{(\w+)\}/g,(_,k)=>o[k]),join=(...a)=>a.filter(Boolean).join(B.ui==='en'?' ':'');
const fmt=ms=>{const t=Math.floor(ms/1000),h=Math.floor(t/3600),m=Math.floor(t/60)%60,x=String(t%60).padStart(2,'0');return h?h+':'+String(m).padStart(2,'0')+':'+x:m+':'+x;};
const fmtT=v=>{const d=Math.round(v*10),m=Math.floor(d/600),r=(d%600)/10;return m+':'+(r<10?'0':'')+r.toFixed(1);};
const secs=v=>String(Math.round(v*10)/10);
const KEY='gapcaster-pilot:'+B.run+':'+B.clip+':'+B.window,lo=+B.lo,hi=+B.hi;
const meta={page:B.page,clip_id:B.clip,run:B.run,ui:B.ui,window:B.window?B.window.split('-').map(Number):null,mark_labels:T.marks};
const drafts=$$('.card[data-kind=draft]').map(el=>({id:el.dataset.id,start:+el.dataset.start,end:+el.dataset.end,avail:+el.dataset.avail,text:el.dataset.orig}));
const bar=$('.pbar'),media=$('.media'),vids=$$('video');
const TAB=Date.now().toString(36)+'-'+Math.random().toString(36).slice(2,8);
let LS=null;try{LS=window.localStorage;}catch(e){}
const S=Pilot.store(LS,KEY,TAB),loaded=S.load()&&!!S.s.started;
let s=S.s,active=null,last=Date.now(),ticks=0,sayT=0,warned=false,resetting=false,greet='';
let vid=$('#v-ad')||$('#v-orig'),segVid=null,stopAt=null,segA=0,segBtn=null,segY=null;
if(!s.started&&!s.participant){try{const h=new URLSearchParams(location.hash.slice(1));if(h.get('p'))s.participant=h.get('p').trim().slice(0,20);if(h.get('r')==='1'||h.get('r')==='2')s.round=+h.get('r');}catch(e){}}
if(s.round==null&&B.round)s.round=+B.round;
const own=()=>S.own();
const say=m=>{greet='';const l=$('#live');l.textContent='';clearTimeout(sayT);sayT=setTimeout(()=>{l.textContent=m},60);};
// Another tab of this trial: said only when one is really open, because it answers on the BroadcastChannel or
// writes the stored state (storage event). A stored owner id alone proves nothing (see Pilot.store).
const other=()=>{if(warned||resetting)return;warned=true;say(join(greet,T.other_tab));};
const peek=el=>el.dataset.kind==='draft'?(s.lines[el.dataset.id]||Pilot.blank()):s.added.find(x=>x.id===el.dataset.id);
const item=el=>el.dataset.kind==='draft'?Pilot.line(s,el.dataset.id):s.added.find(x=>x.id===el.dataset.id);
const cardOf=id=>$('.card[data-id="'+id+'"]');
const vname=v=>{const c=v&&$('#cap-'+v.id);return c?c.textContent:'';};
function paintCard(el){const l=peek(el);if(!l)return;const ta=$('textarea',el),b=el.dataset.budget,c=(el.dataset.unit||B.tunit)==='chars',n=Pilot.lengthOf(ta.value,c?'chars':'words');
 $('.lt',el).textContent=fmt(l.ms);$('.count',el).textContent=b?tf(c?T.len_budget_c:T.len_budget,{n:n,max:b}):tf(c?T.len_c:T.len,{n:n});
 if(el.dataset.kind!=='draft')return;const gone=l.deleted||!ta.value.trim();
 el.classList.toggle('deleted',gone);$('.dtag',el).hidden=!gone;$('[data-act=del]',el).setAttribute('aria-pressed',l.deleted?'true':'false');
 $('.whint',el).hidden=!Pilot.unfixed(l,el.dataset.orig);}
function paintBar(){const ph=Pilot.phase(s);$('#clock').textContent=fmt(Pilot.activeMs(s,Date.now()));$('#phase').textContent=T.phase[ph];
 $('#btn-clock').textContent=ph==='idle'?T.btn_start:ph==='running'?T.btn_pause:T.btn_resume;let m=0,e=0,d=0;
 for(const x of drafts){const l=s.lines[x.id]||{},f=Pilot.finalText(l,x.text);if(l.mark)m++;if(l.deleted||!f)d++;else if(f!==x.text.trim())e++;}
 $('#progress').textContent=tf(T.progress,{m:m,n:drafts.length,e:e,d:d,a:s.added.filter(a=>a.text.trim()).length});}
function mount(a){const el=$('#tpl-added').content.firstElementChild.cloneNode(true),n=a.id.slice(3),ta=$('textarea',el),c=$('.count',el),h=$('h3',el);
 el.dataset.id=a.id;el.dataset.n=n;el.dataset.start=a.at;el.dataset.end=a.at+3;h.id='h-'+a.id;el.setAttribute('aria-labelledby',h.id);
 $('.hname',h).textContent=tf(T.added_h,{i:n});$('.ht',h).textContent=fmtT(a.at);$$('.sr',el).forEach(x=>{x.textContent=tf(T.ctx_added,{i:n})});
 ta.id='t-'+a.id;$('label',el).htmlFor=ta.id;ta.value=a.text;ta.lang=B.tlang;c.id='c-'+a.id;ta.setAttribute('aria-describedby',c.id);
 const box=$('#cards'),after=[...box.children].find(x=>+x.dataset.start>a.at);box.insertBefore(el,after||null);paintCard(el);return el;}
function syncAdded(){const ids=new Set(s.added.map(a=>a.id));
 for(const el of $$('.card[data-kind=added]'))if(!ids.has(el.dataset.id)){if(active===el.dataset.id)active=null;el.remove();}
 for(const a of s.added){const el=cardOf(a.id);if(!el){mount(a);continue;}const ta=$('textarea',el);if(ta.value!==a.text)ta.value=a.text;paintCard(el);}}
// Paint everything from s: on load, and when another tab's saved state is adopted.
function renderAll(){for(const el of $$('.card[data-kind=draft]')){const l=s.lines[el.dataset.id],ta=$('textarea',el),v=l&&l.text!=null?l.text:el.dataset.orig;
  if(ta.value!==v)ta.value=v;for(const r of $$('.marks input',el))r.checked=!!l&&r.value===l.mark;paintCard(el);}
 syncAdded();const pc=$('#pcode');if(pc.value!==(s.participant||''))pc.value=s.participant||'';$('#pround').value=s.round?String(s.round):'';paintBar();}
// after a reset nothing may write again: visibilitychange/blur/pagehide fire while the page unloads
function save(){if(resetting||!own())return;S.write(Date.now());if(s!==S.s){s=S.s;renderAll();}}
function claim(quiet){if(resetting)return {};const r=S.claim(Date.now(),Pilot.worth);if(r.took)last=Date.now();if(s!==S.s){s=S.s;renderAll();}
 if(!quiet&&r.changed==='reset')say(T.reset_elsewhere);return r;}
function flush(){const now=Date.now();if(own()&&active&&document.hasFocus()&&document.visibilityState==='visible')Pilot.accrue(s,active,Math.min(now-last,2000));last=now;}
function setActive(el){const id=el?el.dataset.id:null;if(id===active)return;flush();active=id;Pilot.visit(s,id);}
function touch(){if(Pilot.phase(s)==='running')return '';flush();const ph=Pilot.touchStart(s,Date.now(),active);last=Date.now();paintBar();
 return ph==='idle'?T.auto_started:ph==='paused'?T.resumed:T.reopened;}
// Videos: the buttons use the video last used (Pilot.videoUse: played, seeked, clicked or a key pressed in its
// controls; tabbing past it does not count); one player at a time.
for(const v of vids){for(const t of Pilot.VIDEO_USE)v.addEventListener(t,e=>{if(Pilot.videoUse(e))vid=v;});
 v.addEventListener('timeupdate',()=>{if(v===segVid&&stopAt!=null&&v.currentTime>=stopAt){stopAt=null;v.pause();segBack();}});
 v.addEventListener('seeked',()=>{if(v===segVid&&stopAt!=null&&(v.currentTime<segA-0.5||v.currentTime>stopAt))stopAt=null;});}
document.addEventListener('play',e=>{const m=e.target;for(const o of $$('video,audio'))if(o!==m&&!o.paused)o.pause();if(m!==segVid)stopAt=null;},true);
// On a narrow screen the videos sit above the lines: bring the one that plays into view, and come back after.
function show(v){segY=null;if(!media)return;const r=v.getBoundingClientRect();
 if(getComputedStyle(media).position==='sticky'){const m=media.getBoundingClientRect();if(r.top<m.top||r.bottom>m.bottom)media.scrollTop+=r.top-m.top-8;return;}
 if(r.top<bar.getBoundingClientRect().bottom||r.bottom>innerHeight){v.scrollIntoView({block:'nearest'});segY=scrollY;}}
function segBack(){const y=segY;segY=null;if(y!=null&&Math.abs(scrollY-y)<4&&segBtn&&segBtn.isConnected)segBtn.scrollIntoView({block:'center'});}
// --bar: the sticky bar's real height (it wraps on narrow screens and grows with a two-line message), for
// scroll-padding-top and the sticky video column
const setBar=()=>{const h=Math.ceil(bar.getBoundingClientRect().height)+'px';if(document.documentElement.style.getPropertyValue('--bar')!==h)document.documentElement.style.setProperty('--bar',h);};
function seg(el,btn){const v=vid;if(!v){say(T.no_video);return;}setBar();const a=Math.max(0,+el.dataset.start-1.5);segVid=v;segA=a;segBtn=btn;stopAt=+el.dataset.end+1;
 if(v.readyState>=1)v.currentTime=a;else v.addEventListener('loadedmetadata',()=>{v.currentTime=a},{once:true});
 show(v);const p=v.play();if(p&&p.catch)p.catch(()=>say(T.play_failed));}
function echoTime(){const at=$('#add-at'),ec=$('#add-at-echo'),raw=at.value.trim();if(!raw){ec.textContent='';return;}const v=Pilot.parseTime(raw);
 ec.textContent=isNaN(v)?T.time_bad:join(tf(T.time_echo,{t:fmtT(v),s:secs(v)}),v>=lo&&v<=hi?'':tf(T.bad_time,{a:fmtT(lo),b:fmtT(hi),sa:secs(lo),sb:secs(hi)}));}
function download(name,data){const u=URL.createObjectURL(new Blob([data],{type:'application/json'})),a=document.createElement('a');
 a.href=u;a.download=name;a.hidden=true;document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(u);a.remove();},1000);}
const logText=()=>JSON.stringify(Pilot.buildLog(s,meta,drafts,Date.now()),null,1);
document.addEventListener('focusin',e=>{claim();setActive(e.target.closest('.card'));});
document.addEventListener('pointerdown',e=>{claim();setActive(e.target.closest('.card'));});
document.addEventListener('keydown',()=>{claim();},true);
addEventListener('focus',()=>{claim();});
document.addEventListener('change',e=>{const t=e.target;claim();
 if(t.matches('.marks input')){t.checked=true;const el=t.closest('.card'),l=item(el),pre=touch();l.mark=t.value;save();paintCard(el);paintBar();
  const hint=$('.whint',el).hidden?'':T.wrong_hint;if(pre||hint)say(join(pre,hint));}
 else if(t.id==='pround'){s.round=t.value?+t.value:null;save();}});
document.addEventListener('input',e=>{const t=e.target,v=t.value;claim();if(t.value!==v)t.value=v;
 if(t.matches('.card textarea')){const el=t.closest('.card'),l=item(el),pre=touch();if(l)l.text=t.value;save();paintCard(el);paintBar();if(pre)say(pre);}
 else if(t.id==='pcode'){s.participant=t.value;save();}
 else if(t.id==='add-at')echoTime();});
document.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;claim();const el=b.closest('.card'),act=b.dataset.act;
 if(act==='seg')return seg(el,b);
 if(act==='del'){const l=item(el),pre=touch();l.deleted=!l.deleted;save();paintCard(el);paintBar();say(join(pre,tf(l.deleted?T.deleted:T.undeleted,{i:el.dataset.n})));return;}
 if(act==='restore'){const l=item(el),pre=touch();l.text=null;$('textarea',el).value=el.dataset.orig;save();paintCard(el);paintBar();say(join(pre,T.restored));return;}
 if(act==='remove'){const id=el.dataset.id,n=el.dataset.n,pre=touch(),next=el.nextElementSibling;flush();if(active===id)active=null;
  Pilot.removeAdded(s,id);el.remove();save();paintBar();(next||$('#add-at')).focus();say(join(pre,tf(T.removed,{i:n})));return;}
 if(b.id==='btn-clock'){const ph=Pilot.phase(s);flush();if(ph==='running'){Pilot.pause(s,Date.now());say(T.paused);}
  else{Pilot.start(s,Date.now(),false);say(ph==='idle'?T.started:ph==='paused'?T.resumed:T.reopened);}last=Date.now();save();paintBar();return;}
 if(b.id==='add-now'){if(!vid){say(T.no_video);return;}const v=Math.round(vid.currentTime*10)/10;$('#add-at').value=fmtT(v);echoTime();
  say(tf(T.filled,{v:vname(vid),t:fmtT(v),s:secs(v)}));return;}
 if(b.id==='add-go'){const at=$('#add-at'),tx=$('#add-text'),err=$('#add-err'),v=Pilot.parseTime(at.value);
  at.removeAttribute('aria-invalid');tx.removeAttribute('aria-invalid');
  const bad=isNaN(v)?T.time_bad:v>=lo&&v<=hi?'':tf(T.bad_time,{a:fmtT(lo),b:fmtT(hi),sa:secs(lo),sb:secs(hi)});
  if(bad){err.textContent=bad;at.setAttribute('aria-invalid','true');at.focus();say(bad);return;}
  if(!tx.value.trim()){err.textContent=T.empty_text;tx.setAttribute('aria-invalid','true');tx.focus();say(err.textContent);return;}
  err.textContent='';const pre=touch(),a=Pilot.addLine(s,v,tx.value.trim());tx.value='';at.value='';echoTime();const nc=mount(a);save();paintBar();
  $('textarea',nc).focus();say(join(pre,tf(T.added,{i:nc.dataset.n,t:fmtT(a.at),s:secs(a.at)})));return;}
 if(b.id==='btn-export'){flush();const pc=$('#pcode'),pr=$('#pround');s.participant=pc.value.trim();pc.removeAttribute('aria-invalid');pr.removeAttribute('aria-invalid');
  if(!s.participant){pc.setAttribute('aria-invalid','true');pc.focus();say(T.need_code);return;}
  if(!s.round){pr.setAttribute('aria-invalid','true');pr.focus();say(T.need_round);return;}
  const un=drafts.filter(d=>!(s.lines[d.id]||{}).mark).length,uf=drafts.filter(d=>Pilot.unfixed(s.lines[d.id]||Pilot.blank(),d.text)).length;
  if((un||uf)&&!confirm(join(un?tf(T.confirm_unmarked,{n:un}):'',uf?tf(T.confirm_unfixed,{n:uf}):'',T.confirm_go)))return;
  Pilot.finish(s,Date.now());save();const txt=logText();download('pilot_log.json',txt);$('#fallback').value=txt;paintBar();say(T.exported);return;}
 if(b.id==='btn-reset'){if(!confirm(T.reset_confirm))return;resetting=true;try{if(LS)LS.removeItem(KEY);}catch(e){}
  // drop #p=..&r=.. so the next participant does not inherit this one's code and round
  const u=location.href.split('#')[0];try{history.replaceState(null,'',u);}catch(e){}location.replace(u);}});
$('#fb').addEventListener('toggle',()=>{if($('#fb').open){flush();$('#fallback').value=logText();}});
$('#add-at').addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();$('#add-go').click();}});
document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')claim();else{flush();save();}});
addEventListener('blur',()=>{flush();save();});
addEventListener('pagehide',()=>{if(resetting)return;flush();S.close(Date.now(),Pilot.worth);});
addEventListener('pageshow',e=>{if(e.persisted){claim();ping();}});
addEventListener('storage',e=>{if(resetting||(e.key!==KEY&&e.key!==null))return;const r=S.sync();if(!r)return;s=S.s;renderAll();
 if(r==='reset'){say(T.reset_elsewhere);return;}
 if(s.closed)claim();else other();});
// Tabs of this trial in this browser say hello on load and answer each other (nothing leaves the browser).
let bc=null;try{bc=new BroadcastChannel(KEY);bc.onmessage=e=>{const d=e.data||{};if(resetting||!d.tab||d.tab===TAB)return;
 if(d.k==='hi')bc.postMessage({k:'here',tab:TAB});if(d.k==='hi'||d.k==='here')other();};}catch(e){bc=null;}
const ping=()=>{try{if(bc)bc.postMessage({k:'hi',tab:TAB});}catch(e){}};
setInterval(()=>{const now=Date.now();if(own()){Pilot.tick(s,now);flush();}paintBar();setBar();
 if(active){const el=cardOf(active),l=el&&peek(el);if(l)$('.lt',el).textContent=fmt(l.ms);}if(own()&&++ticks%5===0)save();},1000);
setBar();if(window.ResizeObserver)new ResizeObserver(setBar).observe(bar);addEventListener('resize',setBar);
if(document.visibilityState==='visible'||!s.owner||s.closed)claim(true);
renderAll();
// the load message stays joinable until something else is said, so an answer from another tab adds to it
if(loaded){say(T.loaded);greet=T.loaded;}ping();
})();
"""


def parse_window(window):
    """'12-41.5' or (12, 41.5) -> (12.0, 41.5); None -> None."""
    if window in (None, ""):
        return None
    a, b = (window.split("-", 1) if isinstance(window, str) else window)
    a, b = float(a), float(b)
    if not 0 <= a < b:
        raise ValueError(f"window must be START-END seconds with START < END, got {window!r}")
    return a, b


def _fmt_t(t):
    """71.35 -> '1:11.4' (minutes:seconds, one decimal)."""
    m, r = divmod(round(max(0.0, float(t)) * 10), 600)
    return f"{m}:{r / 10:04.1f}"


def _num(x):
    """Compact number for data attributes, millisecond precision: 45.55 -> '45.55', 3600.0 -> '3600'."""
    return f"{float(x):.3f}".rstrip("0").rstrip(".")


def _text_lang(lang):
    return "zh-Hant-TW" if str(lang).lower().startswith("zh") else (lang or "en")


# The trial's clip A has English dialogue: its official Traditional Chinese subtitles go on the review page's videos,
# as on the trial site's from-scratch page, so both halves of a describer's task have the same aids.
SUBS_NAME = "clip.zh-TW.vtt"
SUBS_TRACK = f'<track kind=subtitles srclang="zh-Hant" label="繁體中文字幕" default src="{SUBS_NAME}">'


def _copy_subs(run, subs):
    """Check that subs is a WebVTT file and copy it next to the page as clip.zh-TW.vtt (times from the clip's start)."""
    src = Path(subs)
    if not src.is_file():
        raise ValueError(f"subtitle file not found: {src.name}")
    if src.suffix.lower() != ".vtt" or not src.read_bytes()[:16].decode("utf-8-sig", "replace").startswith("WEBVTT"):
        raise ValueError(f"{src.name}: subtitles must be a WebVTT file (.vtt starting with WEBVTT); convert .srt first")
    dst = run / SUBS_NAME
    if not (dst.exists() and dst.resolve() == src.resolve()):
        shutil.copyfile(src, dst)


def build_pilot(run_dir, ui="zh-TW", clip_id=None, round_no=None, window=None, subs=None):
    """Write review_pilot.html, the describer-trial page, next to the run's media and return its path.

    subs: a WebVTT file timed from the start of the run's clip; it is copied next to the page as clip.zh-TW.vtt and added
    to each video as a default Traditional Chinese subtitle track."""
    if ui not in PILOT_UI:
        raise ValueError(f"ui must be one of {', '.join(PILOT_UI)}")
    if round_no not in (None, 1, 2):
        raise ValueError("round must be 1 or 2")
    T, esc = PILOT_UI[ui], html.escape
    run = Path(run_dir)
    if subs:
        if not any((run / f).exists() for f in ("clip.mp4", "clip_with_ad.mp4")):
            raise ValueError("--subs needs a video next to the page (clip.mp4 or clip_with_ad.mp4)")
        _copy_subs(run, subs)
    track = SUBS_TRACK if subs else ""
    doc = json.loads((run / "script.json").read_text())
    total = float(doc["metrics"]["clip_seconds"])
    win = parse_window(window)
    lo, hi = win if win else (0.0, total)
    index = {r["id"]: i + 1 for i, r in enumerate(doc["lines"])}
    lines = [r for r in doc["lines"] if not win or lo <= r["start"] < hi]
    shots = {s["id"]: s for s in doc["shots"]}
    tlang = _text_lang(doc.get("settings", {}).get("lang", "en"))
    tunit = "chars" if tlang.startswith("zh") else "words"
    clip = str(clip_id or Path(doc["source"]["file"]).stem)
    src = doc["source"]
    sub = T["sub"].format(file=src["file"], a=f'{src["start"]:.0f}', b=f'{src["end"]:.0f}', n=len(lines))
    # noindex: the trial hosts these pages on its public site, and they are not meant to be found by search
    out = [f'<!doctype html><html lang="{T["html_lang"]}"><meta charset=utf-8>'
           f'<meta name=viewport content="width=device-width,initial-scale=1"><meta name=robots content="noindex, nofollow">'
           f'<title>{esc(T["title"])}</title><style>{PCSS}</style>',
           f'<body data-run="{_run_id(doc)}" data-clip="{esc(clip)}" data-round="{round_no or ""}" '
           f'data-window="{f"{_num(lo)}-{_num(hi)}" if win else ""}" data-lo="{_num(lo)}" data-hi="{_num(hi)}" '
           f'data-ui="{ui}" data-page="{PILOT_PAGE}" data-tlang="{tlang}" data-tunit="{tunit}">',
           f'<a class=skip href="#lines">{esc(T["skip"])}</a><div class=wrap>',
           f'<header><h1>{esc(T["h1"])}</h1><p class=sub>{esc(sub)}</p></header>',
           f'<div class=pbar role=region aria-label="{esc(T["bar"])}"><p><span>{esc(T["clock"])}</span> <b id=clock role=timer>0:00</b> '
           f'<span id=phase>{esc(T["phase"]["idle"])}</span></p><button type=button id=btn-clock class=primary>{esc(T["btn_start"])}</button>'
           f'<p id=progress></p><p id=live role=status aria-live=polite></p></div><main>']
    out.append(f'<section aria-labelledby=h-how><h2 id=h-how>{esc(T["how_h"])}</h2><ol>'
               + "".join(f"<li>{esc(x)}</li>" for x in T["how"]) + f'</ol><h3>{esc(T["marks_h"])}</h3><dl>'
               + "".join(f"<dt>{esc(a)}</dt><dd>{esc(b)}</dd>" for a, b in T["marks_def"])
               + f'</dl><p>{esc(T["marks_rules"])}</p><p>{esc(T["kbd"])}</p><p>{esc(T["timing"])}</p><p>{esc(T["privacy"])}</p></section>')
    win_note = f'<p>{esc(T["window"].format(a=_fmt_t(lo), b=_fmt_t(hi)))}</p>' if win else ""
    out.append(f'<section aria-labelledby=h-you><h2 id=h-you>{esc(T["you_h"])}</h2>'
               f'<div class=field><label for=pcode>{esc(T["pcode"])}</label><input id=pcode autocomplete=off spellcheck=false maxlength=20 '
               f'aria-describedby=pcode-hint><p id=pcode-hint class=hint>{esc(T["pcode_hint"])}</p></div>'
               f'<div class=field><label for=pround>{esc(T["round"])}</label><select id=pround autocomplete=off><option value="">{esc(T["round_pick"])}</option>'
               + "".join(f'<option value={n}>{esc(T["round_n"].format(n=n))}</option>' for n in (1, 2))
               + f'</select></div><p>{esc(T["clip"])}<b>{esc(clip)}</b></p>{win_note}</section>')
    vids = []
    poster = ' poster="poster.jpg"' if (run / "poster.jpg").exists() else ""
    for vid, f, cap in (("v-orig", "clip.mp4", T["v_orig"]), ("v-ad", "clip_with_ad.mp4", T["v_ad"])):
        if (run / f).exists():
            vids.append(f'<figure><figcaption id=cap-{vid}>{esc(cap)}</figcaption><video id={vid} controls preload=none playsinline'
                        f'{poster} src="{f}" aria-labelledby=cap-{vid}>{track}</video></figure>')
    if vids:    # with both videos, the buttons follow the one last used (PILOT_DOM)
        media = ("".join(vids) + (f'<p class=hint>{esc(T["subs_hint"])}</p>' if track else "")
                 + f'<p class=hint>{esc(T["v_hint"])}</p>' + (f'<p class=hint>{esc(T["v_hint2"])}</p>' if len(vids) > 1 else ""))
    else:
        media = f'<p>{esc(T["v_none"])}</p>'
    out.append(f'<div class=work><section class=media aria-labelledby=h-video><h2 id=h-video>{esc(T["video_h"])}</h2>{media}</section><div>')
    out.append(f'<section id=lines aria-labelledby=h-lines tabindex=-1><h2 id=h-lines>{esc(T["lines_h"].format(n=len(lines)))}</h2><div class=cards id=cards>')
    for r in lines:
        rid, i = esc(r["id"]), index[r["id"]]
        ctx = esc(T["ctx"].format(i=i))
        sh = shots.get(r["shots"][0]) if r.get("shots") else None
        img = _img64(run / sh["frames"][0]) if sh and sh.get("frames") else ""
        img = f'<img alt="" src="{img}">' if img else ""
        end = r.get("window_end") or r["start"] + r["avail"]
        avail = f'{r["avail"]:.1f}'
        voiced = bool(r.get("audio"))
        if voiced:
            meta = T["meta"].format(avail=avail, dur=f'{(r.get("duration") or 0):.1f}')
        elif r.get("status") == "style":       # held by the style gate: never voiced
            meta = T["meta_style"].format(avail=avail)
        else:                                   # voiced, but longer than its silence at every speed
            meta = T["meta_unplaced"].format(avail=avail)
        # approve.py voices an unvoiced line only when its text was edited
        uhint = "" if voiced else f'<p class=uhint id="u-{rid}">{esc(T["unvoiced_hint"])}</p>'
        unit = "chars" if r.get("budget_unit") == "chars" or tunit == "chars" else "words"
        audio = (f'<audio controls preload=none src="{esc(r["audio"])}" aria-label="{esc(T["audio"].format(i=i))}"></audio>'
                 if voiced else "")
        radios = "".join(f'<label><input type=radio name="m-{rid}" value={k}> {esc(T["marks"][k])}</label>' for k in MARKS)
        out.append(
            f'<section class=card data-kind=draft data-id="{rid}" data-n="{i}" data-start="{_num(r["start"])}" data-end="{_num(end)}" '
            f'data-avail="{_num(r["avail"])}" data-budget="{r.get("budget_words") or ""}" data-unit="{unit}" data-orig="{esc(r["text"])}" '
            f'tabindex=-1 aria-labelledby="h-{rid}">'
            f'<h3 id="h-{rid}">{esc(T["line_h"].format(i=i))}　<span class=ht>{_fmt_t(r["start"])}</span><span class=dtag hidden>{esc(T["deleted_tag"])}</span></h3>'
            f'<div class=cols><div class=thumb>{img}</div><div>'
            f'<p class=meta>{esc(meta)} · {esc(T["line_time"])} <span class=lt>0:00</span></p>'
            f'<p class=orig><span class=k>{esc(T["draft"])}</span><span lang="{tlang}">{esc(r["text"])}</span></p>{audio}{uhint}'
            f'<div class=acts><button type=button data-act=seg>{esc(T["seg"])}<span class=sr>{ctx}</span></button></div>'
            f'<fieldset class=marks><legend>{esc(T["legend"].format(i=i))}</legend>{radios}</fieldset>'
            f'<p class=whint hidden>{esc(T["wrong_hint"])}</p>'
            f'<label for="t-{rid}">{esc(T["text"])}<span class=sr>{ctx}</span></label>'
            f'<textarea id="t-{rid}" lang="{tlang}" rows=3 autocomplete=off aria-describedby="c-{rid}{"" if voiced else f" u-{rid}"}">{esc(r["text"])}</textarea>'
            f'<p class=count id="c-{rid}"></p><div class=acts><button type=button data-act=restore>{esc(T["restore"])}<span class=sr>{ctx}</span></button>'
            f'<button type=button data-act=del aria-pressed=false>{esc(T["del"])}<span class=sr>{ctx}</span></button></div></div></div></section>')
    out.append('</div></section>')
    add_intro = T["add_intro_win"].format(a=_fmt_t(lo), b=_fmt_t(hi)) if win else T["add_intro"]
    # a text field: it takes m:ss(.s) like every time shown on the page, or plain seconds, and echoes what it read
    out.append(f'<section aria-labelledby=h-add><h2 id=h-add>{esc(T["add_h"])}</h2><p>{esc(add_intro)}</p>'
               f'<div class=field><label for=add-at>{esc(T["add_at"])}</label><input id=add-at type=text autocomplete=off spellcheck=false '
               f'aria-describedby="add-at-hint add-at-echo add-err"><p id=add-at-hint class=hint>{esc(T["add_at_hint"].format(a=_fmt_t(lo), b=_fmt_t(hi)))}</p>'
               f'<p id=add-at-echo class=hint></p></div>'
               f'<div class=acts><button type=button id=add-now>{esc(T["add_now"])}</button></div>'
               f'<div class=field><label for=add-text>{esc(T["add_text"])}</label><textarea id=add-text lang="{tlang}" rows=2 autocomplete=off></textarea></div>'
               f'<p id=add-err class=hint></p><div class=acts><button type=button id=add-go>{esc(T["add_go"])}</button></div></section>')
    out.append('</div></div>')
    out.append(f'<section class=done aria-labelledby=h-done><h2 id=h-done>{esc(T["done_h"])}</h2><p>{esc(T["done_intro"])}</p>'
               f'<div class=acts><button type=button id=btn-export class=primary>{esc(T["export"])}</button></div>'
               f'<details id=fb><summary>{esc(T["fb_sum"])}</summary><label for=fallback>{esc(T["fb_label"])}</label>'
               f'<textarea id=fallback rows=8 readonly></textarea></details>'
               f'<h3>{esc(T["reset_h"])}</h3><p>{esc(T["reset_intro"])}</p><div class=acts><button type=button id=btn-reset>{esc(T["reset"])}</button></div></section>')
    out.append(f'</main></div><template id=tpl-added><section class="card added" data-kind=added tabindex=-1>'
               f'<h3><span class=hname></span>　<span class=ht></span></h3>'
               f'<p class=meta>{esc(T["line_time"])} <span class=lt>0:00</span></p>'
               f'<div class=acts><button type=button data-act=seg>{esc(T["seg"])}<span class=sr></span></button></div>'
               f'<label>{esc(T["added_text"])}<span class=sr></span></label><textarea rows=2 autocomplete=off></textarea><p class=count></p>'
               f'<div class=acts><button type=button data-act=remove>{esc(T["remove"])}<span class=sr></span></button></div></section></template>')
    text_json = json.dumps(T, ensure_ascii=False).replace("</", "<\\/")
    out.append(f'<script type=application/json id=pilot-text>{text_json}</script><script>{PILOT_LOGIC}{PILOT_DOM}</script>')
    p = run / "review_pilot.html"
    p.write_text("\n".join(out))
    return str(p)


def check_pilot_log(log):
    """Problems found in a pilot_log.json (an empty list means it is well formed)."""
    probs = [] if log.get("schema") == PILOT_SCHEMA else [f"schema is {log.get('schema')!r}, expected {PILOT_SCHEMA!r}"]
    probs += [f"missing field {k}" for k in PILOT_TOP if k not in log]
    lines, added = log.get("lines") or [], log.get("added") or []
    for ln in lines:
        lid = ln.get("id")
        probs += [f"{lid}: missing {k}" for k in PILOT_LINE if k not in ln]
        if ln.get("status") not in STATUSES:
            probs.append(f"{lid}: status {ln.get('status')!r}")
        if ln.get("mark") not in (None, *MARKS):
            probs.append(f"{lid}: mark {ln.get('mark')!r}")
        if ln.get("text") != ln.get("final"):
            probs.append(f"{lid}: text and final differ")
        if not isinstance(ln.get("seconds"), (int, float)) or ln["seconds"] < 0:
            probs.append(f"{lid}: seconds {ln.get('seconds')!r}")
    for a in added:
        probs += [f"{a.get('id')}: missing {k}" for k in PILOT_ADDED if k not in a]
        if not str(a.get("text", "")).strip():
            probs.append(f"{a.get('id')}: empty added line")
    c = log.get("counts") or {}
    if c.get("lines") != len(lines) or c.get("added") != len(added):
        probs.append("counts do not match lines/added")
    return probs
