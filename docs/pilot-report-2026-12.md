# GapCaster human trials: analysis

Computed by `stage2/pilot/analyze.py` under `gapcaster/docs/eval-protocol.md` section 8 as changed by Amendments 1-3, 7, 8 and 9 (line references EP:n are to that file at commit 4662826; Amendment 7, two rounds, Amendment 8, round 2 extended to 15:00 on 3 December, and Amendment 9, round 2 extended to 16:00 on 3 December, are not in that commit).

- Answer key `answer-keys.md` SHA-256 `680be9401b9cbdaf0a9894b9133d446b0656940dd8a8fc05273896b744bed6c4` matches the pre-registered value (EP:452).
- Inbox export manifest time: 2026-12-03T08:47:33.275Z. Trial windows: round 1 2026-11-25 00:00:00 Taipei to 2026-11-29 22:00:00 Taipei (exclusive); round 2 2026-12-02 12:00:00 Taipei to 2026-12-03 16:00:00 Taipei (exclusive). Round 2's end was extended on 3 December from 09:00 to 15:00 (Amendment 8), then to 16:00 (Amendment 9).
- Extras used: none.
- Added by hand after the first publication, on 3 December 2026 (Amendment 10): the section "Data quality (Amendment 10)" and labels in place of codes. Neither changes any number computed here.

## Targets (EP:466-468, EP:659), pooled over both rounds (Amendment 7)

| Target | median | n | rule | met |
|---|---|---|---|---|
| Listeners: mean overall rating of the raw draft | 3.50 | 11 | median >= 4, n >= 5 | not met |
| Describers: editing / from-scratch time per content minute | 1.02 | 5 | median <= 0.5, n >= 3 | not met |
| Describers, without own-tools describers (EP:470) | 1.02 | 5 | median <= 0.5, n >= 3 | not met |

Stage I minimums (EP:415): describers counted 5 of at least 3 (met); listeners counted 11 of at least 5 (met). Participant targets (EP:585): 6 describers, 12 listeners.

### Each round on its own (Amendment 7; shown only when the round has at least 3 counted in that role)

| Round | target | median | n | rule | met |
|---|---|---|---|---|---|
| 1 | Listeners | — | 0 counted, fewer than 3: not shown on its own | — | — |
| 1 | Describers | — | 0 counted, fewer than 3: not shown on its own | — | — |
| 2 | Listeners | 3.50 | 11 | median >= 4, n >= 5 | not met |
| 2 | Describers | 1.02 | 5 | median <= 0.5, n >= 3 | not met |
| 2 | Describers, without own-tools describers | 1.02 | 5 | median <= 0.5, n >= 3 | not met |

Counts by round and route (Amendment 7, item 6; open withdrawals are given for both rounds together, under Participants by route):

| Round | route | listeners enrolled | listeners counted | describers enrolled | describers counted | withdrawn |
|---|---|---|---|---|---|---|
| 1 | invited | 0 | 0 | 0 | 0 | 0 |
| 1 | open | 0 | 0 | 0 | 0 | — |
| 2 | invited | 0 | 0 | 0 | 0 | 0 |
| 2 | open | 21 | 11 | 14 | 5 | — |

Each code belongs to one round (Amendment 7, item 3). Submissions received in the other round's window of their code, not used: 0. Codes counted in both rounds (a check, always 0): listeners 0, describers 0.

Left out under each rule, by round and route (Amendment 7, item 6):

| Round | route | listener: with a used listener result | listener: left out prefer not to say | listener: sighted group | listener: left out both clips exposed | listener: started not counted | describer: with used submissions | describer: no experience group | describer: left out experience unanswered | describer: left out both clips exposed | describer: started not counted | listener clips excluded exposure | describer clips excluded exposure | describer halves with zero or missing time | codes with submissions but no consent |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | invited | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1 | open | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2 | invited | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2 | open | 21 | 3 | 7 | 0 | 0 | 13 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Submissions (not consent records) by round, route and status (Amendment 7, items 3 and 6). Only submissions under an invited or open code received inside a round's window are here; test codes, other codes and submissions outside both windows are in the table by window under Submissions:

| Status | round 1 invited | round 1 open | round 2 invited | round 2 open |
|---|---|---|---|---|
| malformed | 0 | 0 | 0 | 0 |
| withdrawn code | 0 | 0 | 0 | 0 |
| other role kind | 0 | 0 | 0 | 0 |
| other round | 0 | 0 | 0 | 0 |
| no consent | 0 | 0 | 0 | 0 |
| superseded | 0 | 0 | 0 | 4 |
| used | 0 | 0 | 0 | 86 |

Interface language of the used submissions and consent records, by round (Amendment 7, item 2; only the redesigned v6 pages record it, so round 1, the review pages and fallback results are 'not recorded'; it is counted, never used in the analysis). The consent rows count every consent record received in that window, whether or not it qualifies:

| Round | kind | zh-TW | en | not recorded |
|---|---|---|---|---|
| 1 | — | 0 | 0 | 0 |
| 2 | listen | 13 | 8 | 0 |
| 2 | write | 22 | 4 | 0 |
| 2 | review | 0 | 0 | 26 |
| 2 | writer-final | 11 | 2 | 0 |
| 2 | consent | 25 | 11 | 0 |

Round 2's extension (Amendment 8): the used round-2 submissions received from 09:00 to 15:00 on 3 December 2026, Taipei time (09:00 included, 15:00 excluded), by kind and route. Consent records are not counted here. These counts describe the extension; no result is split by them:

| Kind | invited | open | total |
|---|---|---|---|
| listen | 0 | 4 | 4 |
| write | 0 | 14 | 14 |
| review | 0 | 16 | 16 |
| writer-final | 0 | 8 | 8 |
| all kinds | 0 | 42 | 42 |

Counted participants (as in the main n) with at least one used submission received during the extension: listeners 0, describers 3.

Round 2's second extension (Amendment 9): the used round-2 submissions received from 15:00 to 16:00 on 3 December 2026, Taipei time (15:00 included, 16:00 excluded), by kind and route. Consent records are not counted here. These counts describe that extension; no result is split by them:

| Kind | invited | open | total |
|---|---|---|---|
| listen | 0 | 0 | 0 |
| write | 0 | 0 | 0 |
| review | 0 | 0 | 0 |
| writer-final | 0 | 0 | 0 |
| all kinds | 0 | 0 | 0 |

Counted participants (as in the main n) with at least one used submission received during the second extension: listeners 0, describers 0.

## Participants by route (EP:660)

| | invited | open |
|---|---|---|
| Listeners: enrolled | 0 | 21 |
| Listeners: withdrawn | 0 | 0 |
| Listeners: with a used listener result | 0 | 21 |
| Listeners: left out prefer not to say | 0 | 3 |
| Listeners: sighted group | 0 | 7 |
| Listeners: left out both clips exposed | 0 | 0 |
| Listeners: started not counted | 0 | 0 |
| Listeners: counted | 0 | 11 |
| Describers: enrolled | 0 | 14 |
| Describers: withdrawn | 0 | 0 |
| Describers: with used submissions | 0 | 13 |
| Describers: no experience group | 0 | 8 |
| Describers: left out experience unanswered | 0 | 0 |
| Describers: left out both clips exposed | 0 | 0 |
| Describers: started not counted | 0 | 0 |
| Describers: counted | 0 | 5 |
| Codes with submissions but no consent record (EP:687) | 0 | 0 |

Open codes that consented but sent nothing else (EP:687): listeners 0, describers 1.
Open describers per counterbalancing row (EP:644): enrolled row 1: 6, row 2: 1, row 3: 5, row 4: 2; counted row 1: 2, row 2: 0, row 3: 3, row 4: 0.

## Submissions (rules in the order applied)

Inbox records read: 153. Fallback results (e-mail or LINE, EP:630): 0. Consent submissions: 45.

| Status | submissions |
|---|---|
| unreadable or not a trial page's format | 0 |
| test code, starts with T (EP:475) | 13 |
| any other code (EP:620) | 5 |
| other code starting with an invited number (EP:632) | 0 |
| withdrawn code (EP:662) | 0 |
| other role's kind (EP:621) | 0 |
| outside both windows (EP:630, Amendment 7) | 0 |
| in the other round's window of its code (Amendment 7, item 3) | 0 |
| no consent record for its round (EP:687, Amendment 7) | 0 |
| earlier submission of the same kind and half (EP:631) | 4 |
| used | 86 |

The same, by the window each submission was received in (Amendment 7, item 6):

| Status | round 1 | round 2 |
|---|---|---|
| unreadable or not a trial page's format | 0 | 0 |
| test code, starts with T (EP:475) | 0 | 13 |
| any other code (EP:620) | 0 | 5 |
| other code starting with an invited number (EP:632) | 0 | 0 |
| withdrawn code (EP:662) | 0 | 0 |
| other role's kind (EP:621) | 0 | 0 |
| outside both windows (EP:630, Amendment 7) | 0 | 0 |
| in the other round's window of its code (Amendment 7, item 3) | 0 | 0 |
| no consent record for its round (EP:687, Amendment 7) | 0 | 0 |
| earlier submission of the same kind and half (EP:631) | 0 | 4 |
| used | 0 | 86 |

Consent records: 126, qualifying for a round 126; version not accepted (v4; v5 for round 2) 0; a required box missing 0; received at or after 16:00 on 3 Dec (Amendment 9) 0; v3 replies too late 0. Codes with a qualifying record: 35.
By round (EP:687, Amendment 7): round 1 (v4, received before 2026-11-29 22:00:00 Taipei): qualifying 0, received after the deadline 126, of which before the round-1 lock at 12:00 on 30 Nov 0; round 2 (v4 or v5, received before 2026-12-03 16:00:00 Taipei): qualifying 126, received after the deadline 0.

## Listeners: blind and low vision (EP:635)

Counted listeners: 11. Medians with their n; ratings 1-5 (EP:451); comprehension judged by Ted (EP:452).

| Clip | n | plain: understanding | understanding | content | voice clarity | not talking over | overall | would watch again | comprehension correct / judged (unanswered, not judged) |
|---|---|---|---|---|---|---|---|---|---|
| B | 11 | 1.00 (n=11) | 4.00 (n=11) | 4.00 (n=11) | 4.00 (n=10) | 3.00 (n=11) | 3.00 (n=10) | 4.00 (n=11) | 0 / 0 (5, 6) |
| A | 11 | 3.00 (n=11) | 4.00 (n=11) | 4.00 (n=10) | 4.00 (n=11) | 4.00 (n=11) | 4.00 (n=11) | 4.00 (n=10) | 0 / 0 (0, 11) |

Clip A by answer to the English-dialogue question (EP:453): analysed, but not published here, because the consent form (section 6) publishes only the number of each answer. Counted listeners: 大部分聽得懂 6, 聽得懂一部分 3, 幾乎聽不懂 2, unanswered 0.

Per listener (EP:463, EP:481; labels in place of codes, Amendment 10). U C V N O W = understanding, content, voice clarity, not talking over, overall, would watch again; '—' = no value shown.

| Label | route | round | mean overall | B plain | B ratings (U C V N O W) | B comp. | A plain | A ratings (U C V N O W) | A comp. |
|---|---|---|---|---|---|---|---|---|---|
| V01 | open | 2 | 3.50 | 1 | 3 4 3 3 3 4 | not judged | 1 | 3 4 4 4 4 4 | not judged |
| V02 | open | 2 | 4.50 | 2 | 4 5 4 4 5 4 | not judged | 3 | 4 4 5 4 4 5 | not judged |
| V03 | open | 2 | 3.50 | 1 | 3 3 4 4 3 3 | not judged | 2 | 4 4 4 5 4 4 | not judged |
| V04 | open | 2 | 3.50 | 1 | 4 4 4 2 3 4 | — | 3 | 4 4 4 4 4 4 | not judged |
| V05 | open | 2 | 4.00 | 2 | 4 4 5 4 4 4 | not judged | 3 | 4 5 4 5 4 4 | not judged |
| V06 | open | 2 | 3.50 | 1 | 4 4 4 2 3 4 | — | 3 | 4 4 4 4 4 4 | not judged |
| V07 | open | 2 | 3.50 | 1 | 4 4 4 2 3 4 | — | 3 | 4 4 4 4 4 4 | not judged |
| V08 | open | 2 | 4.00 | 1 | 4 4 — 2 — 4 | — | 3 | 4 — 4 4 4 — | not judged |
| V09 | open | 2 | 4.00 | 1 | 5 4 4 5 4 5 | not judged | 2 | 4 5 4 5 4 5 | not judged |
| V10 | open | 2 | 5.00 | 1 | 5 5 4 5 5 5 | not judged | 2 | 5 5 4 4 5 5 | not judged |
| V11 | open | 2 | 3.50 | 1 | 4 4 4 2 3 4 | — | 3 | 4 4 4 4 4 4 | not judged |

## Sighted listeners, a separate group (EP:636)

Listeners who answered 看得見: 7 (counted 7). Never pooled with the blind and low-vision results.

| Clip | n | plain: understanding | understanding | content | voice clarity | not talking over | overall | would watch again | comprehension correct / judged (unanswered, not judged) |
|---|---|---|---|---|---|---|---|---|---|
| B | 7 | 1.00 (n=7) | 4.00 (n=7) | 4.00 (n=7) | 4.00 (n=7) | 5.00 (n=7) | 3.00 (n=7) | 4.00 (n=7) | 0 / 0 (1, 6) |
| A | 7 | 2.00 (n=7) | 4.00 (n=7) | 4.00 (n=7) | 4.00 (n=7) | 5.00 (n=7) | 4.00 (n=7) | 4.00 (n=7) | 0 / 0 (0, 7) |

| Label | route | round | mean overall | B plain | B ratings (U C V N O W) | B comp. | A plain | A ratings (U C V N O W) | A comp. |
|---|---|---|---|---|---|---|---|---|---|
| S01 | open | 2 | 3.50 | 1 | 3 3 4 5 3 4 | not judged | 2 | 4 4 4 4 4 4 | not judged |
| S02 | open | 2 | 3.50 | 1 | 3 3 4 5 3 4 | not judged | 2 | 4 4 4 4 4 4 | not judged |
| S03 | open | 2 | 4.00 | 1 | 4 4 4 5 4 4 | not judged | 2 | 4 4 4 5 4 4 | not judged |
| S04 | open | 2 | 3.50 | 1 | 4 4 4 2 3 4 | — | 3 | 4 4 4 4 4 4 | not judged |
| S05 | open | 2 | 3.50 | 1 | 3 3 4 4 3 4 | not judged | 2 | 4 4 4 5 4 4 | not judged |
| S06 | open | 2 | 4.00 | 2 | 4 4 4 5 4 4 | not judged | 3 | 4 4 4 5 4 4 | not judged |
| S07 | open | 2 | 4.00 | 1 | 4 4 4 5 4 4 | not judged | 2 | 4 4 4 5 4 4 | not judged |

## Describers (EP:457-462, EP:642-643)

Counted describers: 5. Describers marked as writing with their own tools: 0 (EP:470).

| Measure (median over describers) | value |
|---|---|
| time ratio (editing / from scratch) | 1.02 (n=5) |
| time ratio without own-tools describers | 1.02 (n=5) |
| from scratch, minutes per content minute | 12.07 (n=5) |
| editing, minutes per content minute | 3.53 (n=5) |
| share of draft lines kept | 0.09 (n=5) |
| share of draft lines edited | 0.91 (n=5) |
| share of draft lines deleted | 0.00 (n=5) |
| lines added | 1.00 (n=5) |
| character edit distance | 185.00 (n=5) |
| share of draft lines marked correct | 0.27 (n=5) |
| share of draft lines marked minor error | 0.27 (n=5) |
| share of draft lines marked wrong | 0.45 (n=5) |
| share of draft lines left unmarked | 0.00 (n=5) |
| rating: effort | 3.00 (n=5) |
| rating: accuracy | 2.00 (n=5) |
| rating: would use | 3.00 (n=5) |

Marks over all edited draft lines (55 lines): correct 22, minor error 14, wrong 19, unmarked 0.

Per describer (EP:481; labels in place of codes, Amendment 10). Halves: S = from scratch, E = edited. Ratings: effort saved, draft accuracy, would use.

| Label | route | round | row | own tools | halves (task: min per content min) | from scratch | editing | ratio | kept / edited / deleted | added | edit distance | marks C / M / W / unmarked | ratings E A U |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D01 | open | 2 | 1 | no | A1 S: 13.92, A2 E: 38.52, B1 E: 14.96, B2 S: 9.96 | 12.07 | 25.89 | 2.14 | 0.09 / 0.91 / 0.00 | 2 | 185 | 3 / 3 / 5 / 0 | 3 2 3 |
| D02 | open | 2 | 1 | no | A1 S: 135.42, A2 E: 3.35, B1 E: 3.69, B2 S: 14.11 | 78.79 | 3.53 | 0.04 | 0.09 / 0.91 / 0.00 | 1 | 183 | 2 / 2 / 7 / 0 | 4 2 3 |
| D03 | open | 2 | 3 | no | A1 S: 1.71, A2 E: 2.31, B1 E: 1.90, B2 S: 1.79 | 1.75 | 2.09 | 1.19 | 0.00 / 1.00 / 0.00 | 4 | 215 | 8 / 2 / 1 / 0 | 4 4 4 |
| D04 | open | 2 | 3 | no | A1 S: 9.01, A2 E: 3.69, B1 E: 3.20, B2 S: 10.28 | 9.60 | 3.43 | 0.36 | 0.64 / 0.36 / 0.00 | 0 | 48 | 7 / 3 / 1 / 0 | 3 3 4 |
| D05 | open | 2 | 3 | no | A1 S: 25.88, A2 E: 41.21, B1 E: 20.24, B2 S: 33.57 | 29.47 | 29.97 | 1.02 | 0.00 / 1.00 / 0.00 | 1 | 198 | 2 / 4 / 5 / 0 | 3 2 3 |

## Open describers who answered 沒有, a separate group (EP:642)

Open describers who answered 沒有: 8 (counted 8). Never pooled with the describer results.

| Measure (median over describers) | value |
|---|---|
| time ratio (editing / from scratch) | 0.92 (n=8) |
| time ratio without own-tools describers | 0.92 (n=8) |
| from scratch, minutes per content minute | 8.36 (n=8) |
| editing, minutes per content minute | 7.21 (n=8) |
| share of draft lines kept | 0.27 (n=8) |
| share of draft lines edited | 0.64 (n=8) |
| share of draft lines deleted | 0.00 (n=8) |
| lines added | 1.00 (n=8) |
| character edit distance | 124.00 (n=8) |
| share of draft lines marked correct | 0.41 (n=8) |
| share of draft lines marked minor error | 0.27 (n=8) |
| share of draft lines marked wrong | 0.30 (n=8) |
| share of draft lines left unmarked | 0.00 (n=8) |
| rating: effort | 4.00 (n=8) |
| rating: accuracy | 3.00 (n=8) |
| rating: would use | 4.00 (n=8) |

Marks over all edited draft lines (82 lines): correct 37, minor error 23, wrong 22, unmarked 0.

| Label | route | round | row | own tools | halves (task: min per content min) | from scratch | editing | ratio | kept / edited / deleted | added | edit distance | marks C / M / W / unmarked | ratings E A U |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N01 | open | 2 | 1 | no | A1 S: 6.32, A2 E: 2.45, B1 E: 8.74, B2 S: 9.04 | 7.59 | 5.82 | 0.77 | 0.18 / 0.82 / 0.00 | 2 | 203 | 3 / 4 / 4 / 0 | 4 3 4 |
| N02 | open | 2 | 3 | no | A1 S: 20.86, A2 E: 20.40, B1 E: 18.71, B2 S: 18.45 | 19.74 | 19.49 | 0.99 | 0.64 / 0.36 / 0.00 | 0 | 48 | 7 / 3 / 1 / 0 | 4 4 3 |
| N03 | open | 2 | 2 | no | A1 E: 5.09, A2 S: 1.52, B1 S: 1.28, B2 E: 12.59 | 1.39 | 8.59 | 6.18 | 0.44 / 0.56 / 0.00 | 0 | 18 | 5 / 3 / 1 / 0 | 4 4 3 |
| N04 | open | 2 | 1 | no | A1 S: 4.32, A2 E: 0.75, B1 E: 0.73, B2 S: 1.79 | 3.14 | 0.74 | 0.24 | 0.27 / 0.64 / 0.09 | 1 | 154 | 4 / 3 / 4 / 0 | 4 3 4 |
| N05 | open | 2 | 4 | no | A1 E: 34.44, A2 S: 19.82, B1 S: 17.38, B2 E: 88.98 | 18.51 | 59.91 | 3.24 | 0.22 / 0.78 / 0.00 | 1 | 128 | 3 / 3 / 3 / 0 | 4 3 4 |
| N06 | open | 2 | 3 | no | A1 S: 26.26, A2 E: 26.49, B1 E: 16.14, B2 S: 22.23 | 24.38 | 20.94 | 0.86 | 0.27 / 0.73 / 0.00 | 1 | 138 | 4 / 3 / 4 / 0 | 4 3 4 |
| N07 | open | 2 | 1 | no | A1 S: 0.02, A2 E: 2.91, B1 E: 0.01, B2 S: 0.24 | 0.13 | 1.35 | 10.69 | 0.27 / 0.64 / 0.09 | 2 | 120 | 5 / 3 / 3 / 0 | 4 3 4 |
| N08 | open | 2 | 4 | no | A1 E: 1.68, A2 S: 19.07, B1 S: 0.52, B2 E: 3.60 | 9.12 | 2.57 | 0.28 | 0.67 / 0.33 / 0.00 | 1 | 31 | 6 / 1 / 2 / 0 | 4 4 4 |

## Each route on its own (EP:661; only a route with at least 3 counted)

- invited listeners: 0 counted, not shown on its own.
- invited describers: 0 counted, not shown on its own.
- open listeners: target median 3.50 (n=11).

| Clip | n | plain: understanding | understanding | content | voice clarity | not talking over | overall | would watch again | comprehension correct / judged (unanswered, not judged) |
|---|---|---|---|---|---|---|---|---|---|
| B | 11 | 1.00 (n=11) | 4.00 (n=11) | 4.00 (n=11) | 4.00 (n=10) | 3.00 (n=11) | 3.00 (n=10) | 4.00 (n=11) | 0 / 0 (5, 6) |
| A | 11 | 3.00 (n=11) | 4.00 (n=11) | 4.00 (n=10) | 4.00 (n=11) | 4.00 (n=11) | 4.00 (n=11) | 4.00 (n=10) | 0 / 0 (0, 11) |

- open describers: ratio median 1.02 (n=5); without own tools 1.02 (n=5).

| Measure (median over describers) | value |
|---|---|
| time ratio (editing / from scratch) | 1.02 (n=5) |
| time ratio without own-tools describers | 1.02 (n=5) |
| from scratch, minutes per content minute | 12.07 (n=5) |
| editing, minutes per content minute | 3.53 (n=5) |
| share of draft lines kept | 0.09 (n=5) |
| share of draft lines edited | 0.91 (n=5) |
| share of draft lines deleted | 0.00 (n=5) |
| lines added | 1.00 (n=5) |
| character edit distance | 185.00 (n=5) |
| share of draft lines marked correct | 0.27 (n=5) |
| share of draft lines marked minor error | 0.27 (n=5) |
| share of draft lines marked wrong | 0.45 (n=5) |
| share of draft lines left unmarked | 0.00 (n=5) |
| rating: effort | 3.00 (n=5) |
| rating: accuracy | 2.00 (n=5) |
| rating: would use | 3.00 (n=5) |

Marks over all edited draft lines (55 lines): correct 22, minor error 14, wrong 19, unmarked 0.


## Counts only

Exposure question (EP:593-596, EP:602): clips excluded (yes) 0; not sure 2; unanswered 0 (describers without final questions: 0).
- listeners: clip B: 沒有 9, 有 0, 不確定 2, unanswered 0; clip A: 沒有 11, 有 0, 不確定 0, unanswered 0.
- describers: clip B: 沒有 5, 有 0, 不確定 0, unanswered 0; clip A: 沒有 5, 有 0, 不確定 0, unanswered 0.

Vision status by route (EP:639): invited: 全盲 0, 低視能 0, 看得見 0, 不想說 0, unanswered (recruitment answer used) 0, unanswered (treated as 不想說) 0; open: 全盲 6, 低視能 5, 看得見 7, 不想說 2, unanswered (recruitment answer used) 0, unanswered (treated as 不想說) 1.
Describer experience by route (EP:643): invited: 有 0, 沒有 0, unanswered 0; open: 有 5, 沒有 8, unanswered 0.
English-dialogue answers, counted listeners: 大部分聽得懂 6, 聽得懂一部分 3, 幾乎聽不懂 2, unanswered 0.
Device used, counted listeners (EP:474, EP:689): 電腦 6, 手機或平板 4, 其他 1, unanswered 0.

## Anomalies and warnings

- rating or choice values not recognised: 0
- describer halves with zero or missing time: 0
- describer halves sent as both kinds: 0
- describer tasks not matching row: 0
- describers with both kinds but no ratio: 0
- comprehension answers not judged: 30
- fallback results with no recognised answer: 0
- fallback results with no recognised answer used: 0
- listeners counted in both rounds: 0
- describers counted in both rounds: 0
- from scratch halves in time measures with one timed stretch over 60 min: 1
- from scratch halves with one timed stretch over 60 min open no experience group: 0
- receipts applied: 0
- receipts not found: 0
- receipts given too late: 0
- receipts on test code: 0
- receipts same code: 0
- fallback invited code differs: 0
- ties broken: 0
- invited round1 codes with only round2 submissions: 0
- warning: run with --no-invited-route: no code counts as invited

## Stated with the results

- No significance tests are run (EP:482).
- The describers' correctness marks replace Stage I's AI-assisted frame check as the human check of accuracy (EP:465).
- A from-scratch script is never checked for fit, so the time comparison is conservative toward GapCaster (EP:471).
- The described version is always heard after the plain one, so a rise in understanding includes the effect of hearing the clip twice. 'Would watch again' reflects interest in audio description in general and is not used to compare versions (EP:472, EP:601).
- Listeners heard the raw R16 draft only; no describer-approved version was made, and nothing is claimed about how the draft compares with one (EP:589, EP:601).
- The same person may take part more than once under different open codes, or under an invited code and an open code; this cannot be ruled out or checked (EP:664).
- On the open route, age, vision status and describer experience are as declared and are not checked, and a submission cannot be shown to come from a person who took part as described (EP:665).
- Open participants choose themselves from a public link, unlike the invited route (EP:666).
- No counted submission is removed because of its answers; data are left out only by the rules of section 8 and Amendments 1-3, 7, 8 and 9 (EP:667).
- Listeners who cannot use a web page with a screen reader could not take part (EP:689).
- No participant's words are quoted, and free-text answers are never published (EP:689).
- Round 1 on its own is computed with round 1's rules as locked at 12:00 Taipei time on 30 November 2026 (EP:477). Round 2 was added afterwards by Amendment 7. The main numbers pool both rounds, and each round is also given on its own when it has at least 3 counted in that role (A7 item 6).
- Round 2 ran for 28 hours (12:00 on 2 December to 16:00 on 3 December 2026, Taipei time; extended on 3 December from 09:00 to 15:00, Amendment 8, and to 16:00, Amendment 9); round 1 ran for almost five days. The two rounds' participants may differ in who they are and how they heard of the trial (A7 item 8).
- Round 2 was extended on 3 December 2026 from 09:00 to 15:00, Taipei time (Amendment 8). The owner decided this at 08:06 that day, during round 2 and before its window closed, from head counts only: the kind, code and time received in the names of the inbox's stored records. No round-2 answer had been read, and round 2 had not been exported. The messages sent to partner organisations on 2 December gave 09:00 as the end, so some people who heard of the trial through them may not have known of the extension. The used round-2 submissions received during the extension are counted by kind and route, with the counted listeners and describers who have one; these counts describe the extension, and no result is split by them (Amendment 8).
- Round 2 was extended again on 3 December 2026, from 15:00 to 16:00, Taipei time (Amendment 9), to give people invited after a check at about 11:45 more time to finish. It was decided at 13:30 that day, during round 2 and before its window closed, by a rule the owner set at about 12:47 and changed at about 13:12: extend unless round 2's counted describers had reached the describer participant target of 6 by 13:30. Under the first rule (extend if they were still fewer than 3), round 2 would not have been extended. Unlike Amendment 8, this decision used counted head counts: how many participants these rules count, which depend on the answers to the vision-status, experience and exposure questions and on whether the answers and halves that being counted needs were sent. They were read through a counts-only check (stage2/pilot/count_eligible.py, which runs this analysis in memory, and a watcher that runs it every few minutes) that prints only head counts. The check prints no result value, and the assistant read none: no time measure, share, mark, rating, comprehension answer, median, per-person value or whether an outcome target is met. The only times read were the receive times in the names of the inbox's records, as for Amendment 8; the describers' wall-clock time from consent to final page was taken from them, not the active time measured here. The decision does not depend on any result value. Repeated counts can show one person's answers to the eligibility questions, and whether that person sent what being counted needs, never an outcome. The messages and pages seen before Amendment 9 gave 09:00 or 15:00 on 3 December as the end, so some people may not have known of this extension. The used round-2 submissions received during this extension (15:00 to 16:00) are counted by kind and route, with the counted listeners and describers who have one; these counts describe the extension, and no result is split by them (Amendment 9).
- The same person may have taken part in both rounds under different open codes. Round-1 participants were asked not to take part again, but this cannot be checked, and the exposure question asks about audio description met before taking part in this trial, so such a person may have answered no (A7 item 8).
- The described drafts stayed public on the trial site after round 1, so a round-2 participant may have heard or seen them before taking part; the exposure question asks about this, and a yes excludes that clip (A7 item 8).
- A round-2 participant could change their mind only until round 2's window closed, at 16:00 on 3 December (A7 item 8; extended from 09:00 to 15:00, Amendment 8, and to 16:00, Amendment 9).
- Round 2's participants used the redesigned trial site (v6), and some may have used its English interface, which is a translation; the clips and the narration are the same in both interfaces. The number of used submissions in each interface language is given by round (A7 items 2 and 8).
- This qualifies the statement on EP:471 above. The writing page's timer keeps running while the page is closed until the describer presses pause, because a from-scratch describer may write in their own tools (EP:435); the review page leaves out time while the page was closed (over 30 s) or the computer was asleep (no tick for over 10 minutes). So a long unpaused break on a from-scratch half raises its time and favours GapCaster, and in that case the time comparison is not conservative. From-scratch halves in the time measures with one timed stretch over 60 minutes are counted under anomalies. (Added on 3 December 2026, during round 2 and before any round-2 value was read.)

## Data quality (Amendment 10)

Added by hand on 3 December 2026, after round 2's data lock and after this report was first published; not computed by `analyze.py`. Nothing above is changed. No counted submission is removed because of its answers (EP:667), and every number above stands as computed. The facts below come from the per-person tables above, from the names of the inbox's stored records (kind, code, time received; as in Amendments 8 and 9) and from the trial site's code. How these records arose has not been established.

**Limitation, stated with the results** (Amendment 10, item 7; it adds to the list under "Stated with the results" above, which is computed by `analyze.py` and is not edited): "Some open submissions are identical across codes, and some describer halves have recorded times outside the task. They are counted as the rules say, and an exploratory side by side is shown next to the results (Amendment 10)."

**Identical rows**

- **Listeners.** 9 of the 18 counted listeners fall into 3 sets whose rows are identical in all 16 answers shown per listener (and so in mean overall):
  - V04, V06, V07, V11 (blind or low vision) and S04 (sighted). Mean overall 3.50; clip B's comprehension is unanswered and clip A's is answered.
  - S01 and S02 (sighted).
  - S03 and S07 (sighted).
- **A near match.** V08 agrees with the first set on every answer it gives and leaves four ratings blank (clip B voice clarity and overall; clip A content and would watch again), so its mean overall, 4.00, rests on one rating, against the set's 3.50. It is not identical, so it is not in a set. The 6 unanswered clip-B comprehension answers among the 18 counted listeners are those of V04, V06, V07, V08, V11 and S04.
- **Other close rows.** Some rows differ from another row in 1 or 2 of the 16 answers: V03 and S05 in one; S01, S02 and S05 in two; S03, S07 and S06 in two. They are not treated as identical.
- **Describers.** D04 (counted) and N02 (open, answered 沒有) have identical edited-half measures: shares kept, edited and deleted 0.64 / 0.36 / 0.00, 0 lines added, edit distance 48, marks 7 / 3 / 1 / 0. Both drew row 3, so both edited A2 and B1. Their times and ratings differ.

**Timing**

- **Listening.** Playing both clips plain and then described takes about 330 s (clip A 82.1 s and clip B 83.1 s, each the sum of its two half durations under Readings, each played twice). Checked for all 18 counted listener codes: for 6 of them (4 blind or low vision, 2 sighted), the listening result was received less than 330 s after the code's first consent record, between 6 s and about 4 minutes; 4 of these 6 are in the sets above. Which codes they are is not shown, because receive times per code are not among the values the consent form says are published. This alone does not show that the audio was not played:
  - The listening page can be filled in before a code is given, and its answers move to the first code typed.
  - A consent record that failed to send is sent again later, or with the answers.
  - The page does not record whether a recording was played.
- **D02.** Its from-scratch half A1 recorded 135.42 minutes per content minute, about 95 minutes for a 42-second half.
  - This is the one from-scratch half with a timed stretch over 60 minutes under Anomalies and warnings.
  - It is a case of the bias stated above: a long unpaused break raises from-scratch time and favours GapCaster.
  - D02's ratio is 0.04 with this half and 0.25 without it.
- **N07.** It recorded about 0.8 s (A1, from scratch), 0.5 s (B1, edited, every line marked) and 8.8 s (B2, from scratch). It also sent review and writing records after its final page. For each half the last record received in the window is used (EP:631).
- **Halves shorter than the half itself.** 6 halves of 3 open describers who answered 沒有 recorded less active time than the half lasts: N04 A2 and B1, N07 A1, B1 and B2, and N08 B1. The pages allow this. The writing page's timer starts when its Start button is pressed, not when typing starts. The review page's timer starts at the first mark or edit. So watching, or typing before that point, is not timed.

**What the trial site allows** (trial site commit 34defeb)

- **Listening page.**
  - A listening result can be sent with a code alone. The consent note never blocks a send.
  - When one browser tab is pointed at another code, the page reloads, and it does not clear its form if the new code has nothing saved. In Firefox the browser can then restore the previous answers, except the comprehension boxes, under the new code. This was found in a local test that sent nothing. The rows above have clip A's comprehension answered and differ in the vision answer, so this alone does not produce them.
- **Review pages.** They keep progress per browser and clip half, not per code. The code in the link is used only when nothing is saved, and the join page's 換另一個人 does not clear it. So a second person on the same browser starts from the first person's finished review, with the same marks and edits.
- **Inbox and analysis.** The inbox keeps no IP address or other identifier. The analysis keeps the last record per code, kind and half, and does not compare codes (EP:631, EP:664).

**Side by side (exploratory, not pre-registered)**

The criteria were set after every result above, and the facts in this section, had been seen. They are applied to every code. Groups smaller than 3 are not shown (EP:476).

- **(a) Identical records counted once.** Where listening results are identical across codes in every answer shown here, one row of each set is kept. The rows are identical, so the kept values are the same whichever row it is; only the group it counts in matters, and it counts in the group most of the set belongs to: the set of five counts once among the blind and low-vision listeners, and each sighted pair once among the sighted. Where a describer's edited halves, taken together, match another code's in every share, lines added, edit distance and mark count shown here (their times may differ), a counted describer's are kept and the other code's edited halves are left out of the time measures, so it has no time ratio; its ratings stay. This keeps D04's and leaves out N02's.
- **(b) Times outside the task.** A half with under 10 s of active time, or with a single timed stretch over 60 minutes, is left out of the time measures: D02 A1, and N07 A1, B1 and B2.

| Blind and low-vision listeners (median, n) | as published (pre-registered) | (a) counted once (exploratory) |
|---|---|---|
| mean overall rating: the target (median ≥ 4, n ≥ 5), judged on the first column only | **3.50 (11): not met** | 4.00 (8): exploratory, not a result against the target |
| B plain: understanding | 1.00 (11) | 1.00 (8) |
| B understanding | 4.00 (11) | 4.00 (8) |
| B content | 4.00 (11) | 4.00 (8) |
| B voice clarity | 4.00 (10) | 4.00 (7) |
| B not talking over | 3.00 (11) | 4.00 (8) |
| B overall | 3.00 (10) | 4.00 (7) |
| B would watch again | 4.00 (11) | 4.00 (8) |
| A plain: understanding | 3.00 (11) | 2.50 (8) |
| A understanding | 4.00 (11) | 4.00 (8) |
| A content | 4.00 (10) | 4.00 (7) |
| A voice clarity | 4.00 (11) | 4.00 (8) |
| A not talking over | 4.00 (11) | 4.00 (8) |
| A overall | 4.00 (11) | 4.00 (8) |
| A would watch again | 4.00 (10) | 4.00 (7) |

- **Listener variants.**
  - Leaving out every member of the sets gives a mean overall median of 4.00 (n = 7), and leaving out V08 as well gives 4.00 (n = 6). Leaving V08 out of (a) also gives 4.00 (n = 7).
  - Sighted group under (a), n = 4: mean overall 3.75, B understanding 3.50, B content 3.50 and B overall 3.50, against 3.50 (worked out from the 7 rows above; this group has no target), 4.00, 4.00 and 3.00 with all 7. Every other median is unchanged. Leaving out every member would leave 2, which is not shown.
- **Describer variants.**

| Describers (median, n) | as published (pre-registered) | (a) (exploratory) | (a) and (b) (exploratory) |
|---|---|---|---|
| counted: time ratio, the target (median ≤ 0.5, n ≥ 3) | **1.02 (5): not met** | 1.02 (5) | 1.02 (5) |
| counted: ratings effort, accuracy, would use | 3, 2, 3 (5) | 3, 2, 3 (5) | 3, 2, 3 (5) |
| answered 沒有: time ratio | 0.92 (8) | 0.86 (7) | 0.81 (6) |
| answered 沒有: would use | 4 (8) | 4 (8) | 4 (8) |

- **Whole-describer cuts.** These are not among the criteria and are given only to show their direction. Leaving out D02 and D04 entirely would give 1.19 (n = 3). Leaving out instead D03, the counted describer with the least total time, would give 0.69 (n = 4). Cuts of whole describers can be chosen to move the median either way, which is why none is used.

**Judging the targets.** The targets are judged only on the pre-registered analysis above: listeners 3.50 (n = 11) and describers 1.02 (n = 5), both not met. The values in this section are not results against the targets.

## Readings of the protocol where its text is open

- Window end (EP:590, EP:630): 'to 22:00 on 29 November' is read as exclusive, as the inbox does (src/inbox.js: a request at or after 22:00:00.000 Taipei is closed). A fallback received at exactly 22:00 is outside the window. The same reading is used for the consent deadline 'by the end of the window' (EP:687). Round 2's window (A7, 12:00 on 2 December to 16:00 on 3 December, as extended on 3 December from 09:00 to 15:00 by Amendment 8 and to 16:00 by Amendment 9) and its consent deadline (16:00 on 3 December, Amendment 9) are read the same way: start inclusive, end exclusive.
- Rounds (A7): a submission's round is the window it was received in (the inbox's server time, or when the mailbox or LINE received a fallback result), never the round field a page sends. A submission received outside both windows, for example between the rounds, is 'outside the window'.
- Consent per round (A7): a submission is used only if its code has a consent record that counts for the submission's round. Round 1 keeps its rules as locked at 12:00 on 30 November (EP:477): a v4 record, or a v3 reply sent before Amendment 3, received before 22:00 on 29 November (EP:687). Round 2: a v4 or v5 record, or such a v3 reply, received before 16:00 on 3 December (extended on 3 December from 09:00 to 15:00, Amendment 8, and to 16:00, Amendment 9); a record received before round 2 opened (for example in round 1) counts. So a consent given in round 2 never makes a round-1 submission count, and round 1 on its own is exactly the analysis as locked. A7 as given names round 1's deadline 'lock 30 Nov 12:00'; it is read as round 1's rules as locked at that time, not as moving the deadline from 22:00 on 29 November. The inbox was closed in between, so only a result sent by e-mail or LINE could bring a record then; such records are counted (consent.by_round.1.received_after_window_before_lock) and warned about. When that count is 0 both readings give the same numbers.
- Consent v5 (A7): the v5 pages did not exist when this was written. A v5 record is taken to need the same boxes as v4 with the version changed in '讀過試用同意書 v5'. A v5 record without one of these boxes is counted as 'a required box missing' and gives a warning, so that a wording change on the v5 pages is seen before the numbers are used. The consent tally's 'not_v4' counts records whose version is not accepted for any round they could count for (v4; v5 only for round 2).
- A code's round (A7 item 3): each code belongs to one round. An invited code belongs to the round given for it in invited.csv (column round). When none is given (empty, or no column), its number decides: round 1 issued only W01-W07 and L01-L14 (the numbers of Amendment 1's caps of 7 describers and 14 listeners, EP:585, EP:617, in booking order, EP:644; make_invite.py), and a round-2 code has a number not issued in round 1 (A7 item 3), W08-W14 or L15-L28 (make_invite.py, within A7 item 4's caps). So a round-1 number is round 1, a round-2 number is round 2 with a warning (invited.csv should say 2), and any other number stops the run. A given round is used even when the number does not match it, with a warning. A round-1 number given round 2 is taken as round 2 only when nothing in the inputs shows that number in round 1, with a warning; the run stops when another invited.csv row has the number, when a v3 consent reply is under a code with it, or when a receipt for the code was given, or a submission under a code with it (or given to the code by a receipt) was received, before the round-1 lock at 12:00 on 30 November. A number issued in round 1 that left no trace in the inputs cannot be seen; the warning asks the owner to check it. An open code belongs to the round of the window in which the first submission under it (a consent record included, any source) was received; a submission received outside both windows does not decide it. A code's submissions received in the other round's window are not used ('other_round') and their number is reported, so a round-1 code can neither add to nor replace its round-1 data in round 2. An invited code given round 2 that has a submission received in round 1's window stops the run (A7: round-2 invited codes have numbers not issued in round 1). An invited code of round 1 with submissions only in round 2's window is warned about (it may have been issued for round 2 without its round in invited.csv).
- Pooling (A7 item 6, EP:631): the main numbers pool both rounds under the unchanged rules. Since each code belongs to one round, each code's used submissions all come from its own round, and 'the last submission received inside the window' (EP:631) is inside that round's window. Each round on its own is the same analysis run on that round's submissions only, so round 1 on its own gives the round-1 numbers as locked, and the pooled n is the sum of the two rounds' n. The number of codes counted in both rounds is reported as a check; it is always 0.
- Targets by round (A7): a round's targets are shown when that round has at least 3 counted participants in that role (listeners, or describers); otherwise only its counted n is given. When shown, each target gives its own n (a counted describer without both kinds of timed halves has no ratio), as the targets do for the pooled numbers (EP:481, EP:483).
- Receipt numbers (EP:632, A7 item 5): a receipt counts when the invited person it names gave it to the owner before their round's deadline: 12:00 on 30 November for a round-1 code (unchanged), 16:00 on 3 December for a round-2 code (extended on 3 December from 09:00 to 15:00, Amendment 8, and to 16:00, Amendment 9). The submission it points at must also be in that code's round (A7 item 3); otherwise it is 'other_round'.
- Open withdrawals by round (A7 item 6): an open code's data are deleted when it withdraws, so its round is not known afterwards. Open withdrawals are given for both rounds together only; invited withdrawals are given by round, from invited.csv.
- Test codes (EP:475, EP:620): every code starting with T is treated as a test and excluded, as the protocol says, although the inbox itself only treats T00-T99, TOL-xxxxx and TOW-xxxxx as test codes (trial-inbox/README.md). A receipt number pointing at a submission under a T code is not applied (the exclusion of T codes wins).
- Open codes (EP:618): only OL-/OW- followed by exactly five characters of the code alphabet are open codes; any other code starting with OL- or OW- is 'any other code' (EP:620).
- Invited codes (EP:632): a code 'starts with an invited number' when it begins with the W or L number of a code listed in invited.csv; a W/L code whose number was never issued counts under 'any other code' (EP:620).
- v3 consent replies (EP:686): Amendment 3 is dated 23 November 2026 without an hour, so 'before this amendment' is implemented as received before 24 November 00:00 Taipei; the owner should list only replies sent before the amendment was published.
- Consent items (EP:682, EP:683, EP:687): 'every required box ticked' is checked against the exact item strings the pages send; a describer's section-7 options are answers, not required boxes.
- Open enrolled (EP:660 with EP:687): 'enrolled' on the open route is an open code with a qualifying record (v4, or v5 for round 2) received inside the window of the code's own round (A7 item 3), among the data present in the export. Withdrawn open codes (whose records were deleted) are not in 'enrolled' and are reported only as withdrawals. Invited enrolled is every code in invited.csv, withdrawn ones included.
- English-dialogue groups (EP:453): the protocol says 'two groups' but the listening page offers three answers (大部分聽得懂, 聽得懂一部分, 幾乎聽不懂). No merging is guessed: clip A is analysed per answer (plus unanswered), each group only when it has at least 3 listeners (EP:476). The consent form (consent.md section 6, 不會公開) says that for this question only the count of each answer is published, so the split is written only to the private file (PRIVATE-do-not-publish/), never to analysis.json or report.md, which carry only the count of each answer among counted listeners.
- Half durations (EP:433, EP:467 'the sum of the halves' content minutes'): taken from trial-media.json (clip_seconds and h2_start_s, the values the review pages use as their windows): A 42.083 s + 40.017 s, B 46.25 s + 36.85 s. The writing-page video files measure 40.0 s (A second half) and 36.875 s (B second half) by ffprobe.
- Edit distance (EP:460): computed line by line, as the review page records which final line belongs to which draft line: for each draft line, the Levenshtein distance (Unicode code points, after trimming) from the draft text to the final text (an empty string when deleted), plus the length of every added line. It is not the distance between the two halves joined into one string.
- Shares of draft lines (EP:459): a line is deleted when the log marks it deleted or its final text is empty; edited when not deleted and its trimmed text differs from the draft; kept otherwise. Per describer the shares are pooled over that describer's counted edited halves.
- Time measures (EP:655, EP:656): a half whose active time is zero or missing is left out of the time measures; a describer's ratio needs at least one edited and one from-scratch half with active time above zero.
- A half sent both as a writing-page result and as a review-page log (or a task that does not match the describer's counterbalancing row) is still counted as given (EP:667: no counted submission is removed because of its answers); the number of such cases is reported.
- Groups smaller than 3 (EP:476): applied to the side groups (sighted listeners, open describers who answered 沒有, each route's own medians, the English-dialogue groups). A side group's values are shown only when at least 3 of its members are counted: EP:636 and EP:642 count those who answered, but a group of 3 who answered with 2 counted would show 2 people's values, which EP:476 and consent.md section 6 forbid; both numbers are always reported. The main listener and describer results are always shown with their actual n (EP:481, EP:483).
- Targets (EP:467, EP:468): the median and the 'met' decision are computed from unrounded per-person values; numbers are rounded only for display (4 decimals in analysis.json, which also gives the unrounded median of each target).
- Vision status (EP:639): 'published only as the number of each answer, by route' and 'which of 全盲 and 低視能 a code answered is never shown' conflict when a route's counts give every listed code's answer (one of the two is 0 and no recruitment answer was used, while the route has codes in the per-listener table). The program then keeps the promise to participants (consent.md section 6): for that route it publishes 全盲 and 低視能 as one combined number, writes the split to the private file and gives a warning.
- Fallback result texts (EP:630): a text counts only when it is complete (its title line, the 代號 line and the closing 未答 N 題 line); lines wrapped by a mail client are joined back and consent items are compared ignoring spaces; the code inside a fallback file is cleaned the way the pages clean a typed code (common.js cleanCode) before it is compared with the listed code. A complete result with no answer at all still counts as the latest submission (EP:631, EP:667) and is counted and warned about.
- Comprehension (EP:452, answer-keys.md): answers are judged by Ted, by meaning. The program only suggests a judgement from the key's words; an answer without Ted's judgement is reported as 'not judged', never as correct or wrong. Amendment 3 item 2 (EP:689: free-text answers are never published) overrides the key file's line about listing doubtful answers word for word: doubtful answers are reported as a count.
- Recruitment answer of invited listeners (EP:413, EP:638): invited.csv must give 全盲 or 低視能 for every L code, since recruitment recorded only that self-description; a missing or other value stops the run (exit 2) rather than silently treating an unanswered vision question as 不想說.
- Per-person values are listed under a label, not under the participant's code (EP:481: "per-person values under a code"; consent.md, the one-minute summary and section 10: results are published under 匿名代號, anonymous codes). V01–V11 are the blind and low-vision listeners, S01–S07 the sighted listeners, D01–D05 the counted describers and N01–N08 the open describers who answered 沒有, each in the order the codes sort in. An open code is the only thing a person needs to ask for deletion (consent.md section 5), so it is no longer listed here. A participant still asks for deletion by giving Ted their own code. No value changes. The first published version of this report (3 December 2026, commit 447399a) listed the full codes in the same rows and the same order. It remains in the repository's history, so each label can be matched to its code there. The labels keep the codes out of this version, not out of the record (Amendment 10).
- Section-7 options (EP:688: whose text may go into the entry) are not part of the section 8.5 analysis and are not computed here.
- The dot plot (EP:464, EP:600) is not drawn here; analysis.json holds one value per person for it, with the rounds its used submissions came from (A7).
