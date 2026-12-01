"""Describer-trial page (gapcaster review RUN --pilot): builds offline, is labelled and keyboard
operable, keeps the default review page as it was, and its pilot_log.json works with `export`."""
import json
import re
import shutil
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

import pytest

from gapcaster import review

SAMPLE = Path(__file__).resolve().parent.parent / "samples" / "tears-of-steel-0-82"     # 0-82.08 s, 9 draft lines
NODE = shutil.which("node")
needs_node = pytest.mark.skipif(not NODE, reason="node not installed")


@pytest.fixture
def run(tmp_path):
    r = tmp_path / "run"
    shutil.copytree(SAMPLE, r, ignore=shutil.ignore_patterns("*.mp4", "*.wav"))
    (r / "clip_with_ad.mp4").write_bytes(b"")          # the page only links to it
    return r


class Page(HTMLParser):
    """Just enough structure for the accessibility checks below."""

    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.controls, self.label_for, self.buttons, self.headings = [], set(), [], []
        self.media, self.fieldsets, self.ids, self.urls = [], [], [], []
        self.lang, self._label, self._tpl, self._button, self._heading, self._fs = None, 0, 0, None, None, None
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a and not self._tpl:
            self.ids.append(a["id"])
        self.urls += [a[k] for k in ("src", "href") if a.get(k)]
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "template":
            self._tpl += 1
        elif tag == "label":
            self._label += 1
            if a.get("for"):
                self.label_for.add(a["for"])
        elif tag in ("input", "select", "textarea") and not self._tpl:
            self.controls.append((tag, a, self._label > 0))
        elif tag == "button":
            self._button = [a, ""]
        elif tag in ("h1", "h2", "h3"):
            self._heading = [tag, ""]
        elif tag in ("audio", "video"):
            self.media.append((tag, a))
        elif tag == "fieldset":
            self._fs = {"legend": False}
            self.fieldsets.append(self._fs)
        elif tag == "legend" and self._fs is not None:
            self._fs["legend"] = True

    def handle_endtag(self, tag):
        if tag == "template":
            self._tpl -= 1
        elif tag == "label":
            self._label -= 1
        elif tag == "button" and self._button:
            self.buttons.append((self._button[0], self._button[1].strip()))
            self._button = None
        elif tag in ("h1", "h2", "h3") and self._heading:
            self.headings.append((self._heading[0], self._heading[1].strip()))
            self._heading = None

    def handle_data(self, d):
        for open_el in (self._button, self._heading):
            if open_el is not None:
                open_el[1] += d


def _script(page):
    return re.findall(r"<script>(.*?)</script>", page, re.S)[-1]


def _html(page):
    """The page without its scripts (the UI strings are also embedded there as JSON)."""
    return page.split("<script type=application/json", 1)[0]


# --- the default page is untouched -------------------------------------------------------------------

def test_default_page_is_unchanged_and_the_pilot_page_is_separate(run):
    default = Path(review.build(run))
    assert default.name == "review.html"
    before = default.read_bytes()
    assert Path(review.build(run, pilot=False)).read_bytes() == before
    page = before.decode()
    for s in ("Download approved.json", "data-act=approve", "data-act=edit", "data-act=reject", "id=dl-vtt", "<title>GapCaster review</title>"):
        assert s in page
    assert "pilot" not in page.lower() and "正確" not in page
    pilot = Path(review.build(run, pilot=True))
    assert pilot.name == "review_pilot.html" and default.read_bytes() == before


def test_trial_options_without_pilot_are_refused(run):
    with pytest.raises(ValueError, match="--pilot"):
        review.build(run, ui="zh-TW")
    with pytest.raises(ValueError, match="--pilot"):
        review.build(run, window="0-40")


# --- the trial page -------------------------------------------------------------------------------------

def test_pilot_page_has_the_trial_controls_in_traditional_chinese(run):
    page = Path(review.build(run, pilot=True, clip_id="A", round_no=1)).read_text()
    for s in ("口述影像草稿修改試用", "開始計時", "總計時", "本句用時", "參與者代號", "輪次", "正確", "小錯", ">錯<",
              "刪除這句", "還原成草稿", "新增一句", "填入影片目前的時間", "完成並下載 pilot_log.json",
              "清除這台電腦上的暫存", "螢幕報讀軟體", "播放這段影片"):
        assert s in page, s
    assert 'data-clip="A"' in page and 'data-round="1"' in page and 'data-ui="zh-TW"' in page
    for s in ("Approve", "Download approved", "Describer review", "Start timer"):
        assert s not in page, s
    assert page.count("<section class=card data-kind=draft") == 9 and page.count('type=radio name="m-AD001"') == 3
    assert review.PILOT_LOGIC in page                        # the logic the node tests run is the logic the page runs


def test_zh_tw_strings_use_traditional_characters_and_taiwan_terms():
    text = json.dumps(review.PILOT_UI["zh-TW"], ensure_ascii=False)
    simplified = "这时删录载开选频将关认设页为讯计"
    assert not [c for c in simplified if c in text]
    for term in ("視頻", "屏幕", "軟件", "文件", "保存", "默認", "鼠標", "質量", "信息", "用戶"):
        assert term not in text, term
    assert set(review.PILOT_UI["zh-TW"]) == set(review.PILOT_UI["en"])


def test_pilot_page_is_labelled_structured_and_keyboard_operable(run, tmp_path):
    text = Path(review.build(run, pilot=True)).read_text()
    p = Page(text)
    assert p.lang == "zh-Hant-TW"
    assert len(p.ids) == len(set(p.ids)), "duplicate ids"
    unlabelled = [(t, a) for t, a, wrapped in p.controls
                  if not wrapped and a.get("id") not in p.label_for and not a.get("aria-label")]
    assert not unlabelled
    assert all(t for _, t in p.buttons) and all(a.get("type") == "button" for a, _ in p.buttons)
    assert all(fs["legend"] for fs in p.fieldsets) and len(p.fieldsets) == 9
    levels = [h for h, _ in p.headings]
    assert levels.count("h1") == 1 and levels[0] == "h1"
    h2 = [t for h, t in p.headings if h == "h2"]
    for want in ("怎麼用", "你的資料", "影片", "草稿句子（9 句）", "新增一句", "完成"):
        assert want in h2, want
    assert sum(1 for h, t in p.headings if h == "h3" and re.match(r"第 \d+ 句", t)) == 9
    assert p.media and all("controls" in a and "autoplay" not in a and a.get("preload") == "none" for _, a in p.media)
    assert all(a.get("aria-label") or a.get("aria-labelledby") for _, a in p.media)
    assert 'role=status aria-live=polite' in text and "role=timer" in text and ":focus-visible{outline:3px" in text
    assert 'class=skip href="#lines"' in text and "<form" not in text and "tabindex=1" not in text
    # the added-line template gets its label and id from the script
    assert "$('label',el).htmlFor=ta.id" in text


def test_pilot_page_is_offline_and_sends_nothing(run, tmp_path):
    text = Path(review.build(run, pilot=True)).read_text()
    p = Page(text)
    assert not [u for u in p.urls if re.match(r"(https?:)?//", u)]
    assert "<script src" not in text and "<link" not in text and "@import" not in text
    js = _script(text)
    for s in ("fetch(", "XMLHttpRequest", "sendBeacon", "WebSocket", "EventSource", "import(", "http://", "https://"):
        assert s not in js, s
    assert str(tmp_path) not in text and str(Path.home()) not in text


def test_window_keeps_only_that_half_and_numbers_lines_as_in_the_full_draft(run):
    text = Path(review.build(run, pilot=True, window="40-60")).read_text()
    assert re.findall(r'data-kind=draft data-id="(AD\d+)"', text) == ["AD004", "AD005"]
    assert "第 4 句" in text and "第 5 句" in text and "第 1 句" not in text and "0:40.0–1:00.0" in text
    assert 'data-window="40-60"' in text and 'data-lo="40"' in text and 'data-hi="60"' in text
    # the add-a-line text and the time hint name this window, not "any time"
    body = _html(text)
    assert "可以在 0:40.0–1:00.0 之間任何時間點補一句" in body and "可以填 0:40.0 到 1:00.0" in body
    assert "片段裡任何時間點" not in body
    full = _html(Path(review.build(run, pilot=True)).read_text())
    assert "可以在片段裡任何時間點補一句" in full and "之間任何時間點" not in full
    with pytest.raises(ValueError):
        review.build(run, pilot=True, window="60-40")


def test_english_trial_page(run):
    text = Path(review.build(run, pilot=True, ui="en")).read_text()
    assert '<html lang="en">' in text and "Start timer" in text and "Minor error" in text and "開始計時" not in text
    with pytest.raises(ValueError):
        review.build(run, pilot=True, ui="fr")


def test_cli_review_pilot_flags(run, monkeypatch, capsys):
    from gapcaster import cli
    monkeypatch.setattr(sys, "argv", ["gapcaster", "review", str(run), "--pilot", "--ui", "zh-TW", "--clip-id", "B",
                                      "--round", "2", "--window", "0-50"])
    cli.main()
    out = Path(capsys.readouterr().out.strip())
    text = out.read_text()
    assert out.name == "review_pilot.html"
    assert 'data-clip="B"' in text and 'data-round="2"' in text and 'data-window="0-50"' in text
    monkeypatch.setattr(sys, "argv", ["gapcaster", "review", str(run), "--ui", "zh-TW"])
    with pytest.raises(SystemExit):
        cli.main()


# --- pilot_log.json: the page's own logic, run in node ---------------------------------------------------

HARNESS = r"""
const fs=require('fs'),vm=require('vm');
const ctx={};vm.createContext(ctx);vm.runInContext(fs.readFileSync(process.argv[2],'utf8')+'\nthis.Pilot=Pilot;',ctx);
const P=ctx.Pilot,T0=Date.UTC(2026,10,14,2,0,0),S=1000,out={};
const drafts=['A.','B.','C.','D.','E.','F.'].map((t,i)=>({id:'AD00'+(i+1),start:1+2*i,end:3+2*i,avail:2,text:t}));
const s=P.fresh();s.participant=' D01 ';s.round=1;
P.accrue(s,'AD001',5*S);                                   // before the start: not counted
P.start(s,T0,false);
P.line(s,'AD001').mark='correct';P.accrue(s,'AD001',30*S);
const l2=P.line(s,'AD002');l2.mark='minor_error';l2.text='  B, better. ';P.accrue(s,'AD002',60*S);
const l3=P.line(s,'AD003');l3.mark='wrong';l3.deleted=true;
P.line(s,'AD004').mark='wrong';                            // marked wrong but left as it was
P.line(s,'AD006').text='   ';                              // emptied
P.pause(s,T0+100*S);P.accrue(s,'AD001',50*S);              // paused: not counted
out.phasePaused=P.phase(s);
P.start(s,T0+160*S,false);
const a=P.addLine(s,12.34,'New line.');P.accrue(s,a.id,7*S);P.addLine(s,5,'   ');
P.finish(s,T0+400*S);
out.phaseFinished=P.phase(s);
P.start(s,T0+500*S,false);P.finish(s,T0+520*S);           // edited after finishing: reopened, finished again
out.log=P.buildLog(s,{page:'p',clip_id:'B',run:'r',ui:'zh-TW',window:[0,60],mark_labels:{correct:'正確',minor_error:'小錯',wrong:'錯'}},drafts,T0+530*S);
const g=P.fresh();P.start(g,T0,false);P.gap(g,T0+10*S,T0+70*S,'page_closed');out.gapActive=P.activeMs(g,T0+100*S);
const h=P.fresh();P.start(h,T0,true);P.pause(h,T0+10*S);P.finish(h,T0+50*S);out.pausedFinish=[P.activeMs(h,T0+99*S),P.phase(h),h.auto];
console.log(JSON.stringify(out));
"""


@pytest.fixture(scope="module")
def node_out(tmp_path_factory):
    if not NODE:
        pytest.skip("node not installed")
    d = tmp_path_factory.mktemp("node")
    (d / "logic.js").write_text(review.PILOT_LOGIC)
    (d / "harness.js").write_text(HARNESS)
    res = subprocess.run([NODE, str(d / "harness.js"), str(d / "logic.js")], capture_output=True, text=True, timeout=30)
    assert res.returncode == 0, res.stderr
    return json.loads(res.stdout)


@needs_node
def test_page_script_parses(run, tmp_path):
    js = tmp_path / "page.js"
    js.write_text(_script(Path(review.build(run, pilot=True)).read_text()))
    res = subprocess.run([NODE, "--check", str(js)], capture_output=True, text=True, timeout=30)
    assert res.returncode == 0, res.stderr


@needs_node
def test_pilot_log_schema_timers_and_statuses(node_out):
    log = node_out["log"]
    assert review.check_pilot_log(log) == []
    assert node_out["phasePaused"] == "paused" and node_out["phaseFinished"] == "finished"
    assert log["participant"] == "D01" and log["round"] == 1 and log["clip_id"] == "B" and log["mode"] == "edit_draft"
    assert log["started_at"] == "2026-11-14T02:00:00.000Z" and log["finished_at"] == "2026-11-14T02:08:40.000Z"
    assert log["active_seconds"] == 360 and log["wall_seconds"] == 520          # 400 - 60 paused, + 20 after reopening
    assert [p["kind"] for p in log["pauses"]] == ["pause", "after_finish"]
    by = {ln["id"]: ln for ln in log["lines"]}
    assert {k: v["status"] for k, v in by.items()} == {"AD001": "approved", "AD002": "edited", "AD003": "rejected",
                                                      "AD004": "pending", "AD005": "pending", "AD006": "rejected"}
    assert by["AD001"]["seconds"] == 30 and by["AD002"]["seconds"] == 60
    assert by["AD002"]["final"] == by["AD002"]["text"] == "B, better." and by["AD002"]["original"] == "B."
    assert by["AD002"]["mark"] == "minor_error" and by["AD005"]["mark"] is None
    assert by["AD006"]["deleted"] and not by["AD006"]["edited"]
    assert log["added"] == [{"id": "NEW1", "at": 12.3, "text": "New line.", "seconds": 7, "visits": 0}]
    assert log["counts"] == {"lines": 6, "marked": 4, "correct": 1, "minor_error": 1, "wrong": 2, "unmarked": 2,
                             "kept_unchanged": 3, "edited": 1, "deleted": 2, "pending": 2, "added": 1}
    assert node_out["gapActive"] == 40000                                   # closed-page gap excluded
    assert node_out["pausedFinish"] == [10000, "finished", True]


def test_check_pilot_log_reports_problems():
    bad = {"schema": "x", "lines": [{"id": "AD001", "status": "maybe", "mark": "fine", "text": "a", "final": "b", "seconds": -1}],
           "added": [{"id": "NEW1", "text": " "}], "counts": {"lines": 2}}
    probs = review.check_pilot_log(bad)
    for want in ("schema", "missing field participant", "status 'maybe'", "mark 'fine'", "text and final differ",
                 "seconds -1", "empty added line", "counts do not match"):
        assert any(want in p for p in probs), want


@needs_node
def test_pilot_log_works_as_approved_json_for_export(node_out, tmp_path, monkeypatch):
    import numpy as np
    import soundfile as sf
    from gapcaster import approve
    run = tmp_path / "mini"
    (run / "lines").mkdir(parents=True)
    lines = []
    for i, t in enumerate(["A.", "B.", "C.", "D.", "E.", "F."]):
        lid = f"AD00{i + 1}"
        sf.write(run / "lines" / f"{lid}.wav", np.zeros(2400, dtype=np.float32), 24000)
        lines.append({"id": lid, "start": 1 + 2 * i, "duration": 0.1, "avail": 2.0, "text": t,
                      "audio": f"lines/{lid}.wav", "speed": 1.0})
    (run / "script.json").write_text(json.dumps({"lines": lines, "metrics": {"clip_seconds": 14.0}, "settings": {}}))
    (run / "pilot_log.json").write_text(json.dumps(node_out["log"], ensure_ascii=False))

    class FakeTTS:
        sr = 24000

        def __init__(self, *a, **k):
            pass

        def synth(self, text, speed):
            return np.zeros(2400, dtype=np.float32), 0.1

    monkeypatch.setattr(approve, "TTS", FakeTTS)
    monkeypatch.setattr(approve.media, "mux_mix", lambda *a, **k: None)
    out = approve.apply(run, run / "pilot_log.json")
    report = {r["id"]: r for r in json.loads((run / "approved" / "report.json").read_text())}
    assert out["kept"] == 2
    assert report["AD001"]["kept"] and report["AD002"]["kept"] and report["AD002"]["status"] == "edited"
    assert not any(report[k]["kept"] for k in ("AD003", "AD004", "AD005", "AD006"))


# --- review-v2 fixes (11/12) ---------------------------------------------------------------------------
# Each test below covers one finding of the second review: timer gaps, the two videos, the time field, two
# tabs, reset, narrow screens, unvoiced lines, visits, 小錯, wording, and budgets counted in 字.

HARNESS2 = r"""
const fs=require('fs'),vm=require('vm');
const ctx={};vm.createContext(ctx);vm.runInContext(fs.readFileSync(process.argv[2],'utf8')+'\nthis.Pilot=Pilot;',ctx);
const P=ctx.Pilot,M=60000,S=1000,T0=Date.UTC(2026,10,18,2,0,0),out={};
const pz=s=>s.pauses.map(p=>[(p[0]-T0)/M,p[1]==null?null:(p[1]-T0)/M,p[2]]);
// reopened 20 min after a clean close while running: one page_closed gap, and the first ticks add nothing
{const s=P.fresh();P.start(s,T0,false);s.seen=T0+10*M;s.closed=true;const now=T0+30*M;
 P.resume(s,now);P.tick(s,now+S);P.tick(s,now+2*S);out.reopen={pauses:pz(s),active:P.activeMs(s,now+2*S),seen:s.seen-now,closed:s.closed};}
// no clean close (browser crash): 5 min counts as work, 30 min becomes one no_ticks gap
{const a=P.fresh();P.start(a,T0,false);a.seen=T0+10*M;P.resume(a,T0+15*M);
 const b=P.fresh();P.start(b,T0,false);b.seen=T0+10*M;P.resume(b,T0+40*M);P.tick(b,T0+40*M+S);
 out.crash={short:[P.activeMs(a,T0+15*M),a.pauses.length],long:[pz(b),P.activeMs(b,T0+40*M+S)]};}
// computer asleep with the page open: the tick finds a stale seen once
{const s=P.fresh();P.start(s,T0,false);P.tick(s,T0+5*M);P.tick(s,T0+25*M);P.tick(s,T0+25*M+S);out.sleep={pauses:pz(s),active:P.activeMs(s,T0+25*M+S)};}
// a span recorded twice (state saved by the earlier page) counts once; gap() clips to the last pause
{const s=P.fresh();P.start(s,T0,false);s.pauses.push([T0+10*M,T0+30*M,'page_closed'],[T0+10*M,T0+30*M+S,'no_ticks']);
 const g=P.fresh();P.start(g,T0,false);P.gap(g,T0+10*M,T0+30*M,'page_closed');const again=P.gap(g,T0+10*M,T0+31*M,'no_ticks'),dup=P.gap(g,T0+12*M,T0+30*M,'no_ticks');
 out.overlap={legacy:P.activeMs(s,T0+40*M),again,dup,pauses:pz(g),active:P.activeMs(g,T0+40*M)};}
// the time field
out.times=['1:20','1:20.5','80','80.5','80,5',' 0:05 ','１：２０','1:00:05','1分20秒','80秒','80s','.5','1:75','abc','','-3','1:2:3:4','1:20:',
 '1 : 20','1 分 20 秒','80 秒','80 s','1:20,5','８０，５','1 20','1,20','1，20','1\u300020','80,25','1,200','80 .5'].map(x=>[x,P.parseTime(x)]);
// which events make a video the one the buttons use: focus and Tab never do
out.videoUse=[['focus'],['focusin'],['blur'],['keydown','Tab'],['keydown','Shift'],['keydown','Escape'],['keydown','r',{metaKey:true}],
 ['keydown','Tab',{shiftKey:true}],['play'],['seeking'],['pointerdown'],['keydown',' '],['keydown','Enter'],['keydown','ArrowRight']]
 .map(([type,key,mod])=>[type+(key!=null?':'+key:'')+(mod?':'+Object.keys(mod)[0]:''),P.videoUse(Object.assign({type,key},mod||{}))]);
// 字 counts with full-width digits, compatibility ideographs, an Extension B character and Hangul (written as escapes)
out.len2=['無人機飛過１２公尺。','第３架','２０２６年 3 月','\ud840\udc0b字','\uf900\ufa0e','\ud55c\uad6d drone','Drone 2 號：１．５ 公尺、1,000 人','１2 架',
 '\u8c48\uf900'].map(t=>[t,P.lengthOf(t,'chars')]);
// 小錯 and 錯 left unchanged stay pending; 正確 unchanged is approved
{const st=(m,t,d)=>P.status({mark:m,text:t,deleted:!!d},'A cat.');
 out.status={correct:st('correct',null),minor:st('minor_error',null),wrong:st('wrong',null),none:st(null,null),
  minorEdited:st('minor_error','A dog.'),wrongEdited:st('wrong','A dog.'),minorDeleted:st('minor_error',null,true),minorSpaces:st('minor_error','  A cat. ')};
 out.unfixed=[['minor_error',null],['wrong',null],['correct',null],['minor_error','A dog.'],[null,null]].map(x=>P.unfixed({mark:x[0],text:x[1],deleted:false},'A cat.'));}
// visits: the card that already had focus when the first action started (or resumed) the timer
{const s=P.fresh();P.visit(s,'AD001');const ph=P.touchStart(s,T0,'AD001');P.accrue(s,'AD001',3*S);P.visit(s,'AD002');P.accrue(s,'AD002',2*S);
 P.pause(s,T0+10*S);P.visit(s,'AD003');const ph2=P.touchStart(s,T0+20*S,'AD003');P.accrue(s,'AD003',1*S);const ph3=P.touchStart(s,T0+21*S,'AD003');
 const a=P.addLine(s,4,'x');P.visit(s,a.id);P.accrue(s,a.id,2*S);
 const log=P.buildLog(s,{page:'p',clip_id:'A',run:'r',ui:'zh-TW',window:null,mark_labels:{}},[1,2,3].map(i=>({id:'AD00'+i,start:i,end:i+1,avail:1,text:'x'})),T0+30*S);
 out.visits={phases:[ph,ph2,ph3],auto:s.auto,lines:log.lines.map(l=>[l.id,l.seconds,l.visits]),added:log.added.map(l=>[l.id,l.seconds,l.visits])};}
// lengths: 'chars' like gapcaster.zh.length, 'words' as before
out.len=['希莉亞走過 3.5 公尺的 Celia 測試圖案。',"Thom's drone hovers, 2 men run.",'無人機在 12:30 飛過。'].map(t=>[t,P.lengthOf(t,'chars'),P.lengthOf(t,'words')]);
// two tabs on one link, sharing one localStorage
{const mem={},ls={getItem:k=>k in mem?mem[k]:null,setItem:(k,v)=>{mem[k]=String(v)},removeItem:k=>{delete mem[k]}},K='k',W=P.worth;
 const stored=()=>JSON.parse(mem[K]);
 const B=P.store(ls,K,'tabB');B.load();B.claim(T0,W);B.s.participant='D03';B.write(T0);   // the describer opens the link
 const A=P.store(ls,K,'tabA');A.load();const ca=A.claim(T0+S,W);                             // ... and opens it again
 const bSync=B.sync();
 P.start(A.s,T0+2*S,false);P.line(A.s,'AD001').text='EDITED IN TAB A';P.line(A.s,'AD001').mark='correct';A.write(T0+3*S);
 B.sync();
 // the idle tab's 5-second saves and its pagehide must not overwrite tab A's work
 const bWrites=[B.write(T0+5*S),B.write(T0+10*S),B.close(T0+11*S,W)];
 out.tabs1={aKeys:Object.keys(ca).sort(),aOwn:A.own(),bSync,bOwn:B.own(),bWrites,stored:[stored().lines.AD001.text,stored().owner,stored().participant],
  bSees:B.s.lines.AD001&&B.s.lines.AD001.text,rev:stored().rev};
 // a tab that missed the storage event finds the newer revision and adopts it instead of writing
 const C=P.store(ls,K,'tabC');C.load();C.s.owner='tabC';P.line(C.s,'AD001').text='STALE';
 P.line(A.s,'AD002').text='A AGAIN';A.write(T0+12*S);
 const cWrite=C.write(T0+13*S);out.stale={cWrite,cOwn:C.own(),stored:[stored().lines.AD001.text,stored().lines.AD002.text],cSees:C.s.lines.AD001.text};
 // the person switches to tab B: it adopts A's work first, then its own edit is saved and A follows
 const cb=B.claim(T0+20*S,W);P.line(B.s,'AD003').text='EDITED IN TAB B';B.write(T0+21*S);A.sync();const aWrite=A.write(T0+22*S);
 out.tabs2={cb:[cb.changed,cb.took],aOwn:A.own(),bOwn:B.own(),aWrite,aSees:['AD001','AD002','AD003'].map(i=>A.s.lines[i].text),
  pauses:A.s.pauses.length};
 // closing the owner tab while the other stays open: the other takes over, no page_closed gap for a 1 s handover
 B.close(T0+30*S,W);A.sync();const closedSeen=A.s.closed,ca2=A.claim(T0+31*S,W);
 out.tabs3={closedSeen,took:ca2.took,aOwn:A.own(),kinds:A.s.pauses.map(p=>p[2]),closedNow:stored().closed};
 // reset in one tab clears the other
 ls.removeItem(K);out.tabs4={sync:A.sync(),started:A.s.started,lines:Object.keys(A.s.lines).length};
 // a fresh page that nobody has touched writes nothing when it claims
 const mem2={},ls2={getItem:k=>k in mem2?mem2[k]:null,setItem:(k,v)=>{mem2[k]=String(v)}};const F=P.store(ls2,K,'tabF');F.load();F.claim(T0,W);
 out.fresh={stored:Object.keys(mem2).length,own:F.own()};
 // a crash left its owner id behind 2 min ago (no pagehide): the reopened page takes over quietly; 2 min is work
 const mem3={},ls3={getItem:k=>k in mem3?mem3[k]:null,setItem:(k,v)=>{mem3[k]=String(v)}};
 const st=P.fresh();st.started=T0;st.owner='deadtab';st.seen=T0+28*M;st.rev=7;mem3[K]=JSON.stringify(st);
 const R=P.store(ls3,K,'tabR');R.load();const cr=R.claim(T0+30*M,W);
 out.dead={keys:Object.keys(cr).sort(),took:cr.took,own:R.own(),pauses:R.s.pauses.length,owner:JSON.parse(mem3[K]).owner,active:P.activeMs(R.s,T0+30*M)};}
console.log(JSON.stringify(out));
"""


@pytest.fixture(scope="module")
def node2(tmp_path_factory):
    if not NODE:
        pytest.skip("node not installed")
    d = tmp_path_factory.mktemp("node2")
    (d / "logic.js").write_text(review.PILOT_LOGIC)
    (d / "harness.js").write_text(HARNESS2)
    res = subprocess.run([NODE, str(d / "harness.js"), str(d / "logic.js")], capture_output=True, text=True, timeout=30)
    assert res.returncode == 0, res.stderr
    return json.loads(res.stdout)


def _dom(page):
    """The page-wiring script (PILOT_DOM) as built into the page."""
    return _script(page).split("/*PILOT-LOGIC-END*/", 1)[1]


@needs_node
def test_reopening_a_closed_page_subtracts_the_closed_time_once(node2):
    r = node2["reopen"]
    assert r["pauses"] == [[10, 30, "page_closed"]]               # the first ticks add no no_ticks gap over the same span
    assert r["active"] == 10 * 60000 + 2000 and r["seen"] == 2000 and r["closed"] is False
    short, long_ = node2["crash"]["short"], node2["crash"]["long"]
    assert short == [15 * 60000, 0]                                 # no clean close, 5 min: counted as work
    assert long_[0] == [[10, 40, "no_ticks"]] and long_[1] == 10 * 60000 + 1000
    assert node2["sleep"]["pauses"] == [[5, 25, "no_ticks"]] and node2["sleep"]["active"] == 5 * 60000 + 1000
    o = node2["overlap"]
    assert o["legacy"] == 20 * 60000 - 1000                         # two overlapping saved pauses count once
    assert o["again"] is True and o["dup"] is False                 # a second gap starts where the first ended
    assert o["pauses"] == [[10, 30, "page_closed"], [30, 31, "no_ticks"]] and o["active"] == 19 * 60000


def test_page_wiring_refreshes_seen_and_uses_resume_and_tick(run):
    js = _dom(Path(review.build(run, pilot=True)).read_text())
    assert "S.claim(Date.now(),Pilot.worth)" in js and "Pilot.resume" not in js   # the load gap runs inside claim (resume)
    assert "Pilot.tick(s,now)" in js and "Pilot.gap(" not in js
    assert "s.seen&&Date.now()-s.seen>30000" not in js


@needs_node
def test_time_field_reads_minutes_seconds_and_plain_seconds(node2):
    got = {k: v for k, v in node2["times"]}
    assert got["1:20"] == 80 and got["1:20.5"] == 80.5 and got["80"] == 80 and got["80.5"] == 80.5 and got["80,5"] == 80.5
    assert got[" 0:05 "] == 5 and got["１：２０"] == 80 and got["1:00:05"] == 3605 and got["1分20秒"] == 80
    assert got["80秒"] == 80 and got["80s"] == 80 and got[".5"] == 0.5
    # spaces next to ':', 分 and the unit are fine; a comma is a decimal point only before one last digit
    assert got["1 : 20"] == 80 and got["1 分 20 秒"] == 80 and got["80 秒"] == 80 and got["80 s"] == 80
    assert got["1:20,5"] == 80.5 and got["８０，５"] == 80.5
    for bad in ("1:75", "abc", "", "-3", "1:2:3:4", "1:20:",
                "1 20", "1　20", "80 .5",                       # digit, space, digit: not 120 s
                "1,20", "1，20", "80,25", "1,200"):                 # not 1.2 s: a slip for 1:20, or ambiguous
        assert got[bad] is None, bad                                # NaN: refused with time_bad


def test_time_field_is_text_with_hint_and_echo(run):
    text = Path(review.build(run, pilot=True)).read_text()
    assert "<input id=add-at type=text" in text and "type=number" not in text
    assert 'aria-describedby="add-at-hint add-at-echo add-err"' in text and "<p id=add-at-echo class=hint></p>" in text
    assert "時間點（分:秒 或 秒）" in text and "例如 1:20.5（1 分 20.5 秒）或 80.5（秒）。可以填 0:00.0 到 1:22.1。" in text
    js = _dom(text)
    assert "Pilot.parseTime(at.value)" in js and "parseFloat" not in js
    assert "echoTime()" in js and "T.time_echo" in js and "T.time_bad" in js
    t = review.PILOT_UI["zh-TW"]
    assert "{sa}" in t["bad_time"] and "{s}" in t["added"] and "{s}" in t["time_echo"]


def test_buttons_follow_the_last_used_video_and_one_player_at_a_time(run):
    (run / "clip.mp4").write_bytes(b"")
    text = Path(review.build(run, pilot=True)).read_text()
    assert text.index('id=v-orig') < text.index('id=v-ad')
    assert review.PILOT_UI["zh-TW"]["v_hint2"] in text
    js = _dom(text)
    for s in ("for(const t of Pilot.VIDEO_USE)v.addEventListener(t,e=>{if(Pilot.videoUse(e))vid=v;});",
              "document.addEventListener('play',", "o.pause()", "const v=vid;", "vid.currentTime*10", "v===segVid"):
        assert s in js, s
    assert "$('#v-ad')||$('#v-orig')" in js                         # before anything is used: the AD version
    # only Pilot.videoUse switches the target: no focus listener on the videos (keyboard users tab past them)
    assert js.count("vid=v;") == 1 and "addEventListener('focus',use)" not in js and "'focus',use" not in js
    (run / "clip.mp4").unlink()
    one = _html(Path(review.build(run, pilot=True)).read_text())
    assert review.PILOT_UI["zh-TW"]["v_hint2"] not in one and review.PILOT_UI["zh-TW"]["v_hint"] in one


@needs_node
def test_focus_or_tab_alone_does_not_switch_the_video(node2):
    got = dict(node2["videoUse"])
    for k in ("focus", "focusin", "blur", "keydown:Tab", "keydown:Tab:shiftKey", "keydown:Shift", "keydown:Escape",
              "keydown:r:metaKey"):
        assert got[k] is False, k                                   # tabbing past the AD video keeps the original
    for k in ("play", "seeking", "pointerdown", "keydown: ", "keydown:Enter", "keydown:ArrowRight"):
        assert got[k] is True, k
    zh, en = review.PILOT_UI["zh-TW"]["v_hint2"], review.PILOT_UI["en"]["v_hint2"]
    assert "最後操作的那支影片" in zh and "只用 Tab 鍵經過影片不算" in zh and "調整播放進度" in zh
    assert "just tabbing past a video does not" in en and "seeking" in en


@needs_node
def test_two_tabs_do_not_overwrite_each_other(node2):
    t1 = node2["tabs1"]
    assert t1["aOwn"] is True                                       # the second tab takes over
    assert t1["aKeys"] == ["changed", "took"]                       # whether to say so is not the store's call
    assert t1["bSync"] is True and t1["bOwn"] is False
    assert t1["bWrites"] == [False, False, False]                   # idle tab: no 5 s saves, no pagehide save
    assert t1["stored"] == ["EDITED IN TAB A", "tabA", "D03"] and t1["bSees"] == "EDITED IN TAB A"
    st = node2["stale"]
    assert st["cWrite"] is False and st["cOwn"] is False and st["stored"] == ["EDITED IN TAB A", "A AGAIN"]
    assert st["cSees"] == "EDITED IN TAB A"                         # the stale copy was replaced, not written
    t2 = node2["tabs2"]
    assert t2["cb"] == [True, True] and t2["bOwn"] is True and t2["aOwn"] is False and t2["aWrite"] is False
    assert t2["aSees"] == ["EDITED IN TAB A", "A AGAIN", "EDITED IN TAB B"] and t2["pauses"] == 0
    t3 = node2["tabs3"]
    assert t3["closedSeen"] is True and t3["took"] is True and t3["aOwn"] is True
    assert t3["kinds"] == [] and t3["closedNow"] is False
    assert node2["tabs4"] == {"sync": "reset", "started": None, "lines": 0}
    assert node2["fresh"] == {"stored": 0, "own": True}
    d = node2["dead"]                                               # an owner id left behind by a crash
    assert d["keys"] == ["changed", "took"] and d["took"] is True and d["own"] is True and d["owner"] == "tabR"
    assert d["pauses"] == 0 and d["active"] == 30 * 60000            # 2 min since its last tick: still work


def test_two_tabs_wiring(run):
    js = _dom(Path(review.build(run, pilot=True)).read_text())
    for s in ("addEventListener('storage'", "Pilot.store(LS,KEY,TAB)", "S.close(Date.now(),Pilot.worth)",
              "if(own()&&++ticks%5===0)save()", "T.other_tab", "T.reset_elsewhere", "document.addEventListener('keydown',()=>{claim();},true)"):
        assert s in js, s
    assert "saveSoon" not in js                                     # every edit is written at once, nothing waits in memory
    assert "localStorage.setItem" not in js                         # only the store writes


def test_second_tab_notice_needs_a_live_tab_not_a_stored_owner(run):
    js = _dom(Path(review.build(run, pilot=True)).read_text())
    # a stored owner id is left behind by a crash, a force-quit or a discarded tab: never a reason to warn
    assert "r0.other" not in js and "r.other" not in js and "other:" not in review.PILOT_LOGIC
    load = js[js.index("renderAll();\n// the load message"):]
    assert "T.other_tab" not in load and "if(loaded){say(T.loaded);greet=T.loaded;}ping();" in load
    # the notice comes only from other(): an answer on the BroadcastChannel, or a real write by another tab
    assert js.count("T.other_tab") == 1 and "const other=()=>{if(warned||resetting)return;" in js
    assert js.count("other();") == 2 and "if(s.closed)claim();else other();" in js
    assert "bc=new BroadcastChannel(KEY)" in js and "d.tab===TAB)return;" in js       # its own hello is ignored
    assert "if(d.k==='hi')bc.postMessage({k:'here',tab:TAB});if(d.k==='hi'||d.k==='here')other();" in js
    assert "if(e.persisted){claim();ping();}" in js


def test_reset_drops_the_participant_link_hash(run):
    js = _dom(Path(review.build(run, pilot=True)).read_text())
    reset = js[js.index("if(b.id==='btn-reset')"):]
    reset = reset[:reset.index("}});") + 4]
    assert "location.href.split('#')[0]" in reset and "history.replaceState(null,'',u)" in reset and "location.replace(u)" in reset
    assert "location.reload()" not in js and "resetting=true" in reset
    # nothing may write the old state back while the page unloads (visibilitychange, blur, pagehide, a late claim)
    assert "function save(){if(resetting||!own())return;" in js and "function claim(quiet){if(resetting)return {};" in js
    assert "addEventListener('pagehide',()=>{if(resetting)return;" in js
    assert js.count("S.write(") == 1                                # every write goes through save()


def test_narrow_screens_bring_the_video_into_view_and_padding_follows_the_bar(run):
    text = Path(review.build(run, pilot=True)).read_text()
    assert "html{scroll-padding-top:calc(var(--bar,160px) + 12px)}" in text and "scroll-padding-top:160px" not in text
    assert "top:calc(var(--bar,150px) + 2px)" in text and "top:150px" not in text
    assert ".media{position:static;max-height:none;overflow:visible}" in text
    js = _dom(text)
    assert "ResizeObserver" in js and "setProperty('--bar'" in js
    assert "paintBar();setBar();" in js and "setBar();if(window.ResizeObserver)" in js   # re-measured every tick too
    assert "v.scrollIntoView({block:'nearest'})" in js and "segBtn.scrollIntoView({block:'center'})" in js
    assert "getComputedStyle(media).position==='sticky'" in js and "show(v)" in js


@pytest.fixture
def unvoiced_run(tmp_path):
    """The sample with two of its lines left where their first drafts stopped: AD001's first draft was turned down by
    the style gate (credits) and AD009's ran 3.4 s for a 2.5 s silence. Had the rewrite not followed, they would be
    a style-held line and an overflow line: unvoiced, so with their status set and no duration and no audio."""
    r = tmp_path / "unvoiced"
    shutil.copytree(SAMPLE, r, ignore=shutil.ignore_patterns("*.mp4", "*.wav"))
    (r / "clip_with_ad.mp4").write_bytes(b"")
    doc = json.loads((r / "script.json").read_text())
    for ln in doc["lines"]:
        first = ln["attempts"][0]
        if ln["id"] == "AD001":             # held by the style gate: never voiced
            assert first["reason"].startswith("style:") and not first["fit"]
            ln.update(status="style", duration=None, text=first["text"], attempts=[first])
            ln.pop("audio", None)
        if ln["id"] == "AD009":             # an overflow line: voiced at no speed short enough for its silence
            assert first["reason"].startswith("overflow") and not first["fit"]
            ln.update(status="overflow", duration=None, text=first["text"], attempts=[first])
            ln.pop("audio", None)
    (r / "script.json").write_text(json.dumps(doc))
    return r


def _card(text, lid):
    a = text.index(f'data-kind=draft data-id="{lid}"')
    return text[a:text.index("</section>", a)]


def test_unvoiced_lines_give_the_real_reason_and_say_they_need_an_edit(unvoiced_run):
    text = Path(review.build(unvoiced_run, pilot=True)).read_text()
    style, over, ok = _card(text, "AD001"), _card(text, "AD009"), _card(text, "AD002")
    zh = review.PILOT_UI["zh-TW"]
    assert "這句沒有通過用字檢查，還沒有配音" in style and "比空檔長" not in style
    assert "這句草稿比空檔長，目前沒有放進混音" in over and "用字檢查" not in over
    for c, lid in ((style, "AD001"), (over, "AD009")):
        assert zh["unvoiced_hint"] in c and f'aria-describedby="c-{lid} u-{lid}"' in c and "<audio" not in c
    assert zh["unvoiced_hint"] not in ok and "草稿唸完需" in ok and "<audio" in ok
    en = Path(review.build(unvoiced_run, pilot=True, ui="en")).read_text()
    assert "did not pass the wording check" in _card(en, "AD001") and "longer than the silence" in _card(en, "AD009")


@needs_node
def test_visits_count_the_card_that_had_focus_when_the_timer_started(node2):
    v = node2["visits"]
    assert v["phases"] == ["idle", "paused", None] and v["auto"] is True
    assert v["lines"] == [["AD001", 3, 1], ["AD002", 2, 1], ["AD003", 1, 1]]   # never seconds > 0 with visits 0
    assert v["added"] == [["NEW1", 2, 1]]


def test_touch_counts_the_visit(run):
    js = _dom(Path(review.build(run, pilot=True)).read_text())
    assert "Pilot.touchStart(s,Date.now(),active)" in js and "Pilot.visit(s,id)" in js


@needs_node
def test_unchanged_minor_error_is_pending_like_wrong(node2):
    assert node2["status"] == {"correct": "approved", "minor": "pending", "wrong": "pending", "none": "pending",
                               "minorEdited": "edited", "wrongEdited": "edited", "minorDeleted": "rejected",
                               "minorSpaces": "pending"}
    assert node2["unfixed"] == [True, True, False, False, False]


def test_minor_error_definition_and_hint_match_the_status_rule(run):
    zh, en = review.PILOT_UI["zh-TW"], review.PILOT_UI["en"]
    defs = dict(zh["marks_def"])
    assert "要修改後才能用" in defs["小錯"] and "時機" not in defs["小錯"]
    assert "要修改或刪除" in defs["錯"] and "也標「正確」" in defs["正確"]
    assert "「小錯」或「錯」" in zh["wrong_hint"] and "Minor error or Wrong" in en["wrong_hint"]
    assert "needs an edit" in dict(en["marks_def"])["Minor error"]
    text = Path(review.build(run, pilot=True)).read_text()
    js = _dom(text)
    assert "Pilot.unfixed(l,el.dataset.orig)" in js and "T.confirm_unfixed" in js
    assert "l.mark==='wrong'&&" not in js                           # the hint covers 小錯 too


def test_marks_judge_accuracy_only_and_send_omissions_to_add_a_line(run):
    """正確／小錯／錯 are about whether the line matches the picture: style edits go under any mark, a missed
    picture goes to 新增一句 (not onto a neighbouring line), and doubt goes to the more severe mark."""
    zh, en = review.PILOT_UI["zh-TW"], review.PILOT_UI["en"]
    assert [k for k, _ in zh["marks_def"]] == ["正確", "小錯", "錯"]
    assert [k for k, _ in en["marks_def"]] == ["Correct", "Minor error", "Wrong"]
    defs = dict(zh["marks_def"])
    assert "在這個時間點的畫面上都看得到" in defs["正確"] and "只想改文筆或用詞" in defs["正確"]
    assert "稱呼不一致" in defs["小錯"] and "聽眾不會因此誤會劇情" in defs["小錯"]
    assert "認錯角色或性別" in defs["錯"] and "說成事實" in defs["錯"]
    assert "漏掉" not in defs["錯"] and "用詞" not in defs["小錯"]           # no omissions, no style in the marks
    rules = zh["marks_rules"]
    for s in ("不看文筆", "任何一句都可以為了文筆修改", "不要標在別句上", "「新增一句」", "回信備註", "拿不準時，選比較嚴重的那一個"):
        assert s in rules, s
    edefs = dict(en["marks_def"])
    assert "still mark it Correct" in edefs["Correct"] and "named inconsistently" in edefs["Minor error"]
    assert "stated as fact" in edefs["Wrong"] and "more severe" in en["marks_rules"] and "Add a line" in en["marks_rules"]
    body = _html(Path(review.build(run, pilot=True)).read_text())
    dl = body.index("<dt>正確</dt>")
    assert body.index(f"<p>{rules}</p>") > body.index("</dl>", dl)          # the rules line sits right under the list
    assert f"<p>{en['marks_rules']}</p>" in _html(Path(review.build(run, pilot=True, ui="en")).read_text())


def test_participant_code_example_is_w03_as_on_the_trial_site():
    for ui in ("zh-TW", "en"):
        T = review.PILOT_UI[ui]
        assert "W03" in T["how"][0] and "W03" in T["pcode_hint"]
        assert "D03" not in json.dumps(T, ensure_ascii=False)


def test_pilot_page_is_noindex_and_the_default_page_is_not(run):
    meta = '<meta name=robots content="noindex, nofollow">'
    assert Path(review.build(run, pilot=True)).read_text().count(meta) == 1
    assert "noindex" not in Path(review.build(run)).read_text()


VTT = "WEBVTT\n\n00:00:01.000 --> 00:00:03.000\n希莉亞，妳在哪裡？\n"
TRACK = '<track kind=subtitles srclang="zh-Hant" label="繁體中文字幕" default src="clip.zh-TW.vtt">'


def test_subtitles_are_copied_next_to_the_page_and_added_to_every_video(run, tmp_path):
    src = tmp_path / "subs" / "A.zh-TW.vtt"
    src.parent.mkdir()
    src.write_text(VTT, encoding="utf-8")
    page = Path(review.build(run, pilot=True, clip_id="A", subs=str(src)))
    text = page.read_text()
    assert (run / "clip.zh-TW.vtt").read_bytes() == src.read_bytes()
    assert text.count(TRACK) == 1 and TRACK + "</video>" in text      # only clip_with_ad.mp4 in the fixture
    assert str(tmp_path) not in text and "subs/" not in text
    assert review.PILOT_UI["zh-TW"]["subs_hint"] in _html(text)
    p = Page(text)
    assert all(a.get("aria-labelledby") for tag, a in p.media if tag == "video")
    (run / "clip.mp4").write_bytes(b"")
    text = Path(review.build(run, pilot=True, subs=str(src))).read_text()
    assert text.count(TRACK) == 2                                     # the original clip gets it too
    # building again from the copy that already sits next to the page works (same file, not copied onto itself)
    assert Path(review.build(run, pilot=True, subs=str(run / "clip.zh-TW.vtt"))).read_text().count(TRACK) == 2
    # without --subs: no track and no subtitle hint (the half-B pages, and every page before this option)
    plain = Path(review.build(run, pilot=True)).read_text()
    assert "<track" not in plain and review.PILOT_UI["zh-TW"]["subs_hint"] not in _html(plain)


def test_subtitles_must_be_webvtt_and_need_a_video(run, tmp_path):
    srt = tmp_path / "A.srt"
    srt.write_text("1\n00:00:01,000 --> 00:00:03,000\n希莉亞\n", encoding="utf-8")
    fake = tmp_path / "fake.vtt"
    fake.write_text("1\n00:00:01.000 --> 00:00:03.000\n希莉亞\n", encoding="utf-8")
    bom = tmp_path / "bom.vtt"
    bom.write_text("\ufeff" + VTT, encoding="utf-8")
    for bad in (srt, fake, tmp_path / "missing.vtt"):
        with pytest.raises(ValueError):
            review.build(run, pilot=True, subs=str(bad))
    assert not (run / "clip.zh-TW.vtt").exists()
    assert TRACK in Path(review.build(run, pilot=True, subs=str(bom))).read_text()   # a BOM before WEBVTT is fine
    with pytest.raises(ValueError, match="--pilot"):
        review.build(run, subs=str(bom))
    (run / "clip_with_ad.mp4").unlink()
    with pytest.raises(ValueError, match="video"):
        review.build(run, pilot=True, subs=str(bom))


def test_cli_review_pilot_subs(run, tmp_path, monkeypatch, capsys):
    from gapcaster import cli
    src = tmp_path / "A.vtt"
    src.write_text(VTT, encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["gapcaster", "review", str(run), "--pilot", "--clip-id", "A", "--window", "0-41.5",
                                      "--subs", str(src)])
    cli.main()
    text = Path(capsys.readouterr().out.strip()).read_text()
    assert TRACK in text and (run / "clip.zh-TW.vtt").exists()
    monkeypatch.setattr(sys, "argv", ["gapcaster", "review", str(run), "--pilot", "--subs", str(tmp_path / "nope.vtt")])
    with pytest.raises(SystemExit):
        cli.main()
    monkeypatch.setattr(sys, "argv", ["gapcaster", "review", str(run), "--subs", str(src)])
    with pytest.raises(SystemExit):
        cli.main()


def test_zh_tw_wording_fixes(run):
    zh = review.PILOT_UI["zh-TW"]
    assert zh["meta"] == "空檔 {avail} 秒 · 草稿唸完需 {dur} 秒"
    assert zh["v_none"] == "這一頁沒有附影片，請用 Ted 另外提供的影片對照。"
    assert zh["reset_h"] == "換下一位（現場試用時）"
    assert "任何時間點" in zh["add_intro"] and "{a}–{b} 之間任何時間點" in zh["add_intro_win"]
    (run / "clip_with_ad.mp4").unlink()
    text = Path(review.build(run, pilot=True)).read_text()
    assert "這一頁沒有附影片" in _html(text) and "旁邊沒有影片檔" not in text and "現場試用用" not in text
    # Chinese status messages are joined without a space
    assert "join=(...a)=>a.filter(Boolean).join(B.ui==='en'?' ':'')" in _dom(text)


@pytest.fixture
def zh_run(tmp_path):
    r = tmp_path / "zh"
    shutil.copytree(SAMPLE, r, ignore=shutil.ignore_patterns("*.mp4", "*.wav"))
    doc = json.loads((r / "script.json").read_text())
    doc["settings"]["lang"] = "zh-TW"
    for ln in doc["lines"]:
        ln.update(text="希莉亞走過測試圖案。", budget_words=9, budget_unit="chars")
    (r / "script.json").write_text(json.dumps(doc, ensure_ascii=False))
    return r


def test_budget_in_chars_is_shown_as_zi_on_both_pages(zh_run, run):
    page = Path(review.build(zh_run, pilot=True)).read_text()
    assert 'data-tunit="chars"' in page and page.count('data-unit="chars"') == 9 and 'data-unit="words"' not in page
    zh, en = review.PILOT_UI["zh-TW"], review.PILOT_UI["en"]
    assert zh["len_budget_c"] == "長度 {n} 字（建議上限 {max} 字）" and "字" in en["len_budget_c"]
    assert "c?T.len_budget_c:T.len_budget" in _dom(page) and "Pilot.lengthOf(ta.value,c?'chars':'words')" in _dom(page)
    default = Path(review.build(zh_run)).read_text()
    assert default.count("budget 9 字") == 9 and "budget 9 words" not in default
    en_page, en_default = Path(review.build(run, pilot=True)).read_text(), Path(review.build(run)).read_text()
    assert 'data-tunit="words"' in en_page and 'data-unit="chars"' not in en_page
    assert "budget 18 words" in en_default and " 字" not in en_default


@needs_node
def test_length_counts_full_width_digits_and_the_same_cjk_ranges_as_gapcaster_zh(node2):
    from gapcaster import zh
    for text, chars in node2["len2"]:
        assert chars == zh.length(text), text
    got = dict(node2["len2"])
    assert got["無人機飛過１２公尺。"] == 8 and got["第３架"] == 3          # １２ is a number, as Python's \d reads it
    assert got["\U0002000b字"] == 1 and got["한국 drone"] == 1   # Extension B and Hangul are not CJK here
    # the page's CJK class is written as escapes and spans exactly zh.CJK's code points
    src = re.search(r"const CJK=/\[(.*?)\]/g", review.PILOT_LOGIC).group(1)
    assert src.isascii()
    assert not [c for c in review.PILOT_LOGIC if 0xF900 <= ord(c) <= 0xFAFF]   # NFC would turn them into other code points
    js_ranges = [(int(a, 16), int(b, 16)) for a, b in re.findall(r"\\u([0-9a-f]{4})-\\u([0-9a-f]{4})", src)]
    assert js_ranges == [(ord(a), ord(b)) for a, b in re.findall(r"(.)-(.)", zh.CJK)] and len(js_ranges) == 3
    assert "[0-9\\uff10-\\uff19]+(?:[.,][0-9\\uff10-\\uff19]+)*" in review.PILOT_LOGIC


@needs_node
def test_length_in_chars_matches_gapcaster_zh(node2):
    from gapcaster import zh
    for text, chars, words in node2["len"]:
        assert chars == zh.length(text), text
    assert node2["len"][1][2] == 6                                  # English words, counted as before
