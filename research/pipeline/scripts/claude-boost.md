# `Claude Boost`

**The CPU helper. It stopped Windows slowing down the work Claude starts, then put everything back.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 16 November 2026 | An app in C#, about a dozen files | 13 by 20 November, then up to 1.6.1 | Wiped by the owner. Nothing does this job today |

## How it works

```text
 CLAUDE APP
     │  starts
     ▼
 ITS WORK: shells, git, python, tests, helpers
     │
     ▼
 BOOST looks for new work, 20 times a second
     │
     ├─► writes down the old setting first
     ├─► takes the work out of Windows efficiency mode
     ├─► leaves everything that is not Claude's work alone
     └─► PC struggling? eases off, and puts it all back
```

## The numbers

One fixed job, the middle of 5 runs for each, in random order, 20 November 2026:

| What the job was set to | PC idle | PC full, 16 busy threads |
|---|---:|---:|
| Efficiency mode **on**, which Windows does on battery, under load, or to a window behind another | 0.72 s | **2.39 s** |
| Left at the Windows default | 0.72 s | 0.96 s |
| Efficiency mode **off**, which is what Boost did | 0.71 s | **0.92 s** |
| Efficiency mode off, and raised one notch | 0.71 s | 0.85 s |
| Lowered one notch, which an early version did to busy jobs | 0.71 s | **108 s** |

So on a busy PC it saved a job from running 2.6 times slower. On an idle PC it made no difference.

## How it was tested

**1. One job in each CPU state, 20 November 2026**
- **Tested on:** a fixed job that works out SHA-256 sums
- **Against:** the same job at each setting, with the PC idle and with it full
- **Run by:** a script, no model. So no thinking time is in it
- **Judged by:** seconds to finish
- **Result:** the table above
- **Falls short:** one laptop, plugged in. It is not a whole Claude task
- **Verdict:** proven for local work on a busy PC
- **Source:** the speed review, 20 November 2026, version number 1632

**2. Raised one notch against eight busy programs, 17 November 2026**
- **Tested on:** a fixed counting job with one thread
- **Against:** the same job with Boost not applying, 6 pairs, in random order
- **Run by:** a script, no model
- **Judged by:** time to finish, and how much the other programs got done
- **Result:** 15.2 s without, 8.5 s with. The other programs did about 8% less, or about 3% less when the failed pair is left out
- **Falls short:** one of the 6 runs with Boost did not finish. It needs a full CPU to show
- **Verdict:** proven for that case
- **Source:** the status page, number 6595, and its test script, number 6578

**3. Real local jobs started by two apps, November 2026**
- **Tested on:** the same CPU jobs, started through Claude Code and through Codex
- **Against:** the same job with Boost off, 12 pairs in each app
- **Run by:** scripts, started from each app. The model is not recorded
- **Judged by:** which one of each pair finished sooner
- **Result:** with Boost on, sooner in 4 of 12 in Claude Code and 8 of 12 in Codex
- **Falls short:** how busy the PC was is not recorded, and that decides the answer
- **Verdict:** can't tell
- **Source:** the performance history page, number 1633

**4. Hundreds of workers at once, November 2026**
- **Tested on:** made-up page-reading jobs, in the runs called `full400` and `live400`
- **Against:** stretches of time with Boost off
- **Run by:** many workers. The model is not recorded
- **Judged by:** how fast the jobs moved along
- **Result:** about 2.4 times and 1.7 times as fast
- **Falls short:** the workers shared the same stretches of time, so the real range for the first is about 1.8 to 3.2. Later live tests on a fast PC did not show it again. Power plan and efficiency state were not written down
- **Verdict:** thin
- **Source:** the performance history page, number 1632

**5. Did it reach the work in time? 21 November 2026**
- **Tested on:** three minutes of Codex doing real work
- **Against:** nothing
- **Run by:** a watcher script that looked 10 times a second
- **Judged by:** how soon each new process was covered
- **Result:** 36 of 40 reached, half of them within 99 ms. 97.8% of Codex's CPU time ran with efficiency mode off
- **Falls short:** the PC was nearly idle, under 1 of 16 cores busy, so there was nothing to speed up
- **Verdict:** proven that it reaches the work
- **Source:** the speed review, number 1632

**6. "32 runs showed no speed-up"**
- **Tested on:** not recorded
- **Against:** not recorded
- **Run by:** not recorded
- **Judged by:** "no difference", and 0.63 s slower for local work under load
- **Result:** not one record gives the task, the model or how busy the PC was
- **Falls short:** Boost's own page said at the time: "No identical Claude or Codex task was ever timed from request to result with Boost on against off"
- **Verdict:** can't tell. This line was copied from page to page for weeks as if it settled the matter
- **Source:** repeated in later lessons and skill pages from 12 December 2026 on. The test itself has not been found

## Where it broke

Each thing that was tried, what it cost, and where it ended, from the speed review:

| What was tried | What happened | Ended |
|---|---|---|
| Workers set to **High** priority | Short calls 6 to 7 times slower, 12 times in an earlier run. The taskbar froze for 2 to 7 s | Taken out |
| Busy jobs **lowered** one notch | Claude's own jobs lost 46% when another program filled the PC, and 108 s against 0.9 s in the test above | Taken out |
| CPU cores **split into lanes** | Many workers ran 40% slower | Taken out |
| Raising shells and long jobs one notch | 18% gain for a long job and about 2 times for shells, only when another program fills the PC. Slower on a quiet one. Git Bash passed it on to everything it started | Left off |
| Work wrongly left out, 19 November | 20 of Claude's work processes lost their cover. All Codex's commands did too | Put back in 1.3 |
| Codex's helpers missed, 20 November | 45 of 94 processes covered | All 101 covered in 1.4 |
| Easing Windows Defender | No difference on mixed work. It left exclusions behind after crashes, 3 times | Taken out |
| Full check of every process | 8.9 ms, cut to 4.5 ms with 337 processes | Kept, in 1.6 |

- 2 December 2026: the owner asked for it to be purged after three runs that showed him nothing. How busy the PC was in them is not recorded.
- When it was wiped, the fast batcher inside it went too: [`worker.py`](worker.md), [`local_pool.py`](local_pool.md) and [`frontier_capacity.py`](frontier_capacity.md).

## Worth keeping

- **One thing did the work:** taking Claude's work out of efficiency mode. Everything else cost speed or trouble.
- **When it would pay:** many bare agents or tests at once, on battery, or with Claude's window behind another.
- **When it would not:** one chat on a quiet PC. There the time goes on the model and on waiting between calls, which is what [`batch.py`](../today/batch.md) fixes.

---

## The full record

Every file of it is in the owner's private copy, numbers 6529 to 6598, with the speed review at 1632 and the performance history at 1633. `python research/pipeline/find.py claude boost` finds every line about it in this repository.

### What else was measured beside it

| Change | Before | After |
|---|---|---|
| Eight commands that wait for each other, put in one call, Claude Code | 14.282 s and 15.515 s | 0.515 s and 0.484 s |
| 96 made-up pages, one pool of workers kept open | 0.821 s | 0.149 s |
| A long CPU-heavy job in Codex, a pool for each role against one shared | 10.123 s | 10.230 s, no gain |
| 16 CPU jobs, 4 workers against 8, Claude Code, 3 pairs | 2.006 s | 1.709 s |
| The same in Codex, 3 pairs | 2.014 s | 1.622 s |
| Four workers allowed 2 logical CPUs, then all 16 | | 45.6% less time in Claude Code, 43.5% in Codex |
| Windows on Balanced, then High performance, plugged in | | 5.1% less in Claude Code, 3.1% in Codex. Sooner in 9 of 12 pairs on each |

All on one laptop: an Intel i7-13620H with 16 logical processors. Scripts did the timing.

### Its checks

| Version | What passed |
|---|---|
| 0.1.0, 17 November | 36 live checks on stand-in programs |
| 0.1.1, 18 November | 57 built-in checks. The 36 live ones were not run again. Rebuilding its recovered source stopped on an error |
| 0.1.2 | 66 built-in checks and 41 live ones, including a crash and a failed write |
| 0.1.3 | 71 built-in checks and 41 live ones |
| 0.1.4 | 71 built-in checks, 41 live ones and both window checks |
| 1.5.1 | 103 built-in checks and 22 window checks |

These show that it ran and put settings back. They do not show that it helps.
