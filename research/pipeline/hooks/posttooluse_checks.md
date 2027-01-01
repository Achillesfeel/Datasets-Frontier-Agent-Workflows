# `posttooluse_checks`

**A check made to run after the AI uses a tool: it reports changed originals and facts that no longer match, and fixes nothing.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-11-24 | 878 lines | 1 (1.0.0) | not recorded (saved, but no record it was switched on) |

## How it works

```text
A tool has just been used ◄─ which tools set it off: not recorded
        │
        ▼
Read the settings file (strict: wrong keys are errors)
        │
        ├─► Originals: compare with a list of fingerprints
        │     └─ changed, missing or a shortcut? say STOP
        │
        └─► Drift: stated values, made documents, copy files
              └─ mismatch or match? REPORT it
        │
        ▼
Exit 0 = nothing to report
Exit 2 = a finding, its own error, or out of time
```

## The numbers

No measurement on record.

## How it was tested

Nobody tested it, as far as the records show.

## Where it broke

No failure on record.

## Worth keeping

Not proven by any run. These points are read from the code only.
It only reads, and says not to repair a changed original: use when originals must stay untouched.
The list of fingerprints can itself be locked with its own fingerprint (source: number 1768).

---

## The full record

**What it was for:** "PostToolUse checks: drift check + original-file fingerprint check." (file header, number 1768). No words from the owner are quoted in the packet.

**Fires on:** PostToolUse. The code lists read-only tools (Read, Grep, Glob, LS, NotebookRead, WebFetch, WebSearch, TodoWrite) and mutating tools (Bash, Edit, Write, MultiEdit, NotebookEdit). The code that uses these lists is cut off, as is the matcher (number 1768).
**Does:** reports findings only. It never repairs, restores, renames, re-saves or deletes (number 1768).
- Exit 0 means nothing to report. Exit 2 means at least one finding, an internal error or the deadline (number 1768).
- Fingerprint check: compares originals with a SHA-256 manifest and flags a changed, missing or symlinked original, manifest problems and read errors (number 1768).
- Drift check: the config covers stated values (version, path, value), generated documents and duplicate files. The packet's code cuts off partway through reading a stated value's source (number 1768).

**The words it says:** one version only (number 1768).
- STOP_LINE: "STOP: an original may have changed. Do not repair, restore, rename or re-save it. Report to [the owner]."
- DRIFT_LINE: "REPORT: report each mismatch; the code or data is followed when nobody has said otherwise (L11, D33). Nothing was changed."
- DUP_LINE: "REPORT: a matching name or content never authorises a deletion or a merge. Nothing was changed."
- Finding codes in the visible code: ORIG-MANIFEST, ORIG-SYMLINK, ORIG-MISSING, ORIG-CHANGED, CHECK-ERROR (number 1768). The full output format is cut off.

**Its settings and switch:** (number 1768)
- Run as `python posttooluse_checks.py --config PATH`. Needs Python 3.9+, standard library only. The header says "Contract assumptions: needs my PC."
- Config: `schema` (must be 1), `fingerprint` {`manifest`, `manifest_sha256` (null or 64 hex)}, `drift` {`stated`, `generated`, `duplicates` (null or {`scan`, `accept`, `min_bytes`})}.
- Stated entry: `id`, `kind`, `doc`, `pattern` (exactly one capture group), plus `source` unless the kind is path. Source types: python_const, json, text_regex.
- Generated entry: `id`, `doc`, `command` (first item exactly `{PYTHON}`, second a relative file), `output` (plain file name).
- Constants: OUTPUT_CAP 8000; READ_CAP 64 MiB. A deadline exists, but its value is not in the visible code.
- On/off switch: none visible.

**How it went:**
- 2026-11-24: version 1.0.0 first seen, 878 lines. It is the only version (number 1768).
- 2026-11-24: hook builds saved at the wrap-up of runs 2 and 3 (D63), with 7 files holding token-shaped test strings left out (commit a8ddbd1e). The packet does not say which files these were.
- 2026-11-24: that commit was merged (commit aa6afa7e).

**What was measured:** not measured.

**What the owner ruled:** none found. The code cites DECISIONS.md L02 (reserved actions stay the owner's), L11 and D33 (number 1768), but the packet gives no dates or words for them.

**State at the end:** unknown. The packet shows the build saved under run-2026-11-24-b (commit a8ddbd1e). It does not show it installed, switched on, off, retired or replaced.

**Worth keeping:** nothing is proven by a run, since the packet records none. These are design features visible in the code (number 1768):
- Read-only, with a STOP line that forbids repairing a changed original.
- The manifest can itself be pinned by hash (`manifest_sha256`).
- Unsafe or duplicate manifest paths are rejected, and symlinks are not followed.
- The config is strict: unknown or missing keys are errors.
- Sources are parsed, never imported or run.

No failures are recorded in the packet.

**Where:** first number 1768; best number 1768 (the only one); last number 1768.
