# Agent Workflows

This checkout maintains two Claude Code plugins. A project using an installed plugin gets that plugin's files. Keep instructions needed at runtime in its own SKILL.md and references.

## Choose the file that owns the behaviour

- [Marketplace](.claude-plugin/marketplace.json) points to the two plugin roots. Each has its own `.claude-plugin/plugin.json`, `skills/` directory, tests and changelog.
- [Prefetch](plugins/prefetch/skills/datasets-frontier-prefetch/SKILL.md) owns search, packets, live indexes and citation checks. Use a direct read for a known line. Recheck changed evidence on disk.
- [Bare Agents](plugins/bare-agents/skills/datasets-frontier-bare-agents/SKILL.md) owns worker budgets, review chains, proposal checks and returned patches. For a checked job supply the full path to Prefetch's `job_packet.py`. The optional `context` file and the editable files do different jobs.
- [The catalogue](catalog.json) maps tools to guides, inputs, effects and tests. Consult the relevant entry when needed. [The evidence guide](docs/evidence.md) explains what was measured. [Open experiments](docs/roadmap.md) are proposals.

## Check a change

Record the user’s goal, baseline, files within scope and what must keep working. Preserve working cases and other contributors' changes. Check both ends of a shared change. Resolve skill resources from the actual skill directory, including when testing a plugin in isolation. Keep the plugin manifests, root marketplace and catalogue versions in step.

Run the [offline checks](CONTRIBUTING.md#offline-checks) first. Review the data, tools, models, checks and total budget before a live job. A paid run, applying a patch, installing a plugin, publishing changes and removing files each need the relevant authority.

Keep raw output, indexes and private records outside the checkout. Return the revision, diff, tests, skips and unresolved decisions. Keep a lane available for the agreed working period. Update the affected guide and test when an interface changes.
