"""Deterministic style gate for audio description (no model involved).

Hard rules block a line and force a rewrite; soft rules only flag it for the human describer.
Based on common AD practice: describe what is visible, in the present tense, without
interpretation, camera language or guesses.
"""
import re

HARD = {
    "camera-language": r"\b(we see|we hear|we watch|the camera|camera (?:pans|zooms|cuts)|shot of|the scene shows|on screen we)\b",
    "speculation": r"\b(seems?|seemingly|appears? to|apparently|probably|perhaps|maybe|possibly|it looks like|presumably|likely)\b",
    "first-person": r"\bI\b(?=\s+(?:am|was|have|had|see|saw|think|hear|notice|feel|can|will|would|do|did|know)\b)|\bI['’](?:m|ve|d|ll)\b|\b(?i:we|us|our)\b",
}
SOFT = {
    "inner-state": r"\b(sad|happy|angry|upset|worried|nervous|scared|afraid|excited|confused|annoyed|frustrated|guilty|jealous|in love|exhausted|exhaustion|tired|weary|relieved|determined|hopeful|desperate|bored)\b",
    "evaluative": r"\b(beautiful|ugly|stunning|amazing|terrible|creepy|disgusting|gorgeous)\b",
    "simile": r"\bas if\b",
}


# Traditional Chinese (zh-TW). Same rule names as English, so attempts and flags read the same.
# Camera language is hard only when the film's own picture, shot or scene is the subject. The same words also
# tell what happens inside the film (a monitor switching feeds, a hologram fading out, a smile fading), so
# those are a soft flag for the describer (maybe-camera-language): see _zh_camera.
_SLOWLY = r"(?:(?:慢慢|緩緩|漸漸|逐漸)地?)?"
ZH_HARD = {
    # always about the film: 鏡頭, 特寫, the scene changing; 切到 and 淡出/淡入 opening a sentence (切到屋頂，…;
    # 淡出。). Inside a sentence 切到 is also "cut" (刀子切到手指). 畫面 is decided by _zh_camera.
    "camera-language": rf"我們看到|我們聽到|鏡頭|特寫|場景{_SLOWLY}(?:切|轉|淡)|(?:^|[。！？；])\s*(?:切到|淡[出入])",
    "speculation": r"似乎|好像|可能|大概|彷彿|仿佛|也許|或許|顯然|看似|應該是|想必|恐怕|說不定|疑似",
    "first-person": r"我|咱們",          # 我 covers 我們
}
# 畫面 (the picture) in, cut, turning or fading: the film's picture (hard), unless a device word comes right
# before it (螢幕畫面轉成紅色, 監視器的畫面切換到走廊, 大螢幕上的畫面一轉): then it is a screen in the film.
_ZH_PICTURE = re.compile(rf"畫面(?:[中上裡內]|一?(?:切|轉|淡)|{_SLOWLY}(?:切|轉|淡))")
_ZH_DEVICE = re.compile(r"(?:螢幕|熒幕|銀幕|屏幕|顯示器|顯示屏|監視器|監控|監視|電腦|筆電|手機|平板|電視|投影|全像|全息|影像|"
                        r"雷達|攝影機|相機|瞄準鏡|望遠鏡|夜視鏡|儀表板|控制台)[上裡中內]?的?$")
# soft: 淡出/淡入 with something in the film as the subject (全息影像淡出, 她的笑容淡出了; not after an adjective
# ending in 淡: 清淡入口, 冷淡出門, 淡淡出聲), 切換到 opening a sentence (切換到夜視模式)
_ZH_MAYBE_CAMERA = re.compile(r"(?<![清冷平黯暗慘輕素恬淺淡])淡[出入]|(?:^|[。！？；])\s*切換到")
ZH_SOFT = {
    "inner-state": r"開心|難過|害怕|傷心|悲傷|高興|快樂|生氣|憤怒|緊張|擔心|焦慮|不安|興奮|沮喪|失望|困惑|疑惑|惱怒|"
                   r"煩躁|心煩|內疚|愧疚|嫉妒|疲憊|疲倦|疲累|放心|鬆了一口氣|絕望|無聊|恐懼|驚慌|感動",
    "evaluative": r"美麗|漂亮|醜陋|驚人|可怕|恐怖|噁心|令人驚嘆|壯觀|迷人",
    "simile": r"宛如|猶如|如同|好似",
}


def _zh_camera(line: str):
    """'hard', 'soft' (maybe-camera-language) or None for camera language in a Chinese line."""
    if re.search(ZH_HARD["camera-language"], line):
        return "hard"
    soft = False
    for m in _ZH_PICTURE.finditer(line):
        if not _ZH_DEVICE.search(line, 0, m.start()):
            return "hard"
        soft = soft or m.group(0)[2] not in "中上裡內"      # a device's picture changing; 螢幕畫面上 is just where
    return "soft" if soft or _ZH_MAYBE_CAMERA.search(line) else None
# what RESTYLE_ZH is told to fix, per hard rule
ZH_PROBLEMS = {"camera-language": "鏡頭語言", "speculation": "猜測用語", "first-person": "第一人稱", "credits": "唸了製作名單"}
_ZH_QUOTED = re.compile(r"「[^」]*」|『[^』]*』|“[^”]*”|\"[^\"]*\"")


def check_zh(line: str, max_chars: int | None = None, exempt=()):
    """check() for a Traditional Chinese line. Quoted text and on-screen texts read verbatim are
    removed first; a line over 1.6 x its budget (in characters, see zh.length) is flagged long.
    The prompts (WRITE_ZH, READ_TEXT_ZH, zh.text_note) put on-screen text read out, also a translation,
    in 「」: 螢幕上寫著：「希莉亞，我愛你的機械手」。 is a faithful reading, not first person. A translation
    left unquoted cannot be told from narration, so it is judged like narration.
    Camera language is hard only with the film's picture, shot or scene as the subject (畫面轉黑, 場景轉到碼頭,
    切到屋頂); a screen, hologram or person in the film doing the same (監視器畫面切換到走廊, 全息影像淡出,
    切換到夜視模式) gets the soft flag maybe-camera-language instead."""
    from . import zh
    hard, soft = [], []
    line = _ZH_QUOTED.sub(" ", line)
    for t in exempt or ():
        if zh.has_cjk(t):
            for v in {t.strip(), zh.to_tw(t.strip())}:
                if len(v) >= 2:
                    line = line.replace(v, " ")
        else:
            words = [re.escape(w) for w in _norm(t).split() if w]
            if len(words) >= 2:
                line = re.sub(r"\W+".join(words), " ", line, flags=re.I)
    camera = _zh_camera(line)
    for k, pat in ZH_HARD.items():
        hit = camera == "hard" if k == "camera-language" else re.search(pat, line)
        if hit:
            hard.append(k)
    for k, pat in ZH_SOFT.items():
        if re.search(pat, line):
            soft.append(k)
    if camera == "soft":
        soft.append("maybe-camera-language")
    if max_chars and zh.length(line) > max_chars * 1.6:
        soft.append("long")
    return hard, soft


def _norm(t: str) -> str:
    return re.sub(r"[^a-z0-9 ]", " ", t.lower())


def check(line: str, max_words: int | None = None, exempt=(), lang: str = "en"):
    """Return (hard, soft) rule names. `exempt` holds on-screen texts the line may read verbatim:
    they are removed before the rules run, so a caption containing "we" is not first person.
    lang zh-TW: the Traditional Chinese rules (check_zh); max_words is then a budget in characters."""
    from .zh import is_zh
    if is_zh(lang):
        return check_zh(line, max_words, exempt)
    hard, soft = [], []
    # quoted text is read verbatim, not judged; a single quote inside a word (Celia's) is an apostrophe
    line = re.sub(r"[\"“][^\"”]*[\"”]|(?<![A-Za-z])['‘][^'’]{3,}['’](?![A-Za-z])", "", line)
    for t in exempt or ():
        words = [re.escape(w) for w in _norm(t).split() if w]
        if len(words) >= 2:
            line = re.sub(r"\W+".join(words), " ", line, flags=re.I)
    low = line.lower()
    for k, pat in HARD.items():
        flags = 0 if k == "first-person" else re.I
        if re.search(pat, line if k == "first-person" else low, flags):
            hard.append(k)
    for k, pat in SOFT.items():
        if re.search(pat, low):
            soft.append(k)
    if max_words and len(line.split()) > max_words * 1.6:
        soft.append("long")
    return hard, soft


STOP = set("a an the of and or to in on at with from by for his her their its is are as into onto over under up down".split())


def content_words(line: str):
    return {w for w in re.findall(r"[a-z']+", line.lower()) if w not in STOP}


def is_repeat(line: str, recent, threshold: float = 0.5, lang: str = "en") -> bool:
    """True when a draft mostly re-says one of the last lines (Jaccard on content words;
    on character bigrams for a Chinese line, see zh.units)."""
    from . import zh
    if zh.is_zh(lang):
        return zh.is_repeat(line, recent, threshold)
    a = content_words(line)
    for prev in recent[-2:]:
        b = content_words(prev)
        if a and b and len(a & b) / len(a | b) >= threshold:
            return True
    return False
