# Working on Prefetch

Start with [the skill page](../skills/datasets-frontier-prefetch/SKILL.md). Scripts are in `skills/datasets-frontier-prefetch/scripts/`. [The history](../docs/HISTORY.md) says why earlier changes were made.

Run `python -B -m pytest -q -rs -p no:cacheprovider tests` from this folder. Prefetch must run without Bare Agents. The installed plugin is this folder and nothing else, so links to other parts of the repository use a full GitHub address.
