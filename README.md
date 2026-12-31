# Frontier Loadout

**Load up for the job, then go. From one tiny job to a whole thing.**

**A lot of the time in agent work goes between the steps, not in the thinking. This cuts the time between the steps.**

Eight commands, one at a time: 14 seconds. The same eight in one call: **half a second**.

## One plugin, eight skills, each for its moment

You do not have to call them. Each is named for a moment in a job, and Claude reaches for it when that moment comes.

| The moment | Skill | What happens | Cost |
|---|---|---|---|
| Two or more things to run or read | **burst** | They go together. It works whether or not the skill is loaded | free |
| A job starts in a project | **preload** | The project is held in RAM, and searched on the graphics card once that is set up. A small project is ready by the time the page opens | free |
| Someone else has to do it or see it | **payload** | One file with everything in it | free |
| A small thing to write: tests, a page, a note | **one-shot** | It packs the place and gives it to one bare agent | a few cents |
| How does this hang together? | **tracers** | Cheap haikus find it and bring back the lines | under a cent each |
| A fix, and a command that proves it | **escalate** | Haiku tries, then sonnet, then opus | 20 to 45 cents. Up to US$5 when none of them passes |
| Too big for one chat | **pipeline** | The whole crew, round after round | dollars, with a cap |
| A whole thing, made and tested | **builder** | Ten steps: read, plan, doubt, build, attack, patch, verify, wire in, hand over, sum up | dollars, with a cap |

They hand over to each other. From one message, "get across this repo, fix the cache with the cheap agents, then make my mate one file", a new chat went preload, escalate, payload by itself.

The first three start no model and cost nothing.

Two kinds of help, two words. A **bare agent** is what the loadout sends: it starts almost empty, does one job from a full packet, and is gone. A **subagent** is an ordinary chat with its tools, skills and memory, and it costs more.

## What to send, by size

How much there is to read decides it, not how small the job is. **preload** measures the project and says which row you are on.

| The job | Fire, in this order | Bare agents | What was measured |
|---|---|---|---|
| One to three questions, small project | `batch.py` | none | looking yourself 31 to 34 s, with help 39 to 64 s |
| A small thing to write, or several | `send.py --about` (it runs `pack.py`) | 1 bare sonnet each | 14 s and US$0.055, against 37 s and US$0.16 for a chat |
| A fix, with a check that fails now | `loop.py --check` | haiku, then sonnet, then opus | 39 to 75 s, against 86 to 121 s, for the same money |
| Questions about a big project | `prefetch.py`, `trace.py` | 1 haiku each | ten for US$0.023, against US$0.23 to 0.36 |
| Read it all, find facts | `pack.py --fill 60000`, `send.py --model sonnet` | about 12 | all 34 of 34 in 17 s, US$1.20 |
| Read it all, then make something of it | `loop.py --read` | haiku, sonnet, opus, fable | 34 of 34, 135 s, US$4.46 |
| Several pieces, one thing | `build.py` | a crew for each piece | nothing to compare it with yet |

**The sweet spot:** 24,000 characters in a packet to find a place, 60,000 to read for facts. Three to ten bare agents with tools at a time. Above 20, one reply in 40 went missing. "Big" is a line drawn at 1,000 files: 295 and 17,747 were measured, and nothing between.

**What beats all of it is the ask.** A brief the person had corrected got 42 of 48 right. One nobody read got 13.

## The pipeline

The **pipeline** skill runs this once. **builder** runs it for every piece.

```text
                    YOU
              what you asked for
                     │
                     ▼
   ┌───────────►  CONDUCTOR   pictures the finished thing, sends the next batch
   │                 │
   │                 ▼
   │             WARM LANE  ◄── the project, held in memory. Every level can go back in
   │                 │
   │              HAIKU      many. Look, read, follow
   │              SONNET     fewer. Check, correct, join
   │              OPUS       a few. Each brings the whole finished thing
   │              FABLE      one. Passes it, or sends it back
   │                 │
   │             ADVERSARY   knows only what you first asked for
   │                 │
   └───── a small result, and what is still open
```

The work spreads wide. The judgement comes back in. The lane stays warm.

## What the builder proves, and what is left

The builder's ten steps make the thing and test it. They end with files in a folder and a line that puts them into the project. Nothing is merged, installed or in use yet, so say the furthest point you can prove: merged is not installed, installed is not loaded, and loaded is not working.

## Does it work?

| | Before | After |
|---|---|---|
| Writing the missing tests for two functions | 37 s, US$0.16, one chat | **14 s, US$0.055, one bare agent each** |
| Eight commands | 14.3 s, one by one | **0.52 s, in one call** |
| 30 GitHub reads | 15.9 s | **2.8 s** |
| Saying exactly what you want, 1,440 tries | 43% right | **83% right** |
| Finding 34 hidden facts in 366 reports | 28 and 33 found, one chat | **all 34, 17 s, US$1.20, one wave of sonnets** |
| Opening 17,732 files | | **answers after 14 s, then 0.18 s a question** |
| Starting one | about 43,000 tokens, a subagent | **about 650, a bare agent** |
| 8 bad changes that had passed their test | all 8 got through | **68 of 72 reviews caught them** |

[How each was tested, and where it stops](docs/proof.md). It is not quicker at everything: on one to three quick questions in a small project, plain Claude is quicker.

[How it got here](docs/story.md): two months, 49 scripts, and what each one gained and lost.

## Install in Claude Code

```text
/plugin marketplace add Achillesfeel/Datasets-Frontier-Agent-Workflows
/plugin install frontier-loadout@datasets-frontier-agent-workflows
```

Python 3.10 or later, and Git. Without the next line the lane searches by words. With it, by meaning too, on your graphics card. Once for each computer:

```sh
python plugins/frontier-loadout/scripts/lane.py setup .
```

## Make every chat use it

Each skill says when to load it, in its own description. Put this in your `CLAUDE.md` so a chat reaches for them first:

```md
Reach for the Frontier Loadout first. For most jobs it is cheaper and faster than a chat doing the same work itself. Each skill says when to load it, so go by its own description.
The skills: `frontier-loadout:burst`, `frontier-loadout:preload`, `frontier-loadout:payload`, `frontier-loadout:one-shot`, `frontier-loadout:tracers`, `frontier-loadout:escalate`, `frontier-loadout:pipeline`, `frontier-loadout:builder`.
If the loadout is not installed, say so.
```

One run, 1 January 2027, with these words inside a longer memory page: 23 of the 26 jobs that call for the loadout used it, and quick questions were answered directly. The other 3 were lists of commands, run with plain shell calls.

## Run it by hand

Each script explains itself with `--help`.

| | |
|---|---|
| `batch.py` | burst: many commands in one call, side by side, in steps or in waves. |
| `gh.py` | burst: many GitHub reads at once, or every open pull request in a table. |
| `prefetch.py` | preload: RAM, graphics card, first commands and the code nearest to the job, together. |
| `lane.py` | preload: a project held in memory. Ask in words, find exact text, read lines. |
| `files.py` | preload: what fills a folder, what is there twice, what is only here. |
| `db.py` | preload: search what was measured and learnt, and your own runs. |
| `pack.py` | payload: everything a job needs in one file, or whole folders in big packets. |
| `trace.py` | tracers: a cheap haiku for each question, from a crew that stands by. |
| `loop.py` | escalate and pipeline: from the cheapest model up, or the whole crew round after round. |
| `send.py` | one-shot: packs a place and gives it to one bare agent. Also one question to many files. |
| `doers.py` | pipeline: bare agents with tools, each in its own copy. |
| `build.py` | builder: a whole job in ten steps, one crew for each piece. |

```sh
python plugins/frontier-loadout/scripts/db.py "warm lane"      # search all that was measured and learnt
```

[MIT licence](LICENSE)
