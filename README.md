![Datasets Frontier Agent Workflows. Prefetch gathers source evidence, Bare Agents distributes it to workers and a check brings the results together.](docs/assets/agent-workflows.png)

# Give AI workers a shared starting point

**Find the code once. Let independent workers try different fixes. Test what comes back.**

I built Agent Workflows on a laptop because I kept watching agents spend their first few turns finding the same files. I wanted to see how much of that work I could share, and whether a second reader could catch a convincing mistake.

[Try the offline demo](#try-it-without-a-model)  ·  [Install](#install-in-claude-code)  ·  [Explore the results](docs/evidence.md)  ·  [Help develop it](CONTRIBUTING.md)

| [Prefetch](plugins/prefetch/README.md) · 1.15.0 | [Bare Agents](plugins/bare-agents/README.md) · 2.8.9 |
|---|---|
| Find relevant code, callers, tests and history. Give a reader a compact packet with paths and line numbers. Keep a local index in RAM across questions. | Give Claude Code workers focused assignments. Compare independent proposals, replay a counterexample and inspect a patch before applying it. |
| [Search by question](plugins/prefetch/README.md#search-by-question) · [Keep a project warm](plugins/prefetch/README.md#keep-a-project-in-ram) | [Plan a job](plugins/bare-agents/README.md#try-the-free-plan) · [Compare fixes](plugins/bare-agents/README.md#choose-a-workflow) |

Both plugins are independently installable. The local Python tools also work directly from a checkout. The checked patch workflows use Prefetch's `job_packet.py`. Live workers need Claude Code and may incur charges.

## Try it without a model

An archive browser skips the first ten rows and loses its last page. With 21 records, three pages should start at rows **0, 10 and 20**. Can a reader find both faults?

Use Git and Python 3.10 or later. Choose a location where both folders will be new.

```sh
git clone https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows.git
cd Datasets-Frontier-Agent-Workflows
python -I -B demo.py ../frontier-demo
```

The demo writes a packet and a plan. It keeps the bugs visible so you can check the evidence yourself. No install, API key or model call is needed for the demo.

```text
Prefetch     evidence.md includes page_count and first_row
Bare Agents  contest with challenges | up to 11 agents and 8 probes
Plan         US$3.70 planning ceiling | no model calls made
Inspect      JOB.json and plan.json in the new folder
```

Open `../frontier-demo/evidence.md`. Compare the two functions with [the local checker](plugins/bare-agents/skills/datasets-frontier-bare-agents/examples/paging/check.py). The figure above estimates the most expensive planned route. [Review the limits before starting a live job](plugins/bare-agents/skills/datasets-frontier-bare-agents/examples/README.md#run-only-with-approval).

## What survives a second look?

**Eight faulty patches passed their smoke tests.** In 72 independent reviews of those patches, reviewers rejected 68, accepted none and returned four invalid replies. The eight correct patches were accepted in all 72 reviews. [Run the eight paired fixtures yourself](plugins/bare-agents/benchmarks/README.md#check-it-yourself).

**The faster reader also missed evidence.** On a 100 MB code sample, three readers sharing a warm index finished in 126.6 seconds against 179.3 for readers building their own fresh indexes. Both blind reviewers scored the warm answers lower overall. One answer cited a genuine callback on the wrong playback path.

![Warm readers saved time on three tasks, with lower total scores from both reviewers. The separate index build cost 382 seconds.](docs/assets/reader-results.svg)

This small Codex Luna study measured Prefetch. It used one trial per task and method. The **29.4% saving in reader time** excludes the one-off build. Including setup, fresh readers won this three-task comparison. [See the timings, blind scores and limits](docs/evidence.md).

| More experiments | Recorded finding |
|---|---|
| [12 GB on one laptop](docs/evidence.md#what-fit-on-one-laptop) | 162,591 text files indexed. The persisted index opened in eight seconds. |
| [A 54-worker chain](plugins/bare-agents/skills/datasets-frontier-bare-agents/references/chains.md) | All 54 returned. Of 60 edits selected, 52 still fit the source. |
| [1,440 repair attempts](docs/evidence.md#what-helped-the-workers) | Precise requests passed 595/720 attempts. Vague requests passed 312/720 on the same twelve jobs. |

## Install in Claude Code

Add the marketplace once, then run the install line for either plugin or both.

```text
/plugin marketplace add Achillesfeel/Datasets-Frontier-Agent-Workflows
/plugin install datasets-frontier-prefetch@datasets-frontier-agent-workflows
/plugin install datasets-frontier-bare-agents@datasets-frontier-agent-workflows
```

[Switching from an earlier installation?](docs/architecture.md#using-an-existing-installation) Keep one enabled source per plugin. Keep job output and indexes private. Packets can contain source code. Review what a worker receives and which checks it can execute.

## Build the next experiment

Can a reader distinguish two almost identical code paths when only one is active? Start with [a small offline fixture](docs/roadmap.md#r1--where-does-evidence-get-lost). A useful counterexample is as welcome as a speed improvement.

| For people | For software and AI assistants |
|---|---|
| [Architecture and return paths](docs/architecture.md) | [catalog.json](catalog.json) · 2 skills, 18 tools, inputs, side effects and tests |
| [How to read the measurements](benchmarks/README.md) | [results.json](benchmarks/results.json) · one dataset, 69 tables, 17 study groups |
| [Contributing and offline checks](CONTRIBUTING.md) | [CLAUDE.md](CLAUDE.md) · project memory and working guidance |

[Datasets Frontier](https://github.com/Achillesfeel) · [Source history](docs/architecture.md#source-history) · [Research plan](docs/roadmap.md) · [MIT licence](LICENSE)
