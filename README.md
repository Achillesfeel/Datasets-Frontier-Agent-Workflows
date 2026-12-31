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
python plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/loop.py "what you want" --root PROJECT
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

## Two ways to save, and both together

**Prefetch** is free and for anyone, at any stage. One command reads the project off the drive into RAM and holds it, puts search on the graphics card, runs your commands side by side, and hands back a full packet of what the job needs.

```sh
python plugins/prefetch/skills/datasets-frontier-prefetch/scripts/prefetch.py PROJECT "what the job is" --run "npm test"
```

**Bare Agents** are cheap workers for the small things. One call sends them to find it, read it, check it and bring it back.

```sh
python plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/trace.py PROJECT "where is the late fee worked out?" "is old_export still used?"
```

**Together** they do the huge runs, with `loop.py`: the picture above.

| Prefetch | |
|---|---|
| **`prefetch`** | Start here: all of the ones below at once |
| `batch` | Many commands in one go, instead of one model turn each |
| `lane` | Holds a project in memory: ask in plain words, find exact text, read lines |
| `pack` | One file with everything a job needs, or whole folders in big packets |
| `gh` | Many GitHub reads at once |
| `files` | What is in a folder, and what is there twice |
| `db` | Search what was measured and learnt, and your own runs |

| Bare Agents | |
|---|---|
| **`trace`** | Tracers: small questions answered in seconds, for about a cent |
| **`loop`** | A small fix that climbs from haiku to opus, or the whole crew |
| `send` | The first pass alone: one question to many files, for sorting and counting |
| `doers` | Workers with hands, each in its own copy |

## Install in Claude Code

```text
/plugin marketplace add Achillesfeel/Datasets-Frontier-Agent-Workflows
/plugin install datasets-frontier-prefetch@datasets-frontier-agent-workflows
/plugin install datasets-frontier-bare-agents@datasets-frontier-agent-workflows
```

Python 3.10 or later, and Git. Without the next line the lane searches by words. With it, by meaning too, on your graphics card. Once for each computer:

```sh
python plugins/prefetch/skills/datasets-frontier-prefetch/scripts/lane.py setup .
```

[MIT licence](LICENSE)
