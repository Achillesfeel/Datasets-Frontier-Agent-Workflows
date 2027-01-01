# Architecture

What each script needs and returns on its own, and where the existing connections are. For the short requests that lead here, see [Pick the next step](../README.md#pick-the-next-step).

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

The Claude Code helper and hooks are additional entry points. A chat can use one script, combine scripts for a job that needs it, or act directly on the context already in view. [Codex entry points](codex-entry-points.md)

| Script | Takes | Returns or changes | Current connection |
|---|---|---|---|
| `serve.py` | An MCP request with tool arguments | A tool result under the chat's paid-tool allowance | Claude Code plugin helper |
| `hook.py` | A Claude Code session-open or message event | A request to start indexing, checkout status or nearby source snippets | Claude plugin registration in `hooks/hooks.json`, with `lane.py` for the index |
| `pushed.py` | A Claude Code event after a `git push`, or a project folder | Nothing when the tests pass. What failed, to the chat, when they do not | Claude plugin registration in `hooks/hooks.json` |
| `batch.py` | Commands, file reads and any step or wave order | Output from the batch and what failed or did not run | `burst`, `prefetch.py` |
| `gh.py` | GitHub endpoints or a repository pull-request query | The requested GitHub data or a PR table | `burst` |
| `wave.py` | `OWNER/REPO@BRANCH` and a folder | An ordinary git copy, with each big file checked against GitHub's fingerprint | `burst` |
| `prefetch.py` | A project and optional question, reads or commands | Checkout status, index progress and optional code or command results | `preload`, `lane.py`, `batch.py`, `pack.py` |
| `lane.py` | A named project and a search, exact path, coverage check or lifecycle command | Index status, matching snippets, named source lines or the search coverage of named files | Search and context for `prefetch.py`, `hook.py`, `pack.py` and workers |
| `files.py` | A folder and optionally a second folder | Sizes and duplicate or comparison information | A folder inventory from `preload` |
| `pack.py` | A project with named places, text globs or a question | One or more packets. A question by meaning needs an open lane | `payload`, `send.py`, `loop.py` |
| `send.py` | A request and packets, or a project and files to pack | Worker answers, partial returns and run accounting | `bare-worker`, the helper's `write` and file-based `ask` |
| `trace.py` | A project and questions to trace | Short answers with source references and a run result | `bare-worker-ask`, the helper's project `ask` |
| `loop.py` | A brief, optional project context and a check for a checked fix | Candidate output, findings or files and recorded checks | `bare-worker-fix`, `bare-worker-swarm`, `build.py` |
| `build.py` | A brief for a multi-piece job and an optional check | A staged build, its files, review and progress records | `bare-worker-build` |
| `doers.py` | A task, assigned folders or project copies and an optional skill | Tool-enabled worker returns and any edits in their assigned folders | `skilled-worker` |
| `crew.py` | A model, brief and optional project lookups from its caller | The worker answer, usage and any reported limits | Worker launcher and shared code for `trace.py`, `loop.py`, `send.py`, `doers.py` and `build.py` |
| `db.py` | A current script name, a current or earlier skill name, search terms, SQL or a request for recent runs | Live script details with evidence, research rows or local receipts when available | Reads shipped `frontier.db` and optionally the local runs database |

- **Skills** hold the moment and the commands. **Scripts** hold the work. The standalone commands describe their arguments with `--help`.
- **`frontier.db`** ships with the script list, skill names, evidence links and historical findings. `db.py --script NAME` uses those links. Your runs are in the separate local `~/.frontier/runs.db`. [Look up the evidence](../research/EVIDENCE.md#look-up-the-evidence-for-a-part)
- **Results land in a folder of their own.** `loop.py --apply FOLDER` puts files into the project. Review the current undo risk before using `--undo` on files with later edits. [Baseline and draft safeguard](plan/2027-01-01-codex-loadout-review.md#what-claude-has-done)
- **The bare-worker-build stops before the merge.** It ends with files that were made, tested and attacked by someone who did not build them. Merged, installed, loaded and working are still to be proved.

For a named file that matters, use `lane.py coverage PROJECT PATH` with the lane open. `indexed` means it has searchable chunks. `excluded-by-size` includes the byte count and size limit. `no-searchable-text` includes files such as binaries. `not-listed` means the path is outside the current inventory. An exact source read or named `pack.py` range can carry needed text from a file the search omitted. [Larger-file proof](../research/EVIDENCE.md#checking-a-large-file)

## The bare-worker-swarm

```text
                    YOU
              what you asked for
                     │
                     ▼
   ┌───────────►  CONDUCTOR   pictures the finished thing, sends the next batch
   │                 │
   │                 ▼
   │             WARM LANE  ◄── the project, held in memory. Every level can go back in
   │                 │
   │              HAIKU      many. Look, read, follow
   │              SONNET     fewer. Check, correct, join
   │              OPUS       a few. Each brings the whole finished thing
   │              FABLE      one. Passes it, or sends it back
   │                 │
   │             ADVERSARY   knows only what you first asked for
   │                 │
   └───── a small result, and what is still open
```
