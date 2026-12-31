# Help develop Agent Workflows

A useful first contribution is a small, reproducible failure case. Pick a question from the [research plan](docs/roadmap.md), or identify the exact command, revision, expected behaviour and result. No paid model account is needed for the offline work below.

## Offline checks

Use Python 3.10 or later. Run from the combined repository root.

```sh
python -I -B benchmarks/check.py
python -I -B benchmarks/chart.py
python -I -B plugins/bare-agents/benchmarks/score.py
python -I -B plugins/bare-agents/benchmarks/verify.py
python -I -B demo.py ../frontier-demo
```

Choose a new sibling directory for the demo. It prepares an example job and a plan. The input retains the two bugs deliberately. The fixture verifier runs the bundled synthetic programs after checking the fixture digest. Inspect any code changes before running them.

For the plugin suites use a development environment with pytest and NumPy. Some optional cases need platform facilities or a local embedding model. Run each suite from its own plugin folder so the two test environments stay separate.

```sh
cd plugins/prefetch
python -B -m pytest -q -rs -p no:cacheprovider tests
cd ../bare-agents
python -B -m pytest -q -rs -p no:cacheprovider tests
```

The imported workflow files live under each plugin, where GitHub does not run them. The root workflow, `.github/workflows/check.yml`, runs the offline checks and both plugin suites on a pull request and on `main`. A local pass does not establish a hosted CI result.

## Verify the Claude Code package

From the combined root, validate the marketplace and both manifests explicitly. Pointing the validator at a directory containing both kinds of manifest can select only the marketplace.

```sh
claude plugin validate .claude-plugin/marketplace.json --strict
claude plugin validate plugins/prefetch/.claude-plugin/plugin.json --strict
claude plugin validate plugins/bare-agents/.claude-plugin/plugin.json --strict
claude --plugin-dir ./plugins/prefetch --plugin-dir ./plugins/bare-agents plugin details datasets-frontier-prefetch
claude --plugin-dir ./plugins/prefetch --plugin-dir ./plugins/bare-agents plugin details datasets-frontier-bare-agents
```

Each inventory should show one skill. These local checks use the Claude Code CLI. They do not require starting a paid worker. They verify file discovery, leaving installation and live model behaviour as separate checks. If changing either distributed skill, keep its patch version consistent in both marketplaces, its plugin manifest and the catalogue. See [the distribution paths](docs/architecture.md#how-claude-code-finds-the-skills).

### What the package checks exercised

On Windows, Claude Code 2.1.358 recognised one skill per plugin using the local directories alone and together. A versioned test layout held only the files each plugin would receive. The paging example found the companion script in that layout. An isolated copy without the companion asked for an explicit path and planned the job once supplied. A one-shot reader planned from a supplied packet on its own.

All 18 command-line scripts printed usage. Seventeen returned zero for `--help`. The live bridge uses positional arguments, prints its usage text and returns 2 without an index and verb. These checks did not install a plugin into a user's profile or start a paid model.

## Send a focused change

- Name the problem and affected plugin. Include a small working case beside the failure. If a packet, schema or command changes, check the consumer too.
- Keep the plugins independently usable. Preserve explicit paths for jobs that use a different checkout. Check entry points, examples and versions in [catalog.json](catalog.json).
- For experiments include the baseline, fixed inputs, checks, repeats, failure counts, setup time and limitations. Use a new study ID or identify exactly which rows you are correcting. Follow the [dataset guide](benchmarks/README.md). Rebuild the chart with `python -I -B benchmarks/chart.py --write` only if its observations change.
- Share only material you have rights to publish. Use synthetic fixtures in place of third-party code, work records and transcripts. Keep prompts containing private data, machine paths, live indexes and configuration outside the checkout.

In your contribution describe the actual result, what you ran, what was skipped and what remains uncertain. Negative results, slower runs and counterexamples are useful.
