![Datasets Frontier Agent Workflows. Prefetch gathers source evidence, Bare Agents distributes it to workers and a check brings the results together.](docs/assets/agent-workflows.png)

# Prefetch and Bare Agents

**Say what you want in plain words. Get one checked answer, or one tested patch.**

```sh
python plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/frontier.py do "The archive list skips the first ten records and the last page is missing" --root PROJECT --fix --check "python check.py"
```

A real run of that line, on 31 December 2026. No file was named.

```text
[   0s US$0.00] round 1: 2 reader(s), 7 KB of evidence
[  15s US$0.04]   11 real line(s) so far, 0 quote(s) dropped, 5 thing(s) still needed
[  42s US$0.30]   25 real line(s) so far, 0 quote(s) dropped, 12 thing(s) still needed
[  54s US$0.38] 14 of 14 line(s) named in the answer exist
[  54s US$0.38] try 1: sonnet is making the change in a copy
[  64s US$0.40]   the check passes
[  64s US$0.40]   opus is judging the change
## The change: ready
US$0.43 reported, 71 seconds.
```

## Does it work on code it has not seen?

On 31 December 2026 three published Python libraries were each given one bug and had their tests taken away. The system got only the complaint. It was graded afterwards by checks it never saw.

| The complaint, as typed | Before | After | Cost | Time |
|---|---|---|---|---|
| "my cache starts throwing things away when its nowhere near full, seems to happen after i replace stuff with smaller stuff" (`cachetools`) | 16 tests failed | 215 of 215 pass | US$0.26 | 73 s |
| "when i hide days from the long time text the hours come out way too small, 2 days 3 hours should be 51 hours" (`humanize`) | 7 hours 48 minutes | 51 hours, 311 of 311 pass | US$0.34 | 69 s |
| "after i add heaps of numbers to the sorted list, it says a number isnt in there when i can see it is, and removing it blows up" (`sortedcontainers`) | 8,615 faults in a random test | 0 faults | US$0.44 | 88 s |

Each fix was one line, at the cause. Three is a small sample, and a model may have met these well-known libraries in training.

## Fire waves

```sh
python plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/frontier.py fire "Find real bugs. Say the input, what goes wrong and the fix." --root PROJECT --loop 0
```

Loaded workers stay up and take job after job. 30 haikus draft, 8 sonnets and 3 opuses refine, 1 fable picks, and about 10 outputs come back in 6 to 25 seconds, while you fire the next one. `watch` shows speed, money and the machine. [How it works, and what it measured](plugins/bare-agents/skills/datasets-frontier-bare-agents/references/engine.md)

## What happens in `do`

| Step | Who | What you can trust |
|---|---|---|
| 1. Find and pack the code | Prefetch, no model | Real lines with their numbers |
| 2. Read it, and ask for what is missing | Cheap readers, side by side | Every quoted line is looked up. One that is not there is dropped |
| 3. Write one answer | One strong model | Every line number in it is looked up again |
| 4. With `--fix`: make the change in a copy | An agent with tools | Your command has to pass |
| 5. Judge the change | A strong model that did not make it | It has to say GOOD |

You get `ANSWER.md`, `CHANGE.patch` and `REVIEW.md`. Your project is not touched until you apply the patch. It stops before it would spend more than `--cap-usd` (5 US dollars unless you say otherwise).

## Everything else it can do

The same command reaches every tool in both plugins. `frontier.py list` prints them all.

| You want to | Verb |
|---|---|
| Run a list of commands once, ahead of time, and keep what they printed | `stage` |
| Find the code behind a bug report that names no file | `find` |
| Pack a place in the code with its callers, tests and history | `packet` |
| Cut a whole project so every line gets read | `chunks`, `documents` |
| Keep a big project searchable in memory | `lane`, `ask` |
| Send many readers at once | `read` |
| Send agents with tools, one folder each | `work` |
| Run four tiers of models over one job | `chain` |
| Put reviewed files in place, only if nothing changed since | `apply` |
| See what past runs cost, and what the next might | `playbook`, `spend` |

## Install in Claude Code

```text
/plugin marketplace add Achillesfeel/Datasets-Frontier-Agent-Workflows
/plugin install datasets-frontier-prefetch@datasets-frontier-agent-workflows
/plugin install datasets-frontier-bare-agents@datasets-frontier-agent-workflows
```

Then just ask Claude to use Bare Agents for the job. Prefetch also works alone, and never starts a model. To try the parts without spending anything, run `python -I -B demo.py ../frontier-demo`.

## Test results

Eight faulty patches passed a basic test. Three models reviewed each patch three times. Of the 72 replies, 68 rejected the faulty patch and four were invalid. The same reviewers accepted the eight correct patches in all 72 assessments. [Run the paired examples locally](plugins/bare-agents/benchmarks/README.md#check-it-yourself).

In a separate Python retrieval experiment, readers traced a sound through a game engine. One reader explained why the mixer might receive silence and cited a real callback. That callback belonged to a different playback path.

![Warm readers saved time on three tasks, with lower total scores from both reviewers. The separate index build cost 382 seconds.](docs/assets/reader-results.svg)

Six readers tackled three tasks on 100 MB of code. For each task, one reader used a shared Prefetch index and one built a fresh index. The times added up to 126.6 seconds with the shared index and 179.3 seconds with fresh indexes. The playback task accounted for 35.6 of the 52.7 seconds saved.

The shared index took 382.4 seconds to build and 2.8 seconds to open. With setup included, the fresh readers finished first. Both blind reviewers also scored their answers higher overall. Each pair ran once. This was a Python retrieval study outside Claude Code. The Bare Agents launcher and plugin installation were outside its scope. [Full timings and grades](docs/evidence.md)

| Study | Result |
|---|---|
| [12 GB on one laptop](docs/evidence.md#what-fit-on-one-laptop) | Measured once. Prefetch indexed 162,591 text files in 32 minutes. The saved index opened in eight seconds. |
| [54 workers](plugins/bare-agents/skills/datasets-frontier-bare-agents/references/chains.md) | One run. All 54 replied. Of 60 edits selected, 52 still matched the source. |
| [1,440 repair attempts](docs/evidence.md#what-helped-the-workers) | Workers passed 595 of 720 attempts with precise requests and 312 of 720 with vague ones. Precise requests did better on 11 of 12 jobs. |

## Install in Claude Code

Add the marketplace once. Use the install line for either plugin or both.

```text
/plugin marketplace add Achillesfeel/Datasets-Frontier-Agent-Workflows
/plugin install datasets-frontier-prefetch@datasets-frontier-agent-workflows
/plugin install datasets-frontier-bare-agents@datasets-frontier-agent-workflows
```

Check the two [Claude Code commands](docs/architecture.md#how-claude-code-finds-the-skills) after installation. Each command starts with the plugin name, followed by the skill name.

If you [installed an earlier version](docs/architecture.md#using-an-existing-installation), check which copy is active. Keep your indexes and job folders private. A packet can contain source code. Check what each worker will receive and which commands it can run.

## Contributing

I’d like to [reproduce the playback mistake](docs/roadmap.md#r1--where-does-evidence-get-lost) in a small public example. Two similar functions and a test that proves which one runs would help.

| Guides | Project files |
|---|---|
| [How the plugins work together](docs/architecture.md) | [catalog.json](catalog.json) lists the inputs, side effects and tests for 36 tools. |
| [How to read the measurements](benchmarks/README.md) | [results.json](benchmarks/results.json) contains 139 tables across 35 study groups. Several tables describe the same runs. |
| [Contributing and offline checks](CONTRIBUTING.md) | [CLAUDE.md](CLAUDE.md) gives Claude Code the project conventions. |

[Datasets Frontier](https://github.com/Achillesfeel) · [Source history](docs/architecture.md#source-history) · [Provenance](docs/provenance.md) · [Research plan](docs/roadmap.md) · [MIT licence](LICENSE)
