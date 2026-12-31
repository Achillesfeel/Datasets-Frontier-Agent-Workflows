# Run a four-tier review chain

[`run_chain.py`](../scripts/run_chain.py) passes files through readers, writers, reviewers and deciders, with script checks between tiers. Agents start through [`run_oneshot.py`](../scripts/run_oneshot.py) with one packet and no tools, and without a prompt cache.

- Use a chain to check many files against written rules and get exact edits.
- See [`SKILL.md`](../SKILL.md) for smaller jobs or work that needs tools.

These words have one meaning on this page:

- A **tier** is one step of the chain, `w1` to `w4`. A stage is a step of a [`workflow.py` job](workflows.md), though the script's own messages can call a tier a stage.
- A **workflow** here is one named group of slices with its own decider. It is not a `workflow.py` job.
- A **slice** is one list of files in a workflow. It is not Prefetch's `--for slice`, which builds a small packet.
- A **lens** is one kind of check. The `lenses` setting says how many to use. See [Follow the tier rules](#follow-the-tier-rules).

## Know what needs authority

| Step | Cost and authority | Success |
|---|---|---|
| `dry` | Free, writes nothing | Exit 0 and a printed plan |
| `run` | Paid, needs approval for data, models, agent count and ceiling | Exit 0 and a complete `final/SUMMARY.md`. For exit 6, see [Handle failures and retries](#handle-failures-and-retries) |
| `apply` | No model cost. It edits the target, so [the apply rule](../SKILL.md#check-the-result) decides whether you ask first | Exit 0 and every edit marked `applied` in `final/APPLY.md` |

- `run` sends the listed files and rules to the models.
- The `src` folder inside the output folder is a copy, so your own files stay as they are. It does not hold a script back: anything you run there can still reach your other files and the network.

## Start with one file

Create a job folder outside the skill.

- Put `Choose the color for the status label before you save the page.` in `source/GUIDE.md`.
- Put `R1. Use Australian spelling. Change only the misspelt word.` in `RULES.md`.
- Copy `source` to `worktree`.
- Save this as `chain.json`.

```json
{
  "source_root": "source",
  "rules_file": "RULES.md",
  "workflows": [{"name": "A", "files": ["GUIDE.md"]}],
  "tiers": {
    "readers": {"model": "haiku", "jobs": 1, "budget_usd": 0.10},
    "writers": {"model": "sonnet", "jobs": 1, "budget_usd": 0.30},
    "reviewers": {"model": "opus", "jobs": 1, "budget_usd": 0.60},
    "deciders": {"model": "fable", "jobs": 1, "budget_usd": 1.00}
  },
  "output": "chain-out",
  "target": "worktree"
}
```

Run commands from the Bare Agents skill folder, in a clone or an installed copy. Replace `JOB` with the full path to the job folder. Use `python3` on Linux and macOS.

**1. Plan for free**

```sh
python -I -B scripts/run_chain.py dry "JOB/chain.json"
```

- Expect 4 agents and a US$2.20 ceiling. That is US$2.00 of budgets plus 4 × US$0.05 overhead, one per tier, for the launcher's start-up probe: a small paid call that measures what an agent loads before its task.
- Check that the launcher path in the plan ends in `run_oneshot.py`. Check that the ceiling is US$2.20 or less. That is the cap in step 2. `dry` exits 0 even when the ceiling is above the cap.

**2. Run after spending approval**

```sh
python -I -B scripts/run_chain.py run "JOB/chain.json" --cap-usd 2.20
```

- Check that readers and writers show `1/1 answered`.
- Reviewers (`w3`) and deciders (`w4`) show `1/1 answered` only when the writers produce an edit. With no edit they start no agent and say why. In that case skip step 3, report the writers' notes from `final/A-FINAL.md`, and ask before a new paid run.
- Read `final/A-FINAL.md` and `final/A-edits.json`. Entries under `dropped` will not be applied. Show every kept edit and every `dropped` entry before step 3.

**3. Apply, under the apply rule**

Chain edits have passed no check of their own. Follow [the apply rule](../SKILL.md#check-the-result): ask first, unless the user asked for the change, the edits passed a check and the target can be undone. Apply to a copy first.

```sh
python -I -B scripts/run_chain.py apply "JOB/chain.json" --target "JOB/worktree"
```

- Expect at least one edit applied and `0 not`. Inspect the changed file.
- To leave a decided edit out, name its `id` from `final/A-edits.json` with `--skip`, or name the ones to keep with `--only`. The two do not go together. Put the option after `CONFIG` and `--target`, and write an id that starts with a dash as `--skip=-ID`. Each edit left out is listed as `left out` with the reason in `final/APPLY.md` and does not make the exit code 1. An id that no decided edit has stops `apply` with exit 2 before anything is written, and so does an id that two decided edits share: name one of those by its place, `WORKFLOW:INDEX` counting from 0 in the file, as the error lists it (`A:0` is the first edit of `A`). A later `apply` without the option puts the rest in. `--skip` and `--only` never take an edit out of the target: one that an earlier `apply` put in stays and is listed as `already in`.

```sh
python -I -B scripts/run_chain.py apply "JOB/chain.json" --target "JOB/worktree" --skip E-A1-02
python -I -B scripts/run_chain.py apply "JOB/chain.json" --target "JOB/worktree" --only E-A1-01 E-A1-03
```

- `E-A1-02` and the others here are example ids. Read the real ones from `final/A-edits.json`: a decider that gives no id gets one like `F-A-01`.

- Add files, slices or lenses only after this check passes.

## Follow the tier rules

| Tier | Agents | Script check |
|---|---|---|
| `w1` readers | Lenses × slices | Confirms quoted words |
| `w2` writers | One per slice | Finds each `before` text exactly once |
| `w3` reviewers | Lenses × workflows with edits | Counts accept, amend and reject |
| `w4` deciders | One per workflow with edits | Rechecks edits and requires a report |

- Lens 1 checks the rules. Lens 2 checks file agreement for readers and usability for reviewers.
- Readers, writers and reviewers can partly fail while the chain continues. The run then exits 6. See [Handle failures and retries](#handle-failures-and-retries).
- Every scheduled decider must succeed, or the script publishes no decisions.
- A workflow whose writers produced no edits starts no reviewer and no decider. Its `final/` report lists the writers' notes.

## Set the config

Config paths are relative to the config file. Command-line paths are relative to the current folder.

- Require `source_root`, `rules_file`, `workflows` and all four `tiers`.
- Write the rules file as numbered rules with the fixes allowed. It goes into every packet whole.
- Give each workflow a unique `name` using letters, digits or `_`.
- Use `files` for one slice or `slices` for a list of file lists. Entries can be files, folders or `*` globs that match only files.
- Keep each editable file in one workflow to avoid competing decisions.
- Give each tier a `model`, `jobs` of at least 1 and a positive `budget_usd` per agent.
- Set `lenses` to 1 or 2 for readers and reviewers. The default is 1.
- Set `effort` globally or per tier. The default is `low`.
- Keep `output` away from inputs. The default is `chain-out`.
- Set `target` and `editable` if needed. `editable` defaults to `[".md"]`.

## Choose options

The syntax is `run_chain.py {dry,run,apply} CONFIG [w1|w2|w3|w4]`. The tier defaults to `w1` and affects only `dry` and `run`. It names the tier to start from. A start at `w2` or later uses the saved results of the tiers before it.

| Option | Effect |
|---|---|
| `-h`, `--help` | Shows help |
| `--cap-usd N` | Sets the invocation cap, default 5 |
| `--over-cap-ok` | Permits a plan above the cap, needs explicit approval |
| `--live-index FOLDER` | Selects a live index, requires `--bridge` |
| `--bridge PATH` | Selects prefetch's `bridge.py`, requires `--live-index` |
| `--target FOLDER` | Overrides the config target for `apply` |
| `--skip ID [ID ...]` | With `apply`: leaves out the decided edits with these ids or places, not with `--only` |
| `--only ID [ID ...]` | With `apply`: puts in only the decided edits with these ids or places, not with `--skip` |
| `--launcher PATH` | Selects a custom launcher |
| `--launcher-overhead-usd N` | Sets custom launcher overhead per tier |

## Control cost

- The ceiling adds every scheduled agent's budget and one overhead per tier. It is not a price estimate.
- Each resumed run gets a new cap. Check `spend.jsonl` first.
- In the invocation total, `N unknown` includes missing or unpriced worker and probe receipts. Check each tier’s `answers/results.jsonl` and `answers/probes.jsonl` against `spend.jsonl`. Reserve the applicable worker budget for each unknown worker and the planned probe or launcher overhead for an unknown probe. If you cannot separate them, keep the unresolved tier allowance reserved.
- Agents mostly spend far less than their budget. In the run below the budgets came to 52.50 dollars and the spend to 4.92 dollars. Set each budget as the most you would accept one agent spending, then set the cap to match.

Measured once: a chain reviewed skill pages in three workflows, five slices each, against nine rules.

| Tier | Agents | Cost | Time |
|---|---:|---:|---:|
| Haiku readers | 30 | 0.19 dollars | 129 s |
| Sonnet writers | 15 | 1.57 dollars | 80 s |
| Opus reviewers | 6 | 1.21 dollars | 76 s |
| Fable deciders | 3 | 1.95 dollars | 90 s |
| In all | 54 | 4.92 dollars | about 6 minutes |

- All 78 picks that came back were confirmed on their line, and every one of the 54 agents answered.
- The deciders kept 60 edits. When applied, 52 fitted the files. For 8, the `before` text was no longer there exactly once.

## Validate picks through a live bridge

A pick is a reader's quoted finding: a file, a line and the exact words. By default, the script checks picks against the snapshot, the `src` copy in the output folder. It accepts words on the named line, within three lines or in exactly one place in the file.

The optional bridge checks a window of up to three lines either side of the named line in a live [Prefetch](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/tree/main/plugins/prefetch) index. The chain does not search for Prefetch, so give both paths yourself.

- Replace `BRIDGE` with the full path to Prefetch's `bridge.py`. In the checkout, use `plugins/prefetch/skills/datasets-frontier-prefetch/scripts/bridge.py`. In an installation, it is `scripts/bridge.py` under [the Prefetch skill folder](full-guide.md#checking-a-finding).
- First open a Prefetch lane on `JOB/source`, with `LANE` outside it: `python -I -B scripts/lane.py open "JOB/source" "LANE"` from the Prefetch skill folder. Go on only when `lane.py status "LANE"` shows `held` and `live` both true.
- Replace `INDEX` with the full path to `LANE/index`, the folder that holds `LIVE.json`. The lane must hold the files at the same relative paths as `source_root`.
- Do not edit `JOB/source` until the first tier ends. The bridge reads the file on disk now, not the chain's snapshot.
- Check that `bridge.py` comes from a source you trust before you run it. It runs with your permissions.

Test a known line first, without starting an agent.

```sh
python -I -B "BRIDGE" "INDEX" confirm GUIDE.md 1 "Choose the color for the status label"
```

- Continue only if the output starts with `CONFIRMED`. For an exact line, look for `on that exact line`. `confirm` reads the file on disk each time. A holder, the Prefetch process that keeps the lane's index in RAM, still runs the old code if it was left running since before an upgrade of Prefetch. If the lane is yours, close it and open a new one in a fresh folder. Leave a holder that another chat opened running. The Prefetch skill page has the steps.
- Add `--live-index "INDEX" --bridge "BRIDGE"` to a run from `w1`. Later tiers do not use it. The two options go together, and both paths must exist.
- A dead index can stop the run with exit 5 after reader spending.

## Handle failures and retries

| Exit | Meaning |
|---|---|
| 0 | Command completed |
| 1 | `apply` skipped one or more edits and the target is partly edited. List each `NOT APPLIED` line of the newest report in `final/APPLY.md`, which comes first, with its reason. Place an edit by hand only when it was skipped for its `before` text, that text has plainly moved to one place, and `after` goes in unchanged. Then check the file, and do not run `apply` on that target again, because it can put the same edit in twice. Report every other skipped edit and leave it. Make no new edits, because nobody has reviewed them |
| 2 | Invalid input, changed data or missing prerequisite |
| 3 | Over the cap, no agents started |
| 4 | Launcher failed, no answers succeeded or decisions were incomplete |
| 5 | Live index unavailable |
| 6 | The chain wrote `final/`, but at least one worker failed in a new or reused tier. `final/SUMMARY.md` gives the count. |
| 11 | The launcher exited 11, a usage limit. Once the limit has reset, run again from the tier `STOPPED.md` names |

- Resuming from `w2` keeps failures from `w1`. To identify missing answers, compare each tier’s `packets/` with its `answers/results.jsonl` and accepted answer files. Include tiers reused from earlier attempts.
- A run that starts at an unfinished tier keeps its answers and passes `--resume`, so only the rest are paid for. This needs the built-in launcher and the same inputs, model, effort and lenses. Start at that tier: an earlier start moves it to `previous/`.
- If a run stopped early, inspect `STOPPED.md` when present and the affected tier’s `launch.log`. The chain does not retry tiers itself.
- Reconcile any `in_flight` entry in `progress.json` with `spend.jsonl` before retrying.
- After exit 4, 5 or 6, report the failed agents and ask whether to retry. Subtract reported spend and [unresolved allowances](#control-cost) from the approved total. Retry only if the remainder covers the `dry` ceiling for the failed tier and all later tiers you will rerun.
- Apply a result from exit 6 only after you have identified the gaps and the user accepts them.

```sh
python -I -B scripts/run_chain.py run "JOB/chain.json" w3 --cap-usd 1.70
```

- Restart from `w1` if sources, rules, workflows or `editable` change.
- A repeated `apply` on the same target leaves alone the edits recorded in `final/applied.json` and reports them as `already in`. Use a fresh copy if `final/applied.json` is lost or the target was edited by hand since the last `apply`, and after a new `run`, which archives `final/` and that record with it.

## Keep old results separate

- Each rerun moves replaced tiers and `final/` into `previous/`. A resumed tier stays in place.
- `apply` rejects archived, incomplete or hand-edited decisions. Do not prune `final/A-edits.json` by hand: use `apply --skip` or `apply --only`.
- Use one run at a time per output folder.

## Use a custom launcher

- Pass a trusted Python script with `--launcher`, or set `RUN_CHAIN_LAUNCHER`. The option wins.
- Accept `--prompt-file`, `--packets-dir`, `--model`, `--effort`, `--jobs`, `--budget-usd` and `--out-dir`, and `--confirm-count` above 10 packets. `--cap-usd` goes to the built-in launcher only.
- Write `NAME.answer.md` files and `results.jsonl` rows with `packet`, `ok` and `cost_usd` to `--out-dir`.
- Enforce budgets inside the launcher. The chain cannot do that for you.
- Set overhead to 0 only for a verified offline stub. The default is US$0.05 per tier.
