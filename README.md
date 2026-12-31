# Agent Workflows

**You say what you want once. A crew goes out, the good stuff comes back, and it goes round until it is right.**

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

```sh
python plugins/bare-agents/scripts/loop.py "what you want" --root PROJECT
```

Add `--read "*.md"` and haiku reads every line of those files first, in big packets, two readers on each. It can answer a question, write a plan, fix a fault or build something from nothing. Your project is never changed: the result lands in a folder of its own.

## Does it work?

| | Before | After |
|---|---|---|
| Saying exactly what you want, 1,440 tries | 43% right | **83% right** |
| Sharing a warm lane, 100 MB of game engine code | 403 MB read, 179 s | **59 MB read, 127 s** |
| Starting a worker | about 43,000 tokens | **about 650** |
| A loaded worker's first answer | 1.4 s | **0.5 to 1 s** |
| 8 bad changes that had passed their test | all 8 got through | **68 of 72 reviews caught them** |
| Reading 366 reports for 34 hidden facts, sonnet | 24,000 characters a worker: 33 found, US$1.31 | **60,000 a worker: all 34, 17 s, US$1.20** |
| 1,000 drafts at once, four models | | **112 s, US$2.37** |

[How each one was tested, and its limits](docs/proof.md)

## Six skills, each for its moment

You do not have to call them. Each is named for a moment in a job, and Claude reaches for it when that moment comes.

| The moment | Skill | What happens | Cost |
|---|---|---|---|
| Two or more things to run or read | **one-call** | They go together. Always on, loaded or not | free |
| A job starts in a project | **warm-up** | Read into RAM, search on the graphics card, git status, all there as the page opens | free |
| Someone else has to do it or see it | **full-packet** | One file with everything | free |
| You need to know how it hangs together | **tracers** | Cheap haikus find it and bring back the lines | under a cent each |
| A fix, and a command that proves it | **ladder** | Haiku tries, then sonnet, then opus | 1 to 20 cents |
| Too big for one chat | **swarm** | The whole picture above | dollars, with a cap |

They hand over to each other. From one message, "get across this repo, fix the cache with the cheap agents, then make my mate one file", a new chat went warm-up, ladder, full-packet by itself.

The first three are the **Prefetch** plugin and never start a model. The last three are **Bare Agents**.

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

[MIT licence](LICENSE)
