# Frontier Loadout in Codex

The four Codex project skills are in `.agents/skills/`. Use the [short request examples](../README.md#pick-the-next-step) to work out what should come back. The local helper gives a quick checkout read or a named-file packet. The original plugin supplies the search index and packet builder. Its worker transport starts Claude Code.

| Loadout workflow | Codex approach |
|---|---|
| Preload | Use [frontier-codex-preload](../.agents/skills/frontier-codex-preload/SKILL.md) for the revision and current changes. Open a lane when the question benefits from index search. |
| Payload | Use [frontier-codex-payload](../.agents/skills/frontier-codex-payload/SKILL.md) for named tracked text. Use `pack.py` when caller and test discovery would help. |
| Evidence | Use [frontier-codex-evidence](../.agents/skills/frontier-codex-evidence/SKILL.md) for `db.py --script NAME`, source links and the conditions of a recorded result. |
| Bare worker ask | A direct read can settle a known source. For independent traces, use the assigned worker route and check the source lines it returns. |
| Bare worker | Use [frontier-codex-workers](../.agents/skills/frontier-codex-workers/SKILL.md) for a named isolated return in Codex. Use `send.py` with the Claude Code transport for a Loadout bare worker. |
| Burst | Batch known commands or reads. For dependent steps, inspect the result that the next step needs. |
| Bare worker swarm | Apply the same worker and receipt checks between dependent steps. Pass the verified preceding result forward. |
| Bare worker fix | Preserve the first failure and a valid comparison. Re-run the original failure before crediting a repair. |
| Skilled worker | Use the tool-enabled route in the assigned checkout, with the chosen skill supplied when needed. |
| Bare worker build | Keep a single plan with the actual outcome, owners and acceptance evidence. Use one writer per file set. |

The local helper reads a named checkout. Packet inputs use exact tracked paths and a byte limit. Both commands report the revision and whether working files differ. If the checkout or selected text changes during collection, build the packet again from the intended revision. An index start or worker run uses a separate route.

```powershell
python -B tools/codex_local.py status .
python -B tools/codex_local.py payload . plugins/frontier-loadout/scripts/prefetch.py
python -B plugins/frontier-loadout/scripts/db.py --script prefetch.py
```

For a named file omitted from search, read the needed lines directly. Prefetch's size count comes from the last index scan. When a lane is open, `lane.py coverage PROJECT PATH` checks the named file and shows the reason when the size limit excludes it. Use the named range with `pack.py` if the next part needs those lines. [Local comparison](../research/EVIDENCE.md#checking-a-large-file)

The Prefetch summary reports a failed requested step even when `--out` saves the available context. Requests using the same checkout have separate intermediate packets. A named range can hold long lines within the overall reply or packet limit. [Partial outcomes](../research/EVIDENCE.md#prefetch-reports-partial-outcomes) · [Packet isolation](../research/EVIDENCE.md#keeping-each-prefetch-packet-with-its-request) · [Wide-line proof](../research/EVIDENCE.md#exact-ranges-with-wide-lines)

The [working-checkout record](../STATUS.md#working-checkout) says what was proved in Codex, what used Loadout's Claude transport and what still needs runtime evidence.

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
| Durable checkout guidance | Codex reads `AGENTS.md`. This checkout points it at the shared project guidance in `CLAUDE.md`. [Codex project guidance](https://learn.chatgpt.com/docs/agent-configuration/agents-md) |
| Session context and nearby source | The Claude plugin fetch hooks start the index and add relevant source. In Codex, the project skills and scripts provide these results on demand. An optional Codex hook adapter can reuse the checkout and search operations with separately verified events and output. |
| A reminder after compaction | The active plan or pickup note carries verified progress. A host that configures a compact-matched `SessionStart` hook can bring that progress into view. |
| Protected folders and remote writes | Filesystem and connector permissions and repository rules own enforcement. A native tool hook can report work at risk on its supported actions. |
| Windows shell slips | Choose commands for the actual shell. Use PowerShell syntax on PowerShell, and use the Git Bash advice in the [burst skill](../plugins/frontier-loadout/skills/burst/SKILL.md) when that shell is in use. |
| Time and skill or run records | Read the local clock when the date matters. Use the available skill list to check discovery and actual run receipts to establish execution. |

Codex reads hook definitions from active configuration layers and enabled plugins. Review an individual definition and its source in `/hooks` or desktop **Settings → Hooks**. Check the exact host before adapting a Claude event. Codex requires trust for a non-managed hook, and approval prompts and tool coverage differ by host. [Codex hook events, coverage and trust](https://learn.chatgpt.com/docs/hooks)
