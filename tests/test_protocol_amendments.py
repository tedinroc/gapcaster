"""docs/eval-protocol.md: amendments are only ever appended, and Amendment 7's dates hold together.

Amendment 7 (a second trial round, 2-3 December 2026) must leave round 1 and every earlier text alone,
and its times must agree with each other, with round 1's and with the text freeze of section 8.5.
"""
import hashlib
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEXT = (ROOT / "docs" / "eval-protocol.md").read_text(encoding="utf-8")
TPE = timezone(timedelta(hours=8))

# SHA-256 of docs/eval-protocol.md at commit 3583f93 (pre-registration plus Amendments 1-6), the text
# Amendment 7 was appended to. Everything before Amendment 7's heading must still be exactly that text.
BEFORE_AMENDMENT_7_SHA256 = "99bd8f7fab59d8bbb6c836ab70dcc1a9a1d4916d617c62f7cf5f97883b310d86"
A7_HEADING = "### Amendment 7: a second trial round (2–3 December 2026)"

MONTHS = {"November": 11, "December": 12}


def amendment(n):
    """The text of Amendment n, from its heading to the next amendment heading or the end of the file."""
    m = re.search(rf"^### Amendment {n}: .*?(?=^### Amendment \d+: |\Z)", TEXT, re.M | re.S)
    assert m, f"Amendment {n} not found"
    return m.group(0)


def taipei(day, month, hhmm):
    h, mi = map(int, hhmm.split(":"))
    return datetime(2026, MONTHS[month], int(day), h, mi, tzinfo=TPE)


def prose_times(text):
    """Every "HH:MM on D Month" in the text, as Taipei times (the protocol gives every trial time in Taipei time)."""
    return [taipei(d, mo, t) for t, d, mo in re.findall(r"\b(\d{2}:\d{2}) on (\d{1,2}) (November|December)\b", text)]


def github_anchor(heading):
    """GitHub's anchor for a Markdown heading: lower case, punctuation (en dashes included) dropped, spaces to hyphens."""
    s = heading.lstrip("#").strip().lower()
    s = re.sub(r"[^\w\- ]", "", s)
    return s.replace(" ", "-")


# The fixed times Amendment 7 builds on, as the protocol states them elsewhere.
ROUND1_START = taipei(25, "November", "00:00")   # Amendment 1
ROUND1_END = taipei(29, "November", "22:00")     # Amendment 1
ROUND1_LOCK = taipei(30, "November", "12:00")    # section 8.5
TEXT_FREEZE = taipei(2, "December", "12:00")     # section 8.5
# Amendment 7's own times.
ROUND2_START = taipei(2, "December", "12:00")
ROUND2_END = taipei(3, "December", "09:00")       # also round 2's data lock and change-of-mind deadline
NUMBERS_BY = taipei(3, "December", "18:00")       # trial numbers added to the slides, README and video


def test_text_before_amendment_7_is_unchanged():
    i = TEXT.index(A7_HEADING)
    before = TEXT[:i].rstrip("\n") + "\n"
    assert hashlib.sha256(before.encode("utf-8")).hexdigest() == BEFORE_AMENDMENT_7_SHA256


def test_amendments_are_numbered_in_order_and_7_is_appended_last():
    numbers = [int(n) for n in re.findall(r"^### Amendment (\d+): ", TEXT, re.M)]
    assert numbers == list(range(1, len(numbers) + 1))
    assert numbers[-1] >= 7
    assert TEXT.index("### Amendment 6: ") < TEXT.index(A7_HEADING)


def test_amendment_7_heading_matches_the_style_and_anchor():
    assert re.search(rf"^{re.escape(A7_HEADING)}$", TEXT, re.M)
    # Same anchor style as Amendment 1's, which other docs link to.
    a1 = re.search(r"^### Amendment 1: .*$", TEXT, re.M).group(0)
    assert github_anchor(a1) == "amendment-1-the-human-trials-run-as-one-round-2529-november-2026"
    assert github_anchor(A7_HEADING) == "amendment-7-a-second-trial-round-23-december-2026"


def test_amendment_7_is_dated_and_says_what_had_been_seen():
    a7 = amendment(7)
    assert "Dated 2 December 2026, Taipei time." in a7
    assert "before any round-2 data existed" in a7
    for part in ("**Reason.**", "**When it was made.**", "**Changes.**", "**What stays the same.**"):
        assert part in a7, part
    # The file's header asks every amendment to say whether Elephants Dream had been read.
    assert "Elephants Dream had been read" in a7


def test_round_2_window_in_iso_matches_the_prose():
    a7 = amendment(7)
    iso = re.findall(r"`(2026-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\+08:00)`", a7)
    assert [datetime.fromisoformat(s) for s in iso] == [ROUND2_START, ROUND2_END]
    assert "from 12:00 on 2 December to 09:00 on 3 December 2026, Taipei time (+08:00)" in a7
    assert "the start included and the end excluded" in a7


def test_amendment_7_times_hold_together():
    assert ROUND1_START < ROUND1_END < ROUND1_LOCK < TEXT_FREEZE <= ROUND2_START < ROUND2_END < NUMBERS_BY
    # The window is 21 hours, as the limitations say.
    assert ROUND2_END - ROUND2_START == timedelta(hours=21)
    assert "Round 2 runs for 21 hours" in amendment(7)
    # Every time Amendment 7 names is one of these; a typo in a date would show up here.
    known = {ROUND1_START, ROUND1_END, ROUND1_LOCK, TEXT_FREEZE, ROUND2_START, ROUND2_END, NUMBERS_BY}
    found = prose_times(amendment(7))
    assert found, "no times found in Amendment 7"
    assert set(found) <= known, sorted(set(found) - known)
    # The data lock, the consent records and the change-of-mind deadline for round 2 are its window's end.
    a7 = amendment(7)
    assert "Round 2's data are locked at 09:00 on 3 December 2026" in a7
    assert "the consent record must be received by 09:00 on 3 December 2026" in a7
    assert "the consent's change-of-mind deadline is 09:00 on 3 December 2026" in a7
    assert "by 18:00 on 3 December 2026, Taipei time" in a7


def test_round_1_times_in_the_earlier_text_are_still_the_ones_amendment_7_keeps():
    a1 = amendment(1)
    assert "from 00:00 on 25 November to 22:00 on 29 November 2026, Taipei time" in a1
    assert "every trial number is frozen at 12:00 Taipei time on 30 November 2026" in TEXT
    assert "The slides' and README's text is frozen at 12:00 on 2 December 2026." in TEXT
    a7 = amendment(7)
    assert "its window (00:00 on 25 November to 22:00 on 29 November 2026)" in a7
    assert "its data lock at 12:00 on 30 November 2026" in a7
    assert "Round 1's numbers stay as frozen at 12:00 on 30 November 2026" in a7


def test_amendment_7_states_its_rules():
    a7 = amendment(7)
    for phrase in (
        # caps on the invited route in round 2
        "At most 7 describers and 14 listeners are enrolled on the invited route in round 2",
        "Later volunteers are put on a waiting list.",
        # pooling, each round on its own from 3, nothing chosen by result
        "computed over the counted participants of rounds 1 and 2 together",
        "only for a role in which that round has at least 3 counted participants",
        "Round 1's results are still reported on their own",
        "Nothing is dropped or chosen by result.",
        "It does not depend on any round-1 result value",
        # a submission's round is set by when it was received
        "A submission's round is set by when it was received",
        "The round number a link or a submission carries is not used for this.",
        # numbers after the text freeze; Amendment 6 item 6 updated by reference only
        "the trial numbers, and only they, may be added to the slides, the README and the video",
        "The video link stays the other planned change.",
        "Amendment 6's text is not edited.",
        # each code belongs to one round; consent versions for round 2
        "A code's submissions received in the other round's window are not used, and their number is reported.",
        "It counts when it is of version v4 or v5",
        # material
        "keeps the Chinese synthetic-voice drafts (voice `zf_001`) as the trial material",
        # withdrawals and exclusions
        "Withdrawals and exclusions work as before.",
    ):
        assert phrase in a7, phrase


def test_invited_round_2_rows_continue_amendment_2_pattern():
    # Amendment 2, item 6: W01 and W05 row 1, W02 and W06 row 2, W03 and W07 row 3, W04 row 4.
    def row(n):
        return (n - 1) % 4 + 1
    assert [row(n) for n in range(1, 8)] == [1, 2, 3, 4, 1, 2, 3]
    assert "W01 and W05 row 1, W02 and W06 row 2, W03 and W07 row 3, W04 row 4" in amendment(2)
    # Amendment 7's examples follow the same rule.
    assert row(8) == 4 and row(9) == 1
    assert "so W08 gets row 4 and W09 row 1" in amendment(7)





def test_amendment_7_gives_each_round_its_own_receipt_deadline():
    a7 = amendment(7)
    item5 = re.search(r"^5\. \*\*.*?(?=^6\. \*\*)", a7, re.M | re.S).group(0)
    assert ("An invited round-2 person's receipt number (收件編號; Amendment 2, item 4) counts when it reached the "
            "owner before 09:00 on 3 December 2026.") in item5
    assert "changes of mind and receipt numbers before 12:00 on 30 November 2026" in item5
    times = prose_times(item5)
    assert ROUND2_END in times and ROUND1_LOCK in times and ROUND2_START not in times


def test_round_2_opens_at_the_text_freeze_and_says_who_saw_what():
    a7 = amendment(7)
    assert "2026-12-02T12:00:00+08:00" in a7 and "15:00" not in a7
    assert "21 hours" in a7
    assert ROUND2_START == TEXT_FREEZE
    when = re.search(r"\*\*When it was made\.\*\*(.*?)\n", a7, re.S).group(1)
    assert "The owner knew those counts. The assistant that drafted this amendment had seen no round-1 data." in when
