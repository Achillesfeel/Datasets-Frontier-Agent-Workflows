# Help develop Agent Workflows

A useful first contribution is a small, reproducible failure case. Pick a question from the [research plan](docs/roadmap.md), or identify the exact command, revision, expected behaviour and result. No paid model account is needed for the offline work below.

## Offline checks

Use Python 3.10 or later. Run from the combined repository root.

```sh
python -I -B benchmarks/check.py
python -I -B benchmarks/chart.py
python -I -B plugins/bare-agents/benchmarks/score.py
python -I -B plugins/bare-agents/benchmarks/verify.py
python -I -B demo.py ../frontier-demo-check
python -B -m pytest -q -rs -p no:cacheprovider tests/test_one_repo.py
```

The demo needs a sibling directory that does not exist yet and refuses one that does. The block uses `../frontier-demo-check` so that a `../frontier-demo` left by the README stays as it is. Remove `../frontier-demo-check` yourself before a second run. It prepares an example job and a plan. The input retains the two bugs deliberately. The fixture verifier runs the bundled synthetic programs after checking the fixture digest. Inspect any code changes before running them. The last line needs pytest. It checks that this one repository still holds both plugins and their records together.

For the plugin suites use a development environment with pytest and NumPy. Some optional cases need platform facilities or a local embedding model. Run each suite from its own plugin folder so the two test environments stay separate.

```sh
cd plugins/prefetch
python -B -m pytest -q -rs -p no:cacheprovider tests
cd ../bare-agents
python -B -m pytest -q -rs -p no:cacheprovider tests
```

### Test a plugin on its own

Either plugin can be developed and tested without the other. To prove that, copy its folder out of the checkout and test the copy. Use a new folder for each plugin, with nothing else in it, because the Bare Agents tests use a folder named `prefetch` when one sits beside them.

```sh
mkdir ../prefetch-alone ../bare-agents-alone
cp -R plugins/prefetch ../prefetch-alone/prefetch
cp -R plugins/bare-agents ../bare-agents-alone/bare-agents
(cd ../prefetch-alone/prefetch && python -B -m pytest -q -rs -p no:cacheprovider tests)
(cd ../bare-agents-alone/bare-agents && python -B -m pytest -q -rs -p no:cacheprovider tests)
```

Run that block in a POSIX shell from the combined root. The Bare Agents copy skips the tests that ask Prefetch's real `bridge.py`. They run in the checkout. Run them there after a change to either side of [the handover contract](docs/architecture.md#the-handover-contract):

```sh
cd plugins/bare-agents
python -B -m pytest -q -rs -p no:cacheprovider tests/test_bridge_batch.py tests/test_run_chain.py -k prefetch
```

Each plugin folder also holds its own marketplace file, `.claude-plugin/marketplace.json`, so a copy can be added as a marketplace by its path: `claude plugin marketplace add ../prefetch-alone/prefetch`. That file keeps the earlier marketplace name, so a plugin installed from the copy is listed as `datasets-frontier-prefetch@datasets-frontier-prefetch` or `datasets-frontier-bare-agents@datasets-frontier-bare-agents`. Use it only to test the folder alone. Remove the plugin and the marketplace afterwards with the steps in [Using an existing installation](docs/architecture.md#using-an-existing-installation). Installing from a copy was not run for this guide.

### What GitHub runs

The root workflow, `.github/workflows/check.yml`, runs on every pull request, whatever its base branch, and on pushes to `main`. A newer run for the same pull request cancels the older one. Every job uses Python 3.12 and pytest 9.0.3.

| Job | Runs on | What it runs |
|---|---|---|
| `offline` | Ubuntu | The six [offline checks](#offline-checks), the same commands in the same order |
| `prefetch` | Ubuntu and Windows | Copies `plugins/prefetch` out of the checkout and runs its suite in the copy, with NumPy installed |
| `bare-agents` | Ubuntu and Windows | Copies `plugins/bare-agents` out and runs its suite in the copy. Then runs the handover command above in the checkout |
| `check` | Ubuntu | Needs the three jobs above and fails unless every one passed. It is the one name to require in branch protection |

A [test](tests/test_one_repo.py) holds the `offline` job, the catalogue's list and the block above to the same six commands. No job runs on macOS or on a Python older than 3.12. The last pull requests of the earlier repositories were not run on macOS either, so this workflow does not test the macOS notes in the guides. Each plugin also carries its own workflow file, for a copy of the folder used as its own repository. GitHub does not run those two here. A local pass does not establish a hosted CI result.

## Verify the Claude Code package

From the combined root, validate the three marketplaces and both manifests explicitly. Pointing the validator at a directory containing both kinds of manifest can select only the marketplace.

```sh
claude plugin validate .claude-plugin/marketplace.json --strict
claude plugin validate plugins/prefetch/.claude-plugin/plugin.json --strict
claude plugin validate plugins/bare-agents/.claude-plugin/plugin.json --strict
claude plugin validate plugins/prefetch/.claude-plugin/marketplace.json --strict
claude plugin validate plugins/bare-agents/.claude-plugin/marketplace.json --strict
claude --plugin-dir ./plugins/prefetch --plugin-dir ./plugins/bare-agents plugin details datasets-frontier-prefetch
claude --plugin-dir ./plugins/prefetch --plugin-dir ./plugins/bare-agents plugin details datasets-frontier-bare-agents
```

All five should end with `Validation passed`. Each plugin's contributor notes are at `plugins/<name>/.claude/CLAUDE.md`. They are for contributors, and the installed skill does not rely on them.

Each inventory should show one skill. These local checks use the Claude Code CLI. They do not require starting a paid worker. They verify file discovery, leaving installation and live model behaviour as separate checks. See [the distribution paths](docs/architecture.md#how-claude-code-finds-the-skills).

### Bump a version

This is the one list of places a plugin's version is written. Other pages point here. Change them all in one commit, for the plugin you release.

1. `plugins/<name>/.claude-plugin/plugin.json`, the manifest.
2. `plugins/<name>/.claude-plugin/marketplace.json`, the plugin's own marketplace.
3. `.claude-plugin/marketplace.json`, the root marketplace.
4. `catalog.json`, the `version` of that skill. Leave `source` alone.
5. `README.md`, the table at the top.
6. `plugins/<name>/README.md`, the bold version in the last line.
7. `plugins/<name>/CHANGELOG.md`, a new `## x.y.z` heading at the top.
8. The installed pair. `INSTALLED_PAIRS` in the Bare Agents `examples/prepare.py`, the two version lines in `examples/README.md` beside it, and the pair in `plugins/bare-agents/tests/test_examples.py` name a Bare Agents version with the Prefetch version it expects. The pair for the current Bare Agents version must name the current Prefetch version. A Prefetch release therefore changes a file Bare Agents ships, so release Bare Agents in the same commit: bump it through this list too and add its new pair. Keep the old pairs.

Then run `tests/test_one_repo.py`. It compares all eight places and fails on the first one left behind. Do not edit `docs/provenance.md`, `docs/provenance/*.json` or `source` in the catalogue. They record the earlier repositories as they were on 31 December 2026 and stay at 1.15.4 and 2.8.13.

### What the package checks exercised

This records an earlier check of the package, before the contributor notes and history pages joined the plugin folders. On Windows, Claude Code 2.1.358 recognised one skill per plugin using the local directories alone and together. A versioned test layout held only the files each plugin would receive. The paging example found the companion script in that layout. An isolated copy without the companion asked for an explicit path and planned the job once supplied. A one-shot reader planned from a supplied packet on its own.

All 18 command-line scripts printed usage. Seventeen returned zero for `--help`. The live bridge uses positional arguments, prints its usage text and returns 2 without an index and verb. These checks did not install a plugin into a user's profile or start a paid model.

## Send a focused change

- Read the contributor notes of the plugin you change, for [Prefetch](plugins/prefetch/.claude/CLAUDE.md) or [Bare Agents](plugins/bare-agents/.claude/CLAUDE.md).
- When you edit a skill page, a `SKILL.md`, do not write a dollar sign directly before a digit. When the page loads with arguments, that pair is read as an argument placeholder and swapped for a stray word. Write the amount in words. This rule comes from the Bare Agents 2.1.0 notes. A [test](tests/test_one_repo.py) checks both skill pages.
- Name the problem and affected plugin. Include a small working case beside the failure. If a packet, schema or command changes, check the consumer too.
- Keep the plugins independently usable. Preserve explicit paths for jobs that use a different checkout. Check entry points, examples and versions in [catalog.json](catalog.json). Send changes here. The [earlier repositories](docs/architecture.md#where-the-earlier-repositories-went) are being absorbed into the owner's private archive and take no changes.
- For experiments include the baseline, fixed inputs, checks, repeats, failure counts, setup time and limitations. Use a new study ID or identify exactly which rows you are correcting. Follow the [dataset guide](benchmarks/README.md). Rebuild the chart with `python -I -B benchmarks/chart.py --write` only if its observations change.
- Share only material you have rights to publish. Use synthetic fixtures in place of third-party code, work records and transcripts. Keep prompts containing private data, machine paths, live indexes and configuration outside the checkout.

In your contribution describe the actual result, what you ran, what was skipped and what remains uncertain. Negative results, slower runs and counterexamples are useful.
