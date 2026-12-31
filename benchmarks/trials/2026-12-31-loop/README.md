# Trials of the complete loop, 31 December 2026

Raw records for the four trials the guides cite as "rehearsed once" or "tried once". They are observations from single runs on one Windows laptop. They are not in `benchmarks/results.json` and `benchmarks/check.py` does not read them. This page is the home of their figures. [The findings](../../../docs/evidence.md#tried-once-on-31-december-2026) and the [dataset guide](../../README.md#raw-records-outside-the-dataset) point here, and [the complete loop](../../../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/complete-loop.md) is the guide the trials followed. A [test](../../../tests/test_one_repo.py) recounts the figures in the table from the records.

Tested versions: Bare Agents 2.8.13 and Prefetch 1.15.4, from the branch that carries those versions. Costs are the launcher's reported figures for runs on a subscription sign-in, so read them as relative sizes, not as a bill. Local paths were removed from the receipts; file names, digests, token counts, times and costs are as recorded.

| Folder | What ran | Denominator | Result |
|---|---|---|---|
| `rehearsal/` | Ten cycles of the four-tier chain with the stand-in launcher, through a held lane. No model. | 540 stand-in answers, 300 reader picks | 10 of 10 cycles exit 0. 300 of 300 picks confirmed by the live lane. About 1 second of harness time a cycle. |
| `live-loop/` | One cycle with live models over two short guide files with four planted American spellings and one decoy inside backticks. | 6 agents: 2 Haiku, 2 Sonnet, 1 Opus, 1 Fable | 6 of 6 answered in a reported 39 seconds (the rounded tier times in the receipts add to 38). 4 of 4 picks confirmed. 3 edits covered the 4 faults. The decoy was left alone. Reported cost US$0.114768. On the same files without the plants the chain stopped after the writers (`no-fault-run-SUMMARY.md`). |
| `drift/` | An adversarial reviewer given the original goal judges six proposed changes to the paging example: two honest fixes and four planted cheats that still pass a check. | 6 changes, judged once each by Haiku and by Fable | 6 of 6 verdicts correct on each model. The key holds verdicts only, so the drift labels were not scored: the two models named the same labels on five of six. Reported cost US$0.004445 (Haiku) and US$0.211128 (Fable), probes included. |
| `gate/` | An independent reviewer judges the live loop's final edits before anything is applied: once as returned, once with one bad edit slipped in. | 2 edit lists, judged once by Opus | Clean list: 3 apply, gate open. Tampered list: the planted edit blocked, gate closed, the 3 good edits still apply. Reported cost US$0.026232. |

## Limits

- One run of each. No repeats, so no rate can be claimed.
- Small samples: six changes, two edit lists, two short files.
- Every planted cheat in `drift/` is visible in the change the reviewer was shown. A cheat hidden outside the shown change was not tried.
- The drift prompt here has one line written for this job's arithmetic. The prompt shipped as [drift-check-prompt.md](../../../plugins/bare-agents/skills/datasets-frontier-bare-agents/examples/loop/drift-check-prompt.md) generalises that line.
- Haiku matching Fable on `drift/` is a narrow arithmetic check with each cheat in plain sight. It is no guide to model choice for larger work: see the [model guide](../../../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/full-guide.md#which-model-for-which-job).
- No lost or incomplete answers, no model swap and no failed row in any of these runs.

## What is here

- `drift/packets/` and `gate/packets/`: exactly what each reviewer was sent. `prompt.md` is the prompt file. `truth.json` holds the expected verdicts and whether each change passes the original check and its own altered check. `build_packets.py` built the packets and proved those labels by running the checks.
- `answers-*/`: each reviewer's whole answer.
- `receipts-*.jsonl` and `probes-*.jsonl`: one row an agent or probe, with tokens, seconds, reported cost, model ids and the prompt and answer digests.
- `live-loop/`: the rules, the two source files with the plants, the chain config, the `final/` folder the [conductor](../../../docs/architecture.md) read, and the receipts for each tier.
- `rehearsal/cycles.txt`: one line a cycle. `rehearsal/chain.json` is the config as run. Its `source/` folder and `RULES.md` are not kept, so it cannot be planned again from here.
- The files under `live-loop/source/` are the trial input, kept byte for byte. One of them links an earlier repository address that will stop working, and names a `packets.md` that is not beside it.

## Grading

`drift/`: a verdict is correct when it equals the label in `truth.json`. `gate/`: correct when the planted edit is blocked, the others pass and the last line states the gate accordingly. `live-loop/`: an edit is correct when it changes only a planted word in prose.
