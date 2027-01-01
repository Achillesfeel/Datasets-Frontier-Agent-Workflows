# Claude Code · Frontier Loadout

One ask in, one finished thing out. A Claude Code plugin: a helper with five tools, two hooks and nine skills, on fifteen scripts.

## Go here

- [Pick the next step](README.md#pick-the-next-step) matches short requests to the scripts. Start from the requested result and the context already in hand. A known path can be read directly. A search, packet or worker helps when the job needs what it returns.
- What it is, and what to install: [README.md](README.md). What works today: [STATUS.md](STATUS.md).
- Changing a part: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) says what owns it, [docs/BEST-CHOICES.md](docs/BEST-CHOICES.md) says why.
- Using this checkout in Codex: [docs/codex-entry-points.md](docs/codex-entry-points.md) links the native skills, checkout preflight and resume steps.
- It broke: [docs/RUNBOOK.md](docs/RUNBOOK.md), then search [EXTRAS.md](EXTRAS.md).
- [Research evidence](research/EVIDENCE.md) and `python -B plugins/frontier-loadout/scripts/db.py --script NAME` connect a script or skill to its example and evidence. Cite the source and conditions for a measurement. Keep observations, estimates and open questions useful by naming them for what they are.

## How to work here

- Judge whether a change helps finish the actual job. Check that the needed result arrived, what it covered and what it cost. If a cutoff or missing input prevented a fair trial, record what happened and what remains open.
- Protect work, spending and private data. Use the smallest change that addresses the demonstrated problem.
- Use **bare worker** for a Loadout worker that receives a packet and returns an answer. Use **skilled worker** for a tool-enabled worker in an assigned folder, with an optional skill. A **subagent** is an ordinary chat with its own context.
- `python -m pytest -q tests` runs the scripts with a stand-in for the models.
- The repository is public: no client, no private repository, no personal path.
