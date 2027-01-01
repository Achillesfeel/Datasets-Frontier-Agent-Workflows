# Frontier Loadout review and Codex continuation

**Review date** 1 January 2027. **Working checkout** `codex/native-entry-points` at `f65476c`, with existing Codex edits in the working tree. GitHub `main` is at the same commit and carries 1.2.1.

This is the starting snapshot. The [completed local work and handover](2027-01-01-front-door-and-evidence.md) give the later results.

## Needs a yes

- The next build starts on the owner's go. It uses this Loadout checkout and reads the setup reference for memory and project conventions.
- A merge, push, install, login change or deletion would be a separate decision. The proposed build ends with verified changes in the working checkout.

## What the build will produce

The wiring diagram becomes the front door. From one page a new chat can see what starts each part, what it hands to the next part, which checkout or PR holds it, and what the evidence actually proves. Claude's research stays available through the links. The first Codex build proves one route from project status through an actual returned result.

## Stages for the next build

1. **Settle the starting point.** Check the four draft heads against the saved Codex work. Bring the worker names, routing and relevant documentation into agreement on this branch.
2. **Follow one real job end to end.** Start in a fresh Codex chat on Loadout, discover the skill, read status, assemble a packet and check its return against a known answer. Try a job where the only useful evidence is in a large file.
3. **Put the result where the next chat starts.** Link the wiring and receipt from the existing project pages. Record the working revision, command, outcome and limits.

## Outside the next build

The Claude CPU helper, third-read hook, live login rollout and GitHub file-wave rollout are separate changes. Their research and dependencies are mapped below.

## Open evidence

PR 14 contains eight text stage drawings and the wiring plan. The separate image versions were outside the sources reviewed, so the drawing below is a code-backed summary. The current four-login version and automatic Codex hook behaviour still need runtime evidence. The snapshot below distinguishes the checkout, GitHub drafts and reported trials.

---

## What is wired where

```text
Claude Code     chat opens ─► session hook ─► hold project
                message ────► message hook ─► relevant code when found
                tool call ──► helper ──────► burst / find / ask / write / fix

Codex           skill ──────► local status or named tracked-file payload
                search ─────► explicit existing Prefetch / lane command
                worker job ─► assigned worker surface ─► reviewed return

Shared route    RUN ─► HOLD ─► PACK ─► SEND ─► CHECK ─► BUILD
                         │                            │
                         └── index and exact lines    └── files and run records
                TRACK records the result; hooks can bring context into the chat.
```

| Stage | Who owns it on the working base | What to carry forward |
| --- | --- | --- |
| Run | `batch.py`, `gh.py`, `serve.py` | One call can do a batch. PR 15 adds collection of work that finishes after the first response. Its own quick-command benchmark got slower. |
| Hold | `prefetch.py`, `lane.py` | Word search can come up before meaning search. Check what the lane indexed, what it skipped and whether the needed line has an exact read path. |
| Pack | `pack.py`, or `tools/codex_local.py payload` for named tracked files | Loadout's packer can add nearby code, callers and tests. Codex's local helper returns explicitly named text with revision and dirty-tree state. |
| Send | `send.py`, `trace.py`, `crew.py`, `doers.py` | A bare worker gets a packet. A skilled worker can use tools in an assigned folder. Codex discovery, a Codex worker and the Claude-backed Loadout transport each need their own receipt. |
| Check | `loop.py` and the job's acceptance check | Reproduce a reported failure or verify the claim on the actual source. A quote match proves the line exists. The conclusion still needs to follow from it. |
| Build | `build.py` and `loop.py` | Review the actual output and working revision before applying anything. The current `--undo` path can overwrite later edits. PR 13 contains the proposed safeguard. |
| Track | `db.py`, the result folders and the evidence pages | Preserve returns, including partial paid answers. Keep source, conditions and outcomes together so another chat can pick up the decision. |
| Remind or fetch | `hooks/hooks.json`, `hook.py`, skill descriptions | The two shipped Claude hooks perform work. The proposed third-read hook in PR 14 needs a real-chat trial. Codex's local skill routes are explicit. |

[Local architecture](../ARCHITECTURE.md) · [Codex entry points](../codex-entry-points.md) · [Claude's eight-stage map with its source cards](https://github.com/Achillesfeel/Frontier-Loadout/blob/7e4fe218fae2f23e6a3ecdc388577bd2bb0f54b6/research/pipeline/THE-MAP.md)

## What Claude has done

The history runs from the shell and GitHub batchers, to the shared warm index and packet sender, to the separate Prefetch and Bare Agents plugins, then to one Loadout product. The 1.1 series brought back paid-answer recovery and gave the evidence one home. PR 11 landed the five-tool helper and two fetch hooks in 1.2.0. PR 12 brought the Windows no-popup changes into 1.2.1. The base for the present Codex work includes both. [History](../../research/HISTORY.md) · [Changelog](../../CHANGELOG.md) · [GitHub base](https://github.com/Achillesfeel/Frontier-Loadout/commit/f65476c7835c68119db710c2749ccee0cec0e23f)

| Where | What is there | Why it matters here |
| --- | --- | --- |
| [PR 13](https://github.com/Achillesfeel/Frontier-Loadout/pull/13) · `ef677a7` | Draft 1.3.0. Draft a failing check, use a cheaper small-fix judge, protect undo, apply several fixes with a check, and record usage. | Treat the undo protection as important before any live apply-and-undo trial. The draft overlaps PR 15 in the tool, hook, worker and test code. Compare behavior on the selected base. |
| [PR 14](https://github.com/Achillesfeel/Frontier-Loadout/pull/14) · `7e4fe21` | Draft research, stage drawings, script and hook cards, a searchable archive, the wiring plan and a handover. | Use the map to see what already exists before building. The wiring plan supersedes the older hooks proposal. The handover still says it awaits a go, while the newer plan records owner confirmation of its scope and says implementation is pending. Neither is proof of a runtime change. |
| [PR 15](https://github.com/Achillesfeel/Frontier-Loadout/pull/15) · `1849b1e` | Draft long-job handoff, worker inactivity limits, warm-index fixes and resumable GitHub fetch waves. | There is measured benefit for long and interrupted jobs and a cost for some quick jobs. The evidence includes Linux/cloud trials. The real Windows chat continuation is open. This is also where the large-file transfer work lives. |
| [PR 16](https://github.com/Achillesfeel/Frontier-Loadout/pull/16) · `573d62f` | Draft worker renames, a separate skilled-worker skill and updated Prefetch advice. | The local checkout already uses the new skill names in docs and folders and adds Codex guidance. At the time of review, its `prefetch.py` still printed the old names. Compare the shared files with the draft and coordinate any later memory wording with the approved setup source. |
| [Local Codex work](../codex-entry-points.md) | Three project skills, a local status and payload helper, and Codex sections in the plugin skills. | Status and selected-file payload ran here. Skill discovery was previously reported. A fresh end-to-end model-backed return and automatic hook behaviour still need proof. |

Two stale pages can send the next chat in the wrong direction. The old always-on plan has unchecked boxes for the helper and hooks that shipped in PR 11. The local status page also still refers to the old skill names. Use the changelog and current script entry points to settle the runtime state, then bring the living pages into agreement in stage 3. [Always-on plan](2027-01-01-always-on.md) · [Local status](../../STATUS.md) · [Wiring plan](https://github.com/Achillesfeel/Frontier-Loadout/blob/7e4fe218fae2f23e6a3ecdc388577bd2bb0f54b6/docs/plan/2027-01-01-wiring.md)

## Judge the job the person is trying to finish

For each proposed part, start with the outcome and the exact conditions. A fast first response can be valuable while work continues. It only counts as a finished job once the required work is back and checked. When the original trial cut off running work, omitted the required input, or recorded too little to judge, use **can't tell** for the wider claim and keep the specific result. Where the user only needs a few paths or lines, judge whether those arrived. Where the user asked to account for every eligible file, account for what was included, deferred, skipped and failed.

| Example | What the evidence says | Decision for the next job |
| --- | --- | --- |
| **Prefetch drops a large text file from search** | Local words-only probe. Search found a marker at **1,000,000 bytes** and missed a marker at **1,000,001 bytes**. The exact read of the larger file returned the requested line. The source filters by size before adding files to the index. | Use the warm index for discovery. When a necessary file sits above the limit, try the existing exact path or range reader. If the task depends on discovering all eligible text, test the large-file path explicitly and report any file the index left out. |
| **A wave starts fast and then finishes** | PR 15's simulated 10,500-file transfer had 10,000 small files ready in **3.1–3.2 s** and all files in **23.7 s**, against **24.2–24.6 s** for clone. A separate good-line trial favoured clone. The comparison tested getting files from GitHub, before any local indexing or packet assembly. | Record time to the first file the task can actually use, time to a verified complete transfer, and whether interrupted files resume. Check local search coverage after transfer as its own step. |
| **A slow check or worker gets cut off** | PR 14 reports 33 of 48 push-test runs hit a 15-second cutoff. PR 15 reports the long writing jobs returned 0 of 3 complete before and 3 of 3 after. Its tiny-command comparison rose from 45 to 78 ms. | Give running work a fair chance to finish and capture its final outcome. Also keep a short-job comparison. If a check stalls or a tool hands off the work, record which happened. |
| **A candidate has thin results** | One Boost fixture went from **2.39 s to 0.92 s** on a busy PC with no gain idle. The conditions behind the older 32-run rejection are missing. The hook reminder's 0 of 29 also lacks an exact wording record. | Keep the history and treat each as open for its stated use. Reconsider on a matched real job if that use is needed. Avoid turning an idle-machine result, a reminder count, or a quote check into a verdict on a whole mechanism. |

The Prefetch example is about index coverage. The GitHub wave example is about transfer coverage. Packet delivery is another handoff. To show a large file served its purpose, the receipt needs to carry the relevant line or finding through the handoffs the job actually uses. [Index size gate](../../plugins/frontier-loadout/scripts/lane.py#L133) · [Exact reader](../../plugins/frontier-loadout/scripts/lane.py#L253) · [PR 15 measurements](https://github.com/Achillesfeel/Frontier-Loadout/blob/7e4fe218fae2f23e6a3ecdc388577bd2bb0f54b6/research/pipeline/WHAT-CHANGED.md) · [Tight settings and incomplete trials](https://github.com/Achillesfeel/Frontier-Loadout/blob/7e4fe218fae2f23e6a3ecdc388577bd2bb0f54b6/research/pipeline/TIGHT-SETTINGS.md)

## For whoever builds it

1. **Preserve the working tree.** Use the named checkout and record its revision and diff before touching shared files. In stage 1, compare PR 16's rename and `prefetch.py` routing with the local names first. For runtime patches, compare PRs 13 and 15 by change and acceptance case because their shared files include `loop.py`, `send.py`, `serve.py`, `hook.py` and the tests. Use the setup memory guide for any later coordination. [Local workflow](../codex-entry-points.md) · [PR 13 files](https://github.com/Achillesfeel/Frontier-Loadout/pull/13/files) · [PR 15 files](https://github.com/Achillesfeel/Frontier-Loadout/pull/15/files)
2. **Choose a small end-to-end proof.** On a known Loadout question, compare the original ask, the packet's actual source coverage and the returned answer. For the large-file case, use a temporary fixture with a marker each side of the size limit and an exact line read. If actual use needs automatic discovery for larger files, compare the existing fast path with a visible, targeted follow-up and record the found line, time, and skipped or deferred files. Use the agreed Loadout bare worker when that transport is the thing being proved. When the assigned route is Codex, record the actual Codex worker surface. [Project worker skill](../../.agents/skills/frontier-codex-workers/SKILL.md)
3. **Write the result in its existing home.** Architecture owns the wiring, Status owns the furthest verified step, Best Choices owns the decision and Evidence owns the measurements. In the acceptance receipt, give the revision, host, command, actual output, elapsed time when relevant, and the input the check covered. Use the same acceptance rule before and after any fix.

### Checks run for this review

| Check | Result |
| --- | --- |
| Local status and a payload from two named tracked docs | **Pass.** Both returned `f65476c` and the dirty-tree flag. The payload contained both requested documents. |
| Prefetch lane size boundary, synthetic text fixture | **Pass for reproduction.** Exact search returned one small-file hit and zero large-file hits. The exact line read returned the large-file marker. Local words-only test with no model required. |
| `python -B -m pytest -q -p no:cacheprovider tests` on Windows, Python 3.12.10 | **Fail.** 30 passed and 4 failed in 101.24 s. Two send tests failed with a locked worker folder during cleanup. The loop test reported a passing inner check and then failed during subprocess cleanup. The helper test could read the file and failed to start its two commands. All four failed again on a targeted rerun. Record this as the local baseline alongside the published Python 3.10 and 3.13 test matrix. |
| Live Codex worker return, current facts on the four logins and PR 15 Windows chat continuation | **Not run** in this review. |

**Review coverage.** Read the working Loadout docs, skills, plans, status, changelog and evidence with relevant script and test readback. Checked GitHub `main`, the four open draft PRs, their changed-file inventories and PR 14's map, handover, wiring plan, stage and evidence pages. The archive cards and historical records are indexed by the draft map. This review traces the decisions above to those sources and gives no fresh verdict on every historical trial. The setup index and memory guide were used as references.
