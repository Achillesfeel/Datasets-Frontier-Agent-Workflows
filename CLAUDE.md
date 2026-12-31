# Agent Workflows

One system in two installable plugins. Build, run it, fix what breaks.

| Part | Where |
|---|---|
| Prefetch: stages commands, finds and packs evidence | [skill](plugins/prefetch/skills/datasets-frontier-prefetch/SKILL.md), [notes](plugins/prefetch/.claude/CLAUDE.md) |
| Bare Agents: plans, launches and checks agents | [skill](plugins/bare-agents/skills/datasets-frontier-bare-agents/SKILL.md), [notes](plugins/bare-agents/.claude/CLAUDE.md) |
| How the parts connect | [docs/architecture.md](docs/architecture.md) |
| Every tool, its inputs, guide and test | [catalog.json](catalog.json) |

Tests and commands are in [CONTRIBUTING.md](CONTRIBUTING.md). Each plugin is installed as its own folder, so its code and links must work from that folder alone.
