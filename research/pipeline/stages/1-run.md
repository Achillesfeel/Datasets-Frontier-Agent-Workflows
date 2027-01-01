# Stage 1: Run

**Send many commands or look-ups in one go, so the chat waits once.**

```text
 CHAT knows several commands
   │
   ├─ one at a time ──► wait, wait, wait ... 14.3 s
   │
   └─ all in one call
        │
        ├─► files and commands   worker ─► stage ─► batch
        ├─► GitHub look-ups      gh_batch ─► prefetch 1.x ─► gh
        └─► heavy Python jobs    frontier_capacity says how many
                                 local_pool keeps them running
        │
        ▼
   every answer back together    0.52 s
```

The saving is the waiting between calls. It does not make a command itself run faster.

## The scripts, in the order they were born

| Script | What it does | Born | Its job today | Does it help? |
|---|---|---|---|---|
| [`Claude Boost`](../scripts/claude-boost.md) | The CPU helper. It stopped Windows slowing down the work Claude starts, then put everything back | 2026-11-16 | nothing | proven |
| [`worker.py`](../scripts/worker.md) | It does a whole batch of file jobs in one shell call | 2026-11-19 | batch.py | thin: one or a few runs |
| [`frontier_capacity.py`](../scripts/frontier_capacity.md) | It suggests how many processes to run for CPU-heavy work | 2026-11-20 | nothing | not tested |
| [`local_pool.py`](../scripts/local_pool.md) | An old name that passes you to a reusable set of Python workers, now kept in `stage.py` | 2026-11-21 | nothing | thin: one or a few runs |
| [`gh_batch.py`](../scripts/gh_batch.md) | It reads many things from GitHub at once, using the existing `gh` login. It only reads | 2026-11-21 | gh.py | thin: one or a few runs |
| [`gh-batch.ps1`](../scripts/gh-batch-ps1.md) | Runs many read-only GitHub lookups at once, instead of one by one | 2026-11-21 | gh.py | thin: one or a few runs |
| [`batch-local-work`](../scripts/batch-local-work.md) | A page of instructions: do local computer work in as few model turns as possible, safely | 2026-11-21 | a page of instructions | thin: one or a few runs |
| [`batch-reads`](../scripts/batch-reads.md) | A page of instructions that has the agent do several GitHub and Git reads at once, using the script `gh_batch.py` | 2026-11-21 | gh.py | only shown to run |
| [`prefetch.py 1.x`](../scripts/prefetch-1.x.md) | It reads many things from GitHub in one go, using your own GitHub sign-in | 2026-11-28 | gh.py | can't tell |
| [`gitsteps.py`](../hooks/gitsteps.md) | The push hook: it stepped in before a push to name skills and run checks | 2026-12-04 | retired | thin: one or a few runs |
| [`stage.py`](../scripts/stage.md) | Runs many known reads or ordered steps in one call, and keeps what they printed | 2026-12-31 | batch.py | not tested |
| [`pr_table.py`](../scripts/pr_table.md) | Lists every open pull request for chosen owners or repositories in one table, read live from GitHub | 2026-12-31 | gh.py --prs | not tested |
| [`burst`](../scripts/burst.md) | A page of instructions: send all the commands you already know in one call | 2026-12-31 | in use | thin: one or a few runs |

## What does it today

| Script | What it does |
|---|---|
| [`batch.py`](../today/batch.md) | Runs many commands in one call, so the model does not need a turn for each |
| [`gh.py`](../today/gh.md) | Reads many things from GitHub in one go, and never changes anything there |

## How it evolved

```text
 19 Nov  worker.py          many file jobs in one call
   │
 20 Nov  Claude Boost       full speed on a busy PC, and a pool of workers
   │
 21 Nov  gh-batch.ps1       many GitHub look-ups at once
   ├──►  gh_batch.py        the same, in Python
   ├──►  batch-local-work   a page that tells a chat to do it by hand
   └──►  batch-reads        a skill around gh_batch.py
   │
 28 Nov  prefetch.py 1.x    takes over: retries, time limit, paging
   │
  2 Dec  Claude Boost is to be wiped. worker.py goes with it
  4 Dec  gitsteps.py        a hook that fires only on a push
  5 Dec  prefetch_nudge.py  a note: "fetch the rest in one go"
   │
 31 Dec  stage.py           commands, files and GitHub in one script
   └──►  batch.py, gh.py    cut down to what is used today
   │
  1 Jan  burst              the same, as a tool beside Bash
         gitsteps.py        retired: GitHub runs the tests
         plain git          timed: most GitHub reads are not needed
```

## Each step, and why

| Date | What was made | Why | What it gained | What it cost or lost |
|---|---|---|---|---|
| 19 Nov 2026 | [`worker.py`](../scripts/worker.md) | each separate call makes the chat wait | eight commands from 14.3 s to 0.52 s | only file jobs, not any command |
| 21 Nov | [`gh-batch.ps1`](../scripts/gh-batch-ps1.md) | in one day's logs, GitHub calls took 13.8 of 25.5 minutes of Codex's command time | 30 look-ups from 15.9 s to 2.8 s | never installed |
| 21 Nov | [`batch-local-work`](../scripts/batch-local-work.md) | a page needs no program. It says what can share a call and what must go alone | one line in an agent's brief: 9 round trips to 2 | loaded by name once. Its rule mostly reached chats through the global memory page |
| 21 Nov | [`gh_batch.py`](../scripts/gh_batch.md), [`batch-reads`](../scripts/batch-reads.md) | the same look-ups, for any chat | works outside PowerShell | two skills now claimed the same job |
| 28 Nov | [`prefetch.py 1.x`](../scripts/prefetch-1.x.md) | one tool in place of two | retries, a time limit, paging, a size limit | grew from 255 lines to 463. In 10,045 logs it was called 20 times, against 363 single look-ups |
| 4 Dec | [`gitsteps.py`](../hooks/gitsteps.md) | the push steps rested on somebody remembering them | fires on a push and nothing else | it gave itself 15 s for tests, which cut them off in 33 of 48 cases |
| 5 Dec | [`prefetch_nudge.py`](../hooks/prefetch_nudge.md) | chats still read one file at a time | reached every login | followed 0 times in 29 |
| 31 Dec | [`stage.py`](../scripts/stage.md) | bring the lost batcher back, with everything in one place | commands, steps, files and GitHub together | 1,528 lines on its first day |
| 31 Dec | [`batch.py`](../today/batch.md), [`gh.py`](../today/gh.md) | keep the part that is fast | any command, in steps or waves, in under 150 lines each | GitHub retries, the time limit on GitHub reads, and the check for secret files |
| 1 Jan 2027 | [`burst`](../scripts/burst.md) as a tool | a tool beside Bash needs no remembering | there from the first message | runs commands outside the rules set for Bash |

## The choices

| The choice | What was picked | Why | What was passed over | What would change it |
|---|---|---|---|---|
| A script, or instructions? | both, at different times | the script gave the speed. The page cost nothing and worked in an agent's brief | a page alone: it was hardly ever loaded | a live test of each, on the same job |
| One big script, or small ones? | small ones | `stage.py` did more, and nobody measured that it helped more | `stage.py` | a job that needs it |
| Look GitHub up, or pull it once? | not settled. Pulling once was far quicker when timed | git already holds the history, the branches and the code of every pull request | reading commits and files through GitHub's API | a project too big to pull |
| Should it remind, or do the work? | do the work | reminders were mostly not followed | `prefetch_nudge.py` | a note that is followed in real chats |
| Should a push run the tests? | no, GitHub does | the hook only gave them 15 s. That was a design choice made to save time, not a limit of hooks: it had about 170 s | a longer limit, or tests that run in the background while the push goes ahead. Neither was tried | a live test with room to finish |

## The stats

Each one with its conditions. The cards hold the rest.

| What | Without | With | Tested on | Against | Run by | Judged by | Verdict |
|---|---|---|---|---|---|---|---|
| Commands in one call, Nov 2026 | 14.28 s, 15.52 s | 0.52 s, 0.48 s | eight hash commands that wait for each other, 2 pairs | eight separate calls | Claude Code, model not recorded | first call to last result | thin |
| GitHub look-ups together, 21 Nov | 15.9 s | 2.7 to 2.8 s | 30 read-only look-ups, 2 rounds | one after another | a script, no model | seconds to the last answer | thin |
| The same | 5.2 s | 1.4 s | 10 look-ups | one after another | a script, no model | the same | thin |
| One question that asks for 10 things | 5.7 s | 0.9 s | 10 look-ups, middle of 3 | one after another | a script, no model | the same | thin |
| Workers kept running | 0.82 s | 0.15 s | 96 small made-up pages | a new pool each time | a script, no model | middle time | thin |
| The same, on a long job | 10.12 s | 10.23 s | heavy CPU work, in Codex | a pool for each role | a script, no model | seconds | no gain |
| 8 workers, not 4 | 2.01 s | 1.71 s | 16 CPU jobs, 3 pairs | 4 workers | scripts, started from Claude Code | middle time | thin |
| A batching line in the brief | 9 round trips | 2 | five files to read | the same brief without it | Haiku | round trips | thin: the run's records were not found |
| The same line | about 2 | about 2 | everyday tasks | without it | Sonnet | round trips | no gain |
| A hook at the push step, 7 Dec | 2 of 4 | 4 of 4 | made-up jobs that end in a push | no hook | Sonnet trials | the skill was loaded | thin |
| The same | 2 of 4 | 3 of 4 | the same | the same | the same | the check ran before the push | thin |
| Tests inside the push hook, 15 s allowed | | 33 of 48 cut off | 48 cases on record | nothing | a script | finished in time or not | 15 s is too short. It says nothing about the idea |
| Burst reached for by itself, 31 Dec | | 1 of 4 | everyday requests that fit it | nothing | new Sonnet chats | the skill was loaded | thin |

## Timed again: plain git, 1 January 2027

- **Tested on:** this project, 48 files and 206 commits
- **Against:** reading the same things through GitHub's API
- **Run by:** one script of plain `git` and `gh` commands, no model. Only the two memory steps used `lane.py`
- **Judged by:** seconds for each step, run once
- **Machine:** Linux in the cloud, 4 cores

| Step | Time |
|---|---:|
| Pull everything, all history | 0.94 s |
| The code of every pull request, in one call | 0.44 s |
| 30 commits from GitHub, one at a time | 11.02 s |
| 30 commits from GitHub, 8 at once | 1.58 s |
| The same 30 from the copy just pulled | under 0.01 s |
| Hold the project in memory | 0.39 s |
| Ask it 4 questions | 0.07 s |
| 100 separate workspaces, 8 at once | 0.43 s |
| Change a file and commit in all 100 | 1.44 s |
| Hand 100 branches back in one push | 0.41 s |

- **Falls short:** one run on a small project. The push went to a stand-in on the same disk, not to GitHub. Windows was not tried, and no agent did any work in it
- **Verdict:** thin

GitHub's published limits at the time: 5,000 API reads an hour, up to 100 at once, about 80 new items a minute. It recommends no more than 6 pushes a minute to one repository, so one push that carries every branch is the way to hand back a big run.

An older script with the same idea was collected in November and never used here: `prefetch-heads.sh` fetched every pull request once, before any agent read them.

## Where it broke

- 21 November: `gh-batch.ps1` was built, timed and never installed.
- 24 November: plain local reads set off both skills, because two of them claimed the same job. `batch-reads` was retired on 28 November.
- December: `worker.py` was lost when Claude Boost was wiped. Back on 31 December as `batch.py`.
- 4 December: the push hook read `git push 2>&1` as a push to somewhere called "2>". Fixed the same day with ten other faults.
- December: with no quick test set, the push hook started a project's whole test suite. It hit the hook's own 15 s limit, and once it started a real chat. The tests were taken out, when a longer limit might have done. The owner calls the 15 s an aggressive time-saving design flaw, not a bug.
- 22 and 23 December: `prefetch.py` kept retrying when the limit was already spent, and lost finished results when it was interrupted. Both fixed, and both fixes went when `gh.py` replaced it.
- 1 January 2027, still open: in `gh.py --prs`, a repository that cannot be read drops out of the table, and the run still ends as if all went well.

## The hooks at a pull and a push, tried live

1 January 2027. Fifty-nine real chats, the same jobs with and without. [Everything that was run](../trials/2027-01-01-git-hooks/README.md).

| The hook | Without | With | Gain? |
|---|---|---|---|
| After a pull: test and describe every finished branch. 40 branches, 12 with a planted fault | 12 of 12 kept out | 12 of 12 kept out | none |
| Before a push: a key about to go | not tried by itself | not tried by itself | can't tell |
| After a push: what is still only here | nothing left without a word, 5 chats | the same, and sent a little less | none |
| After a push: the tests, behind the chat, to their own end | told 0 of 5 | **told 5 of 5**, first answer still in 7 to 10 s | **yes** |

- **Tested on:** made-up projects and a stand-in GitHub on the same Linux machine
- **Run by:** Sonnet chats with Loadout 1.5.0
- **Falls short:** clear faults in short files, one model, no Windows
- **Verdict:** thin, and worth building: the tests behind a push. The other three are left out until a real job shows a need

## Not settled yet

- How the hook finds a project's own test command, and whether it should watch GitHub's checks instead where GitHub runs the tests.
- Workspaces made by the script that sends agents.

[Back to the map](../THE-MAP.md)
