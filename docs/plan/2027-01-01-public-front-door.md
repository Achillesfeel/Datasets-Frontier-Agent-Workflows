# Finish the public Loadout front door and speed work

Cameron asked for the public skill repo, its speed items, front-facing pages, documentation, architecture and the original wiring drawings. The working draft is [Loadout #21](https://github.com/Achillesfeel/Frontier-Loadout/pull/21) at 52b2c6c before this work. The existing Codex checkout is the source of the earlier local proof.

## Sources and how they apply

| Source | What it contributes |
|---|---|
| [One product](2027-01-01-one-product.md) and [history](../../research/HISTORY.md) | One home per fact and a clear boundary between the active product and previous plugins. |
| [Original review](2027-01-01-codex-loadout-review.md) and [public eight-stage map](https://github.com/Achillesfeel/Frontier-Loadout/blob/7e4fe218fae2f23e6a3ecdc388577bd2bb0f54b6/research/pipeline/THE-MAP.md) | The visual front door and the Run, Hold, Pack, Send, Check, Build, Track and Remind drawings. Reconcile each stage against current source. |
| [Short requests and evidence](2027-01-01-front-door-and-evidence.md) and [Codex handover proof](2027-01-01-codex-into-claude.md) | Standalone script choices, native entry points, the named-range fallback, and proof of the returned result. |
| [Always-on plan](2027-01-01-always-on.md) and [the shipped speed and continuation work](https://github.com/Achillesfeel/Frontier-Loadout/pull/15) | Historical timing and the already-shipped batch, index and worker behavior. Retest a current gap before claiming another speed improvement. |
| [Evidence](../../research/EVIDENCE.md) and [status](../../STATUS.md) | Exact conditions for measurements and the difference between a fixture, a live run and a proposal. |

## Build blocks

1. **Front door.** Start with short asks and the output each returns. Link one visual overview, the eight stage drawings and the script contracts. Keep the title and examples clear for someone opening the public repo for the first time.
2. **Current wiring.** Draw the inputs, outputs and optional transitions for all eight stages. Show Codex direct entry and Claude's registered helper/hooks where they differ. Use current code and the historical material for orientation.
3. **Speed.** Reproduce the Hold wait overrun and measure packet reads. Verify normal entry and the actual answer or packet, then record measured changes and bounds. Check the PR #15 observations against the present paths so shipped work is carried forward once.
4. **Proof and draft.** Run the normal CLI fixtures, tests, local link checks, the catalogue lookup, and a check for missing or unreadable drawings. Review the exact diff from the public reader's point of view. Keep #21 as a draft with the proof visible.

## Source reconciliation

The public PR #14 tree preserves the eight stage figures as Markdown text. The overview and eight stage images here are new renderings of those routes, checked against the current implementation. PR #15's long-job continuation and warm-index improvements are already on main. [1.7.0 #22](https://github.com/Achillesfeel/Frontier-Loadout/pull/22) is on main and included in this draft's base. It covers same-prompt rewarming and GPU handling.

The current work adds measured lane-startup, packet-read and Windows quick-batch evidence. It also protects later work from undo, a data-loss case found while checking the Build stage. The public evidence page links the tested behavior, and the catalogue exposes the measured routes by script name.

The adversarial review reproduced failures in Pack, Batch, Wave and Apply, including the late comparison used by Repair and Build. It checked how the useful first result, completed follow-up and file sizes are reported. The specific fixtures and their limits live in [the evidence](../../research/EVIDENCE.md#local-script-and-handoff-checks).

## Timing and public document review

Cameron asked for 30 reviewers on script speed and handoff timing, and 20 on the public front door and its documentation. This pass stays on the Loadout draft.

1. **Runtime.** Exercise short reads, warm and follow-up scans, worker exits, staged downloads and each script's normal route. Reproduce a failure or compare equivalent output before proposing a change. Tune the transition at fault and repeat the same input.
2. **Public pages.** Match short asks, commands, diagrams, script rows and evidence to the routes people use. A page has one editor, with separate readers checking its claims and examples.
3. **Draft readback.** Run the focused reproductions, catalogue and links, then the Windows suite and GitHub checks. Keep the proof on draft #21.
4. **Local install.** Set up the verified draft plugin for this Loadout checkout. Read back the installation scope, plugin and bundled skills. Check the four Codex project skills from a fresh prompt preview.
