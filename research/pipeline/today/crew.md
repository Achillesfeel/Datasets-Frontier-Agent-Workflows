# `crew.py`

**It keeps bare AI helpers (no tools) loaded, so each can answer, be wiped and take the next job.**

| Born | Size | Versions | Now |
|---|---|---|---|
| not recorded | not recorded | not recorded | on, in Frontier Loadout 1.2.0. Used by trace, loop, send, doers and build |

## How it works

```text
job from another script
  │
  ▼
check: room free? usage limit? money cap? ─► stop
  │
  ▼
take a loaded helper (or start one)
  │
  ▼
helper reads job ◄──► may look at the project (Lane)
  │
  ├─► answer goes back at once ─► wipe ─► wait for next job
  └─► error or too slow ─► helper is shut down
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Time to answer a one-word question (four models, one Linux machine, 31 Dec 2026) | 1.4 s from a cold start | 0.45 to 0.96 s already loaded |
| Time to wipe a helper between jobs (same machine) | not recorded | 0.07 s |
| 1,000 drafts through 89 loaded helpers (31 Dec 2026) | not recorded | 112 s, US$2.37 |

## How it was tested

**1. Loaded against cold start, 31 December 2026**
- **Tested on:** the same one-word question to all four models, on one Linux machine
- **Against:** a cold start
- **Run by:** haiku, sonnet, opus and fable answered. Who ran the test is not recorded
- **Judged by:** seconds to answer
- **Result:** 0.45 to 0.96 s loaded, against 1.4 s cold
- **Falls short:** one machine and a tiny question. Number of repeats and how busy the machine was are not recorded
- **Verdict:** thin. It shows a speed gain in this one setup
- **Source:** `docs/proof.md`, line not recorded

**2. Wipe check, 31 December 2026**
- **Tested on:** a loaded helper between jobs, on one Linux machine
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** wipe time, and whether the helper had forgotten
- **Result:** wiped in 0.07 s and shown to have forgotten
- **Falls short:** how forgetting was checked, and how many times, is not recorded
- **Verdict:** thin
- **Source:** `docs/proof.md`, line not recorded

**3. Wide and tiny run, 31 December 2026**
- **Tested on:** 15 lines of code to each haiku, then sonnet, opus and fable
- **Against:** nothing
- **Run by:** 89 loaded helpers
- **Judged by:** time, cost, and final answers read against the code
- **Result:** 1,000 drafts in 112 s for US$2.37. Of 20 final answers, 2 were false
- **Falls short:** no comparison, so it does not show a gain over another way
- **Verdict:** only shows that it runs at this size
- **Source:** `docs/proof.md`, line not recorded

**4. Automatic tests, date not recorded**
- **Tested on:** a made-up three-file shop project, on Linux and Windows
- **Against:** not recorded
- **Run by:** a stand-in for the models
- **Judged by:** not recorded
- **Result:** not recorded
- **Falls short:** no real model is used, so it says nothing about answer quality or speed
- **Verdict:** only shows that it runs
- **Source:** the packet's note on automatic tests; file not recorded

## Where it broke

- 31 December 2026: 2 of 20 final answers in the wide run were false. The record does not blame `crew.py`, and no fix is recorded.

## Worth keeping

Keeping helpers loaded and wiping them between jobs.
Reach for it when many small jobs would each have to wait for a start.

---

## The full record

- **The code:** [`crew.py`](../../../plugins/frontier-loadout/scripts/crew.py)
- **Every change to it:** `git log --follow -- plugins/frontier-loadout/scripts/crew.py`
- **Its tests:** [`tests/test_it_works.py`](../../../tests/test_it_works.py), which use a stand-in for the models
