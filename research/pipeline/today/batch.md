# `batch.py`

**Runs many commands in one call, so the model does not need a turn for each.**

| Born | Size | Versions | Now |
|---|---|---|---|
| not recorded | first size and largest size not recorded | not recorded | on, in Frontier Loadout 1.2.0 |

## How it works

```text
commands, a list file, files to read
  │
  ▼
risky command found? ── yes ─► refuses the lot (exit 2)
  │ no
  ▼
show any files asked for, with line numbers
  │
  ├─ side by side (normal, up to 16 at once)
  ├─ steps: one by one, stop at first failure
  └─ waves: next group starts only if all passed
  │  one time limit for the lot (110 s unless changed)
  ▼
each result as it finishes ─► pass/fail count (exit 0 or 1)
```

## The numbers

No measurement on record.

## How it was tested

None of these tests shows whether it saves time, turns or money. Pass or fail results of a test run are not recorded.

**1. Basic run, steps and refusal, date not recorded**
- **Tested on:** a made-up three-file shop project, set up for Linux and Windows
- **Against:** nothing
- **Run by:** a script, no real model
- **Judged by:** output text and exit codes
- **Result:** expects output and file lines to show, failures to be named, steps to stop, and `git push` to be refused
- **Falls short:** of the risky commands, only `git push` is tried
- **Verdict:** only shows that it runs
- **Source:** `test_batch`

**2. Time running out and odd cases, date not recorded**
- **Tested on:** the same made-up project, with quick and slow commands
- **Against:** nothing
- **Run by:** a script, no real model
- **Judged by:** output text and exit codes
- **Result:** expects finished results to be kept and a slow command to be stopped. Also covers a missing file and starting from step 2
- **Falls short:** short waits only, not a real long job
- **Verdict:** only shows that it runs
- **Source:** `test_batch_keeps_what_is_done_when_time_runs_out`

**3. Output size, date not recorded**
- **Tested on:** a made-up long file of 900 lines
- **Against:** a limit of 30,000 characters
- **Run by:** a script, no real model
- **Judged by:** length of the output
- **Result:** expects the output to stay under the limit
- **Falls short:** does not show that the cut output is still enough to work from
- **Verdict:** only shows that it runs
- **Source:** `test_what_comes_back_fits_one_call`

**4. Waves, date not recorded**
- **Tested on:** the made-up project, with short commands
- **Against:** nothing
- **Run by:** a script, no real model
- **Judged by:** order of output and the pass count
- **Result:** expects each wave to wait for the one before, and to stop after a failure
- **Falls short:** no heavy builds or real jobs
- **Verdict:** only shows that it runs
- **Source:** `test_batch_in_waves`

## Where it broke

No failure on record.

## Worth keeping

- Use it when you have several commands and do not need to think between them.
- Use steps when order matters, and waves when some can run side by side.
- Run delete, publish and merge commands by themselves, after reading them.

---

## The full record

- **The code:** [`batch.py`](../../../plugins/frontier-loadout/scripts/batch.py)
- **Every change to it:** `git log --follow -- plugins/frontier-loadout/scripts/batch.py`
- **Its tests:** [`tests/test_it_works.py`](../../../tests/test_it_works.py), which use a stand-in for the models
