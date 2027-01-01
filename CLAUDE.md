# Claude Code · Frontier Loadout

One ask in, one finished thing out. A Claude Code plugin: a helper with five tools, two hooks and eight skills, on fifteen scripts.

## Go here

- What it is, and what to install: [README.md](README.md). What works today: [STATUS.md](STATUS.md).
- Changing a part: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) says what owns it, [docs/BEST-CHOICES.md](docs/BEST-CHOICES.md) says why.
- Building or changing a hook: [research/pipeline/README.md](research/pipeline/README.md) first. It holds every hook there has been, what the owner said about each, and why it went.
- Picking up the work: [PICKUP.md](PICKUP.md).
- It broke: [docs/RUNBOOK.md](docs/RUNBOOK.md), then search [EXTRAS.md](EXTRAS.md).
- A number for a page: [research/EVIDENCE.md](research/EVIDENCE.md), or `python plugins/frontier-loadout/scripts/db.py "words"`. A number with no row there is not used.

## How to work here

- Judge a change by one thing: more checked, useful results for each hour and each dollar.
- Guard what could lose work, money or a secret. Other guards wait until the real job breaks, because 45 scripts of them once buried the parts that were fast.
- Say **bare agent** for what the loadout sends, and **subagent** for an ordinary chat with its tools, skills and memory.
- `python -m pytest -q tests` runs the real scripts in seconds, with a stand-in for the models.
- The repository is public: no client, no private repository, no personal path.
