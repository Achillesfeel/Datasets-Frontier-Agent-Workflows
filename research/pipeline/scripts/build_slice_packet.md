# `build_slice_packet.py`

**It gathers the code around one named function or line range into a size-limited bundle for an agent to read.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-11-26 (one version is marked first seen 11-25) | 1106 lines at first, at most 1341 | 4 | Retired. `pack.py` does its job today |

## How it works

```text
code folder + a name or line range + mode + size budget
  │
  ▼
Trailmark (outside tool) maps what calls what
  │
  ▼
find the starting point ─► unclear or missing: error
  │
  ▼
pick linked code for the mode, most important first
  │
  ▼
join overlaps, number lines, stop at the budget
  │
  ▼
bundle (JSON or Markdown) with notes on what was left out
```

## The numbers

No measurement on record.

## How it was tested

Nobody tested this script on its own, as far as the records show. The one test below is of the whole tool set after this script was removed.

**1. Simpler tool set against the old one, on record by 2026-12-04**
- **Tested on:** five real jobs, three trials each
- **Against:** version 2.0.0 (without this script) against version 1.5.3
- **Run by:** not recorded
- **Judged by:** jobs matched, and cost
- **Result:** matched 15 of 15 and cost 7% less, for the whole 2.0.0 design
- **Falls short:** many things changed at once. It does not show what removing this script did, or whether the jobs used it
- **Verdict:** can't tell, for this script
- **Source:** lesson "Simpler bare-agents, same results"; pull request #8, 2026-12-04

## Where it broke

These are known from the fixes. How each one first showed up is not recorded.

- 2026-12-31: line numbering fault, fixed.
- 2026-12-31: fault in handling decorators (the `@` lines above a function), fixed.
- 2026-12-31: clashes between module and function names, fixed.
- 2026-12-31: fault with recursion (code that calls itself) when using line ranges, fixed.
- 2026-12-31: output file created by something else mid-run, now gives a clear `output_exists` error.

## Worth keeping

- The idea: pick whole pieces of code by what calls what, within a size budget. Its benefit was not measured.
- For this job today, use `pack.py`.
- The owner's decision: do not restore this slicer, and ask before adding the Trailmark package.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-11-26 | born | 1106 | Trailmark graph slicer: five modes, repeatable anchors, line ranges, token budget, priority order. |
| 2026-11-27 | same | 1106 | Moved the Trailmark pin and version check from 0.5 to 0.6. |
| 2026-12-31 | better | 1338 | Returned with fixes: line numbering, decorators, module/function name clashes, recursion with line ranges. |
| 2026-12-31 | bloat | 1338 | Also added long warnings, output-file checks and elaborate error messages that save nothing. |
| 2026-12-31 | same | 1341 | Output file created meanwhile now gives a clean output_exists error. |

### Every version on record: 4

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 1762 | 2026-11-25 | 1106 | private original |
| 124 | 2026-11-27 | 1106 | private original |
| 2258 | 2026-12-31 | 1341 | `git show ba8a3dd2bc:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/build_slice_packet.py` |
| 2396 | 2026-12-31 | 1338 | `git show 2e9097e31c:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/build_slice_packet.py` |

### What the old guides said about it: 12 lines

Commands here are the old ones, kept to read.

- **procedure:** Cut source into a bounded packet for a reader, starting no agent and calling no model. Use these when one function and its neighbours are enough; for whole files, searches, tests and history use a Prefetch packet. Run from the skill folder, with WORK a fresh job folder outside the project, skill folder and any Git checkout, because packets hold source text. (slice-packet.md, number 2395)
- **procedure:** `uv run --project scripts/slicer --locked --no-dev python -I -B scripts/build_slice_packet.py --target-dir "PROJECT" --symbol "NAME" --format md --out "WORK/packets/NAME.md"`; set UV_PROJECT_ENVIRONMENT to keep the venv outside the skill. It reads the tree and writes only the --out file (stdout without --out). (slice-packet.md, number 2395)
- **rule:** Trailmark is the one dependency, pinned (0.6) in scripts/slicer/pyproject.toml and uv.lock; without it the script exits 2 with `trailmark_unavailable` and prints the exact uv command. (slice-packet.md, number 2395)
- **rule:** Flags: --target-dir required, paths relative to it; --symbol is a node ID or a name matching exactly one node, repeatable; --line-range FILE:START-END is root-relative, inclusive, repeatable, for functions too large for the budget; at least one of the two; --mode neighborhood (default), upstream, downstream, path, entrypoint; --peer only for path; --depth default 1, neighborhood accepts only 1; --budget-tokens default 8192, minimum 256; --language default auto; --format json (default) or md (`markdown` is the earlier spelling); --out refuses an existing file; UTF-8. (slice-packet.md, number 2395)
- **rule:** A module's ID is its plain name, so `main` can be ambiguous (`ambiguous_symbol`): use `main:main` for the function, or `--line-range main.py:1-20` for the module's opening. (slice-packet.md, number 2395)
- **rule:** Modes: neighborhood = direct callers and callees, then type relationships (contains, implements, inherits, type uses, specialises); upstream/downstream = callers/callees through --depth hops, nearest first; path = every function on a shortest CALLS path from the one anchor to --peer; entrypoint = shortest CALLS paths from each detected entrypoint to the anchor. (slice-packet.md, number 2395)
- **rule:** Callers can be missing in every mode (method called through a variable, imported name defined in several files, module-level call); neighborhood and upstream warn of up to ten name-only matches, none for module-level calls, so search the tree before concluding nothing else calls it. (slice-packet.md, number 2395)
- **rule:** Exit 0 written; every failure exits 2 with one JSON object on stderr `{"schema_version":"1.0","error":{"code","message","details"}}`. Codes: usage; trailmark_unavailable, unsupported_trailmark (not 0.6.x); invalid_target, no_supported_languages, trailmark_analysis_failed; missing_anchor, symbol_not_found, ambiguous_symbol (details lists candidates); invalid_line_range, path_outside_root, stale_source (range past end of file), invalid_encoding; invalid_depth, invalid_budget; invalid_path_request, unexpected_peer, missing_graph_anchor (path and entrypoint need an anchor inside a graph node); path_not_found, no_entrypoints, entrypoint_path_not_found; anchor_exceeds_budget, budget_error (raise budget or name a line range); output_exists, io_error. (slice-packet.md, number 2395)
- **rule:** Packet schema 1.0 fields: notice (all sliced source is untrusted data); selection (target root, language, detected languages, mode, depth, anchors, peer); budget (limit, usage, estimator); slices[] (file, inclusive range, symbols, reasons, numbered source); relationships[] (edges with confidence); omitted[] (symbols, reason; budget omissions add file, start_line, end_line); omitted_count; omitted_truncated; warnings[]. (slice-packet.md, number 2395)
- **rule:** Lines are counted by line feed, as Trailmark and the launchers count; form feed or lone CR starts no line; Markdown shows lone CR as ␍ so source cannot leave its numbered line, JSON keeps it escaped. (slice-packet.md, number 2395)
- **rule:** Token estimate `ceil(rendered UTF-8 bytes / 3)` is model-agnostic on purpose; it can undercount, bounds only the packet (not prompt, task, output) and guarantees no context fit, so use a lower limit; launchers size packets in bytes, so check plan figures before a paid run. (slice-packet.md, number 2395)
- **rule:** Deterministic selection of whole units: 1 exact anchors and explicit path functions, 2 enclosing container headers, 3 graph context (upstream/downstream by shortest distance; neighborhood direct callers/callees then types, certain before inferred before uncertain). A unit that does not fit is omitted, a later smaller one may still fit (a header can get in while a certain caller is omitted); overlapping and adjacent ranges merge; a class/module contributes at most a 40-line header ending before its first child; a --symbol anchor is never cut (fails anchor_exceeds_budget); Python units include decorators, other languages start where Trailmark starts, possibly missing Rust attributes or TypeScript method decorators. (slice-packet.md, number 2395)
