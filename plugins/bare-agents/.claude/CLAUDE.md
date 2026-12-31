# Working on Bare Agents

These notes apply when working on this plugin, either in `plugins/bare-agents` of the [combined repository](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows) or in a copy of this folder alone. In the combined repository the [root notes](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/CLAUDE.md) apply as well. The installed plugin carries its own SKILL.md and references.

See [SKILL.md](../skills/datasets-frontier-bare-agents/SKILL.md) for supported routes and [the history](../docs/HISTORY.md) for the failures behind them.

## Choose the right check

- Test a one-shot reader with a supplied packet and no Prefetch installation. A checked patch workflow instead requires the full path to Prefetch’s `job_packet.py`. Set `editable` explicitly when some inputs are read-only. If omitted, it defaults to all listed files.
- Treat a recorded answer, a valid contract and a correct result separately. Include a wrong answer that passes a shallow check. An interrupted copy of a previous batch must not become a successful result.
- Review the job folder before using tools. Selecting a skill can change files and settings in that folder. Include probes and possible discovery calls in the cost estimate. The printed plan is not a combined spending limit. Keep paid runs, application of changes and publication within their own approvals.

## Verify offline

Run `python -B -m pytest -q -rs -p no:cacheprovider tests` from this folder. Recount the [benchmark fixtures](../benchmarks/README.md) separately. The [example plans](../skills/datasets-frontier-bare-agents/examples/README.md) stop before model execution. Keep job output and private source outside the checkout.

In the combined repository, also run the [offline checks](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/CONTRIBUTING.md#offline-checks) from the root. Relative links must stay inside this folder, and links on the skill's own pages must stay inside the skill folder. Use a full GitHub URL for anything else.

When packaging changes, check both manifests in `.claude-plugin/` and the installed skill paths. In the combined repository, keep every copy of the version in step: [the contributor guide](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/CONTRIBUTING.md#bump-a-version) lists them. For shared changes check the handoff to [Prefetch](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/tree/main/plugins/prefetch) against the [handover contract](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/docs/architecture.md#the-handover-contract). The combined repository owns the shared [research data](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/tree/main/benchmarks).
