# `synthesis_check.py`

**It checks that each claim in a summary points to a real finding, with the same place and the same short verdict.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 17 Dec 2026 (the script table says 18 Dec) | 121 lines at first, 142 at most | 5 in the script table (6 copies listed) | Changed on 24 Dec 2026. Today's on or off state is not clear; its "home today" reads "nothing" |

## How it works

```text
findings list (JSON)        summary claims list (JSON)
        └──────────────┬──────────────┘
                       ▼
      compare row ID, file, line, short verdict
      (claim words and source files are not read)
                       ▼
 NO ROW │ UNKNOWN ROW │ WRONG PLACE │ CONTRADICTS
 FINDERS DISAGREE │ MISSING VALUE │ CASE DIFFERS
                       ▼
 exit 0 = matched │ 1 = problem │ 2 = could not check
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Planted claims with the verdict flipped, right place (17 Dec 2026) | not measured | 40 of 40 caught; the clean copy passed |

## How it was tested

**1. Planted wrong verdicts, 17 Dec 2026**
- **Tested on:** 40 claims with the `says` verdict flipped on purpose, plus a clean copy
- **Against:** the clean copy only
- **Run by:** not recorded (the script itself uses no model)
- **Judged by:** how many flipped claims it caught
- **Result:** all 40 caught, clean copy passed. Only for a flipped verdict at the right place
- **Falls short:** does not test claims whose words disagree, or whether agents do better work with it
- **Verdict:** thin
- **Source:** pull request #193, commit 43aee205

**2. Run on real files, 17 Dec 2026**
- **Tested on:** files from the project; details are cut off in the record
- **Against:** not recorded
- **Run by:** not recorded
- **Judged by:** not recorded
- **Result:** not recorded
- **Falls short:** we cannot see what it found
- **Verdict:** can't tell
- **Source:** pull request #193

**3. Code tests, 17 Dec 2026**
- **Tested on:** the script's own test file
- **Against:** the tests failing before the code or fix was in
- **Run by:** not recorded
- **Judged by:** tests passed or failed
- **Result:** first 8 failed and 2 passed, then 11 passed. After review, 6 failed and 11 passed, then 17 passed
- **Falls short:** does not show that it helps
- **Verdict:** only shows that it runs
- **Source:** pull request #193

**4. Full test set for release 2.8.2, 24 Dec 2026**
- **Tested on:** the whole release, not this script alone
- **Against:** nothing
- **Run by:** not recorded for the Windows run; GitHub runs the tests on Linux and Windows
- **Judged by:** tests passing
- **Result:** 1,077 tests passed on Windows
- **Falls short:** no separate result for this script, and no measure of help
- **Verdict:** only shows that it runs
- **Source:** release pull request #12

## Where it broke

- 17 Dec 2026: it was described as catching claims that contradict findings, but it only compared the verdict. Wording fixed.
- 17 Dec 2026: review found a problem with files that were not UTF-8 text. Fixed, with a test.
- 21 Dec 2026: blank values needed to count as missing. Fixed.
- 22 Dec 2026: a rewrite dropped both verdicts and most claim text from contradiction messages. Fix not recorded.
- 24 Dec 2026: paths differing only by letter case needed their own warning. Fixed with `CASE DIFFERS`.

## Worth keeping

Use it when merging agents' findings, to catch missing or mismatched references.
Exit 0 does not mean a claim is true: still read its words against the source line.
When they clash, the source wins.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-18 | born | 121 | Free literal comparison of place and verdict; findings show claim, values and re-read line |
| 2026-12-21 | same | 121 | Blank and whitespace values now count as missing |
| 2026-12-22 | worse | 131 | Rewrite: better path matching, but CONTRADICTS dropped both verdicts and most claim text |
| 2026-12-23 | same | 131 | Error messages bounded and made printable |
| 2026-12-24 | bloat | 142 | Added CASE DIFFERS findings for paths spelled with different letter case |

### Every version on record: 6

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 4330 | 2026-12-17 | 121 | private original |
| 4339 | 2026-12-17 | 94 | private original |
| 4297 | 2026-12-21 | 121 | private original |
| 1140 | 2026-12-22 | 131 | `git show 82c1cc83f7:skills/datasets-frontier-bare-agents/scripts/synthesis_check.py` |
| 912 | 2026-12-23 | 131 | `git show dc481c484f:skills/datasets-frontier-bare-agents/scripts/synthesis_check.py` |
| 708 | 2026-12-24 | 142 | `git show ea562de877:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/synthesis_check.py` |

### What the old guides said about it: 12 lines

Commands here are the old ones, kept to read.

- **procedure:** Outside the skill folder save FINDERS.json `[{"id":7,"path":"src/gate.py","line":8,"says":"closed"}]` (unique ids, all finders' rows joined) and SYNTHESIS.json `[{"claim":"The gate is closed.","row":"7","path":...,"line":8,"says":"closed"}]`; from skills/datasets-frontier-bare-agents run `python -I -B scripts/synthesis_check.py "WORK/FINDERS.json" "WORK/SYNTHESIS.json"`; exit 0 all match, 1 problems (NO ROW, UNKNOWN ROW, WRONG PLACE, CONTRADICTS, FINDERS DISAGREE, MISSING VALUE, CASE DIFFERS), 2 arguments/file/UTF-8/JSON/type/duplicate id/empty synthesis (synthesis.md, number 2637)
- **rule:** Never opens cited paths or starts workers; id number or text (7="7"); line ≥1; slashes and ./.. normalised; case ignored only for drive/share paths; check accented names by hand; `says` exact including case and spaces; blank/null/"None" = MISSING VALUE; messages count entries from 1 (synthesis.md, number 2637)
- **rule:** Still read each claim against source after exit 0: a reversed claim ("open") with intact fields passes (synthesis.md, number 2637)
- **procedure:** `synthesis_check.py "WORK/FINDERS.json" "WORK/SYNTHESIS.json"` compares row IDs, locations, literal values (not claim words, never opens cited files, so read each claim against source); exit 0 agree, 1 findings, 2 input error (commands.md, number 2376)
- **procedure:** From the skill folder: `python -I -B scripts/synthesis_check.py "WORK/FINDERS.json" "WORK/SYNTHESIS.json"` (python3 if needed), files in a work folder outside the skill. FINDERS is all finders' rows joined, e.g. `[{"id":7,"path":"src/gate.py","line":8,"says":"closed"}]`, ids unique; SYNTHESIS links claims by row, e.g. `[{"claim":"The gate is closed.","row":"7","path":"src/gate.py","line":8,"says":"closed"}]`. Self-test: as written exit 0; change synthesis says to `open` for exit 1 `CONTRADICTS 7 in synthesis 1` (finder id 7, list place 1), then restore. (synthesis.md, number 2525)
- **rule:** Reads two UTF-8 JSON lists, never opens cited paths or starts workers; ids are whole numbers or text (7 = "7"); lines are whole numbers from 1 (8 or "8"); slash direction and . or .. steps ignored; case ignored only in drive or share paths; accented names may look alike yet not match (check by hand); says matches exactly including case and spaces; list places start at 1. (synthesis.md, number 2525)
- **rule:** Exit 0 all row/path/line/says match; 1 a problem: NO ROW (claim lacks row), UNKNOWN ROW, WRONG PLACE (path/line differ), CONTRADICTS (says differs), FINDERS DISAGREE (same place, different says, even if one cited), MISSING VALUE (absent, blank, null or "None"), CASE DIFFERS (src/Gate.py vs src/gate.py: check whether one file, fix spelling, rerun); 2 arguments, file access, UTF-8, JSON structure, field types (e.g. list for path), duplicate finder ids or empty synthesis. (synthesis.md, number 2525)
- **rule:** Read each claim against source even after exit 0: a reversed claim ("The gate is open") leaves every structured field intact. (synthesis.md, number 2525)
- **procedure:** Run on structured claims (claim wording not read); resolve conflicts by "re-read that line; the source wins" (SKILL.md, number 1161)
- **procedure:** `python -I -B scripts/synthesis_check.py FINDERS.json SYNTHESIS.json` (UTF-8 lists); finders: {"id":7,"path":"src/gate.py","line":8,"says":"closed"}; synthesis: {"claim":"…","row":"7","path":…,"line":8,"says":"closed"}; then read each claim against its source (synthesis.md, number 1127)
- **rule:** Never opens cited files or reads claim words (a reversed claim passes), starts no worker. IDs string or int compared as strings; positive line numbers as int or decimal string; paths use Windows rules (case, slashes, dot segments) on all platforms, so keep case-sensitive trees separate; `says` compared exactly; messages count entries from one (synthesis.md, number 1127)
- **rule:** Exit 0 fields match; 1 findings: NO ROW, UNKNOWN ROW, WRONG PLACE, CONTRADICTS, FINDERS DISAGREE (same place, even if one cited), MISSING VALUE (absent, blank, null or "None" path/line/answer); 2 args, file access, UTF-8, JSON structure, field types, duplicate finder IDs or empty synthesis (synthesis.md, number 1130)
