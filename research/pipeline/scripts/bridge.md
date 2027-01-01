# `bridge.py`

**It asks an already-running index for code, and checks a quote is really on that line.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-12-04 | 99 lines at first, 288 at most | 11 | `lane.py` (find, read, ask) does its job today, with `pack.py` for saved packets |

## How it works

```text
agent or script: command + index folder
   │
   ▼
read LIVE.json (where the holder is, and its key)
   │        └─ not there ─► "not live" (exit 3)
   ▼
send the request to the holder on the same computer
   │        ├─ slow ─► "busy, ask again" (exit 3)
   │        └─ refused ─► reason (exit 4)
   ▼
holder searches its index; for confirm, reads the file now
   │
   ▼
CONFIRMED or NOT CONFIRMED, lines, places or a packet
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| 60 checks, test holder, measured once | 7.5 s, one process per check | 0.26 s, loaded once |
| 6 checks, slowdown fix, same answers | 1394 ms | 125 ms |
| Judge turns, batched checks, one trial | 97 | 33 |
| Whole run time, same trial | 502 s | 281 s |
| Judge cost, same trial | 47 cents | 61 cents (dearer) |
| One confirm, holder running | not measured | about 0.1 s |
| Reading lines, one laptop, measured once | not measured | 0.13 s |
| Meaning search, 238,280 chunks, same laptop | not measured | under 1 s |
| 57 checks after a Haiku read of 28 MB (about $18), one job | not measured | 0.6 s |
| Rehearsal, each of 10 cycles, lines cut off | not measured | 30 of 30 confirmed, 1.0 to 1.1 s per cycle |
| Live loop, one run, 4 picks handed back | not measured | 4 confirmed, 0 thrown out |

## How it was tested

**1. One load against many, date not recorded**
- **Tested on:** 60 picks on a test holder
- **Against:** one process for each pick
- **Run by:** a script; model not recorded
- **Judged by:** time taken
- **Result:** 0.26 s against 7.5 s
- **Falls short:** measured once, on a test holder
- **Verdict:** thin. It shows a speed gain for the way it is called.
- **Source:** `CONVENTIONS-AND-FAILURES.md:350`

**2. Slowdown fix, date not recorded**
- **Tested on:** six confirms
- **Against:** the slowed version
- **Run by:** not recorded
- **Judged by:** time, and same answers
- **Result:** 125 ms against 1394 ms
- **Falls short:** shows a fault was removed, not that the script beats plain file reading
- **Verdict:** thin
- **Source:** lesson "Decorator silently slowed the bridge"

**3. Batched checks with a judge, date not recorded**
- **Tested on:** a chain of agents doing work and a judge
- **Against:** checks not batched
- **Run by:** models not recorded
- **Judged by:** judge turns, run time, cost
- **Result:** fewer turns and faster, but the judge cost more
- **Falls short:** one trial
- **Verdict:** thin
- **Source:** `full-guide.md:32`, `CONVENTIONS-AND-FAILURES.md:815`

**4. Speed of single answers, 2026-12-04 and undated**
- **Tested on:** a live index; 238,280 chunks on one laptop
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** time taken
- **Result:** about 0.1 s to confirm, 0.13 s for lines, under 1 s to search
- **Falls short:** no comparison, and the holder must already be running
- **Verdict:** can't tell if it helps
- **Source:** commit `72ff07a9`, `live-directory.md:228`

**5. Loop runs, 2026-12-31**
- **Tested on:** a rehearsal and live loop runs on a live index
- **Against:** nothing
- **Run by:** Haiku picks in the live runs; rehearsal model not recorded
- **Judged by:** picks confirmed or thrown out
- **Result:** all picks handed back were confirmed. One no-fault wave handed back none.
- **Falls short:** nothing was thrown out, so it does not show a wrong quote being caught
- **Verdict:** only shows that it runs
- **Source:** `cycles.txt:1`, `final/SUMMARY.md:4`, `no-fault-run-SUMMARY.md:4`

**6. Code tests, 2026-12-23 and 2026-12-28**
- **Tested on:** the Prefetch test suite on Windows
- **Against:** for the close fix, the tests failed without it and passed with it
- **Run by:** test suite, plus a second reviewer
- **Judged by:** pass or fail
- **Result:** 743 passed, 3 skipped; later 1,129 passed, 5 skipped
- **Falls short:** covers more than this script. These two runs were not on Linux or macOS.
- **Verdict:** only shows that it runs
- **Source:** Prefetch pull requests #6 and #19

## Where it broke

- 2026-12-04: a missing value was not guarded against. Fixed the same day.
- 2026-12-05: on Windows, some characters crashed it after CONFIRMED and looked like bad usage (7 of 78 picks). Fixed.
- 2026-12-23: a slow holder was reported as not live. Fixed in 1.11.1.
- 2026-12-23: `ask` could return an empty packet with no reason. Fixed in 1.12.0.
- Date not recorded: a change in 1.14.0 made another tool start one process per request. Fixed.
- Date not recorded: a quote split up by the shell left extra arguments, so `confirm` could check only part of it. Fixed by refusing extra arguments.

## Worth keeping

- Check the exact quote on the exact line, instead of trusting a summary.
- For many checks, load it once and reuse it.
- Reach for it when the same files are asked about again and again. Today, start with `lane.py`.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-04 | born | 99 | Thin client for the holder: confirm, lines, find, ask, copies; missing-value guard same day. |
| 2026-12-05 | better | 111 | UTF-8 output fixes Windows crash on arrows that looked like bad usage. |
| 2026-12-22 | same | 111 | Only the description of how confirm reads files changed. |
| 2026-12-23 | better | 146 | Plain socket replaces urllib for faster start; extra arguments now refused. |
| 2026-12-23 | bloat | 216 | Three releases of pipe, atomic-write and reply-shape guards; busy no longer reported dead. |
| 2026-12-28 | bloat | 285 | LIVE.json locking and call_at added for lane ownership; no speed gain. |
| 2026-12-31 | same | 288 | Adds only a message when copies has no path. |

### Every version on record: 10

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 165 | 2026-12-04 | 102 | private original |
| 189 | 2026-12-04 | 99 | private original |
| 151 | 2026-12-05 | 111 | `git show 70ccd2136a:skills/datasets-frontier-prefetch/scripts/bridge.py` |
| 3500 | 2026-12-22 | 111 | `git show 290e729b48:skills/datasets-frontier-prefetch/scripts/bridge.py` |
| 3064 | 2026-12-23 | 216 | `git show 78a7b077ff:skills/datasets-frontier-prefetch/scripts/bridge.py` |
| 3174 | 2026-12-23 | 197 | `git show 16ac0908d4:skills/datasets-frontier-prefetch/scripts/bridge.py` |
| 3252 | 2026-12-23 | 180 | `git show a49cc0d741:skills/datasets-frontier-prefetch/scripts/bridge.py` |
| 3430 | 2026-12-23 | 146 | `git show b17f8a3c28:skills/datasets-frontier-prefetch/scripts/bridge.py` |
| 2908 | 2026-12-28 | 285 | `git show ea562de877:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/bridge.py` |
| 2266 | 2026-12-31 | 288 | `git show ba8a3dd2bc:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/bridge.py` |

### What the old guides said about it: 20 lines

Commands here are the old ones, kept to read.

- **procedure:** Live pick check: from the Prefetch skill folder `python -I -B scripts/lane.py open "JOB/source" "LANE"` (LANE outside source, same relative paths as `source_root`); require `held` and `live` true; test `python -I -B "BRIDGE" "INDEX" confirm GUIDE.md 1 "Choose the color for the status label"` and continue only on `CONFIRMED`; add `--live-index "LANE/index" --bridge "BRIDGE"` to a run from `w1`; do not edit the source until the first tier ends (chains.md, number 2271)
- **rule:** Default pick check uses the `src` snapshot: words on the named line, within three lines, or in exactly one place; bridge checks up to three lines either side in a live index; bridge reads the disk now, not the snapshot; chain does not search for Prefetch, give both paths (chains.md, number 2271)
- **rule:** Run `bridge.py` only from a trusted source (runs with your permissions); a holder left running since before a Prefetch upgrade runs old code: close your own lane and open in a fresh folder, leave another chat's holder; a dead index can stop the run with exit 5 after reader spending (chains.md, number 2271)
- **procedure:** Confirm one quote from the Bare Agents skill folder: `python -I -B "<prefetch skill>/scripts/bridge.py" "<index>" confirm "<path>" "<line>" "exact words"`; `<prefetch skill>` is the full path to `plugins/prefetch/skills/datasets-frontier-prefetch` (checkout) or `skills/datasets-frontier-prefetch` (installed plugin); `<index>` is the full path to `LANE/index` from `lane.py open`; `<path>` is relative to the lane's folder, so open it on the same `--root` the packets used (full-guide.md, number 2377)
- **rule:** `<line>` is counted in the file on disk now, because confirm reads the current file, not the index; neither bridge command searches for Prefetch (full-guide.md, number 2377)
- **branch:** 1.4.0 added copy counting, a disk index held in RAM, holder and bridge (775845fd, 4 December). 1.5.0 released the idle graphics card (HISTORY.md, number 2300)
- **number:** 1.14.0 tests, Windows: PR #18 14 new (4 controls), 1,088 passed, 5 skipped; PR #19 41 new, 1,129 passed, 5 skipped; PR #20 5 new, 1,134 passed, 5 skipped, real waits timed at 60.0 s and 5.0 s with clean retry; keeper-wait tests first ran on Linux in that PR's Ubuntu job (HISTORY.md, number 2300)
- **procedure:** Check reader quotes with `questions.py check`; recheck one live-index line with `bridge.py confirm` (check-pages.md, number 2334)
- **procedure:** Ask with `meaning_packet.py --live-index LANE/index --max-bytes --wide-bytes` (one run for both sizes), or query `bridge.py` for a known line (live-directory.md, number 2413)
- **procedure:** `python -I -B scripts/bridge.py LANE/index confirm "src/app.py" 12 "def main"` (root-relative, forward slashes) (live-directory.md, number 2413)
- **rule:** `confirm` exits 0 for both `CONFIRMED` and `NOT CONFIRMED` (read the verdict); matches within 3 lines count (look for `on that exact line`); reads disk each time; `unchanged since it was indexed` = size, timestamp, chunk fingerprints match; `CONFIRMED` proves the words are there, not that the finding is right (live-directory.md, number 2413)
- **procedure:** Have agents return path, line and quoted words, and a script `confirm` each before a dearer model sees them; for `lane.py check`, one finding per line, tab-separated (live-directory.md, number 2413)
- **procedure:** `python -I -B scripts/bridge.py LANE/index` with `status`; `refresh`; `lines src/app.py 10 16`; `find "parse_args"`; `copies src/app.py`; `ask "Which function reads the input?" --out answer.md` (live-directory.md, number 2413)
- **rule:** `ask` `--max-bytes` default 24,000; if no match fits whole it shows the part around the best line; "larger limit needed" means not one line fitted, not nothing found (live-directory.md, number 2413)
- **rule:** `find` shows first 20 matches (`--limit N`); `PREFETCH_LIVE` omits the index argument; `--model` on open picks the model (live-directory.md, number 2413)
- **number:** Same tree: file lines in 0.13 s; meaning search over 238,280 chunks under 1 s (live-directory.md, number 2413)
- **rule:** Exit 2 = bad usage (too many arguments, split quote) or `--out` unwritable; 3 = no live holder, broken `LIVE.json` or partial JSON reply (with `"live": true, "busy": true` still working: ask again, same holder); 4 = holder refused or unreadable answer (live-directory.md, number 2413)
- **procedure:** Optional: trust bridge code first (runs with your permissions); test `python -I -B "BRIDGE" "INDEX" confirm GUIDE.md 1 "Choose the color for the status label"`, continue only on `CONFIRMED`; add `--live-index "INDEX" --bridge "BRIDGE"` from `w1` (relative paths match `source_root`; later stages unused); a dead index can stop after reader spend (chains.md, number 1126)
- **procedure:** Live calls on LANE/index: status, refresh, `lines src/app.py 10 16`, `find "parse_args"`, `copies src/app.py`, `ask "…" --out answer.md`, stop (live-directory.md, number 3529)
- **rule:** confirm: root-relative forward-slash path; exits 0 for CONFIRMED and NOT CONFIRMED, read verdict; match may be within three lines (look for "on that exact line"); proves words exist, not that finding is right (live-directory.md, number 1128)
