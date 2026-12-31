# Working on Bare Agents

Start with [the skill page](../skills/datasets-frontier-bare-agents/SKILL.md). Scripts are in `skills/datasets-frontier-bare-agents/scripts/`. [The history](../docs/HISTORY.md) says why earlier changes were made.

Run `python -B -m pytest -q -rs -p no:cacheprovider tests` from this folder. Tests stub the Claude CLI, so the suite costs nothing. The installed plugin is this folder and nothing else, so links to other parts of the repository use a full GitHub address.
