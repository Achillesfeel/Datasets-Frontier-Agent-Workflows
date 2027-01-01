# `lane.py 1.x`

**It held a big job's folder open, checked what agents found, and closed with one short page.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-12-05 | 492 lines at first, 1772 at most | 13 | Retired. A rewritten `lane.py` uses one index in memory (best: 327 lines, 31 Dec). It drops `changed`, `check` and `compare`, including the quote check |

## How it works

```text
folder + lane name
  │
  ▼
open ─► count files ─► build index ─► holder keeps it ready
  │
  ├─ changed ─► files added, edited, deleted
  ├─ check   ─► is each quote at that file and line?
  ├─ compare ─► where two sets of checks differ
  ├─ status  ─► is it open, is it held?
  │
  ▼
close ─► holder stopped ─► one short page
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Checking 57 picks by script (date and machine not recorded) | not recorded | 0.6 seconds |
| `changed` with 200 edited files (machine and run count not stated) | not recorded | 1.97 seconds, of which 1.9 was the index refresh |
| Reader lines confirmed before judges saw them (run cost $1.29) | not recorded | 202 of 235 |

## How it was tested

No test on record compares doing the job with and without it.

**1. Reader lines checked in a real run, date not recorded**
- **Tested on:** lines from readers in an orientation run
- **Against:** nothing
- **Run by:** model not recorded
- **Judged by:** lines confirmed
- **Result:** 202 of 235 confirmed before judges saw them; run cost $1.29
- **Falls short:** does not say why 33 were not confirmed, or if judging got better
- **Verdict:** thin
- **Source:** lesson record "lane.py run manager"

**2. True and false findings, about 5 December**
- **Tested on:** a scratch copy, with the holder running
- **Against:** findings known to be true or false
- **Run by:** built by one agent, confirmed by a second; commit credits Claude Fable 5.2
- **Judged by:** right answers, and changed files seen
- **Result:** 6 true confirmed, 1 false rejected, one added and one changed file seen
- **Falls short:** very small; no speed or cost comparison
- **Verdict:** thin
- **Source:** lesson records "Prefetch lane, holder and bridge" and "Lane for big runs"; commit fe6c5531

**3. Speed timings, dates not recorded**
- **Tested on:** 57 picks; 200 edited files
- **Against:** nothing
- **Run by:** a script for the 57 picks; not recorded for the other
- **Judged by:** seconds
- **Result:** 0.6 seconds to check; 1.97 seconds for `changed`
- **Falls short:** no other way was timed
- **Verdict:** can't tell if it helps
- **Source:** `references/live-directory.md:91`; `CHANGELOG.md:130`

**4. First tests and a real run, date not recorded**
- **Tested on:** 20 tests, then open, changed, check, compare and close
- **Against:** nothing
- **Run by:** not recorded; a checker repeated part of it
- **Judged by:** passing
- **Result:** passed, with the holder running
- **Falls short:** the checker repeated only the path without the index
- **Verdict:** only shows that it runs
- **Source:** lesson record "lane.py for big runs"

**5. Full Prefetch test suites, 7 to 23 December**
- **Tested on:** all of Prefetch, not this script alone
- **Against:** nothing
- **Run by:** test scripts; a second reader went over changed scripts on 23 December
- **Judged by:** tests passing
- **Result:** suites passed on Linux (7 December). On Windows, 743 passed with 3 skipped, and later 1,022 passed (23 December)
- **Falls short:** the 23 December code was not run on Linux or macOS
- **Verdict:** only shows that it runs
- **Source:** pull requests #58, #6 and #8

## Where it broke

- 7 Dec: crashed on an unusual file name on Linux. Fixed.
- 11 Dec (fix date): a hook pointed to an old copy with no `lane.py`. Fixed.
- 22 Dec: a failed `open` could leave its holder running. Fixed.
- 23 Dec: an interrupted `open` could leave a holder behind. Fixed.
- 23 Dec: `changed` could call files deleted when it could not list them. Fixed.
- 23 Dec: `close` could write its page before the holder stopped. Fixed.
- 28 Dec: `close --page` could write over a project file. Fixed.
- 28 Dec: `close` could stop a holder it did not start. Fixed.
- 28 Dec: `close` did not say which wait had run out. Fixed.

## Worth keeping

The quote check: it confirms a finding's quoted words are in that file.
They can be at the given line, or within 3 lines either side.
Reach for it before anyone judges what agents found.
Whether it saves time or money has not been measured.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-05 | born | 492 | One lane: count, index, hold; changed, check, compare, close page. |
| 2026-12-08 | same | 495 | Works on Linux; handles awkward file names. |
| 2026-12-22 | better | 527 | Adds --gpu-idle and --reserve; file walk now shared with count.py. |
| 2026-12-23 | bloat | 1277 | Parallel check helps speed; mostly process killing, locks, interrupt and damaged-file handling. |
| 2026-12-28 | bloat | 1772 | Page overwrite guards, machine identity, holder ownership proofs, process group checks; no speed gain. |
| 2026-12-31 | better | 232 | Rewritten: one SQLite index in RAM, incremental, plain-words ask. Drops changed/check/compare. |
| 2026-12-31 | better | 327 | Batched questions, find, read, setup; parallel file loading; shares GPU; repeated text embedded once. |

### Every version on record: 25

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 154 | 2026-12-05 | 492 | private original |
| 1411 | 2026-12-05 | 488 | private original |
| 1281 | 2026-12-08 | 495 | private original |
| 3538 | 2026-12-22 | 527 | `git show 70ccd2136a:skills/datasets-frontier-prefetch/scripts/lane.py` |
| 3067 | 2026-12-23 | 1277 | `git show 78a7b077ff:skills/datasets-frontier-prefetch/scripts/lane.py` |
| 3181 | 2026-12-23 | 1157 | `git show 16ac0908d4:skills/datasets-frontier-prefetch/scripts/lane.py` |
| 3259 | 2026-12-23 | 961 | `git show a49cc0d741:skills/datasets-frontier-prefetch/scripts/lane.py` |
| 3437 | 2026-12-23 | 857 | `git show b17f8a3c28:skills/datasets-frontier-prefetch/scripts/lane.py` |
| 3476 | 2026-12-23 | 683 | `git show 7a522b7c68:skills/datasets-frontier-prefetch/scripts/lane.py` |
| 2980 | 2026-12-25 | 1281 | `git show 37b24d12f2:skills/datasets-frontier-prefetch/scripts/lane.py` |
| 2915 | 2026-12-28 | 1730 | `git show ea562de877:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/lane.py` |
| 2956 | 2026-12-28 | 1660 | `git show 3ee1c40a4c:skills/datasets-frontier-prefetch/scripts/lane.py` |
| 2961 | 2026-12-28 | 1638 | `git show e6bd4df0bc:skills/datasets-frontier-prefetch/scripts/lane.py` |
| 2966 | 2026-12-28 | 1389 | `git show 4043c2a51b:skills/datasets-frontier-prefetch/scripts/lane.py` |
| 1973 | 2026-12-31 | 427 | `git show 6e58591e2f:plugins/frontier-loadout/scripts/lane.py` |
| 2049 | 2026-12-31 | 397 | `git show 407a4a80dd:plugins/frontier-loadout/scripts/lane.py` |
| 2074 | 2026-12-31 | 397 | `git show 00d3bb260f:plugins/frontier-loadout/scripts/lane.py` |
| 2125 | 2026-12-31 | 396 | `git show cbe12ae89b:plugins/frontier/scripts/lane.py` |
| 2142 | 2026-12-31 | 390 | `git show 192217b555:plugins/prefetch/scripts/lane.py` |
| 2149 | 2026-12-31 | 389 | `git show fc5ef78f6d:plugins/prefetch/scripts/lane.py` |
| 2165 | 2026-12-31 | 389 | `git show 152fc24ca4:plugins/prefetch/scripts/lane.py` |
| 2188 | 2026-12-31 | 383 | `git show b6af02f5b6:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/lane.py` |
| 2211 | 2026-12-31 | 327 | `git show 15e234280b:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/lane.py` |
| 2239 | 2026-12-31 | 232 | `git show a6b13a4ddc:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/lane.py` |
| 2270 | 2026-12-31 | 1772 | `git show 0132c9b02f:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/lane.py` |

### What the old guides said about it: 77 lines

Commands here are the old ones, kept to read.

- **procedure:** Search by meaning on the GPU needs `python plugins/prefetch/skills/datasets-frontier-prefetch/scripts/lane.py setup .` once per computer; without it the lane searches by words (Python 3.10+ and Git) (README.md, number 2202)
- **number:** Shared warm lane, 100 MB game engine code: 403 MB read/179 s to 59 MB/127 s (README.md, number 2202)
- **rule:** Source stays authoritative; disk index outlasts process, holder loads to RAM, model can leave GPU while index stays; a live process doesn't prove changes are indexed (architecture.md, number 2442)
- **number:** 12 GB, ~320,000 files: count 23 s, hash 308,000 in 158 s, copies 61% of space; build 162,591 text files 32 min, 238,280 unique chunks, 705 MB disk, open 8 s, 816 MB RAM, line lookup 0.13 s, semantic <1 s (evidence.md, number 2443)
- **number:** 54 reports, 4,096-token batch: 128/256/512 tokens per chunk gave 385/174/56 chunks/s, located 30/35/41 faults (evidence.md, number 2443)
- **number:** Second pass embedded 2 texts not 372, same packets; 200 edited files: refresh 1.9 of 1.97 s (evidence.md, number 2443)
- **number:** 100 MB index build 382.420 s, open 2.837 s; counting them warm = 511.826 s, existing index 129.406 s; break-even projected ~job 22, untested (evidence.md, number 2442)
- **number:** DirectML BGE-small-en-v1.5 on RTX 5050 laptop; 4 calls ranked 90,991 vectors each, 1.318 s total; drive idle 80.61% while readers ran (evidence.md, number 2443)
- **number:** Failures: real callback on wrong playback path; routing direction reversed; both missed part of listener lifetime/upload sequence; real line can be quoted yet misread (evidence.md, number 2443)
- **branch:** PRs #18–22 (28 Dec, 1.14.0/1.15.0): `close --page` no longer overwrites files; close stops only the holder its own open started; close says which wait ran out and how long; more holder, lane and packet checks (provenance.md, number 2283)
- **rule:** A held lane needs Prefetch's packages and local model; without them `open` can exit 0 with `held` false, `why_not_held` says what is missing (complete-loop.md, number 2451)
- **rule:** For a large run the conducting chat may open a lane first and close it after the last confirm of the final check; agents inside the run do not open or close it (full-guide.md, number 2377)
- **branch:** 1.6.0 grouped open, check, compare and close into a lane. Lane command added 5 December (41fe95f3) (HISTORY.md, number 2300)
- **number:** Three paired tasks with readers using Python scripts outside Claude Code: 126.569 s total with an open index, 179.303 s building their own, 511.826 s including building and opening the shared index. Both reviewers scored the faster group lower. One comparison per task (HISTORY.md, number 2300)
- **rule:** 1.13.1 clears a notice after confirming the process ended. 1.14.0 tightened ownership and protected the closing page. 1.15.0 locks opening and closing and checks ownership before querying the holder, so closing cannot affect another job. Refuses to stop a holder it did not start, or to use a project file as closing page (HISTORY.md, number 2300)
- **rule:** Exit 7 can mean the lane closed but the comparison failed, so read the returned state before retrying (HISTORY.md, number 2300)
- **number:** 1.14.0 tests, Windows: PR #18 14 new (4 controls), 1,088 passed, 5 skipped; PR #19 41 new, 1,129 passed, 5 skipped; PR #20 5 new, 1,134 passed, 5 skipped, real waits timed at 60.0 s and 5.0 s with clean retry; keeper-wait tests first ran on Linux in that PR's Ubuntu job (HISTORY.md, number 2300)
- **procedure:** `lane.py ask PROJECT "question" "question"` (unknown names); `lane.py find PROJECT "late_fee" "split_bill"` (exact words); `lane.py read PROJECT src/a.py:20-80 src/b.py` (SKILL.md, number 2208)
- **rule:** Lane stays open and follows changes, frees the GPU after 30 quiet seconds and leaves it alone during a game. `lane.py close PROJECT` frees RAM when done (SKILL.md, number 2208)
- **rule:** Use a live directory when many questions or agents need one tree: a holder keeps the text index in RAM; run commands from the skill folder (python3 on Linux or if `python` missing) (live-directory.md, number 2413)
- **rule:** Keep LANE, COUNT, INDEX, reports, packets, `.tsv` and answer files outside the skill folder; LANE and COUNT outside the project (a lane inside gets a count but no held index); quote paths with spaces (live-directory.md, number 2413)
- **rule:** A held lane needs the meaning-ranking packages and local model; otherwise `open` is count-only and `why_not_held` says what is missing (live-directory.md, number 2413)
- **rule:** No step launches a reader or spends model tokens (local disk, RAM, CPU only); sending a packet to a model is a separate decision and cost (live-directory.md, number 2413)
- **rule:** Authority: count/status/compare need read access; `open` needs none for local RAM, disk, GPU but say you opened it and close it; `--reserve` needs authority to reserve memory and prevent sleep; packets need write access; `changed`/`check` need lane access (`changed` refreshes); `close` is lane owner only (live-directory.md, number 2413)
- **procedure:** Find or open: one lane per tree sharing `LANE/index` (each extra lane duplicates RAM); no list of lanes exists, so ask the user or opening chat; reuse if owner permits and readers, source and version match, sharing only with readers having the same source access; if another chat's holder is stale, open your own elsewhere and leave it running; else within scope `lane.py open` (private LANE folder outside project, separate holder whose disk/RAM/GPU use can outlast the reader); tell the user location and record owner, location, lifetime (live-directory.md, number 2413)
- **procedure:** Check live with `lane.py status`; use the index only when `held` and `live` are true (a count-only lane can't search by meaning) (live-directory.md, number 2413)
- **procedure:** Before using a finding run `lane.py changed` and `lane.py check`; use it only if `CONFIRMED` and its file not listed by `changed`, else open the file and confirm (holder re-reads for confirmation, but search and change lists depend on size and mtime) (live-directory.md, number 2413)
- **procedure:** Close: when done, `lane.py close` only your own lane unless assigned; if asked to keep it warm, leave open and report (stopping a build or finishing a measurement isn't a release request); done only when `state` is `closed`, else show output; `error` beside `closed` means project comparison failed (show it, don't re-close); if holder not stopped, check `status` and close again only after it has gone; read the closing page and report unexpected added/changed/deleted files (live-directory.md, number 2413)
- **rule:** Never read the whole lane; go to files you wanted changed or use `changed` (live-directory.md, number 2413)
- **procedure:** Hot path: start with a small subfolder, one report, one finding; broaden only when `status` shows `held`/`live` true, `packets` holds a packet, and `confirm` gives `CONFIRMED` for a line from it; `python -I -B scripts/lane.py open project LANE --note "parser check"`, then `lane.py status LANE` (live-directory.md, number 2413)
- **rule:** Don't rely on exit code: `open` can exit 0 with `held` false; a holder not live within 300 s is stopped with all processes it started (live-directory.md, number 2413)
- **rule:** Count-only (`held` false): `changed`, `close`, disk `check` work, live packets and bridge don't (read `why_not_held`); `held` = holder started at opening; `live` = answers now (live-directory.md, number 2413)
- **procedure:** Have agents return path, line and quoted words, and a script `confirm` each before a dearer model sees them; for `lane.py check`, one finding per line, tab-separated (live-directory.md, number 2413)
- **number:** 57 picks checked in 0.6 s (live-directory.md, number 2413)
- **rule:** Default refresh interval 60 s for a lane, 300 s for a standalone holder; `--every 0` = manual; results can lag edits, so confirm important lines (live-directory.md, number 2413)
- **procedure:** After a skill upgrade restart holders: lane owner closes and opens in a fresh directory; standalone: `bridge.py INDEX stop` then `holder.py keep` (live-directory.md, number 2413)
- **branch:** Lanes opened by 1.13.2 or earlier don't name their holder: `close` exits 3 without stopping or clearing it (live-directory.md, number 2413)
- **rule:** `--reserve` asks Windows to lock index pieces, pin memory and keep the PC awake (not lock the project); reserves nothing on Linux/macOS, and `reserved` notes say so and name unreservable files (live-directory.md, number 2413)
- **procedure:** `python -I -B scripts/lane.py open project LANE --reserve --gpu-idle 120 --note "approved long run"`; print only the `reserved` key of `LANE/index/LIVE.json` (it holds the token; `status` omits it): `python -I -B -c "import json, sys; print(json.load(open(sys.argv[1], encoding='utf-8'))['reserved'])" LANE/index/LIVE.json` (live-directory.md, number 2413)
- **rule:** In a big run the conducting chat owns the lane; agents inside don't open or close it (live-directory.md, number 2413)
- **procedure:** Two grabs: first open, check, ask; second changed, check, close: `lane.py changed LANE`, then `lane.py check LANE findings.tsv --out checked-a.tsv`; findings UTF-8 `path<TAB>line<TAB>words`, `#` lines are comments unless a full row for a file starting with `#` (live-directory.md, number 2413)
- **rule:** Asks only the lane's own holder to re-read edited files; `holder_refresh` null for another root/open, silent or refusing holder; lanes from earlier versions judged by root alone; `--no-refresh` for lists only (live-directory.md, number 2413)
- **procedure:** Second chat (any login, same computer): "Enter this lane, run check on these findings, and we compare"; `check ... --out checked-b.tsv`, then `lane.py compare checked-a.tsv checked-b.tsv` (live-directory.md, number 2413)
- **rule:** Exit 5 if any finding unconfirmed; each row records route `holder` or `disk` (both read the file; only own holder asked, otherwise all `disk`); check exact-line flag separately (live-directory.md, number 2413)
- **rule:** Exit 0 agreement, 6 difference; matches rows by path and line, counts all quotations including repeats; differing wording, verdicts or exact-line flags are differences; order and checker don't matter (live-directory.md, number 2413)
- **rule:** Only owner chat, same computer and login (elsewhere exit 3, nothing stopped or written); stops only the holder its own `open` started, identified by a word published in `LIVE.json` and kept over restarts; can't check which chat owns the lane (live-directory.md, number 2413)
- **procedure:** `python -I -B scripts/lane.py close LANE` writes `LANE/CLOSE.md` and stops the holder (live-directory.md, number 2413)
- **rule:** `--page FILE` must be outside the project and new or an earlier close's page of this project, else refused before stopping (lane stays open); a lane inside the project keeps pages in its folder (live-directory.md, number 2413)
- **rule:** Page holds note, times, counts, file lists (cut at 200 each) and first line of each added or changed `VERIFY-REPORT.md` in the project, so checkers end with one with verdict on line 1; no project files deleted or moved (live-directory.md, number 2413)
- **procedure:** `held` false and `live` not true: read `why_not_held`; if holder not confirmed stopped, check the named processes, and if one runs stop and ask owner; else read `index.log`/`holder.log`, close, fix, open in a fresh directory (live-directory.md, number 2413)
- **procedure:** `held` true, `live` false: read `notice`; another root/open's holder: don't use, tell owner; else pause, recheck `status` every 30 s, after 300 s stop, read `holder.log`, tell owner (live-directory.md, number 2413)
- **procedure:** `held` false, `live` true: `close` won't stop it; don't stop it; owner establishes whose it is from `notice`, `root`, `why_not_held` (live-directory.md, number 2413)
- **rule:** Exit 3: wrong state, another open/close running, holder notice exists, or (close) lane reopened after this close began, or close refused; don't delete `LIVE.json` or `open.lock`; exit 4: `LANE.json` missing or damaged (live-directory.md, number 2413)
- **rule:** Exit 7: count failed or `LANE.json` unwritable; read `error`, then `count.log` (live-directory.md, number 2413)
- **rule:** Exit 7 "lane could not be locked" (e.g. drive without file locks): nothing opened or closed (`open` may have made folder and `open.lock`); retry same computer/login once reachable; put new lanes on a local drive; don't move or delete records while a job may use them, never delete `open.lock` (live-directory.md, number 2413)
- **rule:** Exit 7: output file unwritable; results still in printed JSON (live-directory.md, number 2413)
- **rule:** Exit 7: read `state` then `error`; `closed` = only comparison failed, don't re-close; else still open: page unwritable, `LIVE.json` damaged, or holder not stopped (live-directory.md, number 2413)
- **rule:** "holder has not stopped yet" gives `wait`/`waited_seconds`: `notice` = `LIVE.json` still there after 60 s; `keeper` = notice gone or absent but keeper running 5 s later; check `status`, re-close only once gone (live-directory.md, number 2413)
- **rule:** Clears `LIVE.json` only for a holder confirmed ended and shown its own (this version, computer, login; machine and login ids given; notice carries the open's word); else keeps and names it: remove only when named and process confirmed ended, then close again (live-directory.md, number 2413)
- **procedure:** Exit 3 for a 1.13.2-or-earlier lane: on the opening computer/login run `bridge.py INDEX_DIR stop` (the lane's index folder), confirm process ended and its `LIVE.json` gone (remove a leftover yourself), then `lane.py close LANE --holder-ended` (plain close is refused) (live-directory.md, number 2413)
- **rule:** `--holder-ended` is asked (exit 3 or 7) when no notice remains and end can't be shown (no holder process named, unseeable, or no machine/login id); give only after confirming yourself on the opening computer/login; asks and ends nothing, reports `holder_stopped` null; refused (exit 3) while `LIVE.json` exists (live-directory.md, number 2413)
- **rule:** `state` `closed` with `holder_stopped` true means success for a held lane (`null` only after `--holder-ended`) (live-directory.md, number 2413)
- **rule:** Exit 7 notice appeared mid-close: lane stays open, notice left whole; find whose it is first. Exit 3 "foreign holder": other root or word, nothing stopped; find whose first (live-directory.md, number 2413)
- **rule:** Search, `changed`, refresh and `lines` can miss a same-size edit keeping mtime; use `confirm` or read the file (live-directory.md, number 2413)
- **rule:** New snapshot: close and open in a fresh directory (reopening can reuse old record); confirmation never rewrites search results (live-directory.md, number 2413)
- **rule:** `LANE/index/LIVE.lock` serialises holder and close; may linger, never shows liveness, never delete it; holders/close from 1.13.2 or earlier ignore it and can write or remove the notice out of turn (live-directory.md, number 2413)
- **rule:** Other-computer and other-login cases were tested with synthetic lane records, not on two real machines (live-directory.md, number 2413)
- **rule:** Keep `LIVE.json` private (token, port, root path): never commit, paste or packet it; treat the whole lane as private (logs, index, closing page) (live-directory.md, number 2413)
- **rule:** For a large run the conducting chat may open a Prefetch lane first and close it after the second run confirms; inner agents do not use, open or close it (full-guide.md, number 3529)
- **procedure:** Start with a small subfolder, one report, one finding. `lane.py open project LANE --note "…"`, `lane.py status LANE` (continue only if held and live true; open can exit 0 with held false); build packets with --live-index LANE/index; confirm a line with `bridge.py LANE/index confirm "src/app.py" 12 "def main"` (live-directory.md, number 3526)
- **rule:** Keep LANE and COUNT outside project (lane inside root gets count, no held index); a holder keeps text index in RAM; `held` = result at open, `live` = answering now; finish edits before a batch and rerun after edits; need owner approval for background process, storage, GPU; close only your own lane (live-directory.md, number 3526)
- **rule:** --reserve asks Windows to lock index pieces, pin memory, keep awake (not lock project); needs authority; see `reserved` notes in LIVE.json. E.g. `open project LANE --reserve --gpu-idle 120 --note "approved long run"` (live-directory.md, number 3529)
- **procedure:** Findings TSV (UTF-8; path TAB line TAB quoted words); `lane.py changed LANE`, `lane.py check LANE findings.tsv --out checked-a.tsv` (second chat → checked-b.tsv), `lane.py compare a b`, `lane.py close LANE` (live-directory.md, number 3526)
- **rule:** changed and check can update index; check exits 5 if anything unconfirmed; compare exits 0 agree, 6 differ, matching by path+line, all quotes at a location counted (repeats too), wording/verdict/exact-line differences count, row order and checker ignored (live-directory.md, number 3529)
- **rule:** close writes LANE/CLOSE.md, stops holder (closed with holder_stopped true), deletes no project files; checks root, not identity (live-directory.md, number 3529)
- **rule:** Failures: held false → read why_not_held, index.log/holder.log, close, fix, reopen; held but not live → pause, holder may be restarting; live but not held → close won't stop it, owner runs bridge.py stop; exit 3 wrong state or holder notice (don't delete LIVE.json to bypass); 4 no LANE.json; open 7 count failed (count.log); close 7 lane stays open, owner confirms holder ended before removing stale notice; missing packages: -I ignores user-site, use env containing them (live-directory.md, number 3529)
- **rule:** Index stores source on disk and RAM; closing keeps disk copy, old text can remain; nothing caps RAM (see holder.ram_mb); neither lane nor copied job is a sandbox; LIVE.json holds token, port, root: never commit, paste or packet it; treat whole lane as private (logs, index, closing page) (live-directory.md, number 3526)
