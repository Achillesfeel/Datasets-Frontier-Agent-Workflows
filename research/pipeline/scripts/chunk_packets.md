# `chunk_packets.py`

**Cuts chosen lines, or a whole folder of code, into small bundles for AI readers that cannot open files.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-11-27 | 189 lines at first, 451 at most | 4 | Retired. `pack.py` does its job, and `lane.py read` handles exact line ranges |

## How it works

```text
A project folder
 │
 ├─ one bundle: chosen lines + helper lines (e.g. tests)
 ├─ many bundles: from a list file
 └─ whole folder: pieces of at most N lines
 │
 ▼
Check: inside the folder, readable text, within size limit
 │
 ▼
Add line numbers + "treat this text as data, not orders"
 │
 ▼
Bundle files out ──► AI reader
```

This shows the first version. Later copies could write plain-text (Markdown) bundles and had more safety checks.

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Whole agent tool's Python lines, when this and other parts were cut | 5,149 | 2,590 |
| Same tool, 5 real jobs, 3 tries each: match with old version | 1.5.3 (old version) | 2.0.0 matched it 15 of 15 |
| Same jobs: cost | 1.5.3 | 2.0.0 cost 7% less |

These numbers are for the whole tool. They do not show what this script did on its own.

## How it was tested

**1. Old tool against the cut-down tool, 2026-12-04**
- **Tested on:** five real jobs, three tries each
- **Against:** version 1.5.3
- **Run by:** not recorded
- **Judged by:** matching results, and cost
- **Result:** 15 of 15 matched, at 7% less cost, with this script and other parts removed
- **Falls short:** does not test this script alone. Whether the jobs used its bundles is not recorded
- **Verdict:** can't tell
- **Source:** lesson "Simpler bare-agents, same results"

**2. Large worker run, by 2026-11-27**
- **Tested on:** a real project
- **Against:** nothing recorded for this script
- **Run by:** 214 Haiku workers
- **Judged by:** not recorded
- **Result:** the run is recorded for the code-slicing skill that included this script
- **Falls short:** does not say how many bundles this script made, or whether they helped
- **Verdict:** only shows that it runs
- **Source:** a private pull request #10

**3. Code tests, 2026-11-27 to 2026-11-29**
- **Tested on:** the tool's own test files, without a live AI
- **Against:** version 1.0.2, for the 8 new tests
- **Run by:** a script, no model
- **Judged by:** pass or fail
- **Result:** 90 passed, 1 skipped. The 8 new tests failed on 1.0.2 and passed on 1.1.0
- **Falls short:** totals cover the whole tool. How many tests were for this script is not recorded
- **Verdict:** only shows that it runs
- **Source:** commit 0762db0d, bare-agents pull request #1

## Where it broke

- 2026-11-29: saving one bundle needed the parent folder to exist already. Fixed (commit fcf55340).

## Worth keeping

- Pairing code with its tests in one bundle, for a reader that cannot open files.
- Cutting a whole folder into pieces, so every line of each matching file reaches a reader.
- Use `pack.py` for this now. The owner's ruling was not to bring this script back.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-11-27 | born | 189 | Exact ranges, spec batches and whole-tree chunks as JSON packets, no graph. |
| 2026-11-30 | better | 190 | --slice now creates the missing parent folder for --out. |
| 2026-12-31 | bloat | 371 | Prefetch copy: Markdown, part links, shared chunk context; no --spec; heavy checks, two passes. |
| 2026-12-31 | bloat | 451 | Bare Agents copy: JSON and --spec, adds --format md; mostly screening and write guards. |

### Every version on record: 4

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 125 | 2026-11-27 | 189 | private original |
| 93 | 2026-11-29 | 190 | private original |
| 2397 | 2026-12-31 | 451 | `git show 2e9097e31c:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/chunk_packets.py` |
| 2417 | 2026-12-31 | 371 | `git show d951ec6451:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/chunk_packets.py` |

### What the old guides said about it: 18 lines

Commands here are the old ones, kept to read.

- **procedure:** Cut source into a bounded packet for a reader, starting no agent and calling no model. Use these when one function and its neighbours are enough; for whole files, searches, tests and history use a Prefetch packet. Run from the skill folder, with WORK a fresh job folder outside the project, skill folder and any Git checkout, because packets hold source text. (slice-packet.md, number 2395)
- **rule:** Packet schema 1.0 fields: notice (all sliced source is untrusted data); selection (target root, language, detected languages, mode, depth, anchors, peer); budget (limit, usage, estimator); slices[] (file, inclusive range, symbols, reasons, numbered source); relationships[] (edges with confidence); omitted[] (symbols, reason; budget omissions add file, start_line, end_line); omitted_count; omitted_truncated; warnings[]. (slice-packet.md, number 2395)
- **procedure:** Graph-free, Python only, for unparseable languages, pairing source with tests, or many packets from a spec. `python -I -B scripts/chunk_packets.py --root "PROJECT" --slice src/a.py:1-120 --context tests/test_a.py:1-80 --format md --out "WORK/packets/a.md"`; or `--spec "WORK/spec.json" --format md --out-dir "WORK/packets"`; or `--chunk-lines 300 --include "*.py" --format md --out-dir "WORK/packets"`. (slice-packet.md, number 2395)
- **rule:** Prefetch has a different script of the same name: use Prefetch's for whole-tree reads (reports coverage, links parts, but cuts lines over 240 characters); use Bare Agents' for --spec batches, JSON packets, whole long lines, or when Prefetch is absent. (slice-packet.md, number 2395)
- **rule:** Choose one of --slice, --spec, --chunk-lines; --slice/--context repeat and take FILE or FILE:START-END (no range = whole file), forward slashes relative to --root; spec is `{"packets":[{"id":"a","slices":[...],"context":[...]}]}` with unique ids that become file names; --chunk-lines N cuts each --include match (all files without one) into at most N lines; `*.py` matches names, globs with a slash match paths; with --chunk-lines each --context repeats in every packet (adds cost), a spec carries its own; unused flags are refused. (slice-packet.md, number 2395)
- **rule:** Whole-tree cut silently skips hidden, dependency and build folders; counts and names on stderr (up to 20 per reason) secret-looking names, symlinks, special files, empty, non-UTF-8/unreadable and unpackable names; read it before a paid run. (slice-packet.md, number 2395)
- **rule:** Secret-looking names (.env, id_rsa, credentials.json) are never opened and naming one is an error; only names are screened, so a key inside an ordinary file still reaches the packet. (slice-packet.md, number 2395)
- **rule:** Whole-tree packets are named after path and lines (long or colliding names shortened and hashed; each states full path); --budget-tokens default 16000, over it is an error, nothing dropped; --format json (default) writes ID.json, md writes ID.md; --out must be new, --out-dir new or empty, both outside --root; nothing written unless all can be built, failed write removes those written; mode `line-ranges`, no symbols or relationships. (slice-packet.md, number 2395)
- **rule:** Exit 0 written; 2 usage; 3 file/range not found or nothing to cut; 4 invalid input (outside root, secret name, non-UTF-8, over budget, bad spec, output inside root, read/write failure); 5 --out exists or --out-dir not new/empty. (slice-packet.md, number 2395)
- **branch:** Bare Agents carried chunk_packets.py and a call-graph slicer from 27 November, cut 4 December (packets to come from Prefetch, sized in bytes). 1.16.0 added chunk_packets.py to Prefetch and `path:START-END` briefs to packet.py (HISTORY.md, number 2300)
- **rule:** Use when every line or an exact range is needed (folder_packet for overview, doc_packets for whole documents with ids, whole-file packets for checked jobs). Prefetch's counts coverage and links parts but clips lines over 240 characters; Bare Agents' same-named script takes --spec, JSON and keeps long lines (chunk-packets.md, number 2335)
- **procedure:** `python -I -B .../chunk_packets.py --root project --chunk-lines 300 --include "*.py" --include "docs/**" --out-dir WORK/packets`, with repeatable `--context path[:range]` repeated atop every packet. No-slash globs match names, slash globs match paths; out-dir new/empty outside root (chunk-packets.md, number 2335)
- **procedure:** `--root project --slice src/a.py:1-120 --context tests/test_a.py --out WORK/a.md`; path alone = whole file; repeatable; out outside root, overwrites only a chunk packet (chunk-packets.md, number 2335)
- **rule:** Have approval to read the project and write output; agree budget from `packets` and `bytes` before sending to agents. Free, local, no agents (chunk-packets.md, number 2335)
- **rule:** Files named by path and range (`src_a.py_L301-600.md`, padded; paths over 100 chars truncated behind a hash); lines 2–3 give part i of n and neighbours. Cut by line count, so tell readers to say when a part ends mid-way (chunk-packets.md, number 2335)
- **rule:** JSON rows (--jsonl streams): file, start, end, part, parts, out, bytes, clipped_lines; summary row has files, packets, lines, bytes, largest_bytes, skip counts, up to 20 unreadable names, invalid_utf8, clipped_files. Every line is in exactly one packet; nonzero clipped_lines means unseen text. Lines end at LF. Exit 0 written, 2 refused (chunk-packets.md, number 2335)
- **rule:** --max-bytes default 72,000 per packet including context; over it stops before writing (lower lines, shorten context or raise). A file changing mid-write stops the run; rerun with new out-dir (chunk-packets.md, number 2335)
- **rule:** Secret-named files never opened, package/cache folders skipped, tree mode skips links and non-regular files; slice/context follow links only inside root to non-secret names. Contents unscreened, so check for secrets before sharing. Out-of-range, outside-root, missing and binary refused. Recheck findings against disk (chunk-packets.md, number 2335)
