# Agent Workflows

This checkout is the one home of two Claude Code plugins, Prefetch and Bare Agents. A project using an installed plugin gets that plugin's files. Keep instructions needed at runtime in its own SKILL.md and references.

## Choose the file that owns the behaviour

- [Marketplace](.claude-plugin/marketplace.json) points to the two plugin roots. Each has its own `.claude-plugin/plugin.json`, `skills/` directory, tests, changelog, history and contributor notes: [Prefetch](plugins/prefetch/.claude/CLAUDE.md), [Bare Agents](plugins/bare-agents/.claude/CLAUDE.md). Read the notes of the plugin you change.
- [Prefetch](plugins/prefetch/skills/datasets-frontier-prefetch/SKILL.md) owns search, packets, live indexes and citation checks. Use a direct read for a known line. Recheck changed evidence on disk.
- [Bare Agents](plugins/bare-agents/skills/datasets-frontier-bare-agents/SKILL.md) owns worker budgets, review chains, proposal checks and returned patches. For a checked job supply the full path to Prefetch's `job_packet.py`. The optional `context` file and the editable files do different jobs.
- [The catalogue](catalog.json) maps tools to guides, inputs, effects and tests. Consult the relevant entry when needed. [The evidence guide](docs/evidence.md) explains what was measured. [Open experiments](docs/roadmap.md) are proposals.
- [The handover contract](docs/architecture.md#the-handover-contract) is the only link between the plugins. Prefetch writes files and starts no agents, and neither plugin imports the other. [Provenance](docs/provenance.md) records what came from the earlier repositories. Do not edit that page by hand, and send no changes to the earlier repositories.

## Check a change

Record the user’s goal, baseline, files within scope and what must keep working. Preserve working cases and other contributors' changes. Check both ends of a shared change. Resolve skill resources from the actual skill directory, including when testing a plugin in isolation. For a new version, change every place in [the version list](CONTRIBUTING.md#bump-a-version).

Links in a plugin's pages stay inside that plugin, and links in a skill's pages stay inside that skill. Use a full GitHub URL for anything else.

Run the [offline checks](CONTRIBUTING.md#offline-checks) first, `tests/test_one_repo.py` included. Then test a [copy of the plugin you changed](CONTRIBUTING.md#test-a-plugin-on-its-own), outside the checkout. Review the data, tools, models, checks and total budget before a live job. A paid run, applying a patch, installing a plugin, publishing changes and removing files each need the relevant authority.

Keep raw output, indexes and private records outside the checkout. Return the revision, diff, tests, skips and unresolved decisions. Keep a [lane](plugins/prefetch/skills/datasets-frontier-prefetch/references/live-directory.md) available for the agreed working period. Update the affected guide and test when an interface changes.
