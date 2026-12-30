# Agent Workflows

This repository maintains two independently usable Claude Code skills. Prefetch gathers evidence and keeps a searchable working set available. Bare Agents distributes bounded jobs. The coordinator scopes the search, reads actual returns and integrates accepted work.

## Find the relevant material

- Start with [catalog.json](catalog.json) for paths, commands, effects and dependencies. Read the affected `SKILL.md` and the relevant guide. Load further references as needed.
- [Prefetch](plugins/prefetch/skills/datasets-frontier-prefetch/SKILL.md) owns retrieval, packets, indexes and the live bridge.
- [Bare Agents](plugins/bare-agents/skills/datasets-frontier-bare-agents/SKILL.md) owns workers, chains, plans, checks and returned proposals.
- [Architecture](docs/architecture.md) explains the handoff. [Results](docs/evidence.md) distinguish measured findings from [open experiments](docs/roadmap.md).

## Work on a change

Keep the requested outcome, baseline, editable scope and success check together. For a short question, a direct read may suffice. If a packet misses a relevant dependency, inspect the source. Check file freshness before trusting an earlier result. Preserve working cases and other contributors' changes.

For shared changes, check the producer and its consumer. Distinguish an implemented command, a passing fixture, an installed plugin and a benefit measured in use. Keep contradictory observations visible. A research idea does not start a run.

Use the [offline checks](CONTRIBUTING.md#offline-checks) first. A plan estimates exposure. Get explicit agreement on data, model calls, tools and spend before executing a paid job. Review the check before it runs. Applying edits, installing, publishing and removing material are separate decisions.

## Hand back the outcome

Return the actual changes, tested revision, checks, skips, limitations and next decision. Keep detailed evidence available without copying it into every worker context. When behaviour changes, update the guide, catalogue and checks together. Keep private job folders, caches and transcripts outside this repository.
