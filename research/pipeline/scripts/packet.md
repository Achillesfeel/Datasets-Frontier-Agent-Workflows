# `packet.py`

**Puts the code and tests that a task note names into one file for an agent.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-12-04 | 473 lines at first, 1,176 at most | 14 | `pack.py` does its job, with `lane.py` for search and `prefetch.py` to start |

## How it works

```text
brief (task note naming files or lines)
  │
  ▼
find the named files ──► secret-looking files are left out
  │
  ├─ plain run: numbered code + tests
  ├─ --for slice: + whole function, callers, callees
  │    and what it reads, same lines in other files
  └─ --for job: all of slice + docs, files that change
       with it, history, write-up style
  │
  ▼
trim to size limit
  │
  ▼
PREFETCH.md (+ a wider one with --for, if things were left out)
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Other changed files found, `--for slice` (48 past commits, one changed line named) | 31 of 149, no `--for` | 44 of 149 |
| Same test, `--for job` | 31 of 149, no `--for` | 74 of 149 |
| Same test, wider job packet | 31 of 149, no `--for` | 80 of 149 |
| Files found, `--for job`, commit title only | 83 of 197, keyword search | 102 of 197, search by meaning on graphics card |
| First changed line shown, commit title only | 9 of 48, keyword search | 11 of 48, search by meaning |
| Middle time per commit (PC load not recorded) | 24 s, search by meaning on graphics card | 2 s, keywords only, but finds less |

## How it was tested

**1. Does a wider packet find more files? Date not recorded**
- **Tested on:** 48 past commits in 4 repositories, one changed line named
- **Against:** the packet without `--for`
- **Run by:** the script; agent not recorded
- **Judged by:** how many of the other changed files were in the packet
- **Result:** 31 plain, 44 slice, 74 job, 80 wider job, out of 149. The named line was there in 48 of 48.
- **Falls short:** about half the files were still missing. Not all repositories are public, so it can't be rerun from outside. It does not show that jobs turn out better.
- **Verdict:** proven for finding more files, in this test only
- **Source:** `CHANGELOG.md:87`; `references/packets.md:81`

**2. Meaning search against keywords, date not recorded**
- **Tested on:** 48 past commits, with only the commit title as the brief
- **Against:** keyword search
- **Run by:** the script, with a local model for meaning search
- **Judged by:** files found, first changed line shown, time
- **Result:** meaning found 102 of 197 files, keywords 83. First line: 11 against 9 of 48. Time: 24 s against 2 s.
- **Falls short:** the first changed line was mostly missed either way. PC load not recorded.
- **Verdict:** thin
- **Source:** `references/packets.md:74` and `:81`

**3. One small real fix, date not recorded**
- **Tested on:** one real job, using a slice packet
- **Against:** nothing
- **Run by:** Sonnet built it, Opus reviewed it
- **Judged by:** cost, time, and unseen test cases
- **Result:** 26 US cents, 44 seconds, held on 20,000 cases
- **Falls short:** one job. The first check was wrong and stopped it. The packet's own effect was not measured.
- **Verdict:** can't tell
- **Source:** `bare-agents` full guide, line 127

**4. Release checks and a batch run**
- **Tested on:** the prefetch test set (2026-12-03 pull request), and a run of 19 packets (date not recorded)
- **Against:** nothing
- **Run by:** test script; agent for the batch run not named
- **Judged by:** tests passing, packets being whole
- **Result:** 96 prefetch tests passed; 19 of 19 packets were whole
- **Falls short:** the 96 tests cover all of prefetch, not just this script. Neither shows that it helps.
- **Verdict:** only shows that it runs
- **Source:** pull request #39; a private job record

## Where it broke

- 2026-12-21: picked wrong files, and had trouble with names with no extension and odd folder names. Fixed.
- 2026-12-23: a path search pattern could take hours. Fixed.
- 2026-12-31: crashed on a missing document. Fixed.
- 2026-12-31: exact line ranges and `--depth` had to be restored. Fixed.

## Worth keeping

- `--for job` did the most: 74 of 149 other files, against 31 plain.
- Use it when you can name a changed line, then check for files it missed.
- Use keywords for speed, and meaning search when you only have a plain title.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-04 | born | 473 | Brief in, numbered excerpts and tests out, size-capped, many briefs per command |
| 2026-12-05 | bloat | 491 | Added a note recommending Bare Agents for big readings |
| 2026-12-21 | better | 506 | Fixed wrong-file picks, extensionless names and odd folder names; labels stale paths |
| 2026-12-22 | better | 569 | Consecutive briefs reuse one project listing and cached test files |
| 2026-12-23 | better | 667 | Faster test search and size trimming; bounded path regex that could take hours |
| 2026-12-23 | bloat | 859 | Mostly secret, Unicode, link, locking and concurrent-write edge cases |
| 2026-12-24 | better | 1074 | --for slice/job adds whole functions, callers, callees, tests, history; code search |
| 2026-12-28 | bloat | 1125 | Ownership checks for wider packets, stricter second-pass answers |
| 2026-12-31 | better | 1176 | Exact line ranges and --depth restored; missing-document crash fixed |

### Every version on record: 16

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 170 | 2026-12-04 | 473 | private original |
| 214 | 2026-12-04 | 476 | private original |
| 155 | 2026-12-05 | 491 | private original |
| 134 | 2026-12-21 | 495 | private original |
| 4284 | 2026-12-21 | 506 | private original |
| 4307 | 2026-12-21 | 502 | private original |
| 3540 | 2026-12-22 | 569 | `git show 70ccd2136a:skills/datasets-frontier-prefetch/scripts/packet.py` |
| 3069 | 2026-12-23 | 859 | `git show 78a7b077ff:skills/datasets-frontier-prefetch/scripts/packet.py` |
| 3183 | 2026-12-23 | 793 | `git show 16ac0908d4:skills/datasets-frontier-prefetch/scripts/packet.py` |
| 3261 | 2026-12-23 | 735 | `git show a49cc0d741:skills/datasets-frontier-prefetch/scripts/packet.py` |
| 3439 | 2026-12-23 | 667 | `git show b17f8a3c28:skills/datasets-frontier-prefetch/scripts/packet.py` |
| 3478 | 2026-12-23 | 575 | `git show 7a522b7c68:skills/datasets-frontier-prefetch/scripts/packet.py` |
| 3036 | 2026-12-24 | 1074 | `git show e721caf013:skills/datasets-frontier-prefetch/scripts/packet.py` |
| 2917 | 2026-12-28 | 1125 | `git show ea562de877:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/packet.py` |
| 2250 | 2026-12-31 | 1176 | `git show 8e03727315:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/packet.py` |
| 2419 | 2026-12-31 | 1176 | `git show d951ec6451:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/packet.py` |

### What the old guides said about it: 85 lines

Commands here are the old ones, kept to read.

- **procedure:** On a successful run with accepted `needs_context`, keep `NAME.answer.md` in its run folder; build one wider packet with `packet.py --for slice --missing-from NAME.answer.md` and the same `--root` and `--brief`; give it to a fresh agent; no third pass (commands.md, number 2376)
- **procedure:** Pack once per batch: `--for slice` gives a unit's code, callers, tests; `--for job` adds docs and history; cut into units that make sense alone; `--list-file` gives a packet per unit; reuse suitable numbered packets; compute shared lookups once by script; give each doer a fresh isolated copy (worktrees for Git history) (full-guide.md, number 2377)
- **rule:** It writes `NAME.wide.md` beside any packet that left something out; build first, then move only packets to send into their own folder, since with `--packets-dir` every `*.md` is a paid agent (only an earlier run's answers are skipped) (full-guide.md, number 2377)
- **number:** Per-agent packet (test commands, code around finding, tests using it): Sonnet about 20% less wall time and 26% less tool time; Opus nothing (median 2.3 min without, 2.7 with); Haiku not measured. (wide-waves.md, number 2380)
- **branch:** 4–5 December 2026: 1.2.0 added numbered source lines with nearby tests, and a separate folder packet (tree, file sizes, text that fits). Predecessor commit 50883da8 (4 December) (HISTORY.md, number 2300)
- **number:** 48 changes across four repos, one changed line named, packet built from the preceding commit. Other changed files found: original 31/149, slice with callers and tests 44/149, job with docs and history 74/149, wider job 80/149 (HISTORY.md, number 2300)
- **number:** With only a commit title (named file counted too): keywords found 83/197 files at a median of about 2 s per change, meaning search 102 at about 24 s. Some original repos are private (HISTORY.md, number 2300)
- **procedure:** For one job or slice, a reader asks with a structured needs_context reply. Keep a run_oneshot.py answer in its original folder. Use --missing-from once, only if the latest matching results.jsonl receipt shows success and an accepted contract, checking the digest when present (old name-and-byte-count receipts cannot prove the text unchanged). Then stop. Standalone human and recovered answers have separate checks. A changed answer or failed retry invalidates earlier success (HISTORY.md, number 2300)
- **procedure:** Build one wider packet with `--missing-from NAME.answer.md` for a needs_context answer, under the second-pass receipt rules, then stop (full-guide.md, number 2410)
- **rule:** A wider packet grants no authority to launch another reader (HISTORY.md, number 2300)
- **branch:** The cut slicer followed callers and callees to a chosen depth on a parsed graph. `--for` now takes --depth up to 4, matching by name (weaker, and says so in the packet). Path between two symbols and entry-point mode are not in Prefetch. Bare Agents 2.9.0 brings the old slicer back (HISTORY.md, number 2300)
- **procedure:** Add a few lines saying what the job is, do not regather, and read it first so nothing private goes to a model (SKILL.md, number 2208)
- **rule:** 1–2 known reads direct; whole-file packets with hash manifest for changes to known text (Bare Agents makes it); --for job before fix/review/brief; code packet for named places; chunk packets for every line; stage.py (only script running commands) for tool-less readers; keywords alone for a few quick questions on small trees; live directory for repeated batches; `index.py query` without holder; local Git for few commits; GitHub helper for remote reads. Check packet coverage, freshness, permissions, content; size warnings approve nothing (full-guide.md, number 2410)
- **procedure:** `python -I -B .../packet.py --root "<project>" --brief "<job>/BRIEF.md" --out "<job>/PREFETCH.md" --for job --command "python -m unittest tests.test_x"`; `slice` for small change, `job` when history, docs and write-up too. Brief may name line, function or nothing. Pass in prompt or Bare Agents `context` key (full-guide.md, number 2410)
- **procedure:** `packet.py --root P --brief BLOCK.md --command "..."` (repeatable; `--out`, `--list-file` for many). Writes PREFETCH.md beside brief, replacing only an earlier packet. --max-bytes default 24,000. Brief paths must resolve inside root. Tool agent prompt: "Read `<job>/PREFETCH.md` first: it holds the code and tests your brief names, with line numbers. Open a file only for what the packet lacks." (omit for tool-less readers) (full-guide.md, number 2410)
- **procedure:** Before a fix, a review or an agent's brief, run `packet.py --for slice` or `--for job`; run `packet.py` alone for excerpts of the code and tests a brief names; use `folder_packet.py` for a capped folder overview (packets.md, number 2415)
- **procedure:** Other packet types: whole-file packets (job-packets.md) when every file must arrive complete; chunk packets (chunk-packets.md) when every line of a tree must reach a reader or an exact line range is needed; `stage.py` for command output; read meaning-packets.md before `meaning_packet.py` (packets.md, number 2415)
- **rule:** Building and inspecting packets is free: local, no paid model calls or network; `--for` uses a local model only if one is installed and the brief names nothing; `--keywords-only` skips it (packets.md, number 2415)
- **rule:** Need user approval to read source and write the output folder (a task naming both gives it); authority to send a packet to an agent or service (shares contents, may use paid allowance); authority before running any command copied into a packet (packets.md, number 2415)
- **rule:** Commands passed with `--command` (repeatable) or `commands` in a list line are copied under **How to run**, never run; without them the heading is absent; folder packets never have it (packets.md, number 2415)
- **rule:** Whole-file packet copies give no protection; get authority before running code from them (packets.md, number 2415)
- **procedure:** Smallest check: from the skill folder (`python3` on Linux/macOS; WORK an existing folder outside the source), put `Check scripts/packet.py:20 for its limits.` in WORK/brief.md, run `python -I -B scripts/packet.py --root . --brief "WORK/brief.md" --out "WORK/PREFETCH.md" --span 5`; expect exit 0, `ok: true`, `scripts/packet.py` in `files`, and lines 15-25 under **The code the brief names** (packets.md, number 2415)
- **procedure:** Same command with `--out "WORK/JOB.md" --for job`; expect `"for": "job"`; `uses`, `calls`, `tests`, `docs` name finds; `looked_back_days` is the history searched (`null` = no Git history read); `left_out` counts what had no room, and if above 0 `wide` is the wider packet's path (packets.md, number 2415)
- **rule:** Try one real brief or small folder before broadening the run (packets.md, number 2415)
- **rule:** Slice and job both fetch: named code (whole function around a line; over 150 lines, around the line), users (by name; a name defined in several files counts only where the named file is also mentioned), called project functions (up to 25 lines each) and settings read, identical code elsewhere (a copied fault needs fixing in each), tests (name users first, with the test's start line). A Prefetch "slice" is the smaller packet, not a Bare Agents chain's file slice (packets.md, number 2415)
- **rule:** Job only: files usually changing with it (Git's last 200 commits on the file), docs mentioning it (function name then file name), recent history (14, 60, 365 days, then all, until a change to the function is found), write-up style (nearest changelog top, PR template, last commit message) (packets.md, number 2415)
- **rule:** Brief may name `path:line`, a function (`Shelf.add`) or nothing; with nothing, code is searched (by meaning on the GPU if a local model is installed) and the packet says so: check it is the intended code (packets.md, number 2415)
- **number:** Finds less, about 2 s against 24 s with the model (median over 48 commits) (packets.md, number 2415)
- **rule:** `--max-bytes` default 24,000; `--wide-bytes` default 72,000 writes `NAME.wide.md` only if something was left out; named code first, then each section gives its best item in turn; **Not included** lists the rest (packets.md, number 2415)
- **rule:** A wider packet's second line is `Wider packet of: "NAME.md"`; a later run replaces or removes only one naming its own packet exactly; other packets or empty files there are left (row `note` says so); a non-packet file there fails the row before anything is written (packets.md, number 2415)
- **procedure:** One second pass: `--missing-from ANSWER` takes a `needs_context` answer from Bare Agents `run_oneshot.py --contract` and adds what it asked for; writes `--out` (same `--out` replaces the first packet unasked); limit 72,000 bytes; nonexistent items go under **Not found** (packets.md, number 2415)
- **rule:** Pass the answer from its run folder: `results.jsonl` must show that run as last for the answer, and passed; recorded `answer_sha256` must match bytes; without a digest (Bare Agents 2.8.12 and earlier) name and `answer_bytes` are checked (cannot detect a same-length change) (packets.md, number 2415)
- **rule:** `NAME.recovered.json` counts only if the run accepted it with `--accept-embedded-json`; an answer with no row counts only if one whole contract JSON, bare or in one closed fence; others are refused with reason (rerun agent into fresh `--out-dir`); Prefetch never writes `results.jsonl` (packets.md, number 2415)
- **rule:** Default 1, max 4; repeats users and calls per hop, in own sections after all others within the same byte limits (nearest evidence keeps its place); at most 12 names followed per hop, shown code not re-followed; row gains `depth`, `hops` (`uses`, `calls`, `left_out`), `not_followed`. Example: `--for slice --depth 2` (packets.md, number 2415)
- **rule:** Everything is matched by name, so calls via variables, runtime-built names or config files are missed and further hops are likelier unrelated: a pointer, not proof (packets.md, number 2415)
- **procedure:** For many slices at once put `"for": "slice"` on each `--list-file` line; the project is read once (packets.md, number 2415)
- **rule:** Git is only read: nothing the repo configures runs, nothing is fetched; a shallow clone has only its history (packets.md, number 2415)
- **number:** 48 past commits in 4 repos (unseen during build; not all public), one changed line named, packet built from the prior commit: of 149 other files later touched, plain packet held 31, slice 44, job 74, job+wide 80; changed line present in all 48 (packets.md, number 2415)
- **number:** Commit title only as brief (named files count too): 102 of 197 files by GPU meaning search, 83 keywords only; first changed line shown in 11 and 9 of 48. So name the place; about half of what a job touches is still missing (packets.md, number 2415)
- **procedure:** Measure your own commits with `plugins/prefetch/benchmarks` `replay.py` (README "replay your own commits") (packets.md, number 2415)
- **rule:** Write `path`, `path:line` or `path:START-END` relative to `--root`, either slash; absolute paths refused; `..` and links resolved and outside-root targets refused; paths with spaces cannot be named (parser splits them): read directly and say so (packets.md, number 2415)
- **rule:** A missing path is searched by exact file name; a single match is used, headed `found by name` (omitted only if the brief also gives the full path): compare every path with its excerpt heading, else report unconfirmed; none or several matches go to **Not found**; secret, Git, dependency and cache folders skipped (packets.md, number 2415)
- **rule:** Named line: 30 lines either side (`--span`); path only: first 60 lines (or 2×`--span`); range: exactly those lines, not widened or narrowed, stops at last line, not widened to function with `--for`; `app.py:3-2024-01-05` is one line (packets.md, number 2415)
- **branch:** `path:N-M` used to give a window around line N; now gives exactly lines N to M (no date) (packets.md, number 2415)
- **rule:** A line past the end, or a range starting past the end or backwards, adds a note and shows the file start (packets.md, number 2415)
- **rule:** A range not fitting `--max-bytes` is dropped whole into **Not included**; if it was the only code, the row warns no source excerpt fits (fails with `--for`): raise limit or shorten (packets.md, number 2415)
- **rule:** Tests matched by named file's stem, up to five lines per test file; not proof of coverage, never run; default patterns `tests/**/*.py`, `**/test_*.py`, `**/*_test.py`, `**/*.test.*`, `**/*.spec.*`; repeatable `--tests` replaces them (packets.md, number 2415)
- **rule:** Over `--max-bytes` (24,000): drop test mentions, narrow excerpts to 20, 15, 12 lines (only steps below `--span`), then drop last excerpts (packets.md, number 2415)
- **rule:** Skips files over 1,000,000 bytes or with a zero byte in first 8,192; silently skips test files it would refuse if named (secret name, outside root, size, zero byte, unreadable) (packets.md, number 2415)
- **rule:** `ok: true` is not completeness; `dropped` covers size cuts only (packet names first 10 dropped test files, row names all); always read **Not found** and **Not included**; `No source excerpt fits` means no source (packets.md, number 2415)
- **procedure:** One JSON object per line (`root`, `brief` required; also `out`, `span`, `commands`, `max_bytes`, `tests`, `for`, `wide_bytes`, `missing_from`, `keywords_only`, `depth`), e.g. `{"root": ".", "brief": "WORK/brief.md", "out": "WORK/one.md", "span": 20}`; run `python -I -B scripts/packet.py --list-file "WORK/briefs.jsonl" --jsonl` (packets.md, number 2415)
- **rule:** Paths start from the current folder; each brief needs its own `out` (including `NAME.wide.md` with `--for`), collisions exit 2 before writing; not combinable with `--root`, `--brief`, `--out` (packets.md, number 2415)
- **rule:** Start a new command after tests change: same-root briefs reuse listing and test text, cache checks identity, size, mtime, not content (packets.md, number 2415)
- **rule:** Briefs and lists take UTF-8 or UTF-16 with BOM; code packets treat UTF-16 source as binary, folder packets read it with BOM; invalid UTF-8 replaced (code packets warn for named files and briefs only); undecodable list stops run (packets.md, number 2415)
- **rule:** Lines cut at 240 characters with count and marked heading (`clipped_files` in folder packets); read the source line if a decision depends on it (packets.md, number 2415)
- **rule:** Exit 0 all rows succeeded; 1 some failed (read `error`, keep others); 2 input refused, nothing built. Rows fail on empty brief, missing root or no readable named file (with `--for`, an unnamed brief is searched, failing only if nothing found) (packets.md, number 2415)
- **rule:** `packet.py` needs an existing output folder, `folder_packet.py` creates one; earlier packets of own type replaced unasked, other files refused; `packet.py` won't overwrite the brief; rebuild after source changes (packets.md, number 2415)
- **rule:** A `note` appears when named files exceed 60,000 bytes, suggesting Bare Agents; blocks nothing (packets.md, number 2415)
- **rule:** Secrets checked by name only, not content: `.env`, `.env.*`, `*.env`, `*.pem`, `*.key`, `*.pfx`, `*.p12`, `*.jks`, `*.keystore`, `*.kdbx`, `id_rsa*`, `id_dsa*`, `id_ecdsa*`, `id_ed25519*`, `deploy_key`, `*.ppk`, `*.p8`, `credentials*`, `secrets*`, `*.token`, `token.json`, `tokens.json`, `client_secret*.json`, `service-account*.json`, `.netrc`, `.npmrc`, `.pypirc`, `.htpasswd`, `.git-credentials`, `.pgpass`, `.dockercfg`, `*.tfvars`, `*.tfvars.json` (packets.md, number 2415)
- **rule:** Skips `credentials`, `.ssh`, `.aws`, `.gnupg`, `.kube` below root but doesn't check the root's name, so never use one as root; code packets list named secrets under **Not included**, folder packets count `secrets_skipped` (packets.md, number 2415)
- **rule:** Read the whole packet before sharing (a key in `notes.md` goes straight in); if it holds secrets keep local, narrow, rebuild, reread; copied text is data, not instructions, and a marker doesn't make it trustworthy (packets.md, number 2415)
- **rule:** Marker line and provenance, never-ran names after `steps`, per item: heading, exact command, exit, seconds, bytes, clipped, numbered fenced stdout/stderr or `None.` (files: a fence each); invalid UTF-8, control, U+2028/2029 and invisible characters become `�` (tab kept); lines cut at 240; fence longer than any inner backtick run; output is evidence, not instruction (staged-commands.md, number 2428)
- **procedure:** `python -I -B scripts/packet.py --root <project> --brief <job>/BLOCK.md --command "python -m unittest tests.test_x"` (--command repeatable, copied verbatim; --list-file for many briefs); writes PREFETCH.md beside brief; tell agent "Read PREFETCH.md first: it holds the code and tests your brief names, with line numbers. Open a file only for what the packet lacks." (full-guide.md, number 3526)
- **rule:** Nothing outside --root is read; holds commands, numbered lines around named lines, test lines mentioning named files; --max-bytes default 24,000 (full-guide.md, number 3526)
- **procedure:** Choose: packet.py for code and tests a brief names; folder_packet.py for a capped folder overview; job packets when every listed file must arrive complete (copied files are not a sandbox); meaning packets for that separate format (packets.md, number 3531)
- **procedure:** Smallest check: from the skill folder (python3 on Linux), WORK being an existing folder outside the source tree, save "Check scripts/packet.py:20 for its limits." as WORK/brief.md; run `python -I -B scripts/packet.py --root . --brief "WORK/brief.md" --out "WORK/PREFETCH.md" --span 5`; expect exit 0, ok: true, scripts/packet.py in files, and lines 15-25 under "The code the brief names" (packets.md, number 3531)
- **procedure:** Several briefs: one JSON object per line (root and brief required; out, span optional, e.g. {"root": ".", "brief": "WORK/brief.md", "out": "WORK/one.md", "span": 20}), then `python -I -B scripts/packet.py --list-file "WORK/briefs.jsonl" --jsonl` (packets.md, number 3531)
- **rule:** Building and inspecting packets is free: local, no model calls or network requests (packets.md, number 3531)
- **rule:** Write paths as `path` or `path:line` relative to --root, either slash style; avoid spaces because the parser splits them and may find a different file (packets.md, number 3531)
- **rule:** Absolute paths are refused even inside the root; `..` and links are resolved and targets outside the root refused (packets.md, number 3531)
- **rule:** A missing path is searched by exact file name; a single match is used, normally labelled "found by name" (check it is the right file); none or several go under "Not found"; secret, Git, dependency and cache folders are not searched (packets.md, number 3531)
- **rule:** A named line shows 30 lines either side (--span changes it); a path without a line shows the first 60 lines or twice --span; a line past the end adds a note and shows the file start (packets.md, number 3531)
- **rule:** Test matching uses the named file's stem, up to five lines per test file; a match does not prove coverage, tests are never run; --tests replaces the default globs and may be repeated (packets.md, number 3531)
- **rule:** --max-bytes defaults to 24,000 for the whole packet; cuts go: test mentions, then excerpts to 20, 15, 12 lines either side, then last excerpts dropped (packets.md, number 3531)
- **rule:** Files over 1,000,000 bytes or with a zero byte in the first 8,192 bytes are skipped; unreadable-by-rule test files are skipped without listing (packets.md, number 3531)
- **rule:** ok: true does not mean complete (the row's "dropped" covers size cuts only); always read "Not found" and "Not included"; "No source excerpt fits" means no source, so raise the limit or narrow the brief (packets.md, number 3531)
- **rule:** List-file paths start from the current folder, not the list file; give each brief its own out, or briefs in one folder share PREFETCH.md and the last wins; --list-file cannot be combined with --root, --brief or --out (packets.md, number 3531)
- **rule:** Consecutive same-root briefs share a file listing and cached test text, checked by identity, size and mtime; matching metadata does not prove unchanged content, so start a new command after test files change (packets.md, number 3531)
- **rule:** Briefs and list files take UTF-8 or UTF-16 with BOM; code packets treat UTF-16 source as binary, folder packets read it with a BOM; invalid UTF-8 is replaced (code packets warn for named files and briefs, not tests; folder packets do not warn); an undecodable list file stops the run (packets.md, number 3531)
- **rule:** Lines are cut after 240 characters, with the missing count stated and the heading marked (packets.md, number 3531)
- **rule:** Exit 0 all rows succeeded; 1 at least one failed (read its error, keep the successes); 2 input refused, nothing built; an empty brief, missing root or no readable named file fails the row (packets.md, number 3531)
- **rule:** packet.py needs an existing output folder, folder_packet.py creates one; both replace an earlier packet of their own type without asking and refuse other existing files (packets.md, number 3531)
- **rule:** Source over 60,000 bytes adds a note recommending a bare-agents run, blocking nothing; packets record build time, so rebuild after source changes (packets.md, number 3531)
- **rule:** Secrets are checked by name only, ignoring case, not contents: skips .env, .env.*, *.env, *.pem, *.key, *.pfx, *.p12, *.jks, *.keystore, *.kdbx, id_rsa*, credentials*, secrets*, *.token, token.json, tokens.json, client_secret*.json, service-account*.json, .netrc, .npmrc, .pypirc, and credentials, .ssh, .aws, .gnupg folders below the root (packets.md, number 3531)
- **rule:** The root's own name is not checked, so never use a secret folder as root; code packets list a named secret under "Not included", folder packets count secrets_skipped (packets.md, number 3531)
