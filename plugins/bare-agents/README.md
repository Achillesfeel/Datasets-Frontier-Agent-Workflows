<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/banner-dark.png">
  <img src=".github/assets/banner-light.png" alt="Datasets Frontier Bare Agents" width="100%">
</picture>

# Datasets Frontier Bare Agents

**Give Claude a bounded job. Get a proposal you can test and undo.**

Write a job file and a check for the behaviour you want. In a checked workflow, Claude proposes a fix on a copy. The workflow tests it and saves the selected patch for review. It leaves applying the patch to you.

The `plan` command prints the maximum planned spend without calling a model. Actual charges can differ.

[Install](#install-in-claude-code) · [Try the free plan](#try-the-free-plan) · [Choose a workflow](#choose-a-workflow) · [Did a second opinion help?](#did-a-second-opinion-help) · [Get Prefetch](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/tree/main/plugins/prefetch)

## Install in Claude Code

Add the shared marketplace once, then install Bare Agents. If you already use either plugin, check its source before switching. Keep one enabled copy of each. The earlier `bare-agents` and the current `datasets-frontier-bare-agents` count as the same plugin, and so does a copy from either earlier standalone marketplace. [Using an existing installation](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/docs/architecture.md#using-an-existing-installation)

```text
/plugin marketplace add Achillesfeel/Datasets-Frontier-Agent-Workflows
/plugin install datasets-frontier-bare-agents@datasets-frontier-agent-workflows
```

A one-shot reader can use a packet you provide. Checked patch workflows also need Prefetch’s `job_packet.py`: see [the handover contract](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/docs/architecture.md#the-handover-contract). You can install Prefetch from the same marketplace.

```text
/plugin install datasets-frontier-prefetch@datasets-frontier-agent-workflows
```

To try the installed skill in Claude Code, enter this request.

```text
/datasets-frontier-bare-agents:datasets-frontier-bare-agents Plan a review of one packet. Show the inputs and cost. Do not launch workers.
```

The [skill guide](skills/datasets-frontier-bare-agents/SKILL.md#find-the-scripts) explains how to locate the scripts in an installation or a copied skill. Invoking the skill alone gives no permission to spend, send data or change files.

## Try the free plan

This example needs only the checkout. A list skips its first rows and drops its final partial page. The plan allows for two independent writers and a challenge to each passing proposal. These commands stop at the plan.

With Python 3.10 or later and Git, start in an empty directory. Type `python3` if `python` is not found.

```sh
git clone https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows.git
cd Datasets-Frontier-Agent-Workflows
python -I -B plugins/bare-agents/skills/datasets-frontier-bare-agents/examples/prepare.py paging ../demo --contest --adversarial
python -I -B plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/workflow.py plan ../demo/JOB.json
```

Look for `"ceiling_usd": 3.7`. That is a **US$3.70 ceiling** for this example. It counts every stage that might run, and one small start-up check for each batch of agents. Stop here unless you have approval to spend.

`prepare.py` finds Prefetch in `plugins/prefetch` and puts the example in a new `demo` folder beside the checkout. [Other layouts](skills/datasets-frontier-bare-agents/examples/README.md#prepare-and-plan-for-free)

### What a real run did

One reader briefed two Haiku writers, and they proposed the same fix. Two reviewers checked it, then two challengers supplied new inputs. Both matched the local reference. The runner skipped the tie-breaker, rechecked the result and wrote a patch. Applying it to a fresh copy passed the page checks. Reversing the patch restored the original bytes.

The run used seven workers and four probes. [See both examples and the command that runs them](skills/datasets-frontier-bare-agents/examples/README.md)

## Choose a workflow

Pick the smallest shape that fits the job.

| Recipe | Choose it for | How it decides |
|---|---|---|
| `quick` | One clear change | A single writer and a local check |
| `build-review` | A small change that should not rest on one opinion | One builder, a local check and one independent reviewer |
| `read-write` | A small change that needs reading up first | One reader briefs one writer, then a local check |
| `gated` | A job with a strong check | Try models in the order you specify and stop at the first passing proposal |
| `review` | Changes across several files | A reader, writer, build and independent review |
| `adversarial` | Fixes where you want a failing input you can replay | Ask for a counterexample and replay it when a trusted checker is supplied |
| `contest` | More than one fix could be right | Compare two to ten writers and judge distinct passing proposals blind |

- Fetch the evidence first with Prefetch's `packet.py --for slice` or `--for job`, and name that packet in the job's `context` key. A slice gives workers the relevant code, callers and tests. Use a job packet to add documentation and history when available.
- Add `"adversarial": true` to a contest for both checks.
- Set different instructions, models and effort for each stage.

In the first real `build-review` run, Sonnet built a fix to Prefetch and Opus approved it for 26 US cents. [Write your own job](skills/datasets-frontier-bare-agents/references/workflows.md)

## Did a second opinion help?

Yes. Eight faulty fixes all passed a quick check. In 72 Claude reviews of those fixes, 68 rejected the fix and none accepted it. The other 4 replies were invalid. Reviewers accepted the eight correct fixes in all 72 reviews. [The numbers and how to recount them](benchmarks/README.md)

On working repairs the answer depends on what a wrong result costs. In a separate study of six jobs, each recipe made 36 attempts.

| Recipe | Correct | Wrong | Stopped |
|---|---:|---:|---:|
| `review` | 22 | 11 | 3 |
| `adversarial` | 18 | 2 | 16 |

If a wrong result is costly, count the stopped jobs as part of the price. These are the original grades, in `graded.scoring_sensitivity` of the [shared results](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/benchmarks/results.json). [All four recipes and the scoring rules](docs/HISTORY.md#28--when-a-smaller-job-was-enough)

## One reader, without Prefetch

If you already have a text packet, the one-shot launcher can plan a single reader. This example uses the supplied brief for a fictional notice. From the root of the checkout, it prints a plan and starts nothing.

```sh
python -I -B plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/run_oneshot.py --prompt-file plugins/bare-agents/skills/datasets-frontier-bare-agents/examples/notice/request.txt --packet plugins/bare-agents/skills/datasets-frontier-bare-agents/examples/notice/src/brief.md --out-dir ../oneshot-answers --model sonnet --budget-usd 0.70 --cap-usd 0.75 --plan
```

Add `--max-input-tokens 10000` to that command to cap what one reader may be sent: the plan then lists any packet over the cap and exits 10. Add `--resume` to a stopped batch, with the same `--out-dir`, to run only the packets that have no good answer yet. A `NAME.task` file beside a packet gives that packet its own question, and `--system-file` replaces the one-line system prompt. [Every flag](skills/datasets-frontier-bare-agents/references/commands.md#limit-what-an-agent-starts-with)

The plan warns that `brief.md` looks like a brief. Here it is the packet on purpose. `--out-dir` names a folder beside the checkout, because a launch without it writes `answers` beside the packet, inside this repository.

## Use only what you need

- [One-shot readers](skills/datasets-frontier-bare-agents/references/commands.md#run-one-shot-agents) get one packet and no tools.
- [Skilled workers](skills/datasets-frontier-bare-agents/references/skilled-agents.md) can use named tools in their own job copies. `--only-skills` keeps the skills you name and `--max-overhead-tokens` sets the start-up load limit for one run.
- [Wide waves](skills/datasets-frontier-bare-agents/references/wide-waves.md) cap parallel work and let you pause new starts. `--stagger` spaces the starts from the first one.
- [Chains](skills/datasets-frontier-bare-agents/references/chains.md) pass checked findings between models. `apply --skip` and `apply --only` choose which decided edits go in.
- [Reader workers](skills/datasets-frontier-bare-agents/references/reader-workers.md) are the original launcher: one task and one packet for each reader, JSON slice packets or text, with every result as one JSON line. They have no free plan and no total cap.
- [Slice packets](skills/datasets-frontier-bare-agents/references/slice-packet.md) hold one function and its callers or callees, cut from a call graph through `uv`, or the exact line ranges you name. The scripts start no agent.
- [The Playbook](skills/datasets-frontier-bare-agents/references/playbook.md) keeps one dated line for each run that proved useful and quotes a cost for the next one. The file is yours and lives outside the plugin. A [seed](skills/datasets-frontier-bare-agents/references/playbook-seed.md) holds the first recorded runs, as reported.
- [One system](skills/datasets-frontier-bare-agents/references/one-system.md): `frontier.py` reaches every script of both plugins from one command and can carry one job through one folder.
- [Synthesis checks](skills/datasets-frontier-bare-agents/references/synthesis.md) compare claims with evidence rows.
- [Row checks](skills/datasets-frontier-bare-agents/references/rows-check.md) hold a batch's answers against the documents it was given and list the ones to ask again.
- [Run checks](skills/datasets-frontier-bare-agents/references/verify-run.md) say which model and effort served each worker of a Claude Code workflow run.
- [Hash lists](skills/datasets-frontier-bare-agents/references/proof.md) show whether a worker changed anything outside the places you allowed.
- [Apply reviewed files](skills/datasets-frontier-bare-agents/references/apply-reviewed.md) copies files over their live copies only when every hash is the one reviewed. It is a dry run until `--write`, and keeps a backup and a receipt.
- [Spend counts](skills/datasets-frontier-bare-agents/references/spend.md) read cost back from transcripts and receipts and keep a ledger with a limit. The price table is dated, so check it before you rely on it.
- [Is it still running](skills/datasets-frontier-bare-agents/references/alive.md) asks the operating system about one long job, or waits for it to end.

Before running a job, confirm approval covers the account, data, tools and spend. Use trusted checkers and fresh, isolated worker folders. Tools can reach beyond a working copy. With `--skill`, the launcher replaces same-name skill copies and can change local project settings. `--only-skills` copies nothing and changes the same settings. [Allow for discovery](skills/datasets-frontier-bare-agents/references/skilled-agents.md#get-approval) in addition to the printed estimate. Review a patch before applying it within the agreed scope.

## Codex

The plugin carries a Codex manifest and skill card. Nobody has loaded it in Codex, and the workers are still Claude Code. [What is untested](docs/CODEX.md)

## Run the tests

From the repository root, run the Bare Agents suite on its own.

```sh
cd plugins/bare-agents
python -m pip install pytest
python -m pytest -q -rs tests
```

There is one test file for each script, and one each for shared rules, worker limits, the examples, the benchmark and the links in the guides. They work offline and call no model. `-rs` lists each skipped test and why, such as a check that needs Linux.

**2.9.0** · [Skill](skills/datasets-frontier-bare-agents/SKILL.md) · [Full guide](skills/datasets-frontier-bare-agents/references/full-guide.md) · [Development history](docs/HISTORY.md) · [Project notes](.claude/CLAUDE.md) · [Shared evidence](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/docs/evidence.md) · [Both plugins](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows) · [Contributing](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/CONTRIBUTING.md#offline-checks) · [Changelog](CHANGELOG.md) · [MIT licence](LICENSE)
