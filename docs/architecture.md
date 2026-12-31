# How a job moves through the two skills

Prefetch prepares and locates evidence. Bare Agents distributes bounded assignments. The person or model coordinating a job defines the outcome, reads the returns and decides what deserves another round.

This work grew out of staging shell commands before an agent needed their results. The early Claude Boost and Codex Boost experiments explored the cost of starting tools and repeating reads. The two current plugins separate the speed problem from the parallel work problem. They work independently and share a [file-based handover](#the-handover-contract). The early chronology comes from the maintainer's recollection. The Git history below starts at the recoverable public sources.

## How Claude Code finds the skills

The [marketplace](../.claude-plugin/marketplace.json) selects a plugin directory. Claude reads its `.claude-plugin/plugin.json` and discovers the skill in `skills/<name>/SKILL.md`. The plugin name and skill name happen to be the same here. Use the whole command, including the colon.

| Installed Claude Code command | Skill entry in this checkout |
|---|---|
| `/datasets-frontier-prefetch:datasets-frontier-prefetch` | [Prefetch SKILL.md](../plugins/prefetch/skills/datasets-frontier-prefetch/SKILL.md) |
| `/datasets-frontier-bare-agents:datasets-frontier-bare-agents` | [Bare Agents SKILL.md](../plugins/bare-agents/skills/datasets-frontier-bare-agents/SKILL.md) |

**Working in the repo.** The root [CLAUDE.md](../CLAUDE.md) guides contributors. Each plugin has its own notes for contributors, for [Prefetch](../plugins/prefetch/.claude/CLAUDE.md) and [Bare Agents](../plugins/bare-agents/.claude/CLAUDE.md). The [catalogue](../catalog.json) supplies lookup metadata. Claude Code discovers these plugins through the marketplace or a local `--plugin-dir`, independent of the catalogue.

**Using an installed skill.** Claude Code expands `${CLAUDE_SKILL_DIR}` in the active skill. It refers to that skill's folder, including bundled scripts and guides. It is not a terminal variable you can assume is set. In a shell, substitute the actual directory. Plugin installations are copied separately. The repository root, other plugins and the root project memory are outside that copy.

**Using both.** Resolve Prefetch's `scripts/job_packet.py` before handing the job to Bare Agents. Put its absolute path in `prefetch`. A context packet supplies additional evidence. Set the job's `editable` list to limit proposed changes. If omitted, every path in `files` is editable. Extra context alone adds no editable files. The [example builder](../plugins/bare-agents/skills/datasets-frontier-bare-agents/examples/README.md) has limited automatic discovery. Use an explicit `--prefetch` for separate locations. The workflow itself requires the path.

**Using a worker.** A copied skill and an installed plugin have different scopes. A one-shot reader uses the supplied packet without skills. For a tool worker, inspect the [skill selection side effects](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/skilled-agents.md), use an authorised working folder and allow for discovery costs.

See Anthropic's [skill path rules](https://code.claude.com/docs/en/skills), [plugin reference](https://code.claude.com/docs/en/plugins-reference) and [marketplace update rules](https://code.claude.com/docs/en/plugins/host-marketplace#keep-users-up-to-date). After an upgrade, check the active version before relying on a fix.

## The handover contract

Prefetch writes files and starts no agents. Bare Agents reads those files and reaches Prefetch only by the path it is given. A packet goes in through `--packet`, `--packets-dir` or a job's `context` key. A checked workflow's `prefetch` key holds the path to Prefetch's `scripts/job_packet.py`, best given as an absolute path. An answer comes back with its receipt, a row in `results.jsonl`. A `needs_context` answer whose receipt passed can ask Prefetch for one wider packet with `--missing-from`. Either plugin can be developed and tested without the other.

| Field or file | Who writes it | Who reads it |
|---|---|---|
| Packet file given to `--packet` or `--packets-dir` | Prefetch, for example [packet.py](../plugins/prefetch/skills/datasets-frontier-prefetch/scripts/packet.py), or you | [run_oneshot.py](../plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/run_oneshot.py) |
| `context` in a job file, a path to one packet | You, when you write the job | [workflow.py](../plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/workflow.py), which keeps a copy as `context.md` in the run folder |
| `prefetch` in a job file, the path to `job_packet.py` | You, or the [example builder](../plugins/bare-agents/skills/datasets-frontier-bare-agents/examples/README.md) | `workflow.py`, which runs that script through [flow_io.py](../plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/flow_io.py) |
| `input/packet.md`, `input/manifest.json` and `input/src/` in the run folder | [job_packet.py](../plugins/prefetch/skills/datasets-frontier-prefetch/scripts/job_packet.py) | `flow_io.py`, which checks every digest before a model is called |
| `.prefetch-array` beside grouped packets | [questions.py](../plugins/prefetch/skills/datasets-frontier-prefetch/scripts/questions.py) | `run_oneshot.py`, which refuses `--contract` there |
| `NAME.answer.md` and its row in `results.jsonl` | `run_oneshot.py` | `questions.py check` for grouped questions, `packet.py --missing-from` for one answer |
| `status` and `missing_context` inside a `--contract` answer | The reader, checked by `run_oneshot.py` | `packet.py --missing-from`, through [around.py](../plugins/prefetch/skills/datasets-frontier-prefetch/scripts/around.py) |
| `--live-index` and `--bridge`, the paths to a held lane | You, from an open lane | [run_chain.py](../plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/run_chain.py), which asks Prefetch's [bridge.py](../plugins/prefetch/skills/datasets-frontier-prefetch/scripts/bridge.py) to confirm each reader's pick |

Prefetch is its own plugin. It has its own [manifest](../plugins/prefetch/.claude-plugin/plugin.json), entry in the [marketplace](../.claude-plugin/marketplace.json), version, [changelog](../plugins/prefetch/CHANGELOG.md), [tests](../plugins/prefetch/tests) and job in the [root workflow](../.github/workflows/check.yml). It imports nothing from Bare Agents. Where both sides need a rule, such as what a valid answer looks like, `around.py` states it again. That CI job copies the plugin folder out of the checkout and tests the copy. Bare Agents has the same arrangement. The tests that use both plugins together run in the checkout.

## What you can run today

| Need | Where to start | What comes back |
|---|---|---|
| Known location | [Code packets](../plugins/prefetch/skills/datasets-frontier-prefetch/references/packets.md) | Numbered code and surrounding evidence |
| Unnamed implementation | [Meaning packets](../plugins/prefetch/skills/datasets-frontier-prefetch/references/meaning-packets.md) | Ranked excerpts with source locations |
| Multiple rounds | [Live directory](../plugins/prefetch/skills/datasets-frontier-prefetch/references/live-directory.md) | A persisted index and a holder that can answer further questions |
| One reader | [One-shot launcher](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/commands.md) | A response from a supplied packet |
| Tools or a particular skill | [Skilled workers](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/skilled-agents.md) | A scoped worker result and usage information |
| A proposed patch | [Checked workflows](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/workflows.md) | A plan, checked proposal or recorded stop |
| Many source-backed edits | [Review chains](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/chains.md) | Findings checked across tiers and proposed edits to inspect |

### Walk the handoff

1. State a behaviour and how it will be checked. Record what must keep working and which files may change.
2. Collect evidence. Use a direct read when the location is obvious. For repeated investigations, open a lane once and check freshness after edits.
3. Inspect the packet and record the source revision. Choose the worker, budget and permitted tools. A packet can include callers or tests outside the editable list.
4. Supply the packet through the job's `context` field. The job points to Prefetch's `job_packet.py` for the working files. Run `plan` before considering paid execution. The [local demo](../demo.py) ends here.
5. For an authorised run, check the candidate with trusted tests. Look at refusals and incomplete replies as well as the verdict. Compare the proposal with the actual files before applying it.
6. Return the outcome, diff and evidence to the conductor. Keep the index available while the job still needs it. Record the status of the lane separately from the worker status.

### What stays warm

The source stays authoritative. A saved index on disk can outlast a process. The holder loads searchable data into RAM. The embedding model may use a GPU and can be released while the index stays available. A fresh worker can use the same held evidence without inheriting another worker's conversation.

Those resources have different costs. On the [100 MB sample](evidence.md), building the index took 382.420 seconds. Opening it later took 2.837. A process being alive tells you little about whether a changed file has been incorporated. Check the source revision and current content at the point of use.

## What is still experimental

**What has been rehearsed.** A held lane with the four-tier chain repeated over it, the conductor reading only each cycle's `final/` folder, is now written up as [the complete loop](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/complete-loop.md). On 31 December 2026 ten cycles of 54 stand-in agents gave 540 answers on one Windows laptop, with all 300 reader picks confirmed through a live lane and about one second of harness time a cycle. No model ran in that rehearsal. [Rehearsal record](../benchmarks/trials/2026-12-31-loop/rehearsal/cycles.txt). The loop then ran once with live models at the smallest size: six agents across Haiku, Sonnet, Opus and Fable, all answered in 39 seconds, and three edits covered four planted faults. [Live loop records](../benchmarks/trials/2026-12-31-loop/live-loop). The same loop with live models at the larger size has not been conducted.

**The conductor is the fifth stage.** It holds the original goal and decides what is adopted. Two checks sit between a returned result and adoption, each tried once: an adversarial reviewer given the original goal, proved on planted changes that cheat (an edited check, an edited goal, a loosened assertion, a removed guard), and an independent reviewer that passes or blocks each edit before anything is applied. Six of six planted and honest changes were judged correctly by Haiku and by Fable on one narrow arithmetic check, which is no guide to model choice for larger work, and the gate blocked the one bad edit slipped into a real result. The [drift](../benchmarks/trials/2026-12-31-loop/drift) and [gate](../benchmarks/trials/2026-12-31-loop/gate) records hold every packet, answer and receipt, and the [trial guide](../benchmarks/trials/2026-12-31-loop/README.md) states their limits. In the diagram below these are the "Compare and check" and "Isolated reviewer" steps.

The following return path is a design for repeated allocations. The shipped four-tier chain runs a bounded job. The surrounding autonomous loop and automatic switching are proposals. Independent review at a return has been tried once, as above, and is not built into the chain.

```text
                Original objective
                        |
                +-------v-------+
          +---->|   Conductor   |----> Close when proved
          |     +-------+-------+
          |             |
          |      Choose next batch
          |             |
          |     Shared warm evidence
          |             |
          |        Parallel work
          |             |
          |      Compare and check
          |             |
          |       Final synthesis
          |             |
          |      Isolated reviewer <----+
          |             |               |
          |             +---- Inspect evidence
          |             |
          +-- Unchanged result + separate note
```

The conductor retains the objective, approved amendments, prior decisions and current state. A synthesis model chosen from the [model guide](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/full-guide.md#which-model-for-which-job) can inspect the full returns, resolve disagreements and preserve minority findings that could change the decision. The reviewer gets a concise baseline and the proposed result. Its source checks return to that reviewer. It forwards the original deliverable with its own judgement.

A compact return should identify the baseline, changed files, proposed diff, tests on that version, issues still open and evidence a reviewer can retrieve. A failed or missing worker remains visible. A batch can return when the conductor has a decision to make, avoiding a full wake-up for every local operation.

### Allocate the experiment once

Test a mutable working area against a known baseline. Allocate files or folders to the experiment, then divide work among workers. Let the job keep a current candidate and a best verified state. Record changes and refresh affected evidence before another pass. Preserve untracked work separately because a Git revision cannot recover content it never contained.

Capture documentation changes alongside accepted behaviour. Separate essential repairs, optional improvements and future work. Stop on success, a resource limit, an unresolved authority question or repeated lack of progress. Retention and cleanup need their own evidence and permission.

The [research plan](roadmap.md) proposes comparisons between narrow and broad teams, fresh and persistent reviewers, and lightweight workers using different model capabilities. The hardware, worker count and model mix are variables to test.

## Using an existing installation

Use `/plugin` in Claude Code to inspect the enabled source and version first. The combined marketplace retains the original plugin names. A second source can create ambiguous commands. Choose one enabled source for each plugin. Existing installations and the external loader are unchanged by cloning this repository. In a checkout, use explicit script paths when working with different versions.

## Source history

The combined import `ea562de877c1a8579e0e7d600ebf6ed520455fde` has two parents. Both import trees match their source commits before the installation and documentation changes here.

| Source | Imported version | Commit | Combined folder |
|---|---|---|---|
| Datasets-Frontier-Prefetch | 1.15.0 | `c1da3dad9bc5df30fa6a0469d5865f0c104af9e1` | `plugins/prefetch` |
| Datasets-Frontier-Bare-Agents | 2.8.9 | `27a8b3900b2a523d4d8d3e0b6a172a63e245263b` | `plugins/bare-agents` |

Earlier commits used different paths. A history search restricted to the new path can miss them, including when a tool looks for literal paths. Search the prior roots directly from a full clone.

```sh
git log c1da3da -- skills/datasets-frontier-prefetch/scripts/packet.py
git log 27a8b39 -- skills/datasets-frontier-bare-agents/scripts/workflow.py
```

Both original changelogs remain with their plugins. Each plugin also has a history page, for [Prefetch](../plugins/prefetch/docs/HISTORY.md) and [Bare Agents](../plugins/bare-agents/docs/HISTORY.md). Earlier standalone experiments, unavailable inputs and local-only review material are distinguished from reproducible fixtures in the [evidence guide](evidence.md).

### Standalone changes after the import

This part is history. Until 31 December 2026 changes were also made in each plugin's own repository, and changes after the import reached both places. The commit ids in this part belong to those earlier repositories. They are not in this repository's Git history, so they are given as plain text.

| Shared code | Last revision in the earlier repository | What to read here |
|---|---|---|
| Prefetch 1.15.4 | `d0e8a08` | [History](../plugins/prefetch/docs/HISTORY.md) and [changelog](../plugins/prefetch/CHANGELOG.md) |
| Bare Agents 2.8.13 | `2e4a154` | [History](../plugins/bare-agents/docs/HISTORY.md) and [changelog](../plugins/bare-agents/CHANGELOG.md) |

A comparison on 31 December 2026 found every `.py` file under `plugins/` equal to those two revisions, except each plugin's `tests/test_docs.py`. That test is kept up here, with the guides it checks. The guides here are the newer text.

The comparison before that was Prefetch 1.15.3 at `deda53b` and Bare Agents 2.8.12 at `ee0d6e9`. Those versions carried the receipt rules from Prefetch #25 and Bare Agents #22, the interrupted-copy protection from Bare Agents #23, and the recovery releases Prefetch #26 and Bare Agents #24. The updated calibration test isolates its missing-memory fixture from real host readings. The pull request numbers are the earlier repositories'.

In the catalogue, `source.revision` is the original import and `source.aligned_revision` is the last comparison. Both are records of the past. Changes are now made here only.

## Where the earlier repositories went

Each plugin began as a public repository that was also its own marketplace.

| Earlier repository | What it was | Last tip, on `review/skills-and-alignment` | Tip of `main` | Now in |
|---|---|---|---|---|
| Datasets-Frontier-Prefetch | The Prefetch plugin, its tests, benchmarks and history | `d0e8a08` | `80324c1` | [plugins/prefetch](../plugins/prefetch/README.md) |
| Datasets-Frontier-Bare-Agents | The Bare Agents plugin, its tests, benchmarks and history | `2e4a154` | `33818ce` | [plugins/bare-agents](../plugins/bare-agents/README.md) |

[The provenance page](provenance.md) says where each part went. The full lists of commits, pull requests, versions and files are in [prefetch.json](provenance/prefetch.json) and [bare-agents.json](provenance/bare-agents.json). Of the 152 commits recorded there, 101 are also in this repository's own history and 51 are not: 21 from Prefetch and 30 from Bare Agents.

The earlier repositories are being absorbed into the owner's private archive: their full histories go there, and only then do they leave public GitHub. This repository does not do that step and does not name the archive. The two JSON files are the hand-over manifest for it. Each says which facts came from git, which from the GitHub API and which are the owner's report, with the date they were read. No script, test or install step here uses the earlier repositories, and no page here links to them. The one exception is a raw trial input, `live-loop/source/job-packets.md` in the [trial records](../benchmarks/trials/2026-12-31-loop/README.md). It is kept byte for byte as the file the trial read, so its one link to the earlier Bare Agents address stays and will stop working.

| Follow-on step | Who starts it | Evidence it needs |
|---|---|---|
| Absorb both earlier repositories into the owner's private archive | The owner, after this integration lands | The manifest is complete: every commit on every branch, every pull request, every file at each tip with its sha256, and the GitHub settings. All pull requests are merged, in the earlier repositories and for this integration. The private archive has received both histories, including the 51 commits that are not here, and they were checked there against the manifest. |
