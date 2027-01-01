# `prefetch.py`

**The first call on a job: it loads the project, runs first checks and finds the code nearest your words.**

| Born | Size | Versions | Now |
|---|---|---|---|
| not recorded | not recorded | not recorded (packet shows it in Frontier Loadout 1.2.0) | on, as the preload |

## How it works

```text
project + words about the job + your commands
(words, cmds optional)
   │
   ├─► lane open: hold project in memory ──┐
   ├─► batch: git status, log, commands ───│──┐ side by side
   └─► check for a graphics card ──────────┘  │
                                           │  │
   ┌───────────────────────────────────────┘  │
   ▼                                          │
pack: find the code nearest your words        │ batch may run
   │                                          │
   ▼                                          │
collect batch results ◄───────────────────────┘
   │
   ▼
packet: memory, card, search, size advice, results, code
   │
   └─► screen (long parts cut) or a file with --out
```

It starts no model and does not change your project's code.

## The numbers

Measured project sizes: 295 files and 17,747.
The 1,000-file line was drawn between them.
Source: a private record.

## How it was tested

**1. One command turns it all on, date not recorded**
- **Tested on:** a made-up shop project of three files, on Linux and Windows
- **Against:** nothing
- **Run by:** an automatic test, with a stand-in for the models
- **Judged by:** expected words and code showing up in the output
- **Result:** the test checks that 3 files are held, both commands ran, and the code was returned
- **Falls short:** does not show it saves time or helps a job; no real model or large project
- **Verdict:** only shows that it runs
- **Source:** `test_one_command_turns_it_all_on`; file and line not recorded

## Where it broke

No failure on record.

## Worth keeping

One call gathers project state, command results and the nearest code; reach for it at the start of a job.
The "big or small" advice uses a line of 1,000 files (or 3,000 chunks); the file line was chosen, not measured.
A project that is still loading is always advised as "BIG", whatever its size.

---

## The full record

- **The code:** [`prefetch.py`](../../../plugins/frontier-loadout/scripts/prefetch.py)
- **Every change to it:** `git log --follow -- plugins/frontier-loadout/scripts/prefetch.py`
- **Its tests:** [`tests/test_it_works.py`](../../../tests/test_it_works.py), which use a stand-in for the models
