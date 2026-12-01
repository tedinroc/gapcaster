"""Traditional Chinese (zh-TW) narration: character budgets, the Chinese style gate, the Simplified-to-
Traditional guard on every line / SRT / VTT, repeat detection and the on-screen-text gate on character
bigrams, the cast sheet's name_zh, CLI parsing, Kokoro-82M-v1.1-zh synthesis that never calls espeak-ng,
and English mode left as it was."""
import importlib.util
import json
import re
import shutil
import subprocess
import threading
import types
from pathlib import Path

import numpy as np
import pytest
import yaml

from gapcaster import cli, export, gapmap, pipeline, prompts, styleguard, zh
from gapcaster.config import Settings, check
from gapcaster.pipeline import Narration, Writer, cast_text, needs_context, write_lines

HAVE_OPENCC = importlib.util.find_spec("opencc") is not None
HAVE_MISAKI_ZH = all(importlib.util.find_spec(m) is not None for m in ("jieba", "pypinyin", "cn2an", "misaki"))
needs_opencc = pytest.mark.skipif(not HAVE_OPENCC, reason="needs the [zh] extra (opencc)")
needs_g2p = pytest.mark.skipif(not (HAVE_OPENCC and HAVE_MISAKI_ZH), reason="needs the [zh] extra (misaki[zh], opencc)")

# common characters that exist only in Simplified Chinese (validated against OpenCC below)
SIMPLIFIED_ONLY = "们这说话门见车东语会时国过个来对为发头画开难关进镜机脸师边动听书长实还样题问间点从让认识买卖电视钱数离灯脑楼钟频软标汤缓驶"


def simplified_in(text: str) -> str:
    return "".join(c for c in text if c in SIMPLIFIED_ONLY)


ZH = Settings(lang="zh-TW", tts_backend="kokoro")


# --- budgets and length ---------------------------------------------------------------------------

def test_budget_is_floor_seconds_times_4_chars_clamped_to_4_40():
    n = Narration(ZH)
    assert [n.budget(a) for a in (0.5, 1.1, 2.24, 2.6, 5.0, 9.99, 10.0, 30.0)] == [4, 4, 8, 10, 20, 39, 40, 40]
    assert zh.CHARS_PER_SEC == 4.0 and (zh.BUDGET_MIN, zh.BUDGET_MAX) == (4, 40)
    # the unit is characters, and the shortening target is counted in characters too
    assert n.shorten_target("希莉亞推開實驗室的門，走進昏暗的走廊。", avail=2.0, spoken=4.0) == 7    # floor(17 * 0.5 * 0.9)
    assert n.shorten_target("門開了。", avail=0.5, spoken=4.0) == 4                                  # never below 4


def test_length_counts_characters_not_punctuation():
    assert zh.length("希莉亞推開門。") == 6
    assert zh.length("Thom 舉起槍，對準 Celia。") == 7          # an English word counts as one
    assert zh.length("字卡：40 YEARS LATER") == 5
    hard, soft = styleguard.check("一二三四五六七八九十一二三四五六七", 10, lang="zh-TW")
    assert "long" in soft                                           # 17 characters > 1.6 x 10


# --- the Chinese style gate -----------------------------------------------------------------------

@pytest.mark.parametrize("line,rule", [
    ("我們看到希莉亞走過橋。", "camera-language"),
    ("鏡頭拉近湯姆的臉。", "camera-language"),
    ("畫面中一架無人機飛過。", "camera-language"),
    ("希莉亞似乎在找東西。", "speculation"),
    ("湯姆好像聽到聲音。", "speculation"),
    ("老人可能是她的父親。", "speculation"),
    ("大概是清晨，街上沒有人。", "speculation"),
    ("機器人彷彿活了過來。", "speculation"),
    ("我走向那扇門。", "first-person"),
    ("我們跟著她走進大廳。", "first-person"),
])
def test_zh_style_gate_hard_blocks(line, rule):
    hard, _ = styleguard.check(line, 20, lang="zh-TW")
    assert rule in hard


@pytest.mark.parametrize("line", ["希莉亞看起來很開心。", "湯姆難過地低下頭。", "狙擊手害怕地後退。", "老人緊張地抓住欄杆。"])
def test_zh_style_gate_soft_flags_inner_state(line):
    hard, soft = styleguard.check(line, 20, lang="zh-TW")
    assert hard == [] and "inner-state" in soft


@needs_opencc
def test_zh_style_gate_passes_plain_description_quotes_and_read_text():
    assert styleguard.check("希莉亞推開實驗室的門，走進昏暗的走廊。", 20, lang="zh-TW") == ([], [])
    assert styleguard.check("招牌寫著「我們愛你」。", 20, lang="zh-TW") == ([], [])        # quoted text is read, not judged
    line = "字卡：我們的家園。"
    assert "first-person" in styleguard.check(line, 20, lang="zh-TW")[0]
    assert styleguard.check(line, 20, exempt=["我們的家園"], lang="zh-TW")[0] == []        # on-screen text read verbatim


# --- Simplified never reaches a line, SRT or VTT --------------------------------------------------

@needs_opencc
def test_simplified_only_list_is_right():
    import opencc
    t2s, s2t = opencc.OpenCC("t2s"), opencc.OpenCC("s2t")
    for c in SIMPLIFIED_ONLY:
        assert t2s.convert(c) == c and s2t.convert(c) != c, c


@needs_opencc
def test_tw_guard():
    out = zh.to_tw("我们看到镜头里的软件和视频，鼠标在屏幕上。")
    assert simplified_in(out) == "" and "軟體" in out and "影片" in out and "滑鼠" in out and "螢幕" in out
    # plain s2twp turns Traditional 干擾 into 幹擾 and 打開 into 開啟; the guard leaves Traditional text alone
    # (many more cases in test_zh_fixes.py)
    for t in ("湯姆把干擾器放在桌上。", "他把乾淨的毛巾掛在樹幹上。", "臺北的夜市裡，皇后只有一碗麵。", "看著螢幕",
              "字卡：機器人製造殺手。", "希莉亞打開門。"):
        assert zh.to_tw(t) == t
    assert zh.to_tw("我們看到鏡頭裡的软件") == "我們看到鏡頭裡的軟體"          # mixed input: only the Simplified part
    assert zh.to_tw("U盘插在电脑上") == "隨身碟插在電腦上"                    # a Taiwan phrase of another length
    assert zh.to_tw("Celia waves.") == "Celia waves."


@needs_opencc
def test_zh_replies_are_cleaned_and_converted():
    clean = lambda r: pipeline.clean(r, "zh-TW")   # noqa: E731
    assert clean("SKIP") == "" and clean("  ") == "" and clean("<think>想一想") == "" and clean("……") == ""
    assert clean("<think>x</think>\n旁白：「希莉亚推开实验室的门。」\n（共10字）") == "希莉亞推開實驗室的門。"
    assert clean("字卡：「四十年后」") == "字卡：「四十年後」"           # a quote inside the line is kept
    assert clean("Thom raises a gun.") == ""                               # no Chinese at all: dropped
    assert clean("濃霧籠罩的城巿。") == "濃霧籠罩的城市。"            # look-alike 巿 (fú), written by the model once


# --- writing a Chinese line (fake model and TTS) --------------------------------------------------

REPLIES = {   # what the fake writer answers per shot key; Simplified on purpose
    "door": "希莉亚推开实验室的门。",
    "door again": "希莉亞推開實驗室的門，走進去。",              # repeat of the line before: skipped
    "camera": "我们看到汤姆坐在桌前。",                          # camera language + first person: restyled
    "street": "城市的街道空无一人。",                             # does not read the title card: READ_TEXT
    "drone": "一架无人机在阿姆斯特丹的运河上空盘旋，底下的船只缓缓驶过，岸边的人群抬头看着。",   # too long: shortened
    "gun": "Thom 举起枪。",                                       # an English name the voice can only spell
}


class ZhFake:
    def __init__(self):
        self.prompts, self.lock = [], threading.Lock()

    def chat(self, prompt, images=None, max_tokens=200, temperature=0.4):
        with self.lock:
            self.prompts.append(prompt)
        if prompt.startswith("你要為一部電影寫"):
            return REPLIES[re.search(r"key=([^\n]*)", prompt).group(1)]
        line = re.search(r"旁白：(.*)$", prompt, re.S).group(1).strip()
        if prompt.startswith("把這句口述影像旁白縮短"):
            target = int(re.search(r"最多 (\d+) 個字", prompt).group(1))
            return "".join(re.findall(f"[{zh.CJK}]", line))[:target] + "。"
        if prompt.startswith("改寫這句口述影像旁白，修正"):
            return line.replace("我們看到", "")
        if prompt.startswith("改寫這句口述影像旁白，讓它先唸出"):
            return "字卡：「四十年后」。" + line
        raise AssertionError(prompt[:40])


class ZhTTS:
    """0.25 s per character (4 characters a second)."""
    sr = 100

    def __init__(self):
        self.calls, self.audio_seconds, self.texts = 0, 0.0, []

    def synth(self, text, speed=1.0):
        d = 0.25 * zh.length(text) / speed
        self.calls += 1
        self.audio_seconds += d
        self.texts.append(text)
        return np.zeros(int(d * self.sr), dtype=np.float32), d


def zh_film():
    def shot(i, t0, t1, key, text=""):
        return {"id": f"S{i:03d}", "start": t0, "end": t1,
                "facts": {"who": "Celia", "where": "a lab", "action": key, "text": text, "key": key, "confidence": 0.9}}
    shots = [shot(1, 0, 6, "door"), shot(2, 6, 12, "door again"), shot(3, 12, 20, "camera"),
             shot(4, 20, 28, "street", "40 YEARS LATER"), shot(5, 28, 34, "drone"), shot(6, 34, 40, "gun")]
    slots = [{"start": 0.5, "end": 5.5, "shots": ["S001"], "prev": []},
             {"start": 6.5, "end": 11.5, "shots": ["S002"], "prev": []},
             {"start": 13.0, "end": 19.0, "shots": ["S003"], "prev": []},
             {"start": 21.0, "end": 27.0, "shots": ["S004"], "prev": []},
             {"start": 29.0, "end": 32.0, "shots": ["S005"], "prev": []},
             {"start": 35.0, "end": 39.0, "shots": ["S006"], "prev": []}]
    return shots, slots


def write_zh(parallel=False):
    shots, slots = zh_film()
    s = Settings(lang="zh-TW", tts_backend="kokoro", concurrency=4)
    model, tts = ZhFake(), ZhTTS()
    w = Writer(model, tts, {sh["id"]: sh for sh in shots}, [], [], 0.0, s, tts_lock=threading.Lock() if parallel else None)
    items, repeats, _ = write_lines(w, slots, s, parallel)
    return items, repeats, model, tts


@needs_opencc
def test_zh_writing_loop():
    items, repeats, model, tts = write_zh()
    recs = [rec for rec, _ in items]
    texts = [r["text"] for r in recs]
    assert repeats == 1
    assert texts[0] == "希莉亞推開實驗室的門。"
    assert texts[1] == "湯姆坐在桌前。" and recs[1]["attempts"][0]["reason"] == "style: camera-language, first-person"
    assert texts[2].startswith("字卡：「四十年後」。") and recs[2]["attempts"][0]["reason"] == "text gate: on-screen text not read"
    drone = recs[3]
    assert drone["status"] == "fit" and drone["attempts"][0]["reason"].startswith("overflow")
    assert zh.length(drone["text"]) <= drone["budget_words"] and drone["budget_unit"] == "chars"
    assert all(simplified_in(t) == "" for t in texts + tts.texts)
    assert all(r["status"] == "fit" for r in recs)
    restyle = [p for p in model.prompts if p.startswith("改寫這句口述影像旁白，修正")]
    assert restyle and "鏡頭語言、第一人稱" in restyle[0]                 # the problems, in Chinese
    write = [p for p in model.prompts if p.startswith("你要為一部電影寫")]
    assert "上限 20 個字" in write[0] and "繁體中文" in write[0]
    assert "「40 YEARS LATER」" in write[3]                               # the unread title card is offered
    if HAVE_MISAKI_ZH:
        assert any(f.startswith("spelled out letter by letter by the TTS: Thom") for f in recs[4]["flags"])


@needs_opencc
def test_zh_parallel_writing_matches_serial():
    serial, rep_s, *_ = write_zh(parallel=False)
    par, rep_p, *_ = write_zh(parallel=True)
    assert [r["text"] for r, _ in par] == [r["text"] for r, _ in serial] and rep_p == rep_s


@needs_opencc
def test_simplified_model_output_never_reaches_srt_or_vtt(tmp_path):
    items, *_ = write_zh()
    lines = [{"id": f"AD{n:03d}", **rec, "audio": "x.wav"} for n, (rec, _) in enumerate(items, 1)]
    lines.append({"id": "AD999", "start": 50.0, "duration": 1.0, "text": "门开了。", "audio": "y.wav"})   # slipped past
    export.write_all({"settings": {"lang": "zh-TW"}, "lines": lines}, tmp_path)
    for f in ("ad.srt", "ad.vtt", "ad_script.txt"):
        body = (tmp_path / f).read_text(encoding="utf-8")
        assert simplified_in(body) == "", f
        assert "希莉亞推開實驗室的門。" in body and "門開了。" in body


# --- repeats and the on-screen-text gate ----------------------------------------------------------

def test_zh_repeat_detection_uses_character_bigrams():
    before = ["希莉亞推開實驗室的門。"]
    assert styleguard.is_repeat("希莉亞推開實驗室的門，走進去。", before, lang="zh-TW")
    assert not styleguard.is_repeat("湯姆坐在桌前，盯著螢幕。", before, lang="zh-TW")
    assert not styleguard.is_repeat("希莉亞推開實驗室的門，走進去。", before)   # English words: no overlap found at all
    assert zh.units("門") == {"門"} and zh.units("推開門 EXIT") == {"推開", "開門", "exit"}
    item = ({"text": "希莉亞推開實驗室的門。", "attempts": [{"text": "希莉亞推開實驗室的門。"}]}, np.zeros(1))
    assert needs_context([item], before, "zh-TW") and not needs_context([item], before)


@needs_opencc
def test_zh_on_screen_text_gate():
    assert zh.reads_text(["40 YEARS LATER"], "字卡：四十年後。")              # translated, with a reading cue
    assert zh.reads_text(["EXIT"], "門上亮著 EXIT。")                         # read verbatim
    assert not zh.reads_text(["40 YEARS LATER"], "城市的街道空無一人。")
    assert zh.reads_text(["实验室重地"], "門上寫著實驗室重地。")              # Chinese text: shared bigrams
    assert zh.reads_text(["出口"], "希莉亞跑向出口。")
    assert not zh.reads_text(["實驗室重地"], "希莉亞跑過走廊。")


# --- cast sheet -----------------------------------------------------------------------------------

def test_cast_sheet_name_zh():
    cast = [{"name": "Celia", "name_zh": "希莉亞", "look": "young woman, red hair", "named_from": 23},
            {"name": "the sniper", "look": "young man with a rifle"}]
    zt = cast_text(cast, 30.0, "zh-TW")
    assert zt.startswith("希莉亞（英文事實裡的 Celia）：young woman") and "the sniper：young man" in zt
    early = cast_text(cast, 10.0, "zh-TW")
    assert "不要說「希莉亞」" in early and "希莉亞（" not in early
    assert cast_text(cast, 30.0) == "Celia: young woman, red hair; the sniper: young man with a rifle"    # English unchanged
    assert cast_text(cast, 10.0).startswith("young woman, red hair (not named yet")
    assert zh.cast_names(cast) == "希莉亞 = Celia" and zh.cast_names([]) == "(none)"
    assert cast_text([], None, "zh-TW") == "（無）"


def test_trial_cast_sheet_has_chinese_names():
    path = Path(__file__).resolve().parents[1] / "configs" / "cast_tears_of_steel.yaml"
    cast = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert all(c.get("name_zh") and zh.has_cjk(c["name_zh"]) for c in cast)


# --- CLI and settings -----------------------------------------------------------------------------

def parse(*args):
    ap = cli.build_parser()
    return cli.run_settings(ap.parse_args(["run", "film.mp4", "--out", "out", *args]), ap)


def test_cli_zh_tw():
    s = parse("--lang", "zh-TW")
    assert (s.lang, s.dialogue_lang, s.tts_backend, s.tts_voice) == ("zh-TW", "en", "kokoro", "zf_001")
    s = parse("--lang", "zh-TW", "--voice", "zm_010", "--dialogue-lang", "zh", "--tts", "kokoro", "--tts-device", "cpu")
    assert (s.tts_voice, s.dialogue_lang, s.tts_device) == ("zm_010", "zh", "cpu")


@pytest.mark.parametrize("args,said", [
    (("--lang", "zh-TW", "--tts", "mlx"), "needs the PyTorch Kokoro runtime"),
    (("--lang", "zh-TW", "--voice", "af_heart"), "is not a Chinese voice"),
    (("--lang", "zh-TW", "--inject", "5"), "--inject"),
    (("--lang", "zh"), "invalid choice"),
])
def test_cli_refuses_what_cannot_work(args, said, capsys):
    with pytest.raises(SystemExit):
        parse(*args)
    assert said in capsys.readouterr().err


def test_cli_english_defaults_unchanged():
    s = parse()
    assert (s.lang, s.dialogue_lang, s.tts_backend, s.tts_voice) == ("en", "en", "mlx", "af_heart")
    assert parse("--tts", "kokoro", "--voice", "am_adam").tts_voice == "am_adam"


def test_settings_check():
    check(Settings())
    check(ZH)
    assert ZH.tts_voice == "zf_001" and Settings(lang="zh-TW", tts_voice="zm_010").tts_voice == "zm_010"
    with pytest.raises(ValueError, match="--tts kokoro"):
        check(Settings(lang="zh-TW"))                         # default runtime is mlx-audio
    with pytest.raises(ValueError, match="unknown narration language"):
        check(Settings(lang="fr"))


def test_asr_language_is_the_dialogue_language():
    assert [zh.asr_language(c) for c in ("en", "EN", "zh-TW", "zh", "ja", "auto", "")] == ["en", "en", "zh", "zh", "ja", None, None]
    # words of Chinese dialogue are no longer taken for punctuation by the ASR filters
    assert gapmap._norm("你好，世界！") == "你好世界" and gapmap._norm("Hello, World!") == "hello world"


# --- the TTS --------------------------------------------------------------------------------------

def test_mlx_backend_refuses_chinese_before_loading(monkeypatch):
    utils = pytest.importorskip("mlx_audio.tts.utils")   # [mac] extra
    from gapcaster.tts import TTS
    monkeypatch.setattr(utils, "load_model", lambda path: pytest.fail("loaded a model"))
    with pytest.raises(ValueError, match="mlx-audio does not run Kokoro-82M-v1.1-zh"):
        TTS("mlx-community/Kokoro-82M-bf16", "zf_001", "zh-TW", backend="mlx")


def test_run_refuses_chinese_with_mlx_tts_before_any_work(tmp_path):
    with pytest.raises(ValueError, match="--tts kokoro"):
        pipeline.run(tmp_path / "missing.mp4", tmp_path / "out", settings=Settings(lang="zh-TW"))
    with pytest.raises(ValueError, match="--lang en"):
        pipeline.run(tmp_path / "missing.mp4", tmp_path / "out", settings=ZH, inject=3)
    assert not (tmp_path / "out").exists()


class FakeKModel:
    MODEL_NAMES = {"hexgrad/Kokoro-82M": "kokoro-v1_0.pth", "hexgrad/Kokoro-82M-v1.1-zh": "kokoro-v1_1-zh.pth"}

    def __init__(self, repo_id, config, model):
        self.repo_id, self.files = repo_id, (config, model)

    def to(self, device):
        return self

    def eval(self):
        return self


class FakeKPipeline:
    made = []

    def __init__(self, lang_code, repo_id, model, en_callable=None):
        self.lang_code, self.repo_id, self.model, self.en_callable = lang_code, repo_id, model, en_callable
        self.seen = []
        FakeKPipeline.made.append(self)

    def __call__(self, text, voice, speed):
        self.seen.append((text, voice, speed))
        yield types.SimpleNamespace(audio=np.ones(2400, dtype=np.float32))


@pytest.fixture
def fake_kokoro(monkeypatch):
    kokoro = pytest.importorskip("kokoro")   # [intel] or [zh] extra
    from gapcaster import tts as tts_mod
    FakeKPipeline.made = []
    monkeypatch.setattr(kokoro, "KModel", FakeKModel)
    monkeypatch.setattr(kokoro, "KPipeline", FakeKPipeline)
    monkeypatch.setattr(tts_mod, "local", lambda repo, filename=None: f"cache/{repo}/{filename}")
    monkeypatch.setattr(zh, "english_phonemes", lambda: "en-callable")
    return tts_mod


def test_zh_tts_wiring(fake_kokoro, monkeypatch):
    monkeypatch.setattr(zh, "to_g2p", lambda t: "G2P:" + t)
    t = fake_kokoro.TTS("", "zf_001", "zh-TW", backend="kokoro", device="cpu")
    p = FakeKPipeline.made[0]
    assert (t.repo, p.lang_code, p.repo_id, p.en_callable) == (zh.ZH_REPO, "z", zh.ZH_REPO, "en-callable")
    assert p.model.files == (f"cache/{zh.ZH_REPO}/config.json", f"cache/{zh.ZH_REPO}/kokoro-v1_1-zh.pth")
    assert t.voice == f"cache/{zh.ZH_REPO}/voices/zf_001.pt"
    t.synth("銀行旁邊。", 1.08)
    text, voice, speed = p.seen[-1]
    assert text == "G2P:銀行旁邊。"            # Simplified only on the way into the G2P
    assert speed(50) == 1.08 and speed(183) == pytest.approx(1.08 * 0.8) and speed(133) == pytest.approx(1.08 * 0.9)
    twin = t.twin()
    assert FakeKPipeline.made[-1].en_callable == "en-callable" and twin.zh and twin.pipe.lang_code == "z"
    with pytest.raises(ValueError, match="not a Chinese voice"):
        fake_kokoro.TTS("", "af_heart", "zh-TW", backend="kokoro", device="cpu")


def test_english_kokoro_tts_unchanged(fake_kokoro):
    t = fake_kokoro.TTS("", "af_heart", "en", backend="kokoro", device="cpu")
    p = FakeKPipeline.made[0]
    assert (t.repo, p.lang_code, p.repo_id, p.en_callable) == ("hexgrad/Kokoro-82M", "a", "hexgrad/Kokoro-82M", None)
    t.synth("Celia waves.", 1.15)
    assert p.seen[-1] == ("Celia waves.", "cache/hexgrad/Kokoro-82M/voices/af_heart.pt", 1.15)
    assert p.seen[0][0] == "Ready."


@pytest.fixture
def no_espeak(monkeypatch):
    """Any use of espeak-ng (the phonemizer backend, its library wrapper or misaki's espeak classes) fails."""
    import misaki.espeak
    import phonemizer.backend
    from phonemizer.backend.espeak import wrapper

    def boom(*a, **k):
        raise AssertionError("espeak-ng was called")
    monkeypatch.setattr(phonemizer.backend.EspeakBackend, "__init__", boom)
    monkeypatch.setattr(wrapper.EspeakWrapper, "__init__", boom)
    monkeypatch.setattr(misaki.espeak.EspeakFallback, "__init__", boom)
    monkeypatch.setattr(misaki.espeak.EspeakG2P, "__init__", boom)
    with pytest.raises(AssertionError):           # the trap works
        misaki.espeak.EspeakFallback(british=False)


@needs_g2p
def test_chinese_g2p_never_calls_espeak(no_espeak):
    from kokoro import KPipeline
    pipe = KPipeline(lang_code="z", repo_id=zh.ZH_REPO, model=False, en_callable=zh.english_phonemes())
    assert type(pipe.g2p).__name__ == "ZHG2P" and pipe.g2p.version == "1.1"
    for line in ("希莉亞推開實驗室的門。", "門上亮著 EXIT，Thom 跑過去。", "字卡：40 年後。"):
        ps = [r.phonemes for r in pipe(zh.to_g2p(line))]
        assert ps and all(ps), line
    assert zh.spelled_words("Thom 跑向 EXIT。") == ["Thom"]


def zh_weights_cached() -> bool:
    try:
        from huggingface_hub import try_to_load_from_cache
    except ImportError:
        return False
    return all(isinstance(try_to_load_from_cache(zh.ZH_REPO, f), str)
               for f in ("config.json", "kokoro-v1_1-zh.pth", "voices/zf_001.pt"))


@needs_g2p
@pytest.mark.skipif(not zh_weights_cached(), reason="Kokoro-82M-v1.1-zh is not in the local Hugging Face cache")
def test_real_chinese_synthesis_from_the_cache_without_espeak(no_espeak, monkeypatch):
    import huggingface_hub
    import kokoro.model
    import kokoro.pipeline
    from gapcaster.tts import TTS
    calls, real = [], huggingface_hub.hf_hub_download

    def spy(repo, filename, **kw):
        calls.append((repo, filename, kw.get("local_files_only", False)))
        return real(repo, filename, **kw)
    monkeypatch.setattr(huggingface_hub, "hf_hub_download", spy)
    for mod in (kokoro.model, kokoro.pipeline):          # kokoro's own downloader must never run
        monkeypatch.setattr(mod, "hf_hub_download", lambda *a, **k: pytest.fail("kokoro fetched a file itself"))
    tts = TTS("", "zf_001", "zh-TW", backend="kokoro", device="cpu")
    assert calls and all(local_only for _, _, local_only in calls)      # every file came from the cache
    assert {f for _, f, _ in calls} == {"config.json", "kokoro-v1_1-zh.pth", "voices/zf_001.pt"}
    for line in ("希莉亞推開實驗室的門。", "門上亮著 EXIT。"):
        audio, seconds = tts.synth(line)
        assert 0.8 < seconds < 6.0, (line, seconds)
        assert np.isfinite(audio).all() and np.abs(audio).max() > 0.05
    assert tts.calls == 3                                               # the warm-up and two lines


# --- the whole run in zh-TW (fake models) ---------------------------------------------------------

class RunFake:
    def __init__(self):
        self.verify = []
        self.stats = types.SimpleNamespace(calls=0, as_dict=lambda: {})

    def chat(self, prompt, images=None, max_tokens=200, temperature=0.4):
        if prompt.startswith("You are helping"):
            assert "Celia: young woman" in prompt                    # shot facts keep the English names
            return json.dumps({"who": "Celia", "where": "a lab", "action": "Celia walks", "text": "",
                               "key": "Celia walks past a test pattern", "confidence": 0.9})
        if prompt.startswith("Check an audio"):
            self.verify.append(prompt)
            return '{"supported": true, "unsupported": []}'
        if prompt.startswith("你要為一部電影寫"):
            assert "希莉亞（英文事實裡的 Celia）" in prompt
            return "希莉亚走过测试图案。"
        return re.search(r"旁白：(.*)$", prompt, re.S).group(1)


class RunTTS:
    def __init__(self, model, voice, lang, **kw):
        assert (voice, lang) == ("zf_001", "zh-TW")
        self.sr, self.calls, self.audio_seconds, self.backend = 24000, 0, 0.0, "kokoro"

    def synth(self, text, speed=1.0):
        d = 0.25 * zh.length(text) / speed
        self.calls += 1
        self.audio_seconds += d
        return np.full(int(d * self.sr), 0.1, dtype=np.float32), d


@needs_opencc
@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")
def test_run_zh_tw_end_to_end_with_fakes(tmp_path, monkeypatch):
    clip = tmp_path / "in.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=320x180:rate=24:duration=8",
                    "-f", "lavfi", "-i", "sine=frequency=440:duration=8", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-shortest", str(clip)], check=True)
    cast = tmp_path / "cast.yaml"
    cast.write_text("- name: Celia\n  name_zh: 希莉亞\n  look: young woman\n", encoding="utf-8")
    heard = []
    words = [{"w": w, "start": t, "end": t + 0.3, "p": 1.0} for w, t in [("hello", 0.2), ("there", 0.6), ("bye", 6.6)]]
    monkeypatch.setattr(pipeline.gapmap, "transcribe", lambda wav, model, lang: heard.append(lang) or (words, ""))
    monkeypatch.setattr(pipeline.gapmap, "vad_speech", lambda *a, **k: [])
    model = RunFake()
    monkeypatch.setattr(pipeline.llm, "make", lambda s: model)
    monkeypatch.setattr(pipeline, "TTS", RunTTS)
    s = Settings(lang="zh-TW", dialogue_lang="en", tts_backend="kokoro", concurrency=4)
    doc = pipeline.run(clip, tmp_path / "out", cast_path=str(cast), settings=s, log=lambda *a: None)
    assert heard == ["en"]                                            # ASR listens for the dialogue language
    placed = [r for r in doc["lines"] if r.get("audio")]
    assert placed and all(r["text"] == "希莉亞走過測試圖案。" and r["budget_unit"] == "chars" for r in placed)
    assert model.verify and "Traditional Chinese" in model.verify[0] and "希莉亞 = Celia" in model.verify[0]
    out = tmp_path / "out"
    for f in ("ad.srt", "ad.vtt", "ad_script.txt", "script.json"):
        body = (out / f).read_text(encoding="utf-8")
        assert simplified_in(body) == "", f
    assert "希莉亞走過測試圖案。" in (out / "ad.vtt").read_text(encoding="utf-8")
    assert doc["settings"]["lang"] == "zh-TW" and doc["settings"]["dialogue_lang"] == "en"


# --- English mode is untouched --------------------------------------------------------------------

def test_english_mode_untouched():
    s = Settings()
    assert (s.lang, s.dialogue_lang, s.tts_voice, s.tts_backend) == ("en", "en", "af_heart", "mlx")
    n = Narration(s)
    assert (n.WRITE, n.SHORTEN, n.RESTYLE, n.READ_TEXT) == (prompts.WRITE, prompts.SHORTEN, prompts.RESTYLE, prompts.READ_TEXT)
    assert (n.max_tokens, n.short_tokens) == (80, 60)
    assert [n.budget(a) for a in (0.5, 2.0, 10.0)] == [3, 5, 18]
    assert n.shorten_target("Celia opens the lab door slowly", 2.0, 4.0) == 2
    assert n.text_note(["EXIT"]) == 'On-screen text not read yet (read the story-relevant part, e.g. a headline): "EXIT"'
    assert n.problems(["speculation", "credits"]) == "speculation, credits"
    assert pipeline.clean("希莉亞微笑。") == "" and pipeline.clean('"The sniper aims."') == "The sniper aims."
    assert styleguard.check("We see Celia, who seems upset.") == styleguard.check("We see Celia, who seems upset.", lang="en")
    assert not n.credits("導演：某人") and n.credits("Blender Foundation presents")
