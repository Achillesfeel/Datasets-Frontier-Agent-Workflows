# Working on Prefetch

These notes apply when working on this plugin, in `plugins/prefetch` of the [combined repository](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows) or in a copy of this folder alone. The installed plugin carries its own SKILL.md and references. In the combined repository, the [root notes](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/CLAUDE.md) also apply.

Start with [SKILL.md](../skills/datasets-frontier-prefetch/SKILL.md) for the user workflow and [the history](../docs/HISTORY.md) when a change touches an earlier fix. The script directory here is `skills/datasets-frontier-prefetch/scripts/`.

## Keep evidence useful

- Distinguish a packet of relevant excerpts from a complete file snapshot. Check a known relevant line, a missing result and a stale result. Read the original file before accepting a consequential claim.
- Reusing a saved index, running a holder and confirming a line on disk answer different questions. A lane may serve multiple readers. Respect its owner, scope and agreed lifetime.
- For a single structured answer, check the latest matching receipt before widening a packet. For a grouped job keep its inputs, manifest and return files together. See [the grouped protocol](../skills/datasets-frontier-prefetch/references/meaning-packets.md#grouped-questions).

## Check the change

Use `python -B -m pytest -q -rs -p no:cacheprovider tests` from this folder. It needs nothing from the rest of the repository. In the combined repository, also run the [offline checks](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/CONTRIBUTING.md#offline-checks) from the root. [Benchmark notes](../benchmarks/README.md) distinguish recorded observations from new runs. Keep private inputs and indexes outside the repository. This skill prepares evidence locally. Sending it to a model requires separate authority.

Links to files must stay inside this folder, and pages in the skill folder must link inside the skill folder. Use a full `https://github.com/...` address for anything else in the repository.

[A test](../tests/test_docs.py) pins lines in the skill page and guides that record a lesson. To change one on purpose, change the test in the same commit and say why in the [changelog](../CHANGELOG.md).

Check both manifests in `.claude-plugin/` and the actual installed skill paths when changing packaging. In the combined repository a version is printed in more places than these two. The [contributing guide](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/CONTRIBUTING.md#bump-a-version) lists them: keep them all in step. The optional companion is [Bare Agents](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/tree/main/plugins/bare-agents). If the [packet contract](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/docs/architecture.md#the-handover-contract) changes, test its consumer as well. The combined repository owns the [shared research data](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/benchmarks/README.md).
