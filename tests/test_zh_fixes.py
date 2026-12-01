"""Fixes from the zh-mode review: the OpenCC guard (zh.to_tw) leaves Traditional text alone and converts
Simplified runs as a whole; a reply without Chinese is dropped; translated on-screen text goes in 「」;
more hedging and camera words in the Chinese gate; approved/ exports of a zh-TW run are converted;
the cast sheet's Chinese names match the film's official Traditional Chinese subtitles.
Second round: curated words longest first (顯示屏幕 -> 螢幕, not 螢幕幕) and more X制造成 near misses; the
script is decided by majority with the cast's names neutral; camera words about a screen or thing in the film
are a soft flag, not a hard block; the pipeline passes a slot's unread on-screen texts to zh.clean."""
import importlib.util
import json
import re
import threading
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf
import yaml

from gapcaster import export, pipeline, prompts, styleguard, zh

HAVE_OPENCC = importlib.util.find_spec("opencc") is not None
pytestmark = pytest.mark.skipif(not HAVE_OPENCC, reason="needs the [zh] extra (opencc)")

# Realistic audio-description lines already in Traditional Chinese (Taiwan usage). Every one must come back
# unchanged. They hold the words the old s2twp guard broke (打開 -> 開開, 文件 -> 檔案, 對象 -> 對件,
# 范先生 -> 範先生, 用戶, 聲明, 循環, 在線, 項目, 壁紙, 拷貝, 綁定), shared characters in their Traditional
# sense (干擾, 皇后, 台北, 公里, 里長, 游泳, 岩石, 斗篷, 茶几, 凶手, 雇主, 批准, 不准), Taiwan forms OpenCC
# lists as variants (污水, 發霉, 秘密, 床), and near misses of the curated word list (電視頻道, 管制造成,
# 皇后面前, 王后來到, 貝里面對, 三海里, 水里鄉).
TRADITIONAL = [
    "希莉亞打開實驗室的門，走進昏暗的走廊。", "湯姆打開箱子，拿出一把傘。", "她打開冰箱，拿出一瓶牛奶。",
    "門緩緩打開，一道光照進房間。", "老人把一份文件放在桌上。", "守衛翻閱桌上的文件。",
    "范先生站在窗邊，望著街道。", "她和約會對象坐在咖啡廳裡。", "螢幕上跳出一行字：「用戶已登出」。",
    "市長在台上宣讀一份聲明。", "無人機在城市上空循環巡邏。", "螢幕右上角亮著「在線」兩個字。",
    "白板上寫著項目清單。", "電腦桌面的壁紙是一片海灘。", "他把檔案拷貝到隨身碟裡。",
    "螢幕顯示帳號已綁定。", "湯姆把干擾器放在桌上。", "他把乾淨的毛巾掛在樹幹上。",
    "臺北的夜市裡，皇后只有一碗麵。", "一台老舊的計程車停在台北車站前。", "舞台上的燈光一盞盞熄滅。",
    "前方三公里處冒出黑煙。", "里長拿著大聲公走過巷口。", "一隻黑貓跳上窗台。",
    "孩子們在河裡游泳。", "守衛趴在岩石後面，舉起手電筒。", "老人披著灰色斗篷，站在雨中。",
    "她把汽油倒進漏斗。", "機器人大軍征服了整座城市。", "雇主遞給他一個信封。",
    "咖啡的香氣濃郁，她閉上眼睛。", "凶手戴著手套，悄悄關上門。", "兩人在湖上划船。",
    "茶几上擺著一杯冷掉的茶。", "岳父拍拍湯姆的肩膀。", "小丑在廣場上吹氣球。",
    "字卡：機器人製造殺手。", "電視頻道正在播放新聞。", "電力管制造成全城停電。",
    "她把秘密藏在床底下。", "山峰被白雪覆蓋。", "群眾聚集在廣場上。",
    "污水從管線裡流出來。", "牆角發霉的地方長出黑斑。", "雨水沿著屋簷滴落。",
    "陽台上曬著幾件衣服。", "湯姆看著她，什麼也沒說。", "他們躲在橋下，等待天黑。",
    "機器人的手臂裡藏著一把鑰匙。", "她把麵條倒進鍋裡。", "他準備好行李，走出大門。",
    "餘下的士兵退回碉堡。", "傑克推開沉重的鐵門。", "海浪湧上岸邊。",
    "她把頭髮綁成馬尾。", "松樹下坐著一個老人。", "山谷裡迴盪著鐘聲。",
    "幾架無人機掠過屋頂。", "他把錶調慢了五分鐘。", "字卡：四十年後。",
    "報紙標題：「機器人專家打造殺手機器人」。", "檯燈下放著一本筆記。", "颱風夜，街上空無一人。",
    "他按照程序檢查每一扇門。", "群眾舉牌支持她。", "警察搜索每一個房間。",
    "她在湯裡添加鹽巴。", "一架直升機降落在台灣海峽的油井平台上。", "希莉亞的機械手握住欄杆，指節發出喀喀聲。",
    "湯姆跪在地上，雙手抱頭。", "一群黑衣士兵沿著運河奔跑。", "天空飄著灰色的雪，遠處的大樓冒出火光。",
    "她轉身，背影消失在濃霧裡。", "螢幕上的倒數停在零。", "老人把照片翻過來，背面寫著一行字。",
    "兩名科學家盯著控制台上的數據。", "機器人的眼睛亮起紅光。", "守衛按下開關，螺絲掉在地上。",
    "橋的另一端站著一個穿紅外套的女人。", "她把戒指放回盒子裡，蓋上蓋子。", "貝里戴上耳機，敲了幾下鍵盤。",
    "王后來到大廳，侍衛低頭行禮。", "皇后面前跪著一名士兵。", "天后方才走下舞台。",
    "屋子裡窗明几淨，茶几上擺著一束花。", "市長批准了計畫，核准時間是明天。", "貝里面對螢幕，手指停在鍵盤上。",
    "船駛過三海里外的燈塔。", "他們開車經過水里鄉的山路。", "直升機飛往德里。",
    "萬里無雲，一架無人機劃過天空。", "鄰里的居民站在巷口張望。", "里長把公告貼在布告欄上。",
    "他不准任何人進入房間。", "希莉亞把遙控器瞄準無人機，按下按鈕。", "門上亮著 EXIT，Thom 跑過去。",
    # second round: a word ending in 制 before 造成, 里 after 鄰, a screen in the film
    "民眾抵制造成銷量下滑。", "他們處處受制造成僵局。", "鄰里面臨拆遷，居民聚在巷口。", "控制台的螢幕亮起來。",
]

# Ordinary Traditional words that OpenCC's Taiwan phrase table (TWPhrases, used by s2twp) rewrites, each of
# which the old guard spliced into a non-word or changed (the review put all 818 keys in a sentence: 155 broke).
TWPHRASES_KEYS = ["打開", "文件", "對象", "用戶", "聲明", "循環", "在線", "項目", "壁紙", "拷貝", "綁定", "支持",
                  "搜索", "程序", "添加", "社區", "地址", "創建", "連接", "設置", "保存", "發送", "運行", "窗口",
                  "觸摸", "剪切", "查找", "查看", "數據", "數字", "信號", "通信", "實例", "模擬", "高級", "代碼",
                  "聯繫", "訪問", "截取", "圖像", "消息", "登錄", "激活", "智能", "刷新", "菜單", "公元", "塑料",
                  "奶酪", "B超", "範式", "默認", "芯片", "黑客"]

# Simplified replies (no character that only Traditional writes): every run converted with OpenCC s2tw,
# phrases choosing between Traditional characters, 台 kept, plus the curated Taiwan words.
SIMPLIFIED = [
    ("希莉亚推开实验室的门。", "希莉亞推開實驗室的門。"),
    ("汤姆打开箱子，拿出一把伞。", "湯姆打開箱子，拿出一把傘。"),     # 打開, not s2twp's 開啟
    ("她打开冰箱，拿出一瓶牛奶。", "她打開冰箱，拿出一瓶牛奶。"),
    ("门缓缓打开，一道光照进房间。", "門緩緩打開，一道光照進房間。"),
    ("老人把一份文件放在桌上。", "老人把一份文件放在桌上。"),         # 文件 stays a paper document
    ("她和约会对象坐在咖啡厅里。", "她和約會對象坐在咖啡廳裡。"),
    ("片刻以后，希莉亚走开。", "片刻以後，希莉亞走開。"),           # a run of shared characters only
    ("他的头发被风吹乱。", "他的頭髮被風吹亂。"),
    ("一只黑猫跳上窗台。", "一隻黑貓跳上窗台。"),                   # 台 kept (s2tw: 窗臺)
    ("台风夜，街上空无一人。", "颱風夜，街上空無一人。"),
    ("湖面上漂着几片叶子。", "湖面上漂著幾片葉子。"),
    ("这里是一片废墟。", "這裡是一片廢墟。"),
    ("守卫趴在岩石后面，举起手电筒。", "守衛趴在岩石後面，舉起手電筒。"),
    ("老人干净利落地收起伞。", "老人乾淨利落地收起傘。"),
    ("机器人的眼睛亮起红光。", "機器人的眼睛亮起紅光。"),
    ("他们在河里游泳。", "他們在河裡游泳。"),
    ("一台出租车停在路边。", "一台計程車停在路邊。"),
    ("屏幕上播放着一段视频。", "螢幕上播放著一段影片。"),
    ("他用鼠标点开软件。", "他用滑鼠點開軟體。"),
    ("U盘插在电脑上", "隨身碟插在電腦上"),
    ("机器人制造杀手。", "機器人製造殺手。"),                       # OpenCC alone leaves 制造 here
    ("电视频道正在播放新闻。", "電視頻道正在播放新聞。"),
    ("激光从无人机射出。", "雷射從無人機射出。"),
    ("希莉亚推开门，Thom 举起伞。", "希莉亞推開門，Thom 舉起傘。"),
    ("我们看到镜头里的软件和视频，鼠标在屏幕上。", "我們看到鏡頭裡的軟體和影片，滑鼠在螢幕上。"),
]

# A Traditional reply that slipped into Simplified: only the runs with a Simplified-only character change.
MIXED = [
    ("希莉亞打开實驗室的門。", "希莉亞打開實驗室的門。"),
    ("湯姆把干擾器放在桌上，转身离开。", "湯姆把干擾器放在桌上，轉身離開。"),   # 干擾 untouched
    ("她的頭发被風吹亂。", "她的頭髮被風吹亂。"),                             # phrase seen through tw2s
    ("機器人製造这些零件。", "機器人製造這些零件。"),                         # 製 kept as written
    ("台北的街頭，人们匆匆走过。", "台北的街頭，人們匆匆走過。"),             # 台北 untouched
    ("我們看到鏡頭裡的软件", "我們看到鏡頭裡的軟體"),
    ("污水从管線裡流出來。", "污水從管線裡流出來。"),                         # 污 kept (s2tw: 汙)
    ("皇后面前跪着一名士兵。", "皇后面前跪著一名士兵。"),
]

# Slips on a character both scripts have, caught by the curated list, and Mainland words in shared characters.
CURATED = [
    ("字卡：四十年后。", "字卡：四十年後。"),
    ("湯姆躲在岩石后面。", "湯姆躲在岩石後面。"),
    ("希莉亞走進房間里。", "希莉亞走進房間裡。"),
    ("這里是一片廢墟。", "這裡是一片廢墟。"),
    ("几架無人機掠過屋頂。", "幾架無人機掠過屋頂。"),
    ("希莉亞把遙控器瞄准無人機。", "希莉亞把遙控器瞄準無人機。"),
    ("一台出租車停在路邊。", "一台計程車停在路邊。"),
    ("機器人制造殺手。", "機器人製造殺手。"),
    ("他打開視頻通話。", "他打開視訊通話。"),
    ("他檢查硬件。", "他檢查硬體。"),
    ("公交車駛過路口。", "公車駛過路口。"),
    ("手機收到一條短信。", "手機收到一條簡訊。"),
    ("筆記本電腦的螢幕亮著。", "筆記型電腦的螢幕亮著。"),
    ("打印機吐出一張紙。", "印表機吐出一張紙。"),
    ("網絡斷了。", "網路斷了。"),
    ("顯示屏上跳出警告。", "螢幕上跳出警告。"),
    # second round: the longest curated word wins (not 螢幕幕), in Traditional and Simplified input
    ("控制台的顯示屏幕亮起來。", "控制台的螢幕亮起來。"),
    ("显示屏幕上出现一行红字。", "螢幕上出現一行紅字。"),
    ("顯示屏幕", "螢幕"),
    ("他們躲在里面。", "他們躲在裡面。"),
    ("希莉亞從里面走出來。", "希莉亞從裡面走出來。"),
    ("降低制造成本。", "降低製造成本。"),
]

# A Simplified reply that copies the cast's Traditional names from the prompt (希莉亞, 湯姆): still Simplified, so
# every run is converted, a run of shared characters too (the review: 里面, 于是 and 仿佛 were left as written).
SIMPLIFIED_WITH_NAMES = [
    ("希莉亞走进房间，里面很暗。", "希莉亞走進房間，裡面很暗。"),
    ("湯姆转过身，于是希莉亞跟上。", "湯姆轉過身，於是希莉亞跟上。"),
    ("希莉亞的身影在雾中，仿佛消失了。", "希莉亞的身影在霧中，彷彿消失了。"),
    ("希莉亞看着湯姆。片刻之后，于是走开。", "希莉亞看著湯姆。片刻之後，於是走開。"),
    ("湯姆回头，后面的士兵追上来。", "湯姆回頭，後面的士兵追上來。"),
]
NAMES = ["希莉亞", "湯姆"]


@pytest.mark.parametrize("line", TRADITIONAL)
def test_traditional_line_comes_back_unchanged(line):
    assert zh.to_tw(line) == line
    assert pipeline.clean(line, "zh-TW") == line          # what every model reply goes through


def test_there_are_at_least_40_traditional_lines():
    assert len(TRADITIONAL) >= 40 and len(set(TRADITIONAL)) == len(TRADITIONAL)


@pytest.mark.parametrize("word", TWPHRASES_KEYS)
def test_taiwan_phrase_table_words_are_left_alone(word):
    for line in (f"他看著{word}，轉身離開。", f"螢幕上寫著「{word}」。", word):
        assert zh.to_tw(line) == line


@pytest.mark.parametrize("simplified,traditional", SIMPLIFIED + MIXED + CURATED)
def test_simplified_and_slips_are_converted(simplified, traditional):
    assert zh.to_tw(simplified) == traditional


@pytest.mark.parametrize("reply,traditional", SIMPLIFIED_WITH_NAMES)
def test_simplified_reply_with_traditional_cast_names_is_converted_whole(reply, traditional):
    all_simplified = reply.replace("希莉亞", "希莉亚").replace("湯姆", "汤姆")
    assert zh.to_tw(reply) == traditional == zh.to_tw(all_simplified)       # names given or not
    assert zh.to_tw(reply, NAMES) == traditional
    assert zh.clean(reply, names=NAMES) == traditional and pipeline.clean(reply, "zh-TW") == traditional


def test_script_is_decided_by_majority_with_cast_names_neutral():
    # two copied names (湯, 亞) against one Simplified-only character (进): Traditional without the names...
    reply = "湯姆和希莉亞走进去，里面很暗。"
    assert zh._script_counts(reply) == (1, 2) and zh._script_counts(reply, NAMES) == (1, 0)
    assert zh.to_tw(reply) == "湯姆和希莉亞走進去，里面很暗。"
    # ... and Simplified once they do not count: the run of shared characters is converted too
    assert zh.to_tw(reply, NAMES) == "湯姆和希莉亞走進去，裡面很暗。" == zh.clean(reply, names=NAMES)
    # a Traditional reply with fewer slips than Traditional-only characters: the other runs stay as written
    assert zh.to_tw("湯姆把干擾器放在桌上，转身离开。", NAMES) == "湯姆把干擾器放在桌上，轉身離開。"
    assert zh.to_tw("污水从管線裡流出來，皇后面前一片狼藉。") == "污水從管線裡流出來，皇后面前一片狼藉。"
    # a tie counts as Simplified (the cost: a shared character in its Traditional sense takes OpenCC's reading)
    assert zh._script_counts("范先生站在窗邊，望着街道。") == (1, 1)
    assert zh.to_tw("范先生站在窗邊，望着街道。") == "範先生站在窗邊，望著街道。"
    # a name never hides a Simplified character: a name given in Simplified still makes the text Simplified
    assert zh.to_tw("希莉亚推开门。", ["希莉亚"]) == "希莉亞推開門。"
    # Traditional text with names stays as written
    for line in TRADITIONAL:
        assert zh.to_tw(line, NAMES) == line


def test_review_examples():
    # the old guard: 希莉亞打開門 -> 開開門; 范先生 -> 範先生; 一份文件 -> 檔案; 用戶 -> 使用戶 -> 使使用戶
    for t in ("希莉亞打開門。", "她打開冰箱。", "門緩緩打開。", "他打開電腦。", "約會對象", "范先生", "一份文件",
              "用戶", "B超", "拷貝", "綁定"):
        assert zh.to_tw(t) == t
    assert zh.to_tw("打开门") == "打開門" and zh.to_tw("打开冰箱") == "打開冰箱"     # not 開啟門


def test_idempotent():
    pool = TRADITIONAL + [s for pair in SIMPLIFIED + MIXED + CURATED + SIMPLIFIED_WITH_NAMES for s in pair]
    pool += [f"他看著{w}，轉身離開。" for w in TWPHRASES_KEYS] + ["用戶", "B超", "U盘", "视频", "制造", "出租车"]
    pool += ["显示屏幕", "顯示屏幕幕", "屏幕屏幕", "顯示屏屏幕"]
    for x in pool:
        once = zh.to_tw(x)
        assert zh.to_tw(once) == once, x
        assert zh.to_tw(once, NAMES) == once, x


def test_no_simplified_only_character_survives():
    for simplified, _ in SIMPLIFIED + MIXED + SIMPLIFIED_WITH_NAMES:
        assert not any(zh.simplified_only(c) for c in zh.to_tw(simplified)), simplified


def test_curated_alternatives_are_longest_first():
    """No curated word leaves part of a longer curated word behind (顯示屏幕 -> 螢幕幕 was the review's case):
    every source word, alone and in a sentence, becomes exactly its Taiwan word."""
    words = {"顯示屏幕": "螢幕", "顯示屏": "螢幕", "屏幕": "螢幕", "視頻": "影片", "視頻通話": "視訊通話",
             "軟件": "軟體", "硬件": "硬體", "鼠標": "滑鼠", "U盤": "隨身碟", "出租車": "計程車", "公交車": "公車",
             "制造": "製造", "激光": "雷射", "筆記本電腦": "筆記型電腦", "打印機": "印表機", "網絡": "網路", "短信": "簡訊"}
    for src, tw in words.items():
        assert zh._taiwan_words(src) == tw, src
        assert zh.to_tw(f"湯姆看著{src}上的字。") == f"湯姆看著{tw}上的字。", src
    # literal alternatives of one entry: none is a prefix of a later one, and when one ends where another begins
    # (顯示[屏] + [屏]幕) the word they make together (顯示屏幕) is listed before both
    for pat, _ in zh.TW_WORDS:
        alts = [a for a in pat.pattern.split("|") if re.fullmatch(f"[{zh.CJK}A-Za-z]+", a)]
        for i, a in enumerate(alts):
            assert not any(b.startswith(a) for b in alts[i + 1:]), pat.pattern
            for b in alts:
                for k in range(1, min(len(a), len(b))):
                    if a != b and a[-k:] == b[:k]:
                        both = a + b[k:]
                        assert both in alts and alts.index(both) < min(i, alts.index(b)), (pat.pattern, both)


def test_words_ending_in_zhi_before_zaocheng_are_left_alone():
    for line in ("民眾抵制造成銷量下滑。", "他們處處受制造成僵局。", "嚴格的管制造成塞車。", "雙方互相牽制造成僵局。",
                 "政策限制造成不便。"):
        assert zh.to_tw(line) == line
    assert zh.to_tw("機器人制造殺手。") == "機器人製造殺手。" and zh.to_tw("工廠制造出一批機器人。") == "工廠製造出一批機器人。"


def test_character_classes_match_opencc():
    """The exclusions are characters OpenCC's s2tw would change (otherwise listing them would do nothing);
    the characters promoted out of the shared list, and common Simplified characters, count as Simplified."""
    import opencc
    t2s, s2tw = opencc.OpenCC("t2s"), opencc.OpenCC("s2tw")
    for c in zh._NOT_SIMPLIFIED:
        assert t2s.convert(c) == c and s2tw.convert(c) != c, c
        assert not zh.simplified_only(c)
    for c in "万广厂价极种确适据云叶苹帘柜愿杠蜡腊淀膻荐筑" + "们这说门开来对为发头着么":
        assert zh.simplified_only(c), c
    for c in "干后台里范只床恒污霉著製們擾裡麼":
        assert not zh.simplified_only(c), c


def test_curated_words_never_match_inside_their_own_replacement():
    outs = {tw for _, tw in zh.TW_WORDS}
    for pat, _ in zh.TW_WORDS:
        for o in outs:
            assert not pat.search(o), (pat.pattern, o)


def test_export_leaves_traditional_lines_as_written(tmp_path):
    lines = [{"id": f"AD{i:03d}", "start": float(i), "duration": 0.5, "text": t, "audio": "x.wav"}
             for i, t in enumerate(TRADITIONAL, 1)]
    export.write_all({"settings": {"lang": "zh-TW"}, "lines": lines}, tmp_path)
    body = (tmp_path / "ad.vtt").read_text(encoding="utf-8")
    assert all(f"\n{t}\n" in body for t in TRADITIONAL)


# --- a reply without Chinese --------------------------------------------------------------------------

def test_reply_without_chinese_is_dropped():
    for reply in ("The guard holds a lamp up to the drone.", "Thom raises a lamp.", '"Celia waves."', "EXIT now"):
        assert zh.clean(reply) == "" and pipeline.clean(reply, "zh-TW") == ""
    assert zh.clean("Thom 舉起燈。") == "Thom 舉起燈。"                       # Chinese with an English name: kept
    # the one exception: exactly an unread on-screen text, read as written (case and punctuation aside)
    assert zh.clean("EXIT", verbatim=["EXIT"]) == "EXIT"
    assert zh.clean("40 Years Later.", verbatim=["CREDITS", "40 YEARS LATER"]) == "40 Years Later."
    assert zh.clean("EXIT now", verbatim=["EXIT"]) == "" and zh.clean("……", verbatim=["EXIT"]) == ""
    assert pipeline.clean("EXIT", "zh-TW", ["EXIT"]) == "EXIT" and pipeline.clean("EXIT", "zh-TW") == ""
    assert pipeline.clean("EXIT", "en", ["NO ENTRY"]) == "EXIT"                # English ignores verbatim


class VerbatimModel:
    """The writer answers with the shot's key; READ_TEXT answers with the on-screen text, as written."""

    def __init__(self):
        self.prompts, self.lock = [], threading.Lock()

    def chat(self, prompt, images=None, max_tokens=200, temperature=0.4):
        with self.lock:
            self.prompts.append(prompt)
        if prompt.startswith("你要為一部電影寫"):
            return re.search(r"key=([^\n]*)", prompt).group(1)
        if prompt.startswith("改寫這句口述影像旁白，讓它先唸出"):
            return "No entry."
        raise AssertionError(prompt[:40])


class CharTTS:
    sr = 100

    def synth(self, text, speed=1.0):
        d = 0.25 * zh.length(text) / speed
        return np.zeros(int(d * self.sr), dtype=np.float32), d


def test_pipeline_lets_a_reply_that_reads_unread_on_screen_text_verbatim_through():
    """A zh reply that is exactly the slot's unread on-screen text (EXIT) is kept, from the writer and from the
    READ_TEXT rewrite; the same English reply with no such text on screen is still dropped."""
    from gapcaster.config import Settings
    from gapcaster.pipeline import Writer

    def shot(i, t0, t1, key, text=""):
        return {"id": f"S{i:03d}", "start": t0, "end": t1,
                "facts": {"who": "Celia", "where": "a lab", "action": "x", "text": text, "key": key, "confidence": 0.9}}
    shots = [shot(1, 0, 6, "EXIT", "EXIT"), shot(2, 6, 12, "EXIT"), shot(3, 12, 20, "走廊空無一人。", "NO ENTRY")]
    slots = [{"start": 0.5, "end": 5.5, "shots": ["S001"], "prev": []},
             {"start": 6.5, "end": 11.5, "shots": ["S002"], "prev": []},
             {"start": 13.0, "end": 19.0, "shots": ["S003"], "prev": []}]
    s = Settings(lang="zh-TW", tts_backend="kokoro")
    model = VerbatimModel()
    items, _ = Writer(model, CharTTS(), {sh["id"]: sh for sh in shots}, [], [], 0.0, s).run(slots)
    recs = [rec for rec, _ in items]
    assert [(r["shots"], r["text"], r["status"]) for r in recs] == [(["S001"], "EXIT", "fit"), (["S003"], "No entry.", "fit")]
    assert recs[1]["attempts"][0]["reason"] == "text gate: on-screen text not read"
    assert recs[0]["text_read"] == ["EXIT"] and recs[1]["text_read"] == ["NO ENTRY"]


# --- on-screen text in 「」 -----------------------------------------------------------------------------

CAPTION = "CELIA, I LOVE YOUR ROBOT HAND"


def test_quoted_translation_of_on_screen_text_passes_the_gate():
    for line in ("螢幕上寫著：「希莉亞，我愛你的機械手」。", "字卡：「我們回來了」。", "招牌寫著：「我們今天休息」。"):
        assert styleguard.check(line, 20, exempt=[CAPTION], lang="zh-TW") == ([], []), line
    assert zh.reads_text([CAPTION], "螢幕上寫著：「希莉亞，我愛你的機械手」。")
    # unquoted, a translation cannot be told from narration: still first person (the prompts ask for 「」)
    assert "first-person" in styleguard.check("字卡：希莉亞，我愛你的機械手。", 20, exempt=[CAPTION], lang="zh-TW")[0]
    # 「」 hides only the quote: first person outside it is still caught
    assert "first-person" in styleguard.check("我們看到螢幕寫著「四十年後」。", 20, lang="zh-TW")[0]


def test_prompts_ask_for_on_screen_text_in_quotes():
    assert "放在「」裡" in prompts.WRITE_ZH and "字卡：「四十年後」" in prompts.WRITE_ZH
    assert "放在「」裡" in prompts.READ_TEXT_ZH and "報紙標題：「機器人專家打造殺手機器人」" in prompts.READ_TEXT_ZH
    assert "「」" in prompts.RESTYLE_ZH and "「」" in prompts.SHORTEN_ZH
    assert "放在「」裡" in zh.text_note(["40 YEARS LATER"]) and "「40 YEARS LATER」" in zh.text_note(["40 YEARS LATER"])
    # the prompts' own example readings pass the gate they will be checked by
    for example in ("字卡：「四十年後」。", "報紙標題：「機器人專家打造殺手機器人」。", "招牌寫著：「我們今天休息」。"):
        assert styleguard.check(example, 20, lang="zh-TW") == ([], []), example
    # the prompts still format (the fake models in test_zh.py match on these openings)
    assert prompts.READ_TEXT_ZH.startswith("改寫這句口述影像旁白，讓它先唸出")
    assert prompts.RESTYLE_ZH.startswith("改寫這句口述影像旁白，修正")
    assert prompts.SHORTEN_ZH.startswith("把這句口述影像旁白縮短")
    prompts.READ_TEXT_ZH.format(text="「40 YEARS LATER」", budget=10, line="x")
    prompts.RESTYLE_ZH.format(problems="第一人稱", budget=10, line="x")
    prompts.SHORTEN_ZH.format(dur=2.0, avail=1.0, target=5, line="x")


# --- more hedging and camera words in the hard gate ---------------------------------------------------

@pytest.mark.parametrize("line,rule", [
    ("湯姆顯然認得這個老人。", "speculation"),
    ("他應該是在找出口。", "speculation"),
    ("湖面看似平靜。", "speculation"),
    ("想必是她的父親。", "speculation"),
    ("恐怕已經來不及了。", "speculation"),
    ("說不定他還活著。", "speculation"),
    ("桌上放著一個疑似禮物的包裹。", "speculation"),
    ("畫面切到屋頂，守衛趴著張望。", "camera-language"),
    ("畫面轉黑。", "camera-language"),
    ("畫面一轉，街上下起大雪。", "camera-language"),
    ("畫面淡入一片雪地。", "camera-language"),
    ("切到屋頂，守衛趴著張望。", "camera-language"),
    ("湯姆跑開。切到屋頂，守衛張望。", "camera-language"),
    ("場景轉到碼頭。", "camera-language"),
    # the film's picture, shot or scene as the subject (second round)
    ("淡出。", "camera-language"),
    ("湯姆轉身。淡入：雪地上的腳印。", "camera-language"),
    ("畫面慢慢淡出。", "camera-language"),
    ("整個畫面淡出。", "camera-language"),
    ("場景慢慢淡出。", "camera-language"),
    ("湯姆看著螢幕，畫面轉黑。", "camera-language"),      # a new clause: the film's picture again
    ("畫面中一架無人機飛過。", "camera-language"),
])
def test_zh_gate_blocks_more_hedging_and_camera_words(line, rule):
    assert rule in styleguard.check(line, 20, lang="zh-TW")[0]


@pytest.mark.parametrize("line", ["剪刀切到紙的邊緣。", "他把麵包切到一半。", "這道菜清淡入口。", "她神情冷淡出了門。",
                                  "她淡淡出聲。", "他按下按鈕，切換到另一個頻道。", "監視器畫面上出現一張臉。",
                                  "螢幕上的畫面一片漆黑。"] + TRADITIONAL)
def test_zh_gate_new_words_do_not_fire_on_plain_description(line):
    hard, soft = styleguard.check(line, 40, lang="zh-TW")
    assert "camera-language" not in hard and "speculation" not in hard and "maybe-camera-language" not in soft


# Things that happen inside the film (Tears of Steel has large screens and holograms; the English full-film
# script has "The screen fades to black."): never a hard block, a soft flag for the describer instead.
IN_WORLD = ["監視器畫面切換到走廊。", "螢幕畫面轉成紅色。", "電腦畫面轉為紅色警告。", "控制室的大螢幕畫面一轉，出現一張地圖。",
            "大螢幕上的畫面一轉，出現地圖。", "監視器的畫面慢慢淡出。", "全息影像淡出。", "機器人的身影淡入霧中。",
            "她的笑容淡出了。", "城市的燈光淡出。", "切換到夜視模式，螢幕變綠。", "湯姆轉身。切換到夜視模式，螢幕變綠。"]


@pytest.mark.parametrize("line", IN_WORLD)
def test_zh_gate_in_world_screens_and_fades_are_a_soft_flag(line):
    assert styleguard.check(line, 40, lang="zh-TW") == ([], ["maybe-camera-language"])


def test_zh_gate_soft_camera_flag_is_not_added_to_a_hard_block():
    # one finding per line: a hard block already says camera language
    assert styleguard.check("畫面淡出，全息影像淡出。", 40, lang="zh-TW") == (["camera-language"], [])
    assert styleguard.check("字卡：「淡出」。", 40, lang="zh-TW") == ([], [])          # quoted text is read, not judged


# --- approved/ exports of a zh-TW run -----------------------------------------------------------------

class EditTTS:
    sr = 24000
    texts = []

    def __init__(self, model, voice, lang, backend="mlx"):
        assert (voice, lang) == ("zf_001", "zh-TW")

    def synth(self, text, speed=1.0):
        EditTTS.texts.append(text)
        return np.zeros(2400, dtype=np.float32), 0.1


def test_approved_exports_of_a_zh_run_are_converted(tmp_path, monkeypatch):
    from gapcaster import approve
    run = tmp_path
    (run / "lines").mkdir()
    for i in (1, 2, 3):
        sf.write(run / "lines" / f"AD00{i}.wav", np.zeros(2400, dtype=np.float32), 24000)
    lines = [
        {"id": "AD001", "start": 1.0, "duration": 0.1, "avail": 2.0, "text": "她打開冰箱。", "audio": "lines/AD001.wav", "speed": 1.0},
        {"id": "AD002", "start": 3.0, "duration": 0.1, "avail": 2.0, "text": "門開了。", "audio": "lines/AD002.wav", "speed": 1.0},
        {"id": "AD003", "start": 5.0, "duration": 0.1, "avail": 2.0, "text": "门开了。", "audio": "lines/AD003.wav", "speed": 1.0},
    ]
    (run / "script.json").write_text(json.dumps({"lines": lines, "metrics": {"clip_seconds": 8.0},
                                                 "settings": {"lang": "zh-TW", "tts_backend": "kokoro"}}))
    decisions = {"lines": [{"id": "AD001", "status": "approved", "text": "她打開冰箱。"},
                           {"id": "AD002", "status": "edited", "text": "汤姆打开门。"},      # the describer typed Simplified
                           {"id": "AD003", "status": "approved", "text": "门开了。"}]}       # slipped past the run
    (run / "approved.json").write_text(json.dumps(decisions, ensure_ascii=False))
    EditTTS.texts = []
    monkeypatch.setattr(approve, "TTS", EditTTS)
    monkeypatch.setattr(approve.media, "mux_mix", lambda *a, **k: None)
    out = approve.apply(run, run / "approved.json")
    assert out["kept"] == 3
    assert EditTTS.texts == ["湯姆打開門。"]                     # voiced as the SRT shows it
    for f in ("ad.srt", "ad.vtt", "ad_script.txt"):
        body = (run / "approved" / f).read_text(encoding="utf-8")
        assert "她打開冰箱。" in body and "湯姆打開門。" in body and "門開了。" in body, f
        assert not any(zh.simplified_only(c) for c in body), f


def test_approved_exports_of_an_english_run_are_unchanged(tmp_path, monkeypatch):
    from gapcaster import approve
    (tmp_path / "lines").mkdir()
    sf.write(tmp_path / "lines" / "AD001.wav", np.zeros(2400, dtype=np.float32), 24000)
    lines = [{"id": "AD001", "start": 1.0, "duration": 0.1, "avail": 2.0, "text": "Celia waves.", "audio": "lines/AD001.wav"}]
    (tmp_path / "script.json").write_text(json.dumps({"lines": lines, "metrics": {"clip_seconds": 4.0}, "settings": {}}))
    (tmp_path / "approved.json").write_text(json.dumps({"lines": [{"id": "AD001", "status": "approved", "text": "Celia waves."}]}))
    monkeypatch.setattr(approve.media, "mux_mix", lambda *a, **k: None)
    approve.apply(tmp_path, tmp_path / "approved.json")
    assert (tmp_path / "approved" / "ad.srt").read_text() == "1\n00:00:01,000 --> 00:00:01,100\nCelia waves.\n"


# --- the cast sheet against the official subtitles ----------------------------------------------------

MEDIA = Path(__file__).resolve().parents[2] / "media"
CAST = Path(__file__).resolve().parents[1] / "configs" / "cast_tears_of_steel.yaml"


def test_cast_sheet_names_celia_as_the_subtitles_do():
    cast = {c["name"]: c for c in yaml.safe_load(CAST.read_text(encoding="utf-8"))}
    assert cast["Celia"]["name_zh"] == "希莉亞" and cast["Thom"]["name_zh"] == "湯姆"


@pytest.mark.skipif(not (MEDIA / "TOS-CH-traditional.srt").exists() or not (MEDIA / "TOS-en.srt").exists(),
                    reason="the film's subtitle files are not next to the repo")
def test_every_name_the_film_says_matches_its_traditional_chinese_subtitles():
    """A cast name the English subtitles use must be written the same way as in the official Traditional
    Chinese subtitles, so narration and subtitles agree (trial clip A is shown with them)."""
    en = (MEDIA / "TOS-en.srt").read_text(encoding="utf-8")
    zh_srt = (MEDIA / "TOS-CH-traditional.srt").read_text(encoding="utf-8")
    checked = 0
    for c in yaml.safe_load(CAST.read_text(encoding="utf-8")):
        if c["name"] in en:
            assert c["name_zh"] in zh_srt, c
            checked += 1
    assert checked == 2                               # Celia and Thom; the other two entries are labels, not names
    assert "席莉亞" not in zh_srt and zh_srt.count("希莉亞") == 4


def test_old_draft_name_is_gone_from_code_and_fixtures():
    """Celia is 希莉亞 everywhere a run, a prompt or a test fixture could show her name (the review found the old
    draft name in a pipeline docstring and two review-page fixtures); the clean() docstring no longer says s2twp."""
    old = "席" + "莉亞"
    repo = Path(__file__).resolve().parents[1]
    files = [*repo.glob("gapcaster/*.py"), *repo.glob("configs/*.yaml"), repo / "tests" / "test_zh.py",
             repo / "tests" / "test_review_pilot.py"]
    assert [f.name for f in files if old in f.read_text(encoding="utf-8")] == []
    assert "s2twp" not in pipeline.clean.__doc__ and "希莉亞" in pipeline.cast_text.__doc__
