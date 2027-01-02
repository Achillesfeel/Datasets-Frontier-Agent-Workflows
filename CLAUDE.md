# Frontier Loadout

This is the public source for the Frontier Loadout plugin for Claude Code and its project skills for Codex. The scripts read checkouts, search source, pack handoffs and run workers.

- A known source range can go straight to an exact read. A warm search helps locate unknown code. A packet carries context to the next chat or a worker. [Short requests and what comes back](README.md#pick-the-next-step)
- The drawings show where each stage starts and what it returns. The architecture lists the scripts and who calls them. [Wiring drawings](docs/WIRING.md) · [Architecture](docs/ARCHITECTURE.md)
- From the checkout, `python -B tools/codex_local.py status .` returns the current revision and whether the working tree is clean. [Codex entry points](docs/codex-entry-points.md)
- `python -B plugins/frontier-loadout/scripts/db.py --script NAME` shows a script's example and the evidence linked to it. [Local speed checks](research/EVIDENCE.md#local-script-and-handoff-checks) · [Earlier research](research/HISTORY.md)
- `python -m pytest -q tests` runs the repository checks with a stand-in for the models. [Status and proof](STATUS.md)
- [Installation](README.md#install) · [Runbook](docs/RUNBOOK.md) · [Build decisions](docs/BEST-CHOICES.md) · [Extras](EXTRAS.md)
