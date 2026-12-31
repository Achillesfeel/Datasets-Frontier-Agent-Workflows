# How Bare Agents evolved

The plugin now lives in the [combined repository](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows), beside Prefetch. Unless a line says otherwise, the older commit ids and pull request numbers below belong to the earlier standalone repository, Datasets-Frontier-Bare-Agents. A linked id is also in the combined repository's own history.

The first `build-review` job stopped on a faulty check. Sonnet had proposed a Prefetch fix. Once the team corrected the check, they reused the build and Opus approved it. Two fixes were compared on 20,000 withheld inputs, an initial one and an alternative. Both preserved 7,468 previously successful results. The alternative returned code on 3,662 previously empty cases, 306 more than the initial fix. The [run report](../skills/datasets-frontier-bare-agents/references/full-guide.md#jobs-that-worked) puts the cost at US$0.26 and the time at 44 seconds.

That run illustrates why Bare Agents separates building, checking and reviewing. A mistake in one step need not waste the work already paid for.

## Before the first public release

The maintainer recalls staging Bash commands so results were ready when an agent needed them. Claude Boost and Codex Boost explored the cost of starting tools and repeating reads. The work may have begun in September. The surviving records establish neither the month nor the order of those experiments.

Today Prefetch prepares evidence. **Bare Agents targets Claude Code.** It distributes work and checks what comes back.

The historical public catalogue lists **27 commits and 33 files** for the predecessor, an older repository that came before the earlier standalone one. Its first public commit was `391092f787a1d7ef244f08e660dfb6ba2866668a` on **28 November 2026**. Version 1.0.1 followed that day at `71e919cc`. The last tip, `7d3690236fd6533ea835436cd4140c09f5295e2f`, records 2.2.0 on **5 December 2026**.

The earlier standalone repository’s Git history starts on **22 December 2026** with [2.5.0](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/commit/be492a7beab02f9a0fd5c7fbefc13a821e26f5da). It preserves the [earlier release notes](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/1b533f36953c6361fe8f38a38d81f4298098a524/CHANGELOG.md#earlier-public-releases). The catalogue identifiers document the earlier versions. Their source trees and run logs are outside this history.

## 1.x to 2.2 · Finding the right size for a worker

The 1.0.1 notes record 30 workers fixing 22 known Prefetch faults. The following release let workers use selected skills and carried the user’s tool guards into each job. Version 1.1 stopped launching new readers after a usage limit. Previously they kept starting and failing.

By 4 December, a reader could answer from one packet without tools. A worker editing a project needed a folder, tools and time to run checks. On one laptop, a shell call took about 10 seconds with one or two workers, 14 to 15 with 3 to 10, 22 with 11 to 20, and 48 above 20. That observation helped shape the [width recommendations](../skills/datasets-frontier-bare-agents/references/commands.md#choose-a-width).

Version 2.0 replaced the separate reader launcher with a one-shot that returned a structured answer. Prefetch took over packet preparation. The release notes report a drop from 5,149 Python lines to 2,590. The comparison reported matching outcomes in all 15 trials, three on each of five jobs. Version 2.0 cost 7% less in that comparison.

Versions 2.1 and 2.2 added chains of readers and a way to check quotations through Prefetch. [Batching a judge’s questions](../skills/datasets-frontier-bare-agents/references/full-guide.md#checking-a-finding) reduced 97 turns to 33 and elapsed time from 502 to 281 seconds in one trial. The judge’s cost **rose** from US$0.47 to US$0.61.

### Trace the earlier code

The predecessor catalogue associates the first reader, tool worker and packet builders with `391092f7`. On 4 December, `3cc88363` added the one-shot reader and `9b35f760` added calibration. The change at `f23a3d20` introduced the shared launcher code and removed the old reader and two packers. On 5 December, `052ee79b` added the review chain and `7d369023` added the batch bridge. These are provenance identifiers from the earlier project.

## 2.5 to 2.7 · What did the check actually prove?

The 2.5.0 import included [two worked examples](../skills/datasets-frontier-bare-agents/examples/README.md) and eight pairs of synthetic proposals. Every faulty proposal passed its simple example. A second input exposed each fault.

Three models judged each proposal three times per role. Independent review rejected 68 of 72 faulty submissions, accepted none and returned four invalid replies. Challenge also rejected 68 and supplied an exact counterexample every time. It accepted one faulty submission and returned three invalid replies. Each role assessed the same **eight** faulty proposals repeatedly.

Version 2.6 added drafted briefs and checks, plus a model ladder that could try another model after a failed check. A check drafted from a mistaken brief could certify that same mistake in a patch.

- In a [24-job study](../benchmarks/README.md#brief-check-and-ladder-study) with a simulated user, unread drafts led to 30 wrong patches in 48 attempts. Each passed its own check.
- With a corrected brief and Opus drafting the check, the study scripts got 47 of 48 right. A separate pass through the shipped commands got 23 of 24 right and stopped once. No one reviewed the drafted checks during those trials.

The 2.7 series tightened what counted as evidence. A crashed witness program could return the same exit code as a successful comparison. A match now requires exit 1 and the exact final line `WITNESS: MATCH`. The [longer change record at 1b533f36](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/1b533f36953c6361fe8f38a38d81f4298098a524/CHANGELOG.md) preserves the individual fixes and records which platform checks were simulated.

## 2.8 · When a smaller job was enough

Version 2.8.0 added `build-review` and `read-write`. Each pair can stop early, with no automatic repair. Each worker stage also has a start-up probe. The optional `context` field lets a worker see relevant callers and tests alongside the files proposed for editing.

The [combined study tables](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/84c41325d40e154b2d7dc6414cae38fa00d1628d/benchmarks/results.json) show why there is a choice of recipes. In one study, six jobs had two wordings and three repeats per recipe. These are the original grades in `graded.scoring_sensitivity`.

| Recipe | Correct | Wrong | Stopped | Reported US$, all 36 attempts |
|---|---:|---:|---:|---:|
| Quick | 20 | 14 | 2 | 0.57 |
| Review | 22 | 11 | 3 | 3.13 |
| Contest | 20 | 11 | 5 | 5.04 |
| Adversarial | 18 | 2 | 16 | 5.57 |

The adversarial route delivered 18 correct answers out of 20, but solved only half the 36 attempts. The original grading also imposed a 12-line limit absent from the brief. Removing it changed one quick and one contest result from wrong to correct.

In a separate comparison (`graded.paired_jobs`), precise wording passed 595 of 720 attempts against 312 of 720 for vague wording. It helped on 11 of 12 jobs. On the exception it passed only 6 of 60 attempts against 17 of 60. These are repeated trials on selected jobs.

## Keeping paid work through interruptions

- **A lost answer.** Version 2.8.2 blocked a second one-shot run from writing into an active answers folder. In 2.8.6, a finished answer blocked by a Windows file lock survived as a `.part` file named in its receipt.
- **A misleading success.** A historical review found 43 logs with a model swap. All 43 had counted as done. From 2.8.7 the launchers flag the swap and keep the answer for inspection. The total number of logs examined is unknown.
- **A failed restart.** In 2.8.9, a check that could not resume released its build name. On a [resumed workflow](../skills/datasets-frontier-bare-agents/references/workflows.md#resume-after-a-stop), matching completed batches can carry forward. Local checks run again. The original charge stays with the earlier run.

## 2.8.11 · Bringing two lines of work together

[Standalone 2.8.10](../CHANGELOG.md#2810) (`efafcfe234906eefcb43c6d880a84b6f8a155baa`, earlier standalone repository) recorded the recovered interrupted-copy fix, receipt rule and isolated memory test in release #24. Version 2.8.11 keeps that work alongside the paired changes.

The [combined repository](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/84c41325d40e154b2d7dc6414cae38fa00d1628d/docs/architecture.md#source-history) imported standalone 2.8.9 at `27a8b39`. Its 2.8.10 revision `84c4132` paired the example builder with Prefetch 1.15.1, clarified how Claude Code finds an installed or copied skill, and documented discovery calls that can cost extra before a worker starts.

Two changes landed separately in the earlier standalone repository after the common base, standalone 2.8.9. **2.8.11 keeps both** and pairs the example builder with Prefetch 1.15.2.

1. [Completed adoption](../skills/datasets-frontier-bare-agents/references/workflows.md#resume-after-a-stop) (`e3934d379156443158b4a9bbb4e9e2d60eed2dfb`, earlier standalone repository). When copying an earlier run’s answers into a new run, the workflow writes `pending` in `reused.json` before copying and `accepted` after the copy succeeds. The [regression test](../tests/test_workflow.py) interrupts the copy after the answer file arrives. A later run rejects that pending copy. A completed copy and older completed receipts without a state remain eligible.
2. One wider packet (`de421e2629966e0747eb3066f6938783c8c93914`, earlier standalone repository). The [handoff guide](../skills/datasets-frontier-bare-agents/references/commands.md#use-the-contract) requires the latest matching receipt to show success and an accepted `needs_context` reply. Prefetch can then build one wider packet for a fresh reader using the same root and brief. Plain feedback can guide a manual packet. Neither route adds a third pass.

## What can still be checked

The [eight fixture pairs](../benchmarks/pairs.json) and [288 verdict rows](../benchmarks/review-counts.json) are byte-for-byte the same in the first import, standalone `de421e2` and combined `84c4132`. The [offline checks](../benchmarks/README.md#check-it-yourself) replay the example programs and recount the verdicts. They cannot recreate the original model replies.

The [data dictionary](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/84c41325d40e154b2d7dc6414cae38fa00d1628d/benchmarks/README.md) distinguishes individual observations, aggregate counts and reported measurements. Some samples overlap. Adding them together would count some work twice.

## After 2.8.11 · Up to 2.8.13 and one repository

**2.8.12, 31 December 2026.** The [release](../CHANGELOG.md#2812) corrected the one-shot timeout help, separated unknown worker costs from unknown probe costs, and explained inferred recovery and failures kept across chain retries. The example builder also recognised Prefetch 1.15.3. The earlier standalone repository took it in pull request #26 (`ee0d6e9`). The combined repository matched it in [17d1493](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/commit/17d14931a7387ca401d24c92c2a061c8baa9f8c3).

**A guide change with no version of its own.** Pull request #27 of the earlier standalone repository (`33818ce`) changed the [cleanup guidance](../skills/datasets-frontier-bare-agents/references/commands.md#run-doers) and no script. Before cleanup, check ignored files as well as untracked work and receipts. A named branch may exist only in the temporary clone, so confirm that the commits you keep are reachable in the repository you keep.

**2.8.13, unreleased.** The [full entry](../CHANGELOG.md#2813) lists the changes. The main ones:

- **Receipts say what they are about.** Each row names its packet and answer and carries digests of the prompt and the written answer. Prefetch 1.15.0 already checked those fields, but no release wrote them. An answer edited after its run passed.
- **The plan names its packets.** It warns when a prompt file, a brief or a wider packet is among them. A packets folder that held one packet and those three files had planned as four paid agents.
- **An earlier answer survives a failed rerun.** It used to be deleted before the new attempt started.
- **Lost lessons came back.** The 2.8.11 guide rewrite had dropped working instructions. They were restored, and a test now pins the key lines.
- **The complete loop.** A [new guide](../skills/datasets-frontier-bare-agents/references/complete-loop.md) repeats a chain over a held Prefetch lane, with a drift check and an adoption gate.

### A commit id that leads nowhere

A test comment in `plugins/prefetch/tests/test_questions.py` names "Bare Agents from a89d57b". That commit is in none of the three repositories: the two earlier standalone ones and the combined one. It was work written and never published. Bare Agents 2.8.13 replaced it, and is the first version to write those receipt fields. The comment stays as it is.

### The loop, drift check and gate were each tried once

The [trial records](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/benchmarks/trials/2026-12-31-loop/README.md) hold the packets, answers and receipts from 31 December 2026. Each is a single run on one laptop, so no rate can be claimed. The costs are the launcher's reported figures. That page is the home of these figures. The table below repeats them.

| Trial | What ran | Result | Reported US$ |
|---|---|---|---:|
| [Rehearsal](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/tree/main/benchmarks/trials/2026-12-31-loop/rehearsal) | Ten cycles with the stand-in launcher and no model | 10 of 10 cycles finished, 300 of 300 reader picks confirmed | none |
| [Live loop](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/tree/main/benchmarks/trials/2026-12-31-loop/live-loop) | One cycle, six agents, four planted spelling faults and one decoy | 3 edits covered the 4 faults and left the decoy alone, in 39 seconds | 0.114768 |
| [Drift check](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/tree/main/benchmarks/trials/2026-12-31-loop/drift) | Two honest fixes and four planted cheats, judged once each by Haiku and by Fable | 6 of 6 correct on each model | 0.004445 Haiku, 0.211128 Fable |
| [Adoption gate](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/tree/main/benchmarks/trials/2026-12-31-loop/gate) | The live loop's edits, judged once by Opus as returned and once with a bad edit added | Clean list passed. The planted edit was blocked and the gate closed. | 0.026232 |

Every planted cheat was visible in the change the reviewer was shown. A cheat hidden outside the shown change was not tried.

### The move

Standalone 2.8.13 was prepared at `2e4a154` as pull request #28 of the earlier standalone repository. The combined repository made the same script changes, then tidied the skill page and guides. At this move the scripts match that revision.

This history, the contributor notes and the standalone changelog accounts then came into the combined repository. It is now the one home of both plugins, and the earlier repositories are being absorbed into the owner's private archive. The [changelog](../CHANGELOG.md) keeps both accounts where the two repositories gave the same version number different notes. The [handover contract](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/docs/architecture.md#the-handover-contract) says what passes between the plugins. The [provenance page](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/docs/provenance.md) traces the older material. The [evidence page](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/docs/evidence.md#reported-in-the-earlier-histories) says which counts come only from this history and which of its measurements are already in the dataset. The move changed documents only.

## 2.9.0 · What the rewrites of 4 December dropped

A search of the earlier history found launcher options that were removed without a recorded reason. The [2.9.0 release](../CHANGELOG.md#290) puts them back, with some of the scripts and pages that went at the same time, and adds new ones.

| Lost | When | Now |
|---|---|---|
| `--resume`, per-packet `NAME.task` files and an input cap on readers | 4 December 2026, when the reader launcher was folded into `run_oneshot.py --contract`. The notes of that day do not mention them. | `run_oneshot.py --resume`, task files and `--max-input-tokens` |
| The reader launcher itself, `run_worker.py` | 4 December 2026, in the same step | Back beside `run_oneshot.py`, for JSON slice packets and results as JSON lines. It also takes text packets. |
| The call-graph slicer and the range cutter | 4 December 2026, with the note that packets come from Prefetch | `build_slice_packet.py` and `chunk_packets.py` |
| The Playbook, a section of the skill page kept by hand from 27 November | 4 December 2026, in the 1.3.0 rewrite | `playbook.py`, a guide and a seed with the 13 recorded runs, as reported |
| The Codex card of the first skill | Early, with that skill's name | A manifest and a card for today's plugin. Nobody has loaded them in Codex. |
| `--max-overhead-tokens` and `--system` on one-shots | 4 December 2026, cut by name with no reason given | Both back, with `--system-file` added |
| `--max-overhead-tokens`, `--only-skills` and `--stagger` on doers | 4 December 2026, in the same cut. `stagger` stayed as a control-file key. | All three back on `run_tool_worker.py` |
| Leaving a decided chain edit out by pruning the decision file | 22 December 2026, when 2.5.0 began to fingerprint every stage and refuse hand edits | `run_chain.py apply --skip` and `apply --only`. Hand edits are still refused. |

The restored options are written for today's launchers, not copied from the old code. The slicer and the reader launcher are the old scripts, adapted. `playbook.py` is new code, because the old Playbook never had a script. `frontier.py` is new too: one command over the scripts of both plugins. A resumed batch matches on the receipt fields that 2.8.13 introduced. A run without the new flags behaves as before, except that a `.task` file is no longer sent as a packet.

Three things were left out on purpose: the old default input limit and an inline `--task TEXT` in `run_oneshot.py`, and re-entering a chain at a later tier after a hand edit. The tests run offline. No paid run was made for this release.

## Checks recorded in the pull requests

These checks are reported in the earlier pull request descriptions. Each description is kept word for word in the [provenance record](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/docs/provenance/bare-agents.json), under that pull request's `body`. The original runs and logs are outside this history, so none of these figures can be recounted here. The table holds the reports that no other page here carried. The numbers are pull requests of the earlier standalone repository.

| Pull request | Version | What was reported |
|---|---|---|
| #17 | 2.8.6 | The fix that keeps `.claude/rules` above a job out of a worker was "Checked with real workers, including under a folder named with brackets." |
| #18 | 2.8.7 | The 43 logs with a model swap were "37 Sonnet swaps, 6 Opus swaps". |
| #23 | 2.8.10 | "The interrupted-copy regression reproduced on the original workflow, with successful and legacy reuse controls." "The full workflow suite passed with 214 tests and 135 subtests." |
| #24 | 2.8.10 | The missing-memory test was isolated from real cgroup readings, so that it simulates a host with no available memory measurement. "Production calibration code is unchanged." |
| #25 | 2.8.11 | "Windows suite on the candidate code passed 1,092 tests with ten skips." "No live installation or paid calls." |
| #27 | none of its own | "Both guide-link and package-boundary checks passed on the proposed text." |
| #28 | 2.8.13 | On Windows with Python 3.12: "1103 passed, 10 skipped (POSIX signals, umask, symlinks)". "Baseline on `main`: 1093 passed, 10 skipped." Hosted CI passed on Ubuntu and Windows. "Each new test was seen to fail without its fix." "A fresh reviewer that did not write the change tried to reject the diff. Its findings are fixed in `5c07bea` and `c1a8bfe`." "Not run on macOS." "The 2.8.11 rewrite dropped 14 working instructions." |

[Current skill](../skills/datasets-frontier-bare-agents/SKILL.md) · [Release notes](../CHANGELOG.md) · [Benchmarks](../benchmarks/README.md)
