# Frontier Loadout

Frontier Loadout gives Claude Code and Codex ways to read a checkout, search for source, pack evidence for a handoff, and send a bounded job to a worker. A result can be a few source lines, the output from a batch, a packet, or a worker's answer, draft or checked patch.

[Wiring drawings](docs/WIRING.md) · [Script architecture](docs/ARCHITECTURE.md) · [Local speed checks](research/EVIDENCE.md#local-script-and-handoff-checks) · [Install](#install)

## Pick the next step

| Say it like this | Take this route | What comes back |
|---|---|---|
| **“Read lines 40–65 of this file.”** | Read the named source directly. With a lane already open, use `lane.py read PROJECT PATH:40-65`. | The requested lines. |
| **“Where is the fee set?”** | Use the plugin's `find` tool in Claude, or run `lane.py open PROJECT` followed by `lane.py ask PROJECT "where is the fee set"`. | Matching paths and lines from the warm index. `lane.py coverage` explains what search can see for a named file. |
| **“Pack these sources for the next chat.”** | Use `payload` with `codex_local.py payload` for exact tracked files or `pack.py` for a range, related code, callers or tests. | A packet to hand off with the original request. A search result can also supply the source range. |
| **“Draft a test from this packet.”** | Use `bare-worker` with `send.py`. For separate questions that need source tracing, use `bare-worker-ask` with `trace.py`. | A draft to run and review, or short answers with source references. |
| **“Run these checks and show me the results.”** | Use `burst` with `batch.py` or send a batch of GitHub lookups with `gh.py`. | Command output, requested file reads or GitHub results, together. |
| **“Start work while the large files download.”** | Use `burst` with `wave.py OWNER/REPO@BRANCH --to FOLDER`. | A small-file readiness message, then the result of the whole checkout. |
| **“Get across this checkout.”** | Use `preload` with `prefetch.py`. | Checkout status, index progress and any requested searches, reads or commands. |
| **“What fills this folder, or what’s only here?”** | Use `files.py FOLDER` for an inventory or add `--against OTHER` to compare copies by content. | File sizes, duplicate space or files unique to the first folder. |
| **“Fix this failing check.”** | Use `bare-worker-fix` with `loop.py`. The same script drives `bare-worker-swarm` for a set of readings that need synthesizing. | A candidate patch and check result, or a combined answer. `send.py --read` can return readings by file. |
| **“Build and check these pieces together.”** | Use `bare-worker-build` with `build.py`. Use `skilled-worker` with `doers.py` for independent work in assigned folders. | Staged files and check results, or changes and a return from each assigned folder. |
| **“Which script does this, and what was measured?”** | Run `db.py --script NAME` with a script name or a skill alias from the catalogue. | The current route, a working example and any linked evidence. |

A bare worker gets a request and its packet in a fresh model run. A skilled worker gets tools in an assigned folder and can use a supplied skill. A direct read, a search or a checked packet can be the whole job. When a search misses a file you need, read its source directly or pass the named range to the packer. [Coverage and exact-read proof](research/EVIDENCE.md#checking-a-large-file)

### Try a local handoff

From a Loadout checkout with Python and Git available, package its tracked licence file.

```sh
python -B tools/codex_local.py payload . LICENSE
```

The JSON includes the checkout revision and whether the working tree is clean, plus a `files` entry whose `path` is `LICENSE` and whose `text` starts with `MIT License`. [Codex commands and larger ranges](docs/codex-entry-points.md)

## Install

### Claude Code

```text
/plugin marketplace add Achillesfeel/Frontier-Loadout
/plugin install frontier-loadout@frontier-loadout
```

The plugin needs Claude Code, Python 3.10 or later, and Git. Where Python is called `python3`, set `FRONTIER_PYTHON=python3` for the helper. For meaning search as well as word search, clone the repository and run this from its root once on each computer.

```sh
python plugins/frontier-loadout/scripts/lane.py setup .
```

The plugin adds `burst`, `find`, `ask`, `write` and `fix` beside Bash. The session hook starts warming the checkout. The prompt hook adds source when it matches most of what a message says, and gives a chat each place once. After a push, the third hook watches GitHub checks when available or runs the project tests on a clean copy of the pushed revision. It reports failures.

From the repository root, run `python -B plugins/frontier-loadout/scripts/pushed.py PROJECT` to see what the push hook would do. Its `--use "COMMAND"` option sets the test command and `--use ""` disables that command. Run `python -B plugins/frontier-loadout/scripts/hook.py off` to switch off the hooks, or disable the plugin to switch off the tools too. [Runbook](docs/RUNBOOK.md)

Index data stays local under `~/.frontier`. The paid worker tools use your Claude sign-in or key and send the project context their task needs. The helper's per-chat allowance defaults to US$2, configurable with `FRONTIER_CAP_USD`. Direct worker scripts have their own `--cap-usd` options. [Worker routes](docs/ARCHITECTURE.md#script-contracts)

### Codex checkout

Open the Loadout checkout in Codex. Its project skills cover checkout status, source and file selection, evidence lookup, and worker handoffs. The standalone worker scripts use Claude Code as their transport. [Codex entry points](docs/codex-entry-points.md)

## Add the shortcuts to a project

```md
Use Frontier Loadout when a batch, project search, handoff packet or worker would help finish the job. For a known file or one simple question, a direct read may be enough.
The skills: `frontier-loadout:burst`, `frontier-loadout:preload`, `frontier-loadout:payload`, `frontier-loadout:bare-worker`, `frontier-loadout:bare-worker-ask`, `frontier-loadout:bare-worker-fix`, `frontier-loadout:bare-worker-swarm`, `frontier-loadout:bare-worker-build`, `frontier-loadout:skilled-worker`.
```

## Where to go

| For | Open |
|---|---|
| Current proof and open gaps | [Status](STATUS.md) · [Extras](EXTRAS.md) |
| The stages and how the scripts join | [Wiring drawings](docs/WIRING.md) · [Architecture](docs/ARCHITECTURE.md) |
| Speed checks and earlier experiments | [Local comparisons](research/EVIDENCE.md#local-script-and-handoff-checks) · [Research evidence](research/EVIDENCE.md) · [Project history](research/HISTORY.md) |
| Operating it and why it works this way | [Runbook](docs/RUNBOOK.md) · [Build decisions](docs/BEST-CHOICES.md) · [Guesses](docs/GUESSES.md) |
| Releases and licence | [Changelog](CHANGELOG.md) · [MIT licence](LICENSE) |
