# `verify_run.py`

**It checks that each worker in a run got the model and effort it was asked for.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 31 Dec 2026 | 522 lines | 1 | not recorded whether on or off |

## How it works

```text
run folder: asked-for files, transcripts, journal
  │
  ▼
compare asked model and effort with what served ◄─ phase rules
  │
  ├─ optional: results folder ─► re-hash files, check tests table
  ├─ optional: step log ───────► each step and its file exist
  ▼
one line per worker
  │
  └─ exit 0 all match │ 1 mismatch or missing │ 2 bad usage
```

## The numbers

No measurement on record.

## How it was tested

Nobody tested it, as far as the records show.

A private record looked at agents without this script.
It did not see them show that a worker ran on the model asked.
This was on 28 and 30 Nov.
It is a starting point, not a test of the script.

## Where it broke

No failure on record.

## Worth keeping

The model and effort check: use it after a workflow run, when a worker must be shown to have run on the model asked.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-31 | born | 522 | Only version: model and effort receipts, plus hash and step checks on results. |

### Every version on record: 1

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 2323 | 2026-12-31 | 522 | `git show 291d4f97bf:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/verify_run.py` |

### What the old guides said about it: 8 lines

Commands here are the old ones, kept to read.

- **procedure:** `python -I -B "${CLAUDE_SKILL_DIR}/scripts/verify_run.py" "RUN_FOLDER" --require "Build=sonnet:high" --require "*=opus"`; RUN_FOLDER is the transcript folder the Workflow tool names (ends subagents/workflows/wf_xxxxxxxx-xxx). Run after the run finishes, else new workers show RECEIPT MISSING. Prints per worker the requested model and the serving model and effort; free, changes nothing. (verify-run.md, number 2316)
- **rule:** --require "PHASE=MODEL[:EFFORT]" repeats per phase, `*` covers phases without a rule, "Build=:high" checks effort only; without --require each worker is held to its own request; once any rule is given, a phase without one fails, as does a rule with no worker. (verify-run.md, number 2316)
- **rule:** --shard FOLDER checks handed-back files against TESTS.md hashes; --tests FILE picks the record (relative to it); --steps N checks STATE.log steps 1..N, lines `step 3 build \| <time> \| <path of main file>`, each main file existing inside the folder. (verify-run.md, number 2316)
- **rule:** `sonnet` matches any Sonnet; a full name must match fully (claude-opus-5 ≠ claude-opus-5-5); date, [1m] or cloud prefix ignored; special names like opusplan mismatch (check by hand). (verify-run.md, number 2316)
- **rule:** Exit 0 all match; 1 mismatch or missing record; 2 bad argument or no run folder. MISMATCH = another model/effort served a request; RECEIPT MISSING = no model served, or asked effort absent from a request; STARTED WITH NO RECORD = journalled worker left no files (rerun-and-recorded only counted; without a journal, said and unnoticed); "inherited, not named" = session's model; number after model/effort counts transcript lines (a reply can take several). (verify-run.md, number 2316)
- **rule:** Name effort with --require, because records often omit the requested effort; unchecked shown efforts are counted near the end even under ALL MATCH. (verify-run.md, number 2316)
- **rule:** TESTS.md needs a table with a sha256 column (columns id, command, exit, output, sha256, result; full 64-character hash). Fails: changed or missing file, shortened hash, PASS/FAIL row without hash or output file, file outside folder, or no hash verified. (verify-run.md, number 2316)
- **rule:** Does not judge work, run tests or notice files TESTS.md omits; trusts local records, not the service; prints no worker output but does print phase names and labels (read before sharing); does not check the skill's own launchers' runs (they write results files); if all show RECEIPT MISSING, check for a record-format change first. (verify-run.md, number 2316)
