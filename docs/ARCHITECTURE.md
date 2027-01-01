# Architecture

The [wiring drawings](WIRING.md) show where a request enters, what each stage hands off and which paths are optional. The [task map](../README.md#pick-the-next-step) gives the corresponding commands.

```text
Your request → useful next result
  Commands or GitHub data → batch / gh
  Checkout and source     → prefetch / lane / files
  A handoff packet        → pack
  An answer or draft      → trace / send → crew
  Work in a folder        → doers
  A checked repair        → loop → crew
  A joined build          → build → loop
  A previous result       → db
```

## Host entry points

| Entry | What starts | Where it goes |
| --- | --- | --- |
| Codex project skills | The chat chooses a checkout read, packet, evidence lookup or worker route | The local status and payload helper, or an explicit project script call. [Codex entry points](codex-entry-points.md) |
| Claude Code helper | The chat calls a helper tool | `serve.py` routes the request to the applicable script. |
| Claude Code hooks | Session start, a submitted prompt or a matching Git tool call | The first two reach `hook.py`. The post-push handler reaches `pushed.py`. [Registered events](../plugins/frontier-loadout/hooks/hooks.json) |
| Direct CLI | A named command or an existing result | The requested script returns its own output and exit status. |

## Script contracts

| Script | Takes | Returns or changes | Current connection |
|---|---|---|---|
| [`serve.py`](../plugins/frontier-loadout/scripts/serve.py) | An MCP request with tool arguments | A tool result under the chat's paid-tool allowance | Claude Code plugin helper |
| [`hook.py`](../plugins/frontier-loadout/scripts/hook.py) | A Claude Code session-open or message event | A request to start indexing, checkout status or nearby source snippets | Claude plugin registration in `hooks/hooks.json`, with `lane.py` for the index |
| [`pushed.py`](../plugins/frontier-loadout/scripts/pushed.py) | A Claude Code event after a `git push`, or a project folder | Nothing when the tests pass. What failed, to the chat, when they do not | Claude plugin registration in `hooks/hooks.json` |
| [`batch.py`](../plugins/frontier-loadout/scripts/batch.py) | Commands, file reads and any step or wave order | Output from the batch and what failed or did not run | `burst`, `prefetch.py` |
| [`gh.py`](../plugins/frontier-loadout/scripts/gh.py) | GitHub endpoints or a repository pull-request query | The requested GitHub data or a PR table | `burst` |
| [`wave.py`](../plugins/frontier-loadout/scripts/wave.py) | `OWNER/REPO@BRANCH` and a folder | An ordinary git copy, with each big file checked against GitHub's fingerprint | `burst` |
| [`prefetch.py`](../plugins/frontier-loadout/scripts/prefetch.py) | A project and optional question, reads or commands | Checkout status, index progress, requested results and visible failures, with a packet scoped to this call | `preload`, `lane.py`, `batch.py`, `pack.py` |
| [`lane.py`](../plugins/frontier-loadout/scripts/lane.py) | A named project and a search, exact path, coverage check or lifecycle command | Index status, matching snippets, named source lines or the search coverage of named files | Search and context for `prefetch.py`, `hook.py`, `pack.py` and workers |
| [`files.py`](../plugins/frontier-loadout/scripts/files.py) | A folder and optionally a second folder | Sizes and duplicate or comparison information | A folder inventory from `preload` |
| [`pack.py`](../plugins/frontier-loadout/scripts/pack.py) | A project with named places, text globs or a question | One or more packets. A question by meaning needs an open lane | `payload`, `prefetch.py`, `send.py`, `loop.py` |
| [`send.py`](../plugins/frontier-loadout/scripts/send.py) | A request and packets, or a project and files to pack | Worker answers, partial returns and run accounting | `bare-worker`, file-by-file `bare-worker-swarm`, the helper's `write` and file-based `ask` |
| [`trace.py`](../plugins/frontier-loadout/scripts/trace.py) | A project and questions to trace | Short answers with source references and a run result | `bare-worker-ask`, the helper's project `ask` |
| [`loop.py`](../plugins/frontier-loadout/scripts/loop.py) | A brief, optional project context and a check for a checked fix | Candidate output, findings or files and recorded checks | `bare-worker-fix`, `bare-worker-swarm`, `build.py` |
| [`build.py`](../plugins/frontier-loadout/scripts/build.py) | A brief for a multi-piece job and an optional check | A staged build, its files, review and progress records | `bare-worker-build`, with `loop.py` for checked rounds |
| [`doers.py`](../plugins/frontier-loadout/scripts/doers.py) | A task, assigned folders or project copies and an optional skill | Tool-enabled worker returns and any edits in their assigned folders | `skilled-worker` |
| [`crew.py`](../plugins/frontier-loadout/scripts/crew.py) | A model, brief and optional project lookups from its caller | The worker answer, usage and any reported limits | Worker launcher and shared code for `trace.py`, `loop.py`, `send.py`, `doers.py` and `build.py` |
| [`db.py`](../plugins/frontier-loadout/scripts/db.py) | A current script name, a current or earlier skill name, search terms, SQL or a request for recent runs | Live script details with evidence, research rows or local receipts when available | Reads shipped `frontier.db` and optionally the local runs database |

## Repository tools

| Tool | What it does |
| --- | --- |
| [`tools/codex_local.py`](../tools/codex_local.py) | Reads a checkout's Git status or assembles a byte-limited packet from named tracked files. The packet records the checkout revision. |
| [`tools/update_script_catalogue.py`](../tools/update_script_catalogue.py) | Refreshes the shipped script map, aliases and evidence links. The catalogue is read through `db.py --script`. |

- **Skills** hold the moment and the commands. **Scripts** hold the work. The standalone commands describe their arguments with `--help`.
- **`frontier.db`** ships with the script list, skill names, evidence links and historical findings. `db.py --script NAME` uses those links. Your runs are in the separate local `~/.frontier/runs.db`. [Look up the evidence](../research/EVIDENCE.md#look-up-the-evidence-for-a-part)
- **Results land in a folder of their own.** `loop.py --apply FOLDER` puts files into the project. The run records completed writes for the resolved destination in `applied.sqlite`. Undo uses those records to revert only files that still match what was applied. It reports skipped paths, including older runs that lack an application record. A file-producing run records the checkout baseline before workers start. A resumed build keeps that baseline. Apply leaves files alone when they have changed or been removed since the baseline. Apply and undo report destinations that resolve outside the project and leave them alone. [Undo proof](../research/EVIDENCE.md#undo-preserves-later-work)
- **The bare-worker-build returns a staged result.** It reports which checks and reviews ran and any open items. The published or installed state is separate from those results.

For a named file that matters, use `lane.py coverage PROJECT PATH` with the lane open. `indexed` means it has searchable chunks. `excluded-by-size` includes the byte count and size limit. `no-searchable-text` includes files such as binaries. `not-listed` means the path is outside the current inventory. An exact source read or named `pack.py` range can carry needed text from a file the search omitted. [Larger-file proof](../research/EVIDENCE.md#checking-a-large-file)

The wait budget on `lane.py open` covers startup and readiness. Exit 3 means the caller's wait ended and the holder is still starting or its reply was late. A later status or open call can pick up the result. [Wait proof](../research/EVIDENCE.md#bounded-lane-startup)

## Checked worker rounds

`loop.py` takes the brief and an optional checkout and check command. It can try individual repair candidates before using a full round. A full round plans, scouts, checks source and assembles candidates. The configured check can run in a copy, and the review feeds open points into the next round. The run folder holds the best available result and its status, including when it stops before passing. [Check and build drawings](WIRING.md) · [Proof and limits](../STATUS.md)
