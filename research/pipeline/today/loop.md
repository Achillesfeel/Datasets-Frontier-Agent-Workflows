# `loop.py`

**You ask for one thing. Several models work on it in rounds until it passes, or it hands back the best so far.**

| Born | Size | Versions | Now |
|---|---|---|---|
| not recorded | not recorded | not recorded (packet is Frontier Loadout 1.2.0) | on: used by escalate, pipeline and builder |

## How it works

```text
your ask (+ project, + check command)
  │
  ├─► quick way (project + check): Haiku ► Sonnet ► Opus
  │        first to pass ──────────────┐
  ▼ none pass                          │
plan ► Haiku scouts ► Sonnet checks    │
  ► Opus builds ► script runs check    │
  ▼                                    ▼
Fable judges ◄─────────────────────────┘
  ► adversary: still what you asked?
  ├─ no ─► open points start the next round
  ▼ yes
RESULT.md + files/ (project unchanged until --apply)
```

## The numbers

No measurement on record.

## How it was tested

None of these tests shows whether it helps. They use stand-in models, not real ones. The packet shows the test code, not the results of a run.

**1. Goes round until right, date not recorded**
- **Tested on:** a made-up three-file shop project, set up for Linux and Windows
- **Against:** nothing
- **Run by:** a script, with stand-in models
- **Judged by:** passes in round 2, the fix is in the output, the project is untouched, the run shows as passed
- **Result:** not recorded
- **Falls short:** does not show that real models find or fix anything
- **Verdict:** only shows that it runs
- **Source:** `test_the_loop_goes_round_until_it_is_right`

**2. Small fix, apply and undo, date not recorded**
- **Tested on:** the same made-up shop project
- **Against:** nothing
- **Run by:** a script, with stand-in models
- **Judged by:** it passes, `--apply` changes the file, `--undo` puts it back
- **Result:** not recorded
- **Falls short:** does not show the quick way saves time or money
- **Verdict:** only shows that it runs
- **Source:** `test_a_small_fix_climbs_the_ladder`

**3. A changed file is not overwritten, date not recorded**
- **Tested on:** a hand-made run folder and the shop project
- **Against:** nothing
- **Run by:** a script, no model
- **Judged by:** the file is reported as LEFT and stays the same
- **Result:** not recorded
- **Falls short:** covers one file in one case
- **Verdict:** only shows that it runs
- **Source:** `test_a_second_fix_never_wipes_the_first`

**4. Builder stopped after each step, date not recorded**
- **Tested on:** the shop project, making two small files
- **Against:** nothing
- **Run by:** a script, with stand-in models
- **Judged by:** the builder still finishes, then `loop.py --apply` puts the files in
- **Result:** not recorded
- **Falls short:** mainly tests `build.py`, not the rounds in `loop.py`
- **Verdict:** only shows that it runs
- **Source:** `test_the_builder_killed_after_every_step_still_finishes`

## Where it broke

No failure on record.

## Worth keeping

Which part does the work: not recorded.
Reach for `--check` when a command can prove the files work.
`--apply` and `--undo` let you look first, then put files in or take them out.

---

## The full record

- **The code:** [`loop.py`](../../../plugins/frontier-loadout/scripts/loop.py)
- **Every change to it:** `git log --follow -- plugins/frontier-loadout/scripts/loop.py`
- **Its tests:** [`tests/test_it_works.py`](../../../tests/test_it_works.py), which use a stand-in for the models
