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

## The nine scripts

| | |
|---|---|
| **`batch`** | Many commands in one go, instead of one model turn each |
| **`lane`** | Holds a project warm: indexed once, searched by words and meaning |
| **`pack`** | One file with everything a job needs |
| `gh` | Many GitHub reads at once |
| `files` | What is in a folder, and what is there twice |
| `db` | Search what was measured and learnt, and your own runs |
| **`loop`** | The whole picture above |
| `send` | The first pass alone: one question to many files, for sorting and counting |
| `doers` | Workers with hands, each in its own copy |

The first six are the **Prefetch** plugin and never start a model. The last three are **Bare Agents**.

## Install in Claude Code

```text
/plugin marketplace add Achillesfeel/Datasets-Frontier-Agent-Workflows
/plugin install datasets-frontier-prefetch@datasets-frontier-agent-workflows
/plugin install datasets-frontier-bare-agents@datasets-frontier-agent-workflows
```

Python 3.10 or later, and Git. Meaning search also wants `pip install onnxruntime tokenizers numpy` and a small model such as `bge-small-en-v1.5` (its `model.onnx` and `tokenizer.json`) in `~/.cache/prefetch/bge-small-en-v1.5`. Without it the lane searches by words.

[MIT licence](LICENSE)
