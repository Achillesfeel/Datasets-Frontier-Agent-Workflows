# Where the two earlier repositories went

The two standalone repositories are accounted for here: 155 files, 57 pull requests, 67 changelog versions and 10 branches. No file is missing. Two were removed on the owner's say: the nested CI file in each plugin folder, which could never run here.

**51 of the 152 earlier commits are not in this repository's git history:** 21 from Prefetch and 30 from Bare Agents. Their results are in the files here, but the commit objects still live only in the earlier repositories. The earlier repositories are being absorbed into the owner's private archive, and that absorption needs those commits from the earlier repositories themselves. The two JSON files are its hand-over manifest. This repository does not do the absorption and does not name the archive.

| Counted from git | Prefetch | Bare Agents |
|---|---:|---:|
| Commits | 76 | 76 |
| Commits also in this repository's history | 55 | 46 |
| Commits only in the earlier repository | 21 | 30 |
| Pull requests | 29 | 28 |
| Pull requests merged | 28 | 27 |
| Pull requests open as a draft | 1 | 1 |
| Branches | 5 | 5 |
| Tags | 0 | 0 |
| Changelog versions | 33 | 34 |
| Files | 87 | 68 |
| Files identical | 70 | 49 |
| Files adapted | 14 | 16 |
| Files brought | 2 | 2 |
| Files removed | 1 | 1 |
| Files missing | 0 | 0 |

The files are those at the last standalone commits, `d0e8a08` for Prefetch and `2e4a154` for Bare Agents, compared with this repository on 31 December 2026. A file edited here later stays listed as it was that day. Commit ids in this page belong to the earlier repositories. Every pull request description is kept in the JSON as `body`, and every commit's full message as `message`. No pull request had a conversation comment. Review comments on lines of a diff, check logs and wiki pages were not read and are not here.

The same record is kept as data in [prefetch.json](provenance/prefetch.json) and [bare-agents.json](provenance/bare-agents.json).

## The two repositories and what happens next

Each plugin began as a public repository that was also its own marketplace.

| Earlier repository | What it was | Last tip, on `review/skills-and-alignment` | Tip of `main` | Now in |
|---|---|---|---|---|
| Datasets-Frontier-Prefetch | The Prefetch plugin, its tests, benchmarks and history | `d0e8a08` | `80324c1` | [plugins/prefetch](../plugins/prefetch/README.md) |
| Datasets-Frontier-Bare-Agents | The Bare Agents plugin, its tests, benchmarks and history | `2e4a154` | `33818ce` | [plugins/bare-agents](../plugins/bare-agents/README.md) |

The absorption moves the full histories into the owner's private archive first. Only then do the earlier repositories leave public GitHub. Each JSON file says which facts came from git, which from the GitHub API and which are the owner's report, with the date they were read. No script, test or install step here uses the earlier repositories, and no page here links to them. The one exception is a raw trial input, `live-loop/source/job-packets.md` in the [trial records](../benchmarks/trials/2026-12-31-loop/README.md). It is kept byte for byte as the file the trial read, so its one link to the earlier Bare Agents address stays and will stop working.

| Follow-on step | Who starts it | Evidence it needs |
|---|---|---|
| Absorb both earlier repositories into the owner's private archive | The owner, after this integration lands | The manifest is complete: every commit on every branch, every pull request, every file at each tip with its sha256, and the GitHub settings. All pull requests are merged, in the earlier repositories and for this integration. The private archive has received both histories, including the 51 commits that are not here, and they were checked there against the manifest. |

## Fetch the commits that are not here

This works only while the earlier repositories are still on GitHub. This page holds neither address, because both stop working after the absorption. Each command reads the address from `repository.url` in the manifest. Run it from the root of a full clone, with Python 3. On Windows use Git Bash, and `python` if `python3` is absent. It adds references under `earlier-prefetch` and `earlier-bare-agents` and changes no branch or file.

```sh
git fetch "$(python3 -c "import json; print(json.load(open('docs/provenance/prefetch.json'))['repository']['url'])")" '+refs/heads/*:refs/remotes/earlier-prefetch/*' '+refs/pull/*/head:refs/remotes/earlier-prefetch/pull/*'
git fetch "$(python3 -c "import json; print(json.load(open('docs/provenance/bare-agents.json'))['repository']['url'])")" '+refs/heads/*:refs/remotes/earlier-bare-agents/*' '+refs/pull/*/head:refs/remotes/earlier-bare-agents/pull/*'
git rev-list --count --glob=refs/remotes/earlier-prefetch
git rev-list --count --glob=refs/remotes/earlier-bare-agents
```

Each count should print 76. The pull request references matter: the branches alone reached 72 Prefetch commits and 71 Bare Agents commits when this was tried on 31 December 2026. Fetched objects stay in that clone. Keeping them for good is the job of the owner's private archive, not of this repository.

The list of commits is under `commits` in the JSON. Those with `in_combined_history` set to false are the ones to fetch.

## Files

- **Identical:** the same bytes, in the plugin folder.
- **Adapted:** in the plugin folder, with the changes named below.
- **Brought:** absent here before this work, now added.
- **Removed:** left out on the owner's say, for the reason given. Its sha256 stays in the JSON.

### Prefetch files

70 of 87 are identical. Paths are inside `plugins/prefetch/`.

| Folder | Identical files |
|---|---:|
| the plugin folder itself | 3 |
| `.claude-plugin/` | 1 |
| `.github/assets/` | 4 |
| `benchmarks/` | 4 |
| `skills/datasets-frontier-prefetch/evals/big-batch-with-failures/` | 2 |
| `skills/datasets-frontier-prefetch/evals/big-batch-with-failures/graders/` | 7 |
| `skills/datasets-frontier-prefetch/evals/fakebin/` | 1 |
| `skills/datasets-frontier-prefetch/evals/git-subjects-dup-missing-blob/` | 2 |
| `skills/datasets-frontier-prefetch/evals/git-subjects-dup-missing-blob/graders/` | 6 |
| `skills/datasets-frontier-prefetch/evals/paginated-list-size-cap-deadline/` | 2 |
| `skills/datasets-frontier-prefetch/evals/paginated-list-size-cap-deadline/graders/` | 5 |
| `skills/datasets-frontier-prefetch/scripts/` | 15 |
| `tests/` | 18 |

| Earlier file | Status | What changed |
|---|---|---|
| [.claude-plugin/marketplace.json](../plugins/prefetch/.claude-plugin/marketplace.json) | adapted | Listed both plugins. It now lists only this plugin, and the root marketplace lists both. |
| [.claude-plugin/plugin.json](../plugins/prefetch/.claude-plugin/plugin.json) | adapted | Repository and homepage point here. The description is the one this repository already used. |
| [.claude/CLAUDE.md](../plugins/prefetch/.claude/CLAUDE.md) | brought | Brought in as the plugin's contributor memory, kept at .claude/CLAUDE.md in the plugin folder. Paths follow this repository. |
| `.github/workflows/check.yml` | removed | Removed on the owner's say on 31 December 2026. GitHub runs only the workflows at a repository's root, so this file could never run here. The root workflow tests a copy of each plugin folder on its own, on Ubuntu and Windows. The file's content is kept by its sha256 here and in the earlier history. |
| [CHANGELOG.md](../plugins/prefetch/CHANGELOG.md) | adapted | Keeps the standalone wording and, from 1.15.1, sets this repository's account beside it. Links to old commits point here. |
| [README.md](../plugins/prefetch/README.md) | adapted | Install and clone commands use this repository, and example paths start from plugins/prefetch. |
| [benchmarks/README.md](../plugins/prefetch/benchmarks/README.md) | adapted | The study guide and shared data links go to main in place of a pinned commit. Commands run from plugins/prefetch. Two added sentences say the Prefetch 1.7.0 link is history and that the benchmark input is not in this Git history. |
| [docs/HISTORY.md](../plugins/prefetch/docs/HISTORY.md) | brought | Brought in as the plugin's development history. Links to the earlier repositories were repointed so they still work here. |
| [skills/datasets-frontier-prefetch/SKILL.md](../plugins/prefetch/skills/datasets-frontier-prefetch/SKILL.md) | adapted | Adds the handover contract, defines packet, row, lane, holder and receipt at first use, and links to Bare Agents here. The front-matter description changed in meaning: it now promises a head start with gaps to check, where it said everything a job will need. The lane procedure moved to the live directory guide, with a pointer left here. |
| [skills/datasets-frontier-prefetch/references/full-guide.md](../plugins/prefetch/skills/datasets-frontier-prefetch/references/full-guide.md) | adapted | Paths and Bare Agents links are the ones here. Adds what a doer that carries this skill may do, sends lane steps to the live directory guide and gives two rounded figures more exactly. |
| [skills/datasets-frontier-prefetch/references/github-reads.md](../plugins/prefetch/skills/datasets-frontier-prefetch/references/github-reads.md) | adapted | Names the skill folder by its path here. |
| [skills/datasets-frontier-prefetch/references/job-packets.md](../plugins/prefetch/skills/datasets-frontier-prefetch/references/job-packets.md) | adapted | Names the skill folder by its path here and links to Bare Agents here. |
| [skills/datasets-frontier-prefetch/references/live-directory.md](../plugins/prefetch/skills/datasets-frontier-prefetch/references/live-directory.md) | adapted | Paths are the ones here. One procedure now covers a lane from open to close. |
| [skills/datasets-frontier-prefetch/references/local-git.md](../plugins/prefetch/skills/datasets-frontier-prefetch/references/local-git.md) | adapted | Its link follows the packet guide's renamed section, a head start on a job. |
| [skills/datasets-frontier-prefetch/references/meaning-packets.md](../plugins/prefetch/skills/datasets-frontier-prefetch/references/meaning-packets.md) | adapted | Folder path and Bare Agents links are the ones here, and the launcher is named. |
| [skills/datasets-frontier-prefetch/references/packets.md](../plugins/prefetch/skills/datasets-frontier-prefetch/references/packets.md) | adapted | Paths and links are the ones here. Says that a second pass replaces a first packet of the same name and which slice is meant. The section on --for slice and --for job is headed a head start on a job. |
| [tests/test_docs.py](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/039a119/plugins/prefetch/tests/test_docs.py) | adapted | Adds checks that links stay inside the plugin, that no code imports Bare Agents and that the handover contract is present. |

### Bare Agents files

49 of 68 are identical. Paths are inside `plugins/bare-agents/`.

| Folder | Identical files |
|---|---:|
| the plugin folder itself | 3 |
| `.claude-plugin/` | 1 |
| `.github/assets/` | 4 |
| `benchmarks/` | 4 |
| `skills/datasets-frontier-bare-agents/examples/` | 1 |
| `skills/datasets-frontier-bare-agents/examples/loop/` | 3 |
| `skills/datasets-frontier-bare-agents/examples/notice/` | 2 |
| `skills/datasets-frontier-bare-agents/examples/notice/src/` | 2 |
| `skills/datasets-frontier-bare-agents/examples/paging/` | 3 |
| `skills/datasets-frontier-bare-agents/examples/paging/src/` | 2 |
| `skills/datasets-frontier-bare-agents/scripts/` | 10 |
| `tests/` | 14 |

| Earlier file | Status | What changed |
|---|---|---|
| [.claude-plugin/marketplace.json](../plugins/bare-agents/.claude-plugin/marketplace.json) | adapted | Listed both plugins. It now lists only this plugin, and the root marketplace lists both. |
| [.claude-plugin/plugin.json](../plugins/bare-agents/.claude-plugin/plugin.json) | adapted | Repository and homepage point here. The description is the one this repository already used. |
| [.claude/CLAUDE.md](../plugins/bare-agents/.claude/CLAUDE.md) | brought | Brought in as the plugin's contributor memory, kept at .claude/CLAUDE.md in the plugin folder. Paths follow this repository. |
| `.github/workflows/check.yml` | removed | Removed on the owner's say on 31 December 2026. GitHub runs only the workflows at a repository's root, so this file could never run here. The root workflow tests a copy of each plugin folder on its own, on Ubuntu and Windows. The file's content is kept by its sha256 here and in the earlier history. |
| [CHANGELOG.md](../plugins/bare-agents/CHANGELOG.md) | adapted | Keeps the standalone wording and, from 2.8.10, sets this repository's account beside it. Links to old commits point here. |
| [README.md](../plugins/bare-agents/README.md) | adapted | Install and clone commands use this repository, where Prefetch is already beside the plugin. The six-job results are a table. |
| [benchmarks/README.md](../plugins/bare-agents/benchmarks/README.md) | adapted | The study guide and shared data links go to main in place of a pinned commit, with a new link to what was measured. Commands run from this repository's root. One added sentence says the shared data holds the brief study figures as reported. |
| [docs/HISTORY.md](../plugins/bare-agents/docs/HISTORY.md) | brought | Brought in as the plugin's development history. Links to the earlier repositories were repointed so they still work here. |
| [skills/datasets-frontier-bare-agents/SKILL.md](../plugins/bare-agents/skills/datasets-frontier-bare-agents/SKILL.md) | adapted | Adds the handover contract, one recipe table and one rule for applying a result. The study figures moved to the workflow guide. |
| [skills/datasets-frontier-bare-agents/examples/README.md](../plugins/bare-agents/skills/datasets-frontier-bare-agents/examples/README.md) | adapted | Commands start from this repository's root, where both plugins are present. |
| [skills/datasets-frontier-bare-agents/references/chains.md](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/chains.md) | adapted | Paths are the ones here. Calls the four steps tiers, defines tier, workflow, slice and lens, and points to the one rule for applying a result. |
| [skills/datasets-frontier-bare-agents/references/commands.md](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/commands.md) | adapted | Paths and Prefetch links are the ones here. Links the 31 December 2026 trial records. |
| [skills/datasets-frontier-bare-agents/references/complete-loop.md](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/complete-loop.md) | adapted | Links the trial records, asks approval for one cycle at a time, applies edits to the source folder and leaves model choice to the model guide. The earlier guide said to make the gate's reviewer at least as strong as the stage that produced the edits. The combined rewrite left model choice to the model guide and dropped that clause. It is listed for the owner to rule on. |
| [skills/datasets-frontier-bare-agents/references/full-guide.md](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/full-guide.md) | adapted | Folder path and Prefetch links are the ones here. Says how to pick wide packets out before a second launch. |
| [skills/datasets-frontier-bare-agents/references/skilled-agents.md](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/skilled-agents.md) | adapted | Says what the probe is where the approval list first names it. |
| [skills/datasets-frontier-bare-agents/references/synthesis.md](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/synthesis.md) | adapted | Names the skill folder by its path here. |
| [skills/datasets-frontier-bare-agents/references/wide-waves.md](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/wide-waves.md) | adapted | Says that the probe is the paid load check each launch runs before its workers start. |
| [skills/datasets-frontier-bare-agents/references/workflows.md](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/workflows.md) | adapted | Paths are the ones here, commands start from the skill folder and the study figures moved from the skill page are here. |
| [tests/test_docs.py](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/039a119/plugins/bare-agents/tests/test_docs.py) | adapted | Adds the first and last lines of the handover contract to the pinned lines. |

**The marketplace files.** Each standalone repository's `.claude-plugin/marketplace.json` listed both plugins, its own and the companion from the other repository. That pairing is now the [root marketplace](../.claude-plugin/marketplace.json). The file inside each plugin folder lists only its own plugin.

## Pull requests

"In git" means the merge commit is in this repository's history. For the others the change was compared with the files here, and the row names where it is. The version is the first changelog version after the merge that shipped the change. An asterisk marks four pull requests that no changelog entry names. Dates are UTC. Titles are as GitHub shows them.

### Prefetch pull requests

28 merged and 1 open as a draft.

| Number | Title | Merged | Version | Where it is now |
|---:|---|---|---|---|
| 1 | docs: clarify packet selection, live checks and source freshness | 2026-12-22 | 1.9.1 | In git, `22a46c0` |
| 2 | perf: reuse live search work and check quotes against disk | 2026-12-22 | 1.9.2 | In git, `290e729` |
| 3 | docs: restore operating conventions cut from the Prefetch guides | 2026-12-22 | 1.10.0* | In git, `4bebf07` |
| 4 | feat: Prefetch 1.10.0, exact evidence and a live index that survives failures | 2026-12-22 | 1.10.0 | In git, `b17f8a3` |
| 5 | Prefetch 1.11.0: a second review's fixes and safer defaults | 2026-12-22 | 1.11.0 | In git, `a49cc0d` |
| 6 | Prefetch 1.11.1 | 2026-12-23 | 1.11.1 | In git, `16ac090` |
| 7 | fix: Prefetch 1.11.2, search on the graphics card by default | 2026-12-23 | 1.11.2 | In git, `ebbbcfa` |
| 8 | Prefetch 1.11.3 | 2026-12-23 | 1.11.3 | In git, `78a7b07` |
| 9 | ci: run this repo's own checks on GitHub | 2026-12-23 | 1.11.4* | In git, `ddb340f` |
| 10 | Prefetch 1.11.4 | 2026-12-23 | 1.11.4 | In git, `35766fc` |
| 11 | Prefetch 1.12.0 | 2026-12-23 | 1.12.0 | In git, `e721caf` |
| 12 | Prefetch 1.12.1 | 2026-12-23 | 1.12.1 | In git, `dce3822` |
| 13 | Prefetch 1.12.2 | 2026-12-24 | 1.12.2 | In git, `759cb30` |
| 14 | Simplify the tests and the docs | 2026-12-24 | 1.13.0 | In git, `ee433bf` |
| 15 | Prefetch 1.13.0 | 2026-12-24 | 1.13.0 | In git, `1203463` |
| 16 | Prefetch 1.13.1 | 2026-12-25 | 1.13.1 | In git, `37b24d1` |
| 17 | Prefetch 1.13.2 | 2026-12-25 | 1.13.2 | In git, `bcf955d` |
| 18 | fix: lane.py close --page no longer writes over files | 2026-12-28 | 1.14.0 | In git, `4043c2a` |
| 19 | fix: lane.py close stops only the holder its own open started | 2026-12-28 | 1.14.0 | In git, `e6bd4df` |
| 20 | fix: lane.py close says which wait ran out and for how long | 2026-12-28 | 1.14.0 | In git, `3ee1c40` |
| 21 | fix: Prefetch 1.14.0 | 2026-12-28 | 1.14.0 | In git, `cb950f2` |
| 22 | fix: holder, lane and packet checks found after 1.14.0 | 2026-12-28 | 1.15.0 | In git, `2f2739c` |
| 23 | Skill page: a checked patch that deletes a file waits for the user's yes | 2026-12-29 | 1.14.1 | In git, `508f67b` |
| 24 | Release 1.15.0: the checks found after 1.14.0 | 2026-12-29 | 1.15.0 | In git, `c1da3da` |
| 25 | Clarify when Prefetch can widen a reader packet | 2026-12-30 | 1.15.1 | [full-guide.md](../plugins/prefetch/skills/datasets-frontier-prefetch/references/full-guide.md) |
| 26 | Release Prefetch 1.15.1 | 2026-12-30 | 1.15.1 | [plugin.json](../plugins/prefetch/.claude-plugin/plugin.json) |
| 27 | Prefetch 1.15.2 — trace the search history and clarify Claude Code paths | 2026-12-30 | 1.15.2 | [HISTORY.md](../plugins/prefetch/docs/HISTORY.md), [CLAUDE.md](../plugins/prefetch/.claude/CLAUDE.md), [SKILL.md](../plugins/prefetch/skills/datasets-frontier-prefetch/SKILL.md) |
| 28 | Prefetch 1.15.3 — keep check reports in the job and clarify index freshness | 2026-12-30 | 1.15.3 | [meaning-packets.md](../plugins/prefetch/skills/datasets-frontier-prefetch/references/meaning-packets.md), [live-directory.md](../plugins/prefetch/skills/datasets-frontier-prefetch/references/live-directory.md) |
| 29 | Prefetch 1.15.4: say how answers were matched and restore guide lessons | open draft | 1.15.4 | [questions.py](../plugins/prefetch/skills/datasets-frontier-prefetch/scripts/questions.py), [holder.py](../plugins/prefetch/skills/datasets-frontier-prefetch/scripts/holder.py), [test_docs.py](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/039a119/plugins/prefetch/tests/test_docs.py) |

### Bare Agents pull requests

27 merged and 1 open as a draft.

| Number | Title | Merged | Version | Where it is now |
|---:|---|---|---|---|
| 1 | docs: clarify worker budgets, verification and Prefetch workflows | 2026-12-22 | 2.5.1 | In git, `7613af5` |
| 2 | fix: bound skill discovery and verify workflow charges | 2026-12-22 | 2.5.2 | In git, `49ab4d8` |
| 3 | docs: restore operating conventions cut from the Bare Agents guides | 2026-12-22 | 2.6.0* | In git, `1f6d8ae` |
| 4 | feat: Bare Agents 2.6.0, checked patches from a brief, a model ladder and resume | 2026-12-22 | 2.6.0 | In git, `caa6c2b` |
| 5 | Bare Agents 2.7.0: a second review's fixes and safer defaults | 2026-12-22 | 2.7.0 | In git, `dc481c4` |
| 6 | Bare Agents 2.7.1 | 2026-12-23 | 2.7.1 | In git, `15f4a7a` |
| 7 | Bare Agents 2.7.2 | 2026-12-23 | 2.7.2 | In git, `e7a6239` |
| 8 | ci: run this repo's own checks on GitHub | 2026-12-23 | 2.7.3* | In git, `56aa77c` |
| 9 | Bare Agents 2.7.3 | 2026-12-23 | 2.7.3 | In git, `d845941` |
| 10 | Bare Agents 2.8.0 | 2026-12-23 | 2.8.0 | In git, `318f702` |
| 11 | Bare Agents 2.8.1 | 2026-12-23 | 2.8.1 | In git, `ed59ccd` |
| 12 | Bare Agents 2.8.2 | 2026-12-24 | 2.8.2 | In git, `1b533f3` |
| 13 | Bare Agents 2.8.3: say when to use it in plain words | 2026-12-24 | 2.8.3 | In git, `12df774` |
| 14 | Simplify the tests and the docs | 2026-12-24 | 2.8.4 | In git, `2d10195` |
| 15 | Bare Agents 2.8.4 | 2026-12-24 | 2.8.4 | In git, `94b4877` |
| 16 | Bare Agents 2.8.5 | 2026-12-25 | 2.8.5 | In git, `d049408` |
| 17 | Bare Agents 2.8.6 | 2026-12-25 | 2.8.6 | In git, `d0b2ba5` |
| 18 | Bare Agents 2.8.7: a run answered by a swapped model is not counted as done | 2026-12-27 | 2.8.7 | In git, `931d8e6` |
| 19 | Skill page: a checked patch that deletes a file waits for the user's yes | 2026-12-29 | 2.8.8 | In git, `128e231` |
| 20 | Workers: free an unresumable check's name, keep early children in the job, pass deny rules, name a billed API key | 2026-12-30 | 2.8.9 | In git, `9c38f1f` |
| 21 | Bare Agents 2.8.9 | 2026-12-30 | 2.8.9 | In git, `27a8b39` |
| 22 | Clarify the one wider packet handoff | 2026-12-30 | 2.8.10 | [commands.md](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/commands.md), [full-guide.md](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/full-guide.md) |
| 23 | Require completed adoption before reusing a copied batch | 2026-12-30 | 2.8.10 | [workflow.py](../plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/workflow.py), [test_workflow.py](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/039a119/plugins/bare-agents/tests/test_workflow.py) |
| 24 | Release Bare Agents 2.8.10 | 2026-12-30 | 2.8.10 | [test_calibrate.py](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/039a119/plugins/bare-agents/tests/test_calibrate.py) |
| 25 | Bare Agents 2.8.11 — preserve completed work and document the worker history | 2026-12-30 | 2.8.11 | [HISTORY.md](../plugins/bare-agents/docs/HISTORY.md), [CLAUDE.md](../plugins/bare-agents/.claude/CLAUDE.md), [run_chain.py](../plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/run_chain.py) |
| 26 | Bare Agents 2.8.12 — correct the retry, cost and timeout guidance | 2026-12-30 | 2.8.12 | [run_oneshot.py](../plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/run_oneshot.py), [chains.md](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/chains.md) |
| 27 | Document what survives worktree and clone cleanup | 2026-12-30 | 2.8.13* | [commands.md](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/commands.md) |
| 28 | Bare Agents 2.8.13: receipt digests, plan warnings and restored guide lessons | open draft | 2.8.13 | [run_oneshot.py](../plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/run_oneshot.py), [complete-loop.md](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/complete-loop.md), [test_docs.py](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/039a119/plugins/bare-agents/tests/test_docs.py) |

Prefetch 29 and Bare Agents 28 were never merged into the earlier `main`. Their files are here.

## Changelog versions

**Prefetch, 33 versions**, in its [changelog](../plugins/prefetch/CHANGELOG.md).

- With a heading of their own (22): 1.9.0, 1.9.1, 1.9.2, 1.10.0, 1.11.0, 1.11.1, 1.11.2, 1.11.3, 1.11.4, 1.12.0, 1.12.1, 1.12.2, 1.13.0, 1.13.1, 1.13.2, 1.14.0, 1.14.1, 1.15.0, 1.15.1, 1.15.2, 1.15.3, 1.15.4.
- Together in the section 1.0.0 to 1.7.0 (11): 1.0.0, 1.0.1, 1.0.2, 1.2.0, 1.3.0, 1.4.0, 1.4.1, 1.4.3, 1.5.0, 1.6.0, 1.7.0. Their full notes are in this repository's history: `git show 106b91d:CHANGELOG.md`.
- Standalone wording taken from a commit that is not here: 1.15.1, 1.15.2, 1.15.3, 1.15.4. The changelog keeps that wording.

**Bare Agents, 34 versions**, in its [changelog](../plugins/bare-agents/CHANGELOG.md).

- With a heading of their own (22): 2.5.0, 2.5.1, 2.5.2, 2.6.0, 2.7.0, 2.7.1, 2.7.2, 2.7.3, 2.8.0, 2.8.1, 2.8.2, 2.8.3, 2.8.4, 2.8.5, 2.8.6, 2.8.7, 2.8.8, 2.8.9, 2.8.10, 2.8.11, 2.8.12, 2.8.13.
- Together in the section 1.0.0 to 2.2.0 (12): 1.0.0, 1.0.1, 1.0.2, 1.1.0, 1.3.0, 1.4.0, 1.5.0, 1.5.1, 1.5.3, 2.0.0, 2.1.0, 2.2.0. Their full notes are in this repository's history: `git show b02cf28:CHANGELOG.md`.
- Standalone wording taken from a commit that is not here: 2.8.1, 2.8.10, 2.8.11, 2.8.12, 2.8.13. The changelog keeps that wording.

The commit with the longest account of every version is `full_notes_commit` in the JSON. The last versions, 1.15.4 and 2.8.13, are unreleased and still being added to.

## Branches

`main` was the default branch in both. Every other branch was checked against it. These are the branches that still existed on 31 December 2026. Branches deleted after a merge are covered by their pull requests.

### Prefetch branches

| Branch | Tip | Commits not on main | Outcome |
|---|---|---:|---|
| `main` | `80324c1` | 0 | Default branch. |
| `publish/prefetch-1.15.1` | `44d2e27` | 1 | Superseded by the squash commit of pull request 26, whose files are byte for byte the same. |
| `review/guide-corrections` | `deda53b` | 0 | Merged by pull request 28. |
| `review/skill-history` | `2e015d7` | 0 | Merged by pull request 27. |
| `review/skills-and-alignment` | `d0e8a08` | 8 | Unique work, brought. It was never merged into the earlier main: pull request 29 is still an open draft. |

Commits on `publish/prefetch-1.15.1` that are not on `main`:

- `44d2e27` Release Prefetch 1.15.1

Commits on `review/skills-and-alignment` that are not on `main`:

- `3d08974` Start the holder's worker with -B so no bytecode lands in the skill folder
- `b08e81e` Say whether check matched answers by digest or by name only
- `be2a270` Restore the lessons the 1.15.2 guide rewrite dropped
- `e651506` Prefetch 1.15.4
- `92907b1` Choose the receipt route for each batch, and tighten the plan warnings
- `2b1ba51` Correct guide wording the fresh review found too strong or out of order
- `319c4b9` Surface complete answers that list missing context, and say what a rerun does
- `d0e8a08` Pin the Prefetch lesson lines with a test

### Bare Agents branches

| Branch | Tip | Commits not on main | Outcome |
|---|---|---:|---|
| `main` | `33818ce` | 0 | Default branch. |
| `publish/bare-agents-2.8.10` | `1202b16` | 2 | Superseded by the squash commit of pull request 24, whose files are byte for byte the same. |
| `review/guide-corrections` | `ee0d6e9` | 0 | Merged by pull request 26. |
| `review/skill-history` | `cd73d5c` | 0 | Merged by pull request 25. |
| `review/skills-and-alignment` | `2e4a154` | 10 | Unique work, brought. It was never merged into the earlier main: pull request 28 is still an open draft. |

Commits on `publish/bare-agents-2.8.10` that are not on `main`:

- `930be15` Isolate the missing-memory test from host cgroup readings
- `1202b16` Release Bare Agents 2.8.10

Commits on `review/skills-and-alignment` that are not on `main`:

- `729dae5` Start the chain's launcher with -B so no bytecode lands in the skill folder
- `9ea5036` Record what each one-shot receipt is about, and name the packets in the plan
- `9c00fd5` Restore the lessons the 2.8.11 guide rewrite dropped
- `bda524b` Bare Agents 2.8.13
- `c084bb0` Keep the one-reader example's answers out of the checkout
- `5c07bea` Choose the receipt route for each batch, and tighten the plan warnings
- `c1a8bfe` Correct guide wording the fresh review found too strong or out of order
- `5fa735b` Surface complete answers that list missing context, and say what a rerun does
- `8ad27b0` Keep an earlier answer through a rerun, pin the lesson lines and write up the complete loop
- `2e4a154` Add a drift check and an adoption gate to the complete loop

### One commit that was never published

A comment in [test_questions.py](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/039a119/plugins/prefetch/tests/test_questions.py) names Bare Agents commit `a89d57b`. It is in neither earlier repository and not in this one, so there is nothing to fetch. Bare Agents 2.8.13 is the first release that writes the receipt fields the comment describes. See the [Bare Agents history](../plugins/bare-agents/docs/HISTORY.md).

## Settings on GitHub

| Setting | Prefetch | Bare Agents | How it is known |
|---|---|---|---|
| Description | Find the code behind a question. Reuse a local RAM index, pack numbered evidence and verify quotes against live files. Python and Claude Code. | Plan Claude Code workers, compare independent patches and replay counterexamples with local checks. Free plans, bounded runs and reviewable output. | Read from GitHub on 31 December 2026 |
| Topics | claude-code, claude-code-plugin, code-search, context-engineering, developer-tools, local-first, python, semantic-search | agent-orchestration, ai-agents, claude-code, claude-code-plugin, code-review, developer-tools, python, testing | Read from GitHub on 31 December 2026 |
| Issues | 0 | 0 | Read from GitHub on 31 December 2026 |
| Wiki | On | On | Read from GitHub on 31 December 2026. Whether it holds any page is not verified |
| Tags | 0 | 0 | Counted from git |
| Releases | 0 | 0 | The owner's report, not checked here |
| Protection of `main` | One required check, `check` | One required check, `check` | The owner's report, not checked here |

## Using the JSON

Both files have the same shape. Full commit ids are the keys that join the lists. No author or committer name is recorded. Commit messages and pull request descriptions are kept as written, and a few quote the owner by first name.

| Field | What it holds |
|---|---|
| `format_version`, `about` | The version of this shape, now 1, and one sentence on scope |
| `repository` | Earlier name and address, kept as recorded facts, `main`, the last commit as `tip`, the commit imported here as `imported_commit`, `combined_folder` and `recorded_on` |
| `github` | The settings above, and the pull request totals with the numbers of the open drafts |
| `counts` | One number per list below, plus commits in this history, pull requests by state and files by status |
| `commits` | Every commit on every branch and pull request head: `sha`, `date` and `author_date` in UTC, `subject`, the full `message`, `tree`, `parents`, `branches`, `pull_request` or null, `on_main`, `on_tip` and `in_combined_history` |
| `pull_requests` | `number`, `title`, `title_source`, `state`, `draft`, `url`, `created_at`, `merged_at`, `merge_method`, `merge_commit`, `merge_commit_in_combined_history`, `head_commit`, `commits` as a count, `version`, `changelog_heading_at_merge`, `changelog_entry` and `represented_in`. From GitHub also `closed_at`, `labels`, `conversation_comments` as a count, the description as `body`, and `body_sha256`, the sha256 of `body` as UTF-8. `title_in_git` appears where git and GitHub differ. `head_tree_equals_merge_tree` says the merged files equal the branch's |
| `branches` | `name`, `tip`, `tip_on_main`, `commits_not_on_main`, `pull_request`, `tree_equals_merge_commit`, `outcome` and `represented_in` |
| `tags` | Empty in both |
| `versions` | `version`, `own_heading`, `represented_in`, `full_notes_commit` and `full_notes_in_combined_history` |
| `files` | Earlier `path`, `sha256`, `bytes`, `git_blob` and `mode` of the earlier file, `status`, `combined_path`, and `reason` unless identical |
| `files_at_other_tips` | For every other branch tip: `branch`, `tip` and `files`, each with `path`, `sha256`, `bytes`, `git_blob` and `mode` |
| `sources` | `read_on`, the date everything was read, then which facts came from `git`, which from the `github_api`, which are the `owner_report`, and what was `not_read` |
| `absorption` | One sentence on what the manifest is for |

For an import, load `commits` first, then `pull_requests`, `branches`, `versions`, `files` and `files_at_other_tips`. Use the plugin name with `number`, `name`, `version` or `path` as the key, because both repositories use the same pull request numbers and many of the same paths. `sha256` describes the earlier file, not the one here.
