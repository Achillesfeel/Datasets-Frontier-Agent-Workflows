# Check what each worker of a workflow run ran on

`verify_run.py` reads the records Claude Code keeps for one workflow run. It prints one line for each worker, with the model it asked for and the model and effort that served it. It starts no agents, costs nothing and changes no files.

```sh
python -I -B "${CLAUDE_SKILL_DIR}/scripts/verify_run.py" "RUN_FOLDER" --require "Build=sonnet:high" --require "*=opus"
```

`RUN_FOLDER` is the transcript folder that the Workflow tool names when a run starts. It ends in `subagents/workflows/wf_xxxxxxxx-xxx`. Replace the phase names, models and efforts with your own plan. Leave `--require` out to hold each worker only to its own request.

Wait until the run has finished. A worker that has only just started has no answer on record, so it shows as `RECEIPT MISSING`.

## What to give

| Option | What it does |
|---|---|
| `--require "PHASE=MODEL[:EFFORT]"` | Says what a phase must have run on. Repeat it for each phase. `*` covers every phase without its own rule. `"Build=:high"` checks only the effort. |
| `--shard FOLDER` | Also checks the files a run handed back, against the hashes in that folder's `TESTS.md`. |
| `--tests FILE` | With `--shard`, the test record to read, relative to that folder. |
| `--steps N` | With `--shard`, also checks `STATE.log` for steps 1 to N. |

Each `STATE.log` line reads `step 3 build | <time> | <path of main file>`. Every main file must exist inside the folder.

- **Model names:** `sonnet` matches any Sonnet model. A full name must match in full, so `claude-opus-5` does not match `claude-opus-5-5`. A date, `[1m]` or a cloud provider's prefix makes no difference. A special name such as `opusplan` shows as a mismatch, so check it by hand.
- **Once you give a rule,** a phase with no rule fails, and so does a rule whose phase has no worker.

## What it prints

| Exit | Meaning |
|---|---|
| 0 | Everything checked matches. |
| 1 | Something does not match, or a record is missing. |
| 2 | An argument is wrong, or the run folder does not exist. |

- **MISMATCH:** another model or effort served at least one request.
- **RECEIPT MISSING:** no model served the worker, or an effort was asked for and a request has none on record.
- **STARTED WITH NO RECORD:** the run's journal shows a worker that left no files. A start that was run again and then recorded is only counted. If there is no journal, the output says so, and such a worker goes unnoticed.
- **inherited, not named:** the records say that nobody named a model for this worker, so it took the session's.
- The number after a model or effort counts lines in the transcript. One reply can take several lines.

**Effort needs a rule.** The records often leave out the effort a worker asked for. If any worker's effort was shown and not checked, a line near the end says for how many, even when the result says `ALL MATCH`. Name the effort with `--require` to check it.

## Hashes in the hand-back

`TESTS.md` needs a table with a `sha256` column. This row passes when `out/t1.txt` still has that hash:

```text
| id | command | exit | output | sha256 | result |
|---|---|---|---|---|---|
| T1 | `python -m pytest tests` | 0 | `out/t1.txt` | <all 64 characters> | PASS |
```

A changed or missing file, a shortened hash, a PASS or FAIL row with no hash or no output file, and a file outside the folder each fail. So does a `TESTS.md` in which no hash was found right.

## What it does not do

- It does not judge the work. A run can match on every line and still be wrong.
- It does not run the tests in `TESTS.md`, or notice a file that `TESTS.md` never names.
- It trusts the records on this computer. It does not ask the service what ran.
- It does not print what the workers wrote. It does print phase names and worker labels, so read the output before you share it.
- It does not check runs started by this skill's own launchers. They write their own results files.
- Claude Code can change its record format. If every worker shows `RECEIPT MISSING`, check the format before you blame the run.
