# Frontier Loadout

This is the public source for the Frontier Loadout plugin for Claude Code and its project skills for Codex. Its scripts read checkouts, build handoff packets and run workers.

- The task map connects common requests to the available scripts and shows what each one returns. [Task and script map](README.md#pick-the-next-step)
- In a Codex checkout, `python -B tools/codex_local.py status .` returns the revision and whether the working tree is clean. [Codex entry points](docs/codex-entry-points.md)
- `python -B plugins/frontier-loadout/scripts/db.py --script NAME` shows a script's example and the evidence linked to it. [Recorded evidence](research/EVIDENCE.md)
- `python -m pytest -q tests` runs the repository checks with a stand-in for the models. [Status and proof](STATUS.md)
- [Installation](README.md#install) · [Architecture](docs/ARCHITECTURE.md) · [Build decisions](docs/BEST-CHOICES.md) · [Runbook](docs/RUNBOOK.md) · [Extras](EXTRAS.md)
