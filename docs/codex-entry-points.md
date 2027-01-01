# Frontier Loadout in Codex

The four Codex project skills live in `.agents/skills/`. Each route returns something usable on its own. Pass that result to another step when the next job needs it. [Short requests](../README.md#pick-the-next-step) · [Wiring drawings](WIRING.md) · [Script architecture](ARCHITECTURE.md)

| What you need | Entry | What comes back |
|---|---|---|
| The current revision or known source lines | [frontier-codex-preload](../.agents/skills/frontier-codex-preload/SKILL.md) points to `codex_local.py status` for checkout state and a direct read for named source. | Revision and clean state, or the requested lines. |
| Source you need to locate | Open the checkout with `lane.py open`. Use `lane.py ask` for a question, `lane.py find` for exact text, and `lane.py coverage` to check a named file. | Matching paths and lines, or why a file is outside the index. |
| A packet to hand off | [frontier-codex-payload](../.agents/skills/frontier-codex-payload/SKILL.md) points to `codex_local.py payload` for named tracked files. Use `pack.py` for a range, related source, callers or tests. | Selected text with checkout state, or one or more packets containing the requested context. |
| Several known reads or commands | Run `batch.py`. Use `gh.py` for GitHub lookups or `prefetch.py` for a combined checkout summary, search and optional reads or commands. | The requested outputs together, with failures reported. |
| An answer, draft or work in an assigned checkout | [frontier-codex-workers](../.agents/skills/frontier-codex-workers/SKILL.md) gives a Codex subagent or local Codex CLI the original ask, evidence, scope and requested return. | Source references, a draft, or changes to review in the assigned checkout. |
| The Loadout worker tools | Call `trace.py` for sourced answers, `send.py` for drafts from packets, `loop.py` for repairs or synthesis, `build.py` for a joined build, or `doers.py` for tool-enabled workers. These scripts use Claude Code. | Answers, files or checks with a run result, including any partial return. |
| A past measurement or a current script route | [frontier-codex-evidence](../.agents/skills/frontier-codex-evidence/SKILL.md) points to `db.py --script NAME` and its source records. | The current script, example and linked evidence with the conditions of the result. |

Independent calls can run in parallel. Distinct output locations and assigned files or checkouts keep their work separate. When a job depends on an earlier result, pass along the relevant output and check it against the source. For a repair, use the original failing check.

## Try the local commands

From the Loadout checkout, these read the Git state, package one tracked source file and look up the Prefetch route in the shipped catalogue.

```powershell
python -B tools/codex_local.py status .
python -B tools/codex_local.py payload . plugins/frontier-loadout/scripts/prefetch.py
python -B plugins/frontier-loadout/scripts/db.py --script prefetch.py
```

The first two report the revision and whether the working tree is clean. The packet contains the selected working file text and defaults to a 60,000-byte limit. The command reports a failure if the selected text or checkout state changes during collection. Run it again on the intended checkout.

## Search coverage and larger files

Use `lane.py status PROJECT` to see what is ready. In an open lane, `lane.py coverage PROJECT PATH` reports how the named file is covered, including size exclusion. If the question needs a file that search missed, read the exact range directly or hand it off with `pack.py PROJECT PATH:FIRST-LAST --out PACKET`. An exact range can go straight to the packer. It can hold long lines within the overall packet limit. Prefetch's size count comes from the last index scan. [Large-file comparison](../research/EVIDENCE.md#checking-a-large-file) · [Wide-line proof](../research/EVIDENCE.md#exact-ranges-with-wide-lines)

The Prefetch summary reports a failed requested step even when `--out` saves the available context. Requests using the same checkout have separate intermediate packets. [Partial outcomes](../research/EVIDENCE.md#prefetch-reports-partial-outcomes) · [Packet isolation](../research/EVIDENCE.md#keeping-each-prefetch-packet-with-its-request)

The working-checkout record distinguishes skill discovery, local tests with a model stand-in and a live Loadout worker return through Claude Code. [Working-checkout proof](../STATUS.md#working-checkout)

## Work at risk and resuming

Use the active plan or pickup note to recover a stopped job. Carry forward the latest correction, exact checkout and revision, last result actually checked, and next step. Use preload to read the checkout now and evidence to verify a claim that differs from the handoff. [Example of a completed handover](plan/2027-01-01-front-door-and-evidence.md#handover-for-claude)

### Read-only Git preflight

Before a move or cleanup where work could be lost, use the host's read-only Git preflight for the named checkout. These Git commands let you inspect a point independently:

```powershell
git --no-optional-locks -C CHECKOUT status --short --branch
git --no-optional-locks -C CHECKOUT rev-list --count '@{upstream}..HEAD'
git --no-optional-locks -C CHECKOUT rev-list --count --all --not --remotes
git --no-optional-locks -C CHECKOUT stash list '--format=%gd'
git --no-optional-locks -C CHECKOUT worktree list --porcelain
```

The upstream command checks the current branch. For a whole clone, also inspect the all-local-ref comparison and check each listed worktree for dirty files and detached work. Both commit comparisons use locally stored remote refs. Record when an upstream is missing, and name the source and time of any live remote readback. Check for ignored inputs the work needs and for jobs that still run from the folder when that matters to a move or cleanup.

## Host setup and hooks

| Need | Where it belongs |
|---|---|
| Checkout guidance | `AGENTS.md` points to the shared project guidance in `CLAUDE.md`. [Codex project guidance](https://learn.chatgpt.com/docs/agent-configuration/agents-md) |
| Checkout context or matching source in Codex | The Codex project skills and direct script calls provide those results on demand. [Wiring drawings](WIRING.md) |
| Claude Code plugin hooks | The Claude plugin registers session, prompt and post-push handlers in its own hook configuration. [Registered Claude events](../plugins/frontier-loadout/hooks/hooks.json) |
| A resumed job | The active plan or pickup note carries the last verified progress. [Work at risk and resuming](#work-at-risk-and-resuming) |

In a Codex host with separately configured hooks, `/hooks` or desktop **Settings → Hooks** shows their definitions and trust state. [Codex hook coverage and trust](https://learn.chatgpt.com/docs/hooks)
