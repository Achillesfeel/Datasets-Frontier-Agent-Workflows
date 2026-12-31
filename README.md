![Datasets Frontier Agent Workflows. Prefetch gathers source evidence, Bare Agents distributes it to workers and a check brings the results together.](docs/assets/agent-workflows.png)

# Prefetch and Bare Agents

I use these two Claude Code plugins to give several workers the same code to review, then test the fixes they come up with.

[Try the offline demo](#try-it-without-a-model)  ·  [Install](#install-in-claude-code)  ·  [Test results](docs/evidence.md)  ·  [Contributing](CONTRIBUTING.md)

| [Prefetch](plugins/prefetch/README.md) · 1.16.0 | [Bare Agents](plugins/bare-agents/README.md) · 2.9.0 |
|---|---|
| Collects the relevant code, callers and tests in one file with line numbers. You can keep the index in RAM between searches. | Runs workers in parallel with the tools and budget you choose. You can compare and test their patches before applying one. |
| [History](plugins/prefetch/docs/HISTORY.md) · [Provenance](docs/provenance/prefetch.json) | [History](plugins/bare-agents/docs/HISTORY.md) · [Provenance](docs/provenance/bare-agents.json) |
| [Search by question](plugins/prefetch/README.md#search-by-question) · [Keep a project warm](plugins/prefetch/README.md#keep-a-project-in-ram) | [Plan a job](plugins/bare-agents/README.md#try-the-free-plan) · [Compare fixes](plugins/bare-agents/README.md#choose-a-workflow) |

This one repository is the home of both plugins. Each has its own folder, version, changelog and tests, and can be developed and tested without the other. They meet through files, set out in [the handover contract](docs/architecture.md#the-handover-contract). [Where the earlier repositories went](docs/architecture.md#where-the-earlier-repositories-went) covers the time before that.

Install either plugin or use the Python scripts directly. Bare Agents can read a file you supply. Its checked patch workflows use Prefetch’s `job_packet.py`. Live workers need Claude Code and can incur charges. [`frontier.py`](plugins/bare-agents/skills/datasets-frontier-bare-agents/references/one-system.md) reaches every script of both plugins from one command. Each plugin also carries [Codex files](plugins/bare-agents/docs/CODEX.md) that nobody has loaded in Codex.

## Try it without a model

An archive browser has 21 records and shows ten per page. The first page skips ten records. The last page is missing.

Run this with Git and Python 3.10 or later from a directory that has no `Datasets-Frontier-Agent-Workflows` or `frontier-demo` folder. On macOS and Linux the command may be `python3`.

```sh
git clone https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows.git
cd Datasets-Frontier-Agent-Workflows
python -I -B demo.py ../frontier-demo
```

The demo uses the Python standard library and stops at the plan.

```text
Prefetch     evidence.md includes page_count and first_row
Bare Agents  contest with challenges | up to 11 agents and 8 probes
Plan         US$3.70 planning ceiling | no model calls made
Inspect      JOB.json and plan.json in the new folder
```

A contest is two writers given the same job. A challenge is a new input tried against each fix that passes.

Open `../frontier-demo/evidence.md`. You’ll see why `first_row` starts page one at row 10 and `page_count` gives you only two pages. [The checker](plugins/bare-agents/skills/datasets-frontier-bare-agents/examples/paging/check.py) expects three pages starting at rows 0, 10 and 20.

The US$3.70 ceiling includes every planned worker and probe. A probe is one small start-up check for each batch of agents. The ceiling counts every stage that might run. [Check the limits before a live run](plugins/bare-agents/skills/datasets-frontier-bare-agents/examples/README.md#run-only-with-approval).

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
