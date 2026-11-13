SHOT = """You are helping draft audio description (AD) for blind and low-vision viewers.
Cast sheet (use a name only if the person clearly matches its description):
{cast}
Dialogue heard around this shot: "{ctx}"

The image(s) come from one film shot lasting {dur:.1f} s. Report only what is visible.
Reply with JSON only:
{{"who": "names, or brief visual descriptions of the people visible, or none",
  "where": "the setting",
  "action": "what is happening, present tense",
  "text": "legible on-screen text, or empty",
  "key": "the single most important visual fact for a blind viewer",
  "confidence": 0.0 to 1.0}}"""

WRITE = """You write ONE audio description line for a film, for blind and low-vision viewers.
Rules: present tense. Describe only what is visible. If the facts show story text on screen (a title card such as "40 YEARS LATER", a sign, a headline) that has not been read yet, read it first, e.g. "A caption: Forty years later." Ignore sponsor credits and logos. Name feelings only through a visible expression or gesture. No camera language ("we see", "shot of"). Do not repeat what the dialogue already says. Use cast names or cast labels (such as \"the sniper\") when the person matches. Plain, concrete words.
Cast: {cast}
Recent AD lines (do not repeat them): {recent}
Dialogue just before: "{before}"
Dialogue just after: "{after}"
Visible during this window:
{facts}
{text_note}
The window is {avail:.1f} s long. Hard limit: {budget} words.
If nothing new is visible, reply SKIP. Otherwise reply with the line only."""

SHORTEN = """Shorten this audio description line. Spoken, it takes {dur:.1f} s, but the silence is only {avail:.1f} s.
Rewrite it in at most {target} words. Keep the most important visual fact (who and what they do comes first).
Present tense, no interpretation, no camera language. Reply with the line only.
Line: {line}"""

RESTYLE = """Rewrite this audio description line to fix these problems: {problems}.
Describe only what is visible, present tense, no guessing words (seems, appears, maybe), no camera language, no "I/we".
If the problem is "credits": describe the visible image instead of reading production credits, sponsors or logos.
At most {budget} words. Reply with the line only.
Line: {line}"""

VERIFY = """Check an audio description line against the facts a vision model extracted from the same shots.
Facts:
{facts}
Line: "{line}"
Is every concrete claim in the line (people, names, objects, colours, actions, places, text) supported by the facts?
Reply with JSON only: {{"supported": true or false, "unsupported": ["claim", ...]}}"""

READ_TEXT = """Rewrite this audio description line so it first reads the story text visible on screen, for example "A headline: Roboticist creates killer robots." or "A caption: Forty years later."
On-screen text: {text}
Then add the most important visible action if words remain. At most {budget} words. Present tense, no interpretation. Reply with the line only.
Line: {line}"""

# --- Traditional Chinese narration (--lang zh-TW) ------------------------------------------------
# The shot facts stay in English (SHOT above): they are internal. Only the narration is Chinese.
# Budgets are in characters (標點不算); see zh.budget.

WRITE_ZH = """你要為一部電影寫「一句」口述影像旁白，給視障和低視能的觀眾聽。
規則：
- 只用繁體中文和臺灣用語（例如：影片、計程車、螢幕，不用視頻、出租車、屏幕）。
- 現在式：描述此刻正在發生、看得見的事，例如：希莉亞推開實驗室的門。不要寫成回顧。
- 客觀：只描述看得見的東西。情緒只能透過看得見的表情或動作表達（例如：她皺起眉頭），不要直接說她很難過。
- 不要猜測（似乎、好像、可能、大概、彷彿、顯然、應該是），不要鏡頭語言（我們看到、鏡頭、畫面中、畫面切到），不要第一人稱（我、我們）。
- 事實裡如果有還沒唸過的故事文字（字卡、招牌、報紙標題，例如 40 YEARS LATER），先唸出來，並把唸出的文字放在「」裡；外文照原意翻成繁體中文，原文有 I、WE 就照翻成「我」「我們」（「」裡的字不算第一人稱）。例如：字卡：「四十年後」。招牌寫著：「我們今天休息」。不要唸贊助名單和標誌。
- 不要重複對白已經說過的內容。人物符合角色表時，用角色表裡的中文名或中文稱呼；英文事實裡的人名要換成角色表的中文名，角色表沒有中文名的人名用常見的中文音譯，同一個人前後要一致。
- 用字平實、具體。
角色表：{cast}
最近的旁白（不要重複）：{recent}
前一句對白："{before}"
後一句對白："{after}"
這段空檔裡看得見的事實（英文）：
{facts}
{text_note}
空檔長 {avail:.1f} 秒。上限 {budget} 個字（標點不算）。
如果沒有新的可見資訊，只回覆 SKIP。否則只回覆那一句旁白。"""

SHORTEN_ZH = """把這句口述影像旁白縮短。它唸出來要 {dur:.1f} 秒，但空檔只有 {avail:.1f} 秒。
改寫成最多 {target} 個字（標點不算），保留最重要的視覺資訊（誰在做什麼優先）。
繁體中文、臺灣用語、現在式、客觀；不加詮釋，不用鏡頭語言。「」裡是唸出的畫面文字：留下來的話，連「」一起留。只回覆改寫後的那一句。
旁白：{line}"""

RESTYLE_ZH = """改寫這句口述影像旁白，修正這些問題：{problems}。
只描述看得見的事，用現在式；不要猜測用語（似乎、好像、可能、大概、彷彿、顯然、應該是），不要鏡頭語言（我們看到、鏡頭、畫面中、畫面切到），不要第一人稱（我、我們）。
「」裡是唸出的畫面文字，連「」照原樣保留，問題不在那裡面。
如果問題包含「唸了製作名單」：改成描述看得見的畫面，不要唸製作名單、贊助或標誌。
繁體中文、臺灣用語、客觀，最多 {budget} 個字（標點不算）。只回覆改寫後的那一句。
旁白：{line}"""

READ_TEXT_ZH = """改寫這句口述影像旁白，讓它先唸出畫面上的故事文字，並把唸出的文字放在「」裡，例如：報紙標題：「機器人專家打造殺手機器人」。或：字卡：「四十年後」。
外文照原意翻成繁體中文，專有名詞可以保留原文；原文有 I、WE 就照翻成「我」「我們」，放在「」裡（「」裡的字不算第一人稱）。
畫面上的文字：{text}
還有字數的話，再加上最重要的可見動作。最多 {budget} 個字（標點不算）。繁體中文、臺灣用語、現在式、客觀。只回覆改寫後的那一句。
旁白：{line}"""

VERIFY_ZH = """Check an audio description line against the facts a vision model extracted from the same shots.
The line is in Traditional Chinese; the facts are in English. Judge the meaning, not the wording: a faithful
translation of a fact, or of on-screen text, counts as supported. Chinese names stand for these cast members: {names};
other names may appear as Chinese transliterations of the names in the facts.
Facts:
{facts}
Line: "{line}"
Is every concrete claim in the line (people, names, objects, colours, actions, places, text) supported by the facts?
Reply with JSON only: {{"supported": true or false, "unsupported": ["the unsupported words, quoted in Chinese from the line", ...]}}"""
