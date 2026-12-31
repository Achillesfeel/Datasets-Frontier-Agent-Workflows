# How a job moves through the two skills

Prefetch prepares and locates evidence. Bare Agents distributes bounded assignments. The person or model coordinating a job defines the outcome, reads the returns and decides what deserves another round.

This work grew out of staging shell commands before an agent needed their results. The early Claude Boost and Codex Boost experiments explored the cost of starting tools and repeating reads. The two current plugins separate the speed problem from the parallel work problem. They work independently and share a file-based handoff. The early chronology comes from the maintainer's recollection. The Git history below starts at the recoverable public sources.

## How Claude Code finds the skills

The [marketplace](../.claude-plugin/marketplace.json) selects a plugin directory. Claude reads its `.claude-plugin/plugin.json` and discovers the skill in `skills/<name>/SKILL.md`. The plugin name and skill name happen to be the same here. Use the whole command, including the colon.

| Installed Claude Code command | Skill entry in this checkout |
|---|---|
| `/datasets-frontier-prefetch:datasets-frontier-prefetch` | [Prefetch SKILL.md](../plugins/prefetch/skills/datasets-frontier-prefetch/SKILL.md) |
| `/datasets-frontier-bare-agents:datasets-frontier-bare-agents` | [Bare Agents SKILL.md](../plugins/bare-agents/skills/datasets-frontier-bare-agents/SKILL.md) |

**Working in the repo.** The root [CLAUDE.md](../CLAUDE.md) guides contributors. The [catalogue](../catalog.json) supplies lookup metadata. Claude Code discovers these plugins through the marketplace or a local `--plugin-dir`, independent of the catalogue.

**Using an installed skill.** Claude Code expands `${CLAUDE_SKILL_DIR}` in the active skill. It refers to that skill's folder, including bundled scripts and guides. It is not a terminal variable you can assume is set. In a shell, substitute the actual directory. Plugin installations are copied separately. The repository root, other plugins and the root project memory are outside that copy.

**Using both.** Resolve Prefetch's `scripts/job_packet.py` before handing the job to Bare Agents. Put its absolute path in `prefetch`. A context packet supplies additional evidence. Set the job's `editable` list to limit proposed changes. If omitted, every path in `files` is editable. Extra context alone adds no editable files. The [example builder](../plugins/bare-agents/skills/datasets-frontier-bare-agents/examples/README.md) has limited automatic discovery. Use an explicit `--prefetch` for separate locations. The workflow itself requires the path.

**Using a worker.** A copied skill and an installed plugin have different scopes. A one-shot reader uses the supplied packet without skills. For a tool worker, inspect the [skill selection side effects](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/skilled-agents.md), use an authorised working folder and allow for discovery costs.

See Anthropic's [skill path rules](https://code.claude.com/docs/en/skills), [plugin reference](https://code.claude.com/docs/en/plugins-reference) and [marketplace update rules](https://code.claude.com/docs/en/plugins/host-marketplace#keep-users-up-to-date). After an upgrade, check the active version before relying on a fix.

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

**What has been rehearsed.** A held lane with the four-tier chain repeated over it, the conductor reading only each cycle's `final/` folder, is now written up as [the complete loop](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/complete-loop.md). On 31 December 2026 ten cycles of 54 stand-in agents gave 540 answers on one Windows laptop, with all 300 reader picks confirmed through a live lane and about one second of harness time a cycle. No model ran in that rehearsal. The loop then ran once with live models at the smallest size: six agents across Haiku, Sonnet, Opus and Fable, all answered in 39 seconds, and three edits covered four planted faults. The same loop with live models at the larger size has not been conducted.

**The conductor is the fifth stage.** It holds the original goal and decides what is adopted. Two checks sit between a returned result and adoption, each tried once: an adversarial reviewer given the original goal, proved on planted changes that cheat (an edited check, an edited goal, a loosened assertion, a removed guard), and an independent reviewer that passes or blocks each edit before anything is applied. Six of six planted and honest changes were judged correctly by Haiku and by Fable on one narrow arithmetic check, which is no guide to model choice for larger work, and the gate blocked the one bad edit slipped into a real result. In the diagram below these are the "Compare and check" and "Isolated reviewer" steps.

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
| [Prefetch](https://github.com/Achillesfeel/Datasets-Frontier-Prefetch) | 1.15.0 | `c1da3dad9bc5df30fa6a0469d5865f0c104af9e1` | `plugins/prefetch` |
| [Bare Agents](https://github.com/Achillesfeel/Datasets-Frontier-Bare-Agents) | 2.8.9 | `27a8b3900b2a523d4d8d3e0b6a172a63e245263b` | `plugins/bare-agents` |

Earlier commits used different paths. A history search restricted to the new path can miss them, including when a tool looks for literal paths. Search the prior roots directly from a full clone.

```sh
git log c1da3da -- skills/datasets-frontier-prefetch/scripts/packet.py
git log 27a8b39 -- skills/datasets-frontier-bare-agents/scripts/workflow.py
```

Both original changelogs remain with their plugins. Earlier standalone experiments, unavailable inputs and local-only review material are distinguished from reproducible fixtures in the [evidence guide](evidence.md).

### Standalone changes after the import

The first paired version kept both source histories. Three changes reached the standalone branches separately. These versions preserve the receipt rules from Prefetch #25 and Bare Agents #22 and the interrupted-copy protection from Bare Agents #23. They also include the recovery releases Prefetch #26 and Bare Agents #24. The updated calibration test isolates its missing-memory fixture from real host readings.

| Shared code | Standalone revision | What to inspect |
|---|---|---|
| Prefetch 1.15.3 | [deda53b](https://github.com/Achillesfeel/Datasets-Frontier-Prefetch/tree/deda53b596e8a40a501a53f97aededf629657fe0) | [History and benchmark inputs](https://github.com/Achillesfeel/Datasets-Frontier-Prefetch/blob/deda53b596e8a40a501a53f97aededf629657fe0/docs/HISTORY.md) |
| Bare Agents 2.8.12 | [ee0d6e9](https://github.com/Achillesfeel/Datasets-Frontier-Bare-Agents/tree/ee0d6e90734e5be50e548a88c44a27bd7b3511f8) | [History and interrupted work](https://github.com/Achillesfeel/Datasets-Frontier-Bare-Agents/blob/ee0d6e90734e5be50e548a88c44a27bd7b3511f8/docs/HISTORY.md) |

The script and test files of Prefetch 1.15.3 and Bare Agents 2.8.12 match those revisions. Prefetch 1.15.4 and Bare Agents 2.8.13 changed the same script and test files in both places together. Until their standalone revisions are published, `source.aligned_revision` in the catalogue names the last published comparison. Installation instructions, repository paths, contributor memory and marketplace metadata belong to the distribution that ships them. In the catalogue, `source.revision` identifies the original import and `source.aligned_revision` identifies the later comparison. The release histories record what survives from each earlier project without inventing missing Git ancestry.
