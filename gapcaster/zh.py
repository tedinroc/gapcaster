"""Traditional Chinese (zh-TW, Taiwan usage) narration helpers: script conversion, length counting,
overlap for repeat detection and the on-screen-text gate, and the Kokoro-82M-v1.1-zh settings.

Needs the optional extra: pip install -e '.[zh]' (OpenCC, misaki[zh]). English mode never imports it.
"""
import functools
import re
import threading

ZH_REPO = "hexgrad/Kokoro-82M-v1.1-zh"
# the two voices the model card uses for its own samples (samples/HEARME_zf_001.wav, HEARME_zm_010.wav)
ZH_VOICES = {"female": "zf_001", "male": "zm_010"}
DEFAULT_VOICE = ZH_VOICES["female"]

# Budget for one line: floor(available seconds x CHARS_PER_SEC) characters, clamped to BUDGET_MIN..BUDGET_MAX.
# ASSUMPTION (docs/eval-protocol.md section 2.9): 4.0 characters per second is a first guess, not a measurement of Taiwanese
# AD. The duration Kokoro actually speaks still decides whether a line fits.
CHARS_PER_SEC = 4.0
BUDGET_MIN, BUDGET_MAX = 4, 40

CJK = "㐀-䶿一-鿿豈-﫿"
_CJK_RE = re.compile(f"[{CJK}]")
_CJK_RUN = re.compile(f"[{CJK}]+")
_LATIN_OR_NUM = re.compile(r"[A-Za-z]+(?:['’][A-Za-z]+)*|\d+(?:[.,]\d+)*")

_cc, _cc_lock = {}, threading.Lock()


def is_zh(lang) -> bool:
    """True for a Chinese narration language code (zh-TW and its spellings)."""
    return str(lang or "").lower().replace("_", "-") in ("zh", "zh-tw", "zh-hant", "zh-hant-tw")


def asr_language(code):
    """Whisper language for a dialogue language code: zh-TW -> zh, 'auto' (or empty) -> None (detect)."""
    c = str(code or "").strip()
    if not c or c.lower() == "auto":
        return None
    return "zh" if is_zh(c) else c.lower()


def _convert(config: str, text: str) -> str:
    with _cc_lock:     # one converter per config, shared by the writing threads
        if config not in _cc:
            import opencc
            _cc[config] = opencc.OpenCC(config)
        return _cc[config].convert(text)


_URO_OR_EXT_A = re.compile("[㐀-䶿一-鿿]")      # not the compatibility block (clean() unifies those first)

# Characters OpenCC's s2tw would change that are NOT evidence of Simplified script, from opencc 1.4.2's own tables
# (dumped with its opencc_dict tool; tests/test_zh_fixes.py checks each one still behaves this way):
# - shared: valid Traditional characters that STCharacters also lists as a Simplified form and converts by
#   default (干擾 / 干净, 皇后 / 以后, 公里 / 这里, 范先生 / 模范, 台北 / 台风). STCharacters lists 22 more
#   (万广厂价极种确适据云叶苹帘柜愿杠蜡腊淀膻荐筑) that Taiwan text does not write in their Traditional sense
#   outside a few words OpenCC's phrase table keeps (万俟, 拮据, 人云亦云, 筑波): those count as Simplified.
_SHARED = "㐹丑丰于亘仆伙余佣党准几凶划占厘台吁后咨咸夸尸岩岳干征挂斗朴杰涂涌游熏胜腌范虫蚝蝎跖辟郁采里雇"
# - Traditional variants that the Taiwan table (TWVariants) rewrites (污 -> 汙, 泄 -> 洩); Taiwan writes both;
_TW_VARIANT_FORMS = "幺棱檐污泄潨痹睾踊"
# - characters STCharacters lists as Simplified-only that Taiwan text also writes (發霉, 恒, 羡慕, 晒, 洒, 栖息).
_TW_ALSO = "霉肴凄炖羡瓮栖恒昵晒洒"
_NOT_SIMPLIFIED = frozenset(_SHARED + _TW_VARIANT_FORMS + _TW_ALSO)
_TW_KEEP_IF_MIXED = frozenset(_TW_VARIANT_FORMS + _TW_ALSO)

# Mainland words written in characters that are fine in Traditional script, so no character conversion catches
# them, with the word Taiwan uses. A short, curated list (not OpenCC's s2twp phrase table, which rewrites ordinary
# words: 打開 -> 開啟, 文件 -> 檔案, 對象 -> 物件). Lookarounds keep the words that only contain the sequence:
# 電視頻道, 監視頻率; 出租車輛; 控制造成, 抵制造成, 一國兩制造成 (a word ending in 制, then 造成); 皇后面前,
# 王后來了; 這里長 (this borough chief); 貝里面對, 鄰里面臨.
# Applied to the whole line, also to text that was Traditional already: none of these is Taiwan usage.
# The first four catch a Traditional line that slipped into Simplified on a character both scripts have
# (四十年后, 房間里, 躲在里面, 几個, 瞄准), which the character rule cannot see; only in contexts where the Taiwan
# meaning of 后 (queen), 里 (borough, li; also common in names: 貝里), 几 (茶几) or 准 (permit) does not fit.
# Alternatives that share a start are listed longest first (顯示屏幕 before 顯示屏: otherwise 顯示屏幕 -> 螢幕幕).
# Every replacement is final (no pattern matches inside it), so to_tw stays idempotent.
TW_WORDS = (
    (re.compile(r"(?<=[以之然最背身前午今往向年此日落先而隨])后|(?<![皇王太天影歌母])后(?=[面來退方])"), "後"),
    (re.compile(r"(?<=[這那哪子間心手眼家屋房城夜夢霧雨谷河袋箱盒杯鍋碗湯廳室群暗樓懷])里(?![長民程鄰])"
                r"|(?<=[在從往到進躲出])里(?=[面頭邊])"), "裡"),
    (re.compile(r"(?<!茶)几(?=[乎個架下分位隻天秒步名輛件次張條把塊顆聲年頁層排])"), "幾"),
    (re.compile(r"(?<=[瞄對校標精])准|(?<![批核獲恩])准(?=[備確時])"), "準"),
    (re.compile(r"視頻(?=通話|會議|聊天|電話)"), "視訊"),
    (re.compile(r"(?<![電監注凝窺])視頻(?![道率寬段譜])"), "影片"),
    (re.compile(r"顯示屏幕|顯示屏|屏幕"), "螢幕"),
    (re.compile(r"軟件"), "軟體"),
    (re.compile(r"硬件"), "硬體"),
    (re.compile(r"鼠標"), "滑鼠"),
    (re.compile(r"U盤"), "隨身碟"),
    (re.compile(r"出租車(?![輛位庫行])"), "計程車"),
    (re.compile(r"公交車"), "公車"),
    # not after a character that ends a word in 制 (控制, 抵制, 受制, 一國兩制, 世襲制, 雙軌制…) before 造成
    (re.compile(r"(?<![控限體機抑壓管編強節克專牽遏法學稅幣公英市舊新改定反自宰鉗箝規建軍兵官"
                r"抵受兩挾轄統禁扼調襲軌])制造"), "製造"),
    (re.compile(r"(?<!刺)激光"), "雷射"),
    (re.compile(r"筆記本電腦"), "筆記型電腦"),
    (re.compile(r"打印機"), "印表機"),
    (re.compile(r"網絡"), "網路"),
    (re.compile(r"短信"), "簡訊"),
)


def _taiwan_words(text: str) -> str:
    for pat, tw in TW_WORDS:
        text = pat.sub(tw, text)
    return text


@functools.lru_cache(maxsize=None)
def _traditional_only(c: str) -> bool:
    """A character that exists only in Traditional script (t2s changes it): 製, 們, 擾, 頭 (not 制, 干, 台, 著)."""
    return bool(_CJK_RE.match(c)) and _convert("t2s", c) != c


@functools.lru_cache(maxsize=None)
def simplified_only(c: str) -> bool:
    """A character that only Simplified script writes: 们, 这, 开, 发, 着, 么 (not 干, 后, 台, 里, 范, 床, 恒).
    One that t2s keeps, that s2tw changes, and that Taiwan text never writes (_NOT_SIMPLIFIED)."""
    return (bool(_URO_OR_EXT_A.match(c)) and c not in _NOT_SIMPLIFIED
            and _convert("t2s", c) == c and _convert("s2tw", c) != c)


def _convert_run(run: str, mixed: bool) -> str:
    """One CJK run to Traditional, as a whole: made fully Simplified first (tw2s, so a run that mixes both
    scripts, 頭发 or 干擾这, still meets OpenCC's phrase table: 頭髮, 干擾這), then OpenCC s2tw (characters,
    with phrases only to choose between Traditional characters: 头发 -> 頭髮, 一只 -> 一隻, 以后 -> 以後;
    Taiwan variant forms; no Taiwan phrase table). Both steps map character for character, so position i of
    the result is the Traditional form of position i of the input, and some characters are kept as written:
    - one that only exists in Traditional script (the phrase match can miss: 機器人製造 would come back as
      機器人制造);
    - 台, which s2tw turns into 臺 although Taiwan writes both (台風 -> 颱風 and 吧台 -> 吧檯 do change);
    - in a line that mixes both scripts, a form Taiwan writes too (污, 霉, 恒: _TW_VARIANT_FORMS, _TW_ALSO).
    A shared character (干, 后, 里, 范) takes OpenCC's reading of the run: in a mixed run that can be wrong
    for a name no phrase covers (范先生站在窗边 -> 範先生站在窗邊)."""
    back = _convert("s2tw", _convert("tw2s", run))
    if len(back) != len(run):       # not seen with opencc 1.4.2's tables; then the run is taken whole
        return back
    keep = _TW_KEEP_IF_MIXED if mixed else ()
    return "".join(a if _traditional_only(a) or (a == "台" and b == "臺") or a in keep else b for a, b in zip(run, back))


def _script_counts(text: str, names=()):
    """(Simplified-only, Traditional-only) character counts of a text, not counting the characters of
    `names`: a cast name the prompt shows in Traditional (希莉亞, 湯姆) is copied as shown by a model that
    otherwise writes Simplified, so it says nothing about the script the model was writing in."""
    for n in sorted({str(n) for n in names or () if n}, key=len, reverse=True):
        text = text.replace(n, " ")
    return sum(map(simplified_only, text)), sum(map(_traditional_only, text))


def to_tw(text: str, names=()) -> str:
    """Traditional Chinese in Taiwan usage, whatever script the model replied in. Text that is already
    Traditional comes back unchanged (apart from TW_WORDS); idempotent.

    - No character that only Simplified script writes (simplified_only): the text is Traditional (or uses
      shared characters only) and is left as written, so 打開, 文件, 干擾, 皇后, 范先生, 台北 stay.
    - Otherwise the majority decides: Simplified-only characters against characters that only Traditional
      writes (_traditional_only). The characters of `names` (the cast's name_zh) count for neither side.
      - Simplified (at least as many Simplified-only characters; a tie counts as Simplified, because the
        text did slip and a Traditional name copied from the prompt is the usual Traditional-only character
        in such a reply): every CJK run is converted (_convert_run), a run of shared characters too
        (片刻以后，希莉亚走开 -> 片刻以後，希莉亞走開; 希莉亞走进房间，里面很暗 -> …，裡面很暗).
      - Traditional with slips (more Traditional-only characters): only the runs that contain a
        Simplified-only character are converted, each as a whole; the other runs stay as written.
    A run is a maximal stretch of CJK characters (punctuation, spaces, Latin letters and digits end it).
    Finally TW_WORDS replaces Mainland words that no character conversion can see (视频 -> 視頻 -> 影片)."""
    if not text or not _CJK_RE.search(text):
        return text
    if any(simplified_only(c) for c in text):
        s, t = _script_counts(text, names)
        mixed = t > s

        def run(m):
            r = m.group(0)
            return _convert_run(r, mixed) if not mixed or any(simplified_only(c) for c in r) else r
        text = _CJK_RUN.sub(run, text)
    return _taiwan_words(text)


def to_g2p(text: str) -> str:
    """Simplified characters for the Chinese G2P only (jieba and pypinyin work on Simplified text: on
    Traditional input they mis-segment and misread 銀行, 乾淨, 干擾). Character-level (tw2s), so
    Taiwan wording (滑鼠, 影片) is kept and spoken as written; the line, SRT and VTT stay Traditional."""
    if not text or not _CJK_RE.search(text):
        return text
    return _convert("tw2s", text)


def has_cjk(text: str) -> bool:
    return bool(_CJK_RE.search(text or ""))


def length(text: str) -> int:
    """Length of a Chinese line for budgets: CJK characters, plus one per Latin word or number.
    Punctuation and spaces do not count."""
    return len(_CJK_RE.findall(text or "")) + len(_LATIN_OR_NUM.findall(text or ""))


STOP = set("a an the of and or to in on at with from by for his her their its is are as into onto over under up down".split())


def units(text: str):
    """Comparison units of a line: CJK character bigrams (a lone character counts as itself) and
    lower-case Latin words other than function words. Chinese has no spaces, so word overlap
    (the English measure) would find nothing; bigrams stand in for words."""
    out = set()
    for run in _CJK_RUN.findall(text or ""):
        if len(run) == 1:
            out.add(run)
        out.update(run[i:i + 2] for i in range(len(run) - 1))
    out.update(w for w in re.findall(r"[a-z']+", (text or "").lower()) if w not in STOP)
    return out


def is_repeat(line: str, recent, threshold: float = 0.5) -> bool:
    """True when a draft mostly re-says one of the last two placed lines (Jaccard on units())."""
    a = units(line)
    for prev in recent[-2:]:
        b = units(prev)
        if a and b and len(a & b) / len(a | b) >= threshold:
            return True
    return False


# a line that reads a translated caption or sign usually names it: 字卡：四十年後。招牌寫著「出口」。
READ_CUE = re.compile(r"字卡|標題|招牌|告示|標語|看板|字樣|字幕|螢幕上(?:的字|寫著|顯示)|寫著|寫道|印著|顯示著")


def reads_text(story, line: str) -> bool:
    """The on-screen-text gate for a Chinese line: does it read at least one of the unread texts?
    Chinese text: a shared character bigram. Text in another script (an English title card): either
    a shared word (read verbatim) or a reading cue such as 字卡 / 寫著 (translated, which no
    deterministic check can match word for word; the verifier still checks it against the facts)."""
    mine = units(line)
    for u in story:
        if has_cjk(u):
            if units(to_tw(u)) & mine:
                return True
        elif {w for w in re.findall(r"[a-z']+", u.lower()) if w not in STOP} & mine or READ_CUE.search(line):
            return True
    return False


_PREFIX = re.compile(r"^(?:旁白|口述影像|口述|AD)\s*[:：]\s*")
# look-alikes a model sometimes writes (seen: 城巿 with 巿 U+5DFF "fú" for 市, which the voice then misreads)
_LOOKALIKE = str.maketrans({"巿": "市"})


def _unconfuse(t: str) -> str:
    import unicodedata
    t = t.translate(_LOOKALIKE)
    # CJK compatibility ideographs (U+F900-FAFF) to their unified forms; punctuation is left as written
    return "".join(unicodedata.normalize("NFKC", c) if "豈" <= c <= "﫿" else c for c in t)
_COUNT = re.compile(r"\s*[（(]\s*(?:共|約)?\s*\d+\s*(?:個)?字\s*[)）]\s*$")
_PAIRS = (("「", "」"), ("『", "』"), ("“", "”"), ('"', '"'))


def _plain(t: str) -> str:
    return " ".join(re.findall(r"[0-9a-z]+", (t or "").lower()))


def clean(reply: str, verbatim=(), names=()) -> str:
    """A model reply as one Traditional Chinese line; '' when it is unusable: empty, SKIP, reasoning only, or
    no Chinese character at all (the model drifted into English, which the Chinese voice would then read out:
    English mode drops a reply without Latin letters the same way). The one exception is a reply that is
    exactly one of `verbatim`, the slot's unread on-screen texts, read as written (EXIT, 40 YEARS LATER;
    case and punctuation aside); the pipeline passes them for every reply it cleans for a slot.
    `names` (the cast's name_zh) go to to_tw, where they do not count as evidence of either script. The
    pipeline does not pass them yet; there a reply with one copied name and one Simplified-only character
    is a tie, which to_tw already treats as Simplified."""
    t = reply.rsplit("</think>", 1)[-1] if "</think>" in reply else reply
    if "<think>" in t:
        return ""
    lines = [x.strip() for x in t.strip().splitlines() if x.strip()]
    t = lines[0] if lines else ""
    t = _COUNT.sub("", _PREFIX.sub("", t.strip().strip('"').strip())).strip()
    for a, b in _PAIRS:      # a reply wrapped whole in quotes; keep quotes that open inside the line
        if len(t) > 2 and t.startswith(a) and t.endswith(b) and t.count(a) == 1 and t.count(b) == (2 if a == b else 1):
            t = t[1:-1].strip()
    if not t or re.fullmatch(r"skip\W*", t, re.I):
        return ""
    t = _unconfuse(t)
    if not has_cjk(t):
        return t if _plain(t) and any(_plain(t) == _plain(v) for v in verbatim or ()) else ""
    return to_tw(t, names)


def budget(avail: float, chars_per_sec: float = CHARS_PER_SEC) -> int:
    import math
    return max(BUDGET_MIN, min(BUDGET_MAX, math.floor(avail * chars_per_sec)))


def text_note(unread) -> str:
    if not unread:
        return ""
    return ("畫面上還沒唸過的文字（唸出和故事有關的部分，例如標題；外文請翻成繁體中文；唸出的文字放在「」裡）："
            + " | ".join(f"「{u}」" for u in unread))


def cast_names(cast) -> str:
    """Chinese name -> English name pairs, for the verifier (facts are in English)."""
    rows = [f"{c['name_zh']} = {c['name']}" for c in cast or () if c.get("name_zh")]
    return "; ".join(rows) or "(none)"


def rush_speed(speed: float):
    """Speed callable for Kokoro-82M-v1.1-zh. The model rushes long inputs (little training data
    beyond about 100 phoneme tokens); the model card's own sample script (samples/make_zh.py)
    slows them down linearly from 1.0 at 83 tokens to 0.8 at 183. The ladder speed multiplies that.
    (The sample script also speeds everything up by 1.1; that tempo choice is not copied.)"""
    def f(len_ps: int) -> float:
        k = 1.0 if len_ps <= 83 else (1 - (len_ps - 83) / 500 if len_ps < 183 else 0.8)
        return speed * k
    return f


_lex, _lex_lock = [], threading.Lock()


def spelled_words(text: str):
    """Latin words of a Chinese line that the TTS will spell letter by letter, because misaki's English
    lexicon does not know them and espeak-ng is never used for Chinese (e.g. the names Thom, Celia).
    The writer flags them for the describer; a cast entry's name_zh avoids them. [] when misaki is missing."""
    words = re.findall(r"[A-Za-z]+(?:['’][A-Za-z]+)*", text or "")
    if not words:
        return []
    with _lex_lock:
        if not _lex:
            try:
                from misaki import en
            except ImportError:
                return []
            _lex.append(en.G2P(trf=False, british=False, fallback=None, unk=""))
        g2p = _lex[0]
        return [w for w in dict.fromkeys(words) if not g2p(w)[0].strip()]


def english_phonemes():
    """en_callable for English words inside Chinese lines (names, an English sign read verbatim).
    misaki's English lexicon (gold and silver dictionaries with the spaCy tagger), as in the model
    card's make_zh.py, but WITHOUT the espeak-ng fallback (espeak-ng is GPL-3.0 and stays an
    English-only runtime dependency): a word the lexicon does not know is spelled letter by letter."""
    from misaki import en
    g2p = en.G2P(trf=False, british=False, fallback=None, unk="")
    g2p.fallback = lambda tk: g2p.lexicon.get_NNP(tk.text)
    lock = threading.Lock()

    def call(text: str) -> str:
        with lock:
            ps, _ = g2p(text)
        return ps.strip()
    return call
