# Agent Workflows

**A lot of the time in agent work goes between the steps, not in the thinking. This cuts the time between the steps.**

Eight commands, one at a time: 14 seconds. The same eight in one call: **half a second**.

## Six skills, each for its moment

You do not have to call them. Each is named for a moment in a job, and Claude reaches for it when that moment comes.

| The moment | Skill | What happens | Cost |
|---|---|---|---|
| Two or more things to run or read | **one-call** | They go together. Always on, loaded or not | free |
| A job starts in a project | **warm-up** | The project is held in RAM and searched on the graphics card. Done by the time its page opens | free |
| Someone else has to do it or see it | **full-packet** | One file with everything in it | free |
| How does this hang together? | **tracers** | Cheap haikus find it and bring back the lines | under a cent each |
| A fix, and a command that proves it | **ladder** | Haiku tries, then sonnet, then opus | 1 to 20 cents |
| Too big for one chat | **swarm** | The whole crew, round after round | dollars, with a cap |

They hand over to each other. From one message, "get across this repo, fix the cache with the cheap agents, then make my mate one file", a new chat went warm-up, ladder, full-packet by itself.

The first three are the **Prefetch** plugin and never start a model. The last three are **Bare Agents**.

## The swarm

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

The work spreads wide. The judgement comes back in. The lane never goes cold.

## Does it work?

| | Before | After |
|---|---|---|
| Eight commands | 14.3 s, one by one | **0.52 s, in one call** |
| 30 GitHub reads | 15.9 s | **2.8 s** |
| Saying exactly what you want, 1,440 tries | 43% right | **83% right** |
| Finding 34 hidden facts in 366 reports | | **all 34, 17 s, US$1.20** |
| Opening 17,732 files | | **answers after 14 s, then 0.18 s a question** |
| Starting a worker | about 43,000 tokens | **about 650** |
| 8 bad changes that had passed their test | all 8 got through | **68 of 72 reviews caught them** |

[How each was tested, and where it stops](docs/proof.md). It is not always quicker: on a small job in a new chat, plain Claude is as quick.

[How it got here](docs/story.md): two months, 49 scripts, and what each one gained and lost.

## Install in Claude Code

```text
/plugin marketplace add Achillesfeel/Datasets-Frontier-Agent-Workflows
/plugin install datasets-frontier-prefetch@datasets-frontier-agent-workflows
/plugin install datasets-frontier-bare-agents@datasets-frontier-agent-workflows
```

Python 3.10 or later, and Git. Without the next line the lane searches by words. With it, by meaning too, on your graphics card. Once for each computer:

```sh
python plugins/prefetch/scripts/lane.py setup .
```

## Run it by hand

Each script explains itself with `--help`.

| | |
|---|---|
| `batch.py` | one-call: many commands in one call, side by side, in steps or in waves. |
| `gh.py` | one-call: many GitHub reads at once, or every open pull request in a table. |
| `prefetch.py` | warm-up: RAM, graphics card, first commands and the code nearest to the job, together. |
| `lane.py` | warm-up: a project held in memory. Ask in words, find exact text, read lines. |
| `files.py` | warm-up: what fills a folder, what is there twice, what is only here. |
| `db.py` | warm-up: search what was measured and learnt, and your own runs. |
| `pack.py` | full-packet: everything a job needs in one file, or whole folders in big packets. |
| `trace.py` | tracers: a cheap haiku for each question, from a crew that stands by. |
| `loop.py` | ladder and swarm: from the cheapest model up, or the whole crew round after round. |
| `send.py` | swarm: one question to many files, for sorting and counting. |
| `doers.py` | swarm: workers with tools, each in its own copy. |

```sh
python plugins/prefetch/scripts/db.py "warm lane"      # search all that was measured and learnt
```

[MIT licence](LICENSE)
