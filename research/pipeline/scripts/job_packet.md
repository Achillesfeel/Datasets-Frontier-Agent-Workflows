# `job_packet.py`

**It packs a list of whole files into one numbered document, with a separate copy of each file.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-12-22 | 131 lines at first, 194 at most | 5 | Its job is listed under `pack.py --whole` |

## How it works

```text
source folder + list of files + new output folder
        │
        ▼
check paths ─► refuse secrets, links, unsafe names
        │
        ▼
read each file ─► refuse if too big or not plain text
        │
        ▼
number the lines (packet limit 300,000 bytes by default)
        │
        ├─► packet.md   all files, numbered
        ├─► src         a copy of each file
        └─► manifest    the list of what was packed
```

## The numbers

No measurement on record.

## How it was tested

**1. First version does the job, 2026-12-22**
- **Tested on:** not recorded
- **Against:** not recorded
- **Run by:** not recorded
- **Judged by:** whether one call gave the whole packet and the copies
- **Result:** the 131-line version did this. Conditions not recorded.
- **Falls short:** does not show that it saves time or money, or improves anyone's work
- **Verdict:** only shows that it runs
- **Source:** script table, "best" column, 2026-12-22

## Where it broke

- 2026-12-23: wrongly refused some folders above the project. Changed in 1.10.0 to give fewer false refusals.
- 2026-12-23: refused cloud and deduplicated files (files stored once and shared). Fixed in 1.11.0.
- 2026-12-23: refused some accented file names on macOS. Fixed in 1.11.3.
- 2026-12-23: a review found that hidden characters could fake numbered lines. 1.11.3 now refuses them (pull request #8).

## Worth keeping

- The useful part: one call gives whole, numbered files plus separate copies.
- For that job, look at `pack.py --whole` first.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-22 | born | 131 | One call: listed files to numbered packet.md, src copies, manifest; 300,000-byte cap |
| 2026-12-23 | bloat | 155 | 1.10.0: more path guards and cleanup; fewer false refusals for folders above the project |
| 2026-12-23 | better | 175 | 1.11.0: cloud and deduplicated files no longer refused; also more name and rename guards |
| 2026-12-23 | bloat | 176 | 1.11.1: private permissions on the staging folder |
| 2026-12-23 | bloat | 194 | 1.11.3: race retries, more refused characters; fixes macOS accented-name refusal |

### Every version on record: 6

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 3537 | 2026-12-22 | 131 | `git show 70ccd2136a:skills/datasets-frontier-prefetch/scripts/job_packet.py` |
| 2914 | 2026-12-23 | 194 | `git show ea562de877:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/job_packet.py` |
| 3180 | 2026-12-23 | 176 | `git show 16ac0908d4:skills/datasets-frontier-prefetch/scripts/job_packet.py` |
| 3258 | 2026-12-23 | 175 | `git show a49cc0d741:skills/datasets-frontier-prefetch/scripts/job_packet.py` |
| 3436 | 2026-12-23 | 155 | `git show b17f8a3c28:skills/datasets-frontier-prefetch/scripts/job_packet.py` |
| 3475 | 2026-12-23 | 131 | `git show 7a522b7c68:skills/datasets-frontier-prefetch/scripts/job_packet.py` |

### What the old guides said about it: 21 lines

Commands here are the old ones, kept to read.

- **procedure:** Read each file, then save a UTF-8 JSON list of project-relative, forward-slash, case-exact paths (order = packet order) as files.json; from the Prefetch skill dir run `python -I -B scripts/job_packet.py --root project --files files.json --out job --max-bytes 300000` with new output folder outside the project; don't change files meanwhile; exit 0 prints JSON summary; makes packet.md (`### path`, lines numbered from 1, ≥5 columns + 2 spaces, UTF-8 LF, BOM dropped), src/ byte copies, manifest.json (SHA-256 per copy, packet_sha256, bytes) (job-packets.md, number 2636)
- **rule:** Use whole files when the model needs every line, code packets for excerpts, `packet.py --for` for callers/tests/docs/history; a hand list answers only what is on it (add tests and CI or you get a confident "not covered") (job-packets.md, number 2636)
- **rule:** Only list files the model may see; leave out files with keys (secrets refused by name only, pasted keys unseen); building runs no models and grants no permission to send or spend (job-packets.md, number 2636)
- **rule:** packet.md ≤300,000 bytes by default (`--max-bytes`, counts headings, numbers, endings); source and list files ≤1,000,000 bytes; list non-empty; no duplicate paths ignoring case (job-packets.md, number 2636)
- **rule:** Refuses existing output folder, link/junction in paths or as project folder (links above allowed, e.g. macOS /tmp), secret names, cache folders, non-ordinary, binary or invalid UTF-8 files; failure exits 2 with reason, never clips or publishes partial, leaves no folders; fix list or split job; check a clipped packet by its last line (job-packets.md, number 2636)
- **rule:** Give packet.md as the only model input plus instructions; keep copies and manifest to check answers (live files may have changed); add a batch question to a copy, or packet_sha256 no longer matches (job-packets.md, number 2636)
- **procedure:** Put absolute path of job_packet.py in job `prefetch`, packet in `context` (relative paths resolve from job file folder); set `editable` (omitted = every path in `files`; context adds none); run `workflow.py plan` before paid execution; check candidate with trusted tests, look at refusals and incomplete replies, compare proposal to real files before applying; return outcome, diff, evidence; keep index while needed; record lane and worker status separately (architecture.md, number 2442)
- **procedure:** Resolve scripts from ${CLAUDE_SKILL_DIR} or the folder holding SKILL.md (standalone or copied plugin: skills/datasets-frontier-prefetch; combined checkout: plugins/prefetch/skills/datasets-frontier-prefetch). For a Bare Agents workflow set its `prefetch` field to the absolute path of scripts/job_packet.py, with target project and private output directory separate (HISTORY.md, number 2300)
- **rule:** Use when the reader needs every line of a known file set; for excerpts use a code packet, for users/tests/docs/history use `packet.py --for`; a Bare Agents workflow takes both (whole files plus that packet as `context`) (job-packets.md, number 2412)
- **rule:** A hand-picked list answers only what is on it (omitted tests or CI give a confident "not covered"), so list them or use `packet.py --for job` (job-packets.md, number 2412)
- **rule:** One project, only files the model may see; read each first and omit any holding a password or key (secrets are refused by name only); don't change the files from that read until the command finishes (job-packets.md, number 2412)
- **procedure:** Save a UTF-8 JSON list `files.json` of project-relative, forward-slash paths with on-disk case (order = packet order), then `python -I -B "${CLAUDE_SKILL_DIR}/scripts/job_packet.py" --root project --files files.json --out job --max-bytes 300000`; `job` must be a new folder outside the project (existing refused); skill folder in a clone is `plugins/prefetch/skills/datasets-frontier-prefetch` (job-packets.md, number 2412)
- **rule:** Success exits 0 with a JSON summary (file count, packet bytes, output path); `packet.md` has `### path` headings, lines numbered from 1 (number at least 5 columns plus 2 spaces), UTF-8 LF, BOM removed; `src/` holds byte-for-byte copies (e.g. `job/src/src/limits.py`); `manifest.json` records SHA-256 per copy under `files`, plus `packet_sha256` and `bytes` (job-packets.md, number 2412)
- **procedure:** Give Bare Agents only `packet.md` plus instructions; keep copies and manifest to check the answer (live files may have changed); add a one-shot batch question to a copy of `packet.md`, or its hash no longer matches (job-packets.md, number 2412)
- **rule:** Building the folder runs no models and grants no permission to send files or spend money (job-packets.md, number 2412)
- **rule:** Failure exits 2 with reason on stderr, never clips, publishes a partial packet or leaves folders; fix the list or split into smaller complete sets and rerun (job-packets.md, number 2412)
- **rule:** Limits: packet 300,000 bytes default (`--max-bytes`, counts headings, numbers, line endings); each source file and the list file 1,000,000 bytes; list non-empty; no duplicate paths even ignoring case (job-packets.md, number 2412)
- **rule:** Refuses links or junctions in a listed path or as project folder (links above the project, e.g. macOS `/tmp`, are followed), secret names, cache folders, non-ordinary files, binary or invalid UTF-8 (job-packets.md, number 2412)
- **procedure:** Review contents; write UTF-8 files.json of project-relative forward-slash paths (order = packet order); `python -I -B scripts/job_packet.py --root project --files files.json --out job --max-bytes 300000` with new out folder outside project (job-packets.md, number 3565)
- **rule:** Prints JSON summary (file count, bytes, path); packet.md has ### path and lines numbered from 1 (at least five columns plus two spaces), UTF-8, LF, initial BOM dropped; src/ byte-for-byte copies; manifest.json SHA-256 per file, plus packet_sha256 and bytes; runs no models, grants no permission; keep copies to check answers (job-packets.md, number 3528)
- **rule:** Default limit 300,000 bytes incl. headings, numbers, endings; each source file or input list ≤1,000,000 bytes; list non-empty, paths unique ignoring case; refuses links, junctions, secret names, cache folders, non-regular, binary, invalid UTF-8; fails non-zero, never clips or publishes partial; split into complete sets, keep tree still, fresh directory per run (job-packets.md, number 3528)
