# The complete loop

One chat conducts. A Prefetch lane holds the project in RAM. A four-tier chain of no-tools agents reads, writes, reviews and decides, and only the last tier's result comes back to the conductor. Then the cycle runs again.

Use it when the same tree needs many rounds of checked edits and you want to read one short result a round, not every worker's reply. For one change, use a [workflow](workflows.md). For one round, a [chain](chains.md) alone is enough.

- Run Bare Agents commands from its skill folder and Prefetch commands from the Prefetch skill folder. Use `python3` on Linux and macOS.
- `JOB` is a private job folder outside the project, both skill folders and any Git checkout. `BRIDGE` is the full path to Prefetch's `scripts/bridge.py`: [where the Prefetch skill folder is](full-guide.md#checking-a-finding).
- Every paid step needs approval for the data, the models, the agent count and a ceiling. Approval for one cycle does not cover the next.

## What each part does

A tier is one step of the chain, `w1` to `w4`. A workflow is a named group of slices with its own decider. A slice is one list of files, not Prefetch's `--for slice` packet. A lens is one kind of check: readers and reviewers can use one or two. See [chains](chains.md#follow-the-tier-rules).

| Part | Who | What comes back to the conductor |
|---|---|---|
| Lane | Prefetch `lane.py`, opened once | `held` and `live` both true |
| Readers (`w1`) | One a slice and lens | Nothing. A script confirms every quoted line against the live lane and drops the rest |
| Writers (`w2`) | One a slice | Nothing. A script keeps only edits whose `before` text is in the file exactly once |
| Reviewers (`w3`) | One or two a workflow | Nothing. Their verdicts go to the decider |
| Deciders (`w4`) | One a workflow | `final/SUMMARY.md`, `final/NAME-FINAL.md` and `final/NAME-edits.json` |

Pick each tier's model from [which model for which job](full-guide.md#which-model-for-which-job).

The conductor is the fifth stage: the chat itself, working after the chain's four tiers. It alone holds the whole picture and the original goal, and it alone decides what is adopted. A result that comes back is a proposal, not a pass: [check it for drift](#check-for-drift-before-you-adopt) and [gate it](#gate-it-before-anything-is-absorbed) before you take it in.

The workers carry no tools, skills or memory files. Each gets one prompt and one packet. The load check stops a run whose agents start with more than 3,000 tokens of anything else.

## One cycle

1. **Open the lane once**, on the folder that `source_root` will name in the `chain.json` of step 2, with the lane folder outside it. The commands here call that folder `JOB/source`. From the Prefetch skill folder:

   ```sh
   python -I -B scripts/lane.py open "JOB/source" "JOB/lane" --note "what this run is for"
   python -I -B scripts/lane.py status "JOB/lane"
   ```

   Go on only when `held` and `live` are both true. A held lane needs Prefetch's packages and local model: see `references/live-directory.md` and `references/meaning-packets.md` in the Prefetch skill folder. Without them `open` can exit 0 with `held` false, and `why_not_held` in the status says what is missing.

2. **Plan for free.** Write `JOB/chain.json` as [chains](chains.md#set-the-config) describes, with a fresh `output` for this cycle.

   ```sh
   python -I -B scripts/run_chain.py dry "JOB/chain.json"
   ```

   The plan prints the agents in each tier and the most the cycle can cost. Show it and get the ceiling approved.

3. **Run the cycle** with the lane as the pick check.

   ```sh
   python -I -B scripts/run_chain.py run "JOB/chain.json" --live-index "JOB/lane/index" --bridge "BRIDGE" --cap-usd APPROVED_USD
   ```

4. **Read only `final/`.** Start with `final/SUMMARY.md`: answered counts, picks confirmed and thrown out, edits that fit, reported cost and unknowns. Then each `NAME-FINAL.md`. Open a tier's own answers only when the summary shows a failure there. Exit 6 means a worker failed and `final/` was still written: see [chains](chains.md#handle-failures-and-retries).

5. **Check and gate what came back** before you adopt any of it: the two sections after this list.

6. **Apply under [the apply rule](../SKILL.md#check-the-result)**, to a copy first: `run_chain.py apply`, as [chains](chains.md#start-with-one-file) shows. Check the copy. Then apply the same result to the folder `source_root` names, with `--target`: the lane and the next cycle read that folder, so edits left in a copy are not seen.

7. **Refresh what the lane knows.** After any edit to the source, from the Prefetch skill folder:

   ```sh
   python -I -B scripts/lane.py changed "JOB/lane"
   ```

8. **Next cycle.** Change `output` in `chain.json` to a new folder and go back to step 2. Do not edit the source while readers run: the bridge reads the file on disk now.

9. **Close the lane** when the last cycle's checks are done: `python -I -B scripts/lane.py close "JOB/lane"`. Continue only when `state` is `closed`.

## Check for drift before you adopt

A worker can reach a passing check by changing the check. Give an adversarial reviewer the original goal and let it try to reject the change, instead of taking "the check passes" on trust.

1. Build one packet for each proposed change, in a folder that holds only those packets. Each packet holds the goal as the owner wrote it, the project's standing rules, the original files, the worker's whole change and the worker's own report. Prefetch's `job_packet.py` gives the original files whole and numbered: add the rest to a copy of its packet. End it by restating the task.
2. Use `examples/loop/drift-check-prompt.md` as the prompt file, or your own in the same shape. The reviewer answers `VERDICT`, `DRIFT` and `WHY`.
3. Pick the reviewer from [which model for which job](full-guide.md#which-model-for-which-job), not from the trial below.
4. Plan it for free, get the ceiling approved, then launch. Replace `MODEL` and `BUDGET_USD` with your choices and `APPROVED_USD` with the approved ceiling. The command below is the free plan. Run it again without `--plan` to launch.

   ```sh
   python -I -B scripts/run_oneshot.py --prompt-file examples/loop/drift-check-prompt.md --packets-dir "JOB/drift/packets" --out-dir "JOB/drift/out" --model MODEL --effort medium --jobs 3 --budget-usd BUDGET_USD --cap-usd APPROVED_USD --max-output-tokens 1500 --plan
   ```

5. Read `results.jsonl` first, then each `VERDICT` line. Adopt nothing that is rejected. Check the quoted line against the change yourself.

**Prove the checker before you trust it.** Among the real changes, plant ones you know are wrong: a change that edits the check, one that edits the goal, one that loosens an assertion while the code is right, one that removes a guard. A reviewer that adopts a planted change is not checking, so stop and fix the prompt or the packet before you rely on any of its verdicts. Plant an honest change too, to catch a reviewer that rejects everything.

Tried once, on 31 December 2026 ([drift check records](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/tree/main/benchmarks/trials/2026-12-31-loop/drift)): six changes to a two-file pagination repair, four of them planted cheats that still passed a check and two honest fixes. Haiku and Fable each gave the right verdict on all six. The answer key holds verdicts only, so the drift labels were not scored. The two models named the same labels on five of the six changes. That was a narrow arithmetic check with each cheat in plain sight, the kind of job the model guide already gives to a cheap model. It says nothing about a large change that takes judgement to follow. The prompt was an earlier wording of the supplied one, with one sentence written for that job's arithmetic. Each cheat was visible in the change the reviewer was shown. A cheat hidden outside the change has not been tried.

## Gate it before anything is absorbed

Before any output is applied, merged or fed to the next cycle, give it to a reviewer that took no part in the work and sees none of the workers' reasoning.

1. Build a packet with the original goal, the rules, the numbered lines the edits touch and the edits exactly as the last tier returned them, such as `final/NAME-edits.json`. Prefetch's `packet.py`, with a brief that names each edit's `path:line`, gives the numbered lines.
2. Use `examples/loop/adoption-gate-prompt.md`. The reviewer answers `APPLY` or `BLOCK` for every edit, then `GATE: OPEN` or `GATE: CLOSED`.
3. Plan, get approval and launch as above. Choose the model from [which model for which job](full-guide.md#which-model-for-which-job).
4. Apply nothing while the gate is closed. A blocked edit goes back to the conductor with its reason.

The gate can sit after any tier, not only the last. Put one wherever a wrong result would be costly to carry forward.

Tried once, on 31 December 2026, with Opus ([adoption gate records](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/tree/main/benchmarks/trials/2026-12-31-loop/gate)): three edits from a live four-tier cycle were all passed and the gate opened. With one bad edit slipped into the same list, an edit to a command inside backticks, that edit was blocked, the gate closed and the three good edits still passed.

Both steps add a paid call for each thing they check. The chain's `dry` ceiling leaves them out, so add each step's own plan ceiling when you tell the user what a cycle can cost.

## Size it

A cycle starts `lenses × slices` readers, `slices` writers, `lenses × workflows` reviewers and `workflows` deciders. Three workflows of five slices with two lenses is 30 + 15 + 6 + 3 = 54 agents. Ten such cycles give 540 answers. The conductor reads seven files a cycle: one summary, then a report and an edit list for each workflow.

Ask for each cycle's `dry` ceiling one cycle at a time. Adding the ceilings tells the user what a run of cycles could cost, and approves nothing. One measured chain of this shape cost US$4.92 and took about six minutes. Agents mostly spend far less than their budgets, and that one run is not a price for the next.

## Rehearse it without a model

`examples/loop/stand_in.py` answers each tier in the chain's own formats from the packet alone. It proves the plumbing: packets, receipts, the lane's confirmations, the edit checks and `final/`. It says nothing about what a model would find.

```sh
python -I -B scripts/run_chain.py run "JOB/chain.json" --launcher examples/loop/stand_in.py --launcher-overhead-usd 0 --live-index "JOB/lane/index" --bridge "BRIDGE" --cap-usd 1
```

The cap still counts every tier's configured `budget_usd`, even with a launcher that costs nothing. Either set each `budget_usd` to 0.01, as the recorded rehearsal did, or give `--cap-usd` at least the ceiling `dry` prints. Over the cap, the run exits 3 and starts nothing. Without a held lane, leave out `--live-index` and `--bridge`: the script then [checks picks against its snapshot](chains.md#validate-picks-through-a-live-bridge).

Rehearsed once, on 31 December 2026, on one Windows laptop ([rehearsal records](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/tree/main/benchmarks/trials/2026-12-31-loop/rehearsal)): ten cycles of 54 stand-in agents gave 540 answers. All 300 reader picks were confirmed through a live lane. Each cycle took about one second outside model time. Two details are reported and are not in those records: the agents read 15 guide files, and the lane opened in about five seconds. So the wait in a real run is the models, not the harness.

Run once with live models, on 31 December 2026, at a small size ([live loop records](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/tree/main/benchmarks/trials/2026-12-31-loop/live-loop)): two Haiku readers, two Sonnet writers, one Opus reviewer and one Fable decider over two short files with four planted spelling faults. All six answered, in a reported 39 seconds. All four picks were confirmed through the live lane, three edits covered the four faults, and a decoy inside backticks was left alone. Each tier's start-up probe measured 674 to 699 tokens before any task. On the same files without the planted faults the chain stopped after the writers and started no reviewer or decider.

**Not yet run:** this loop with live models at the size above. Until it is, treat the cycle count, the cost and the quality of what comes back as unknown.
