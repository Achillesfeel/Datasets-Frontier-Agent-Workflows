# Frontier Loadout

**Cheap models get real work right when the ask is exact and something checks the answer. Frontier Loadout does the rest: it packs what they need, sends them out, and brings one finished thing back to your chat.**

It is one plugin for Claude Code. It starts with every chat and puts five tools beside Bash, with nine skills behind them for the bigger jobs. A **bare worker** is a fresh model run that gets one job and one file with everything the job needs, and then it is gone. Only the answer comes back to your chat. A **skilled worker** gets tools in an assigned work folder, with a skill supplied when the job needs one.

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

For a quick answer with the relevant file already in view, a direct read can be quicker. Search helps when the location is unclear. A worker is useful when it can finish a piece from a packet or take on an independent line of enquiry.

Most of these are one or two runs. The [evidence](research/EVIDENCE.md) says which.

## Claude Code helper and hooks

The session hook starts warming the project. The message hook can add nearby code when it finds a match. After a push, a third one runs the project's tests behind the chat and speaks only if they fail. The helper adds these tools beside Bash:

| Tool | What it does | Cost |
|---|---|---|
| `burst` | Many commands and files in one call | free |
| `find` | Code by what it does, with its callers, tests and docs | free |
| `ask` | Workers trace questions in the project or read a set of matching files | under a cent a trace question in the recorded trials |
| `write` | Tests, a page or a note, from a full packet | a few cents |
| `fix` | A fix that a command can prove, from the cheapest model up | 20 to 45 cents |

The paid ones stop at US$2 for each chat, or at `FRONTIER_CAP_USD`. The project is read and kept on your computer, under `~/.frontier`. Only what `ask`, `write` and `fix` need goes to the models.

After a push the tests run to their own end, on a clean copy of what was pushed, so nothing waits and you can go on working. Where GitHub tests the push, the hook watches GitHub's result and runs nothing here. `scripts/pushed.py PROJECT` says what it would do in a project. `--use "COMMAND"` sets another test command, and `--use ""` sets none.

To switch the three hooks off, run `scripts/hook.py off`. To switch off the tools as well, turn the plugin off.

## Pick the next step

Use the words that describe what you want back. These are examples for the chat to understand. The direct script is also available when you already know which part you need.

| Say it like this | Skill or direct script | What comes back |
|---|---|---|
| **“Run those checks together.”** | `burst` · `batch.py` | Command results and named file reads, together. Use `gh.py` for a batch of GitHub lookups. |
| **“Get across this checkout.”** | `preload` · `prefetch.py` | Project status, index progress and optional searches, reads or commands. |
| **“Where is the fee set?”** | `lane.py` · `find` tool | Matching paths and lines. A known path and range can go straight to an exact read. |
| **“Did the index see this file?”** | `lane.py coverage` | The named file's search coverage. Read an excluded file by path when the job needs its contents. |
| **“Pack this for the next chat.”** | `payload` · `pack.py` | An exact selection or a packet with related code, callers and tests. |
| **“Who calls it, and what breaks if it changes?”** | `bare-worker-ask` · `trace.py` | Short answers with source lines for separate questions that need tracing. |
| **“Draft a test for this function.”** | `bare-worker` · `send.py` | A draft from the supplied packet, ready for review and a run. |
| **“Make this failing check pass.”** | `bare-worker-fix` · `loop.py` | A candidate patch checked in a copy, with the result to review. |
| **“Read this pile and pull the findings together.”** | `bare-worker-swarm` · `loop.py` | A combined answer when separate reads need synthesis. `send.py --read` can return the readings by file. |
| **“Build and check these pieces as one thing.”** | `bare-worker-build` · `build.py` | A plan, staged files, checks and a combined result for review. |
| **“Try these alternatives in separate folders.”** | `skilled-worker` · `doers.py` | Changes and a return from each assigned folder, with a skill if the job needs one. |
| **“What handles this, and what showed a gain?”** | `db.py --script NAME` | The current route, a working example and linked evidence. A previous skill name can find its current route. |

Choose the next part from the result and what is still missing. A quick read can finish a job. A large job can start with a small check that proves the connection before more work fans out. If a search misses an input the job needs, read it directly or record the gap. [How the scripts take inputs and hand back results](docs/ARCHITECTURE.md) · [Codex routes](docs/codex-entry-points.md) · [Three local comparisons](research/EVIDENCE.md#local-script-and-handoff-checks)

## Install

### Claude Code

```text
/plugin marketplace add Achillesfeel/Frontier-Loadout
/plugin install frontier-loadout@frontier-loadout
```

It needs Claude Code, Python 3.10 or later, and Git. Where Python is only called `python3`, set `FRONTIER_PYTHON=python3` for the helper. The bare workers run on your own Claude sign-in or key, and they are sent parts of your project. Every paid script has a cap, `--cap-usd`: US$1 for questions, 5 for most, 10 for agents with tools, 25 for the builder. It stops new agents, and answers already on their way can take it a little over.

To search by meaning as well as by words, clone the repository and run this in it, once on each computer:

```sh
python plugins/frontier-loadout/scripts/lane.py setup .
```

### Codex checkout

Open the Loadout checkout in Codex. The project skills cover checkout status, source and file selection, evidence lookup, and worker handoffs. Start with the result you need. A named source read or status check may finish the job. [Codex entry points](docs/codex-entry-points.md)

## Add the shortcuts to a project

For projects that use the Loadout, this gives a chat the names to reach for:

```md
Use Frontier Loadout when a batch, project search, handoff packet or worker would help finish the job. For a known file or one simple question, a direct read may be enough.
The skills: `frontier-loadout:burst`, `frontier-loadout:preload`, `frontier-loadout:payload`, `frontier-loadout:bare-worker`, `frontier-loadout:bare-worker-ask`, `frontier-loadout:bare-worker-fix`, `frontier-loadout:bare-worker-swarm`, `frontier-loadout:bare-worker-build`, `frontier-loadout:skilled-worker`.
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
