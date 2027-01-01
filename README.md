# Frontier Loadout

**Cheap models get real work right when the ask is exact and something checks the answer. Frontier Loadout does the rest: it packs what they need, sends them out, and brings one finished thing back to your chat.**

It is one plugin for Claude Code. It starts with every chat and puts five tools beside Bash, with nine skills behind them for the bigger jobs. The work goes to **bare workers**. Each is a fresh model run that gets one job and one file with everything the job needs, and then it is gone. Only the answer comes back to your chat.

## What the evidence says

These three made the biggest difference in our tests. None of them is a bigger model or more agents.

| | Without | With |
|---|---|---|
| **An exact ask**, 1,440 tries | 43% right | **83% right** |
| **A brief you have corrected, a check, and the cheapest model first** | 14 of 48 right, 30 wrong, when nobody read the brief | **47 of 48 right, none wrong**, about 12 US cents each |
| **Everything in one call**: eight commands | 14.3 s, one at a time | **0.52 s** |

And what did not help: giving Haiku a skill for plain repairs, telling a reviewer to be harsh, and longer review recipes, which cost up to ten times more. [All 50 findings, with their limits](research/EVIDENCE.md).

## When to use it

| The job | What was measured |
|---|---|
| Something small to write: tests, a page, a note | 14 s and US$0.055, against 37 s and US$0.16 for a chat |
| Ten questions about a big project | US$0.023, against US$0.23 to 0.36 |
| Hundreds of files to read | all 34 hidden facts in 366 reports, 17 s, US$1.20 |
| A fix, with a command that proves it | 39 to 75 s, against 86 to 121 s for a chat, for about the same money |

**When not to.** One to three quick questions in a small project: plain Claude is quicker. And more agents do not make up for a vague ask.

Most of these are one or two runs. The [evidence](research/EVIDENCE.md) says which.

## It is always on

Open a project and it is held in memory. Send a message, and the code it is about is already there. Then the chat has these beside Bash:

| Tool | What it does | Cost |
|---|---|---|
| `burst` | Many commands and files in one call | free |
| `find` | Code by what it does, with its callers, tests and docs | free |
| `ask` | A cheap agent on each question, or on every line of a pile of files | under a cent a question |
| `write` | Tests, a page or a note, from a full packet | a few cents |
| `fix` | A fix that a command can prove, from the cheapest model up | 20 to 45 cents |

The paid ones stop at US$2 for each chat, or at `FRONTIER_CAP_USD`. The project is read and kept on your computer, under `~/.frontier`. Only what `ask`, `write` and `fix` need goes to the models.

To switch the two hooks off, run `scripts/hook.py off`. To switch off the tools as well, turn the plugin off.

## The nine skills

You do not have to call them. Each says when to load it, and Claude can load it by itself.

| The moment | Skill | What happens | Cost |
|---|---|---|---|
| Two or more things to run or read | **burst** | They go together, in one call | free |
| A job starts in a project | **preload** | The project is held in memory and searched, on your graphics card once that is set up | free |
| Someone else has to do it or see it | **payload** | One file with everything in it | free |
| A small thing to write | **bare-worker** | One bare worker writes it from a full packet | a few cents |
| How does this hang together? | **bare-worker-ask** | A cheap Haiku for each question brings back the lines | under a cent each |
| A fix, and a command that proves it | **bare-worker-fix** | Haiku tries, then Sonnet, then Opus | 20 to 45 cents. Up to US$5 when none of them passes |
| Too big for one chat | **bare-worker-swarm** | Haiku, Sonnet, Opus and Fable go round until a judge passes it or the cap is reached | dollars |
| A whole thing, made and tested | **bare-worker-build** | Planned, built, attacked and joined in ten steps. It stops before the merge | dollars |
| Work that needs hands: run, edit, try again | **skilled-worker** | A worker with tools in its own copy, and a skill if you give it one | up to US$2 each |

The first three run no Claude model of their own.

## Install

```text
/plugin marketplace add Achillesfeel/Frontier-Loadout
/plugin install frontier-loadout@frontier-loadout
```

It needs Claude Code, Python 3.10 or later, and Git. Where Python is only called `python3`, set `FRONTIER_PYTHON=python3` for the helper. The bare workers run on your own Claude sign-in or key, and they are sent parts of your project. Every paid script has a cap, `--cap-usd`: US$1 for questions, 5 for most, 10 for agents with tools, 25 for the builder. It stops new agents, and answers already on their way can take it a little over.

To search by meaning as well as by words, clone the repository and run this in it, once on each computer:

```sh
python plugins/frontier-loadout/scripts/lane.py setup .
```

## Make every chat reach for the skills too

The tools and hooks need nothing from you. For the skills, put this in your `CLAUDE.md`:

```md
Reach for the Frontier Loadout first. For many jobs it is cheaper and faster than a chat doing the same work itself. Each skill says when to load it, so go by its own description.
The skills: `frontier-loadout:burst`, `frontier-loadout:preload`, `frontier-loadout:payload`, `frontier-loadout:bare-worker`, `frontier-loadout:bare-worker-ask`, `frontier-loadout:bare-worker-fix`, `frontier-loadout:bare-worker-swarm`, `frontier-loadout:bare-worker-build`, `frontier-loadout:skilled-worker`.
If the loadout is not installed, say so.
```

## Where to go

| For | Open |
|---|---|
| What works, what is half done | [STATUS.md](STATUS.md) |
| The evidence | [research/EVIDENCE.md](research/EVIDENCE.md) |
| The parts and how they join | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| Why it is built this way | [docs/BEST-CHOICES.md](docs/BEST-CHOICES.md) |
| What is only guessed | [docs/GUESSES.md](docs/GUESSES.md) |
| It broke, or you want to run a script by hand | [docs/RUNBOOK.md](docs/RUNBOOK.md) |
| Known gaps nobody has needed yet | [EXTRAS.md](EXTRAS.md) |
| How it got here, and what came from where | [research/HISTORY.md](research/HISTORY.md) |
| What changed | [CHANGELOG.md](CHANGELOG.md) |

[MIT licence](LICENSE)
