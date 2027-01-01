# `build.py`

**Takes one request and makes one finished thing, in ten steps.**

| Born | Size | Versions | Now |
|---|---|---|---|
| not recorded | not recorded | not recorded | In use, in Frontier Loadout 1.2.0 |

## How it works

```text
your request (+ your project and a check command, if any)
  │
  ▼
1 read ► 2 plan, cut into pieces ► 3 try to break the plan
  │
  ▼
4 build each piece at the same time (one loop.py each)
  │
  ▼
5 attack ► 6 patch what broke ► 7 check the patches
  │
  ▼
8 join pieces, run your check ► 9 how to put it in
  │
  ▼
10 JOB.md: what was made, what is open, time and money
```

It saves as it goes, so a stopped job can carry on. It does not change your project, and leaves putting the work in to you.

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Phone app (a site diary), one run, 31 Dec 2026 | nothing to compare with | 3 pieces, 10½ minutes, US$4.95 |

## How it was tested

**1. Site diary phone app, 31 December 2026**
- **Tested on:** an app asked for in one paragraph
- **Against:** nothing
- **Run by:** models not recorded
- **Judged by:** use in a browser. The browser was killed mid-typing, and the words were still there on return.
- **Result:** made in 3 pieces, 10½ minutes, US$4.95. The plan took 4 of the 10 minutes.
- **Falls short:** one run only. It does not show it is better, faster or cheaper than another way. How busy the computer was is not recorded.
- **Verdict:** thin
- **Source:** Frontier Loadout, `docs/proof.md`

**2. All ten steps, date not recorded**
- **Tested on:** a made-up three-file shop project, on Linux and Windows
- **Against:** nothing
- **Run by:** automatic test with stand-in models, no real model
- **Judged by:** all ten steps appear, one broken piece is reported, the check command passes, and finished work stays done
- **Result:** these are the things the test requires. A pass record is not in the packet.
- **Falls short:** does not show that real models do good work
- **Verdict:** only shows that it runs
- **Source:** `test_the_builder_goes_all_ten_steps`

**3. Stopped again and again, date not recorded**
- **Tested on:** the same made-up shop project, on Linux and Windows
- **Against:** nothing
- **Run by:** automatic test with stand-in models, no real model
- **Judged by:** it is killed after each step, still finishes, and does not repeat the attack step
- **Result:** these are the things the test requires. A pass record is not in the packet.
- **Falls short:** does not try a stop at every possible moment, or show the quality of the work
- **Verdict:** only shows that it runs
- **Source:** `test_the_builder_killed_after_every_step_still_finishes`

## Where it broke

No failure on record.

## Worth keeping

Saving each finished step, so a stopped job carries on without starting again.
A fresh attacker that sees only the request and the piece. Its benefit has not been measured.
Reach for it when a job can be cut into separate pieces.

---

## The full record

- **The code:** [`build.py`](../../../plugins/frontier-loadout/scripts/build.py)
- **Every change to it:** `git log --follow -- plugins/frontier-loadout/scripts/build.py`
- **Its tests:** [`tests/test_it_works.py`](../../../tests/test_it_works.py), which use a stand-in for the models
