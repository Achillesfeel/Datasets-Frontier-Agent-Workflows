---
name: datasets-frontier-bare-agents
description: 'Scripts that launch separate model runs, paid from a budget. Use when the user gives a budget for agents or says you may use them, asks for a swarm, a hyperscale run, one-shots or a number of Haiku, Sonnet, Opus or Fable agents, readers, reviewers or builders, or wants a second opinion from another model, a delegated worker that edits and tests, a model chain, or a patch drafted, reviewed, challenged or chosen from several attempts by separate runs. Skip it for small lookups, mechanical edits, an ordinary code change you can make and test yourself, or a passing mention of agents.'
---

# Bare Agents

Pick the agent, limit its tools and measure the result.

Cost follows turns times context: every tool call re-reads the whole conversation. So scripts fetch, cheap no-tools agents read, and a strong model is spent only where judgement is needed. Keep inputs small and gather evidence once.

## Many quick answers: fire a wave

```sh
python -I -B "${CLAUDE_SKILL_DIR}/scripts/engine.py" fire "WHAT YOU WANT" --root "PROJECT" --cap-usd APPROVED_USD
python -I -B "${CLAUDE_SKILL_DIR}/scripts/engine.py" show
```

30 haikus draft, 8 sonnets and 3 opuses refine, 1 fable picks, and about 10 outputs come back in 6 to 25 seconds. A script checks every place named between the stages. `fire` returns at once, so fire more while it runs. `--loop 0` goes on until the project is covered. `--shape 1000,30,4,1 --slice 15` goes wide and tiny. Leave `--root` out for ideas and writing.

- Use it first for finding, listing, naming, checking and ideas. Use the next section for one hard question or a fix.
- Read only `show`. `watch --once` gives speed, money and the machine. Do not read the drafts.
- Outputs are leads. Check one against the file before you act on it.
- The words and each stage's settings are in [the engine](references/engine.md).

## One hard question, or a fix

```sh
python -I -B "${CLAUDE_SKILL_DIR}/scripts/frontier.py" do "THE QUESTION OR JOB, IN PLAIN WORDS" --root "PROJECT" --cap-usd APPROVED_USD
```

- It finds the code, sends readers, fetches what they say is missing, drops every quote that is not really in the files, and has one strong model write `ANSWER.md`.
- Add `--fix --check "COMMAND"` to have the change made in a copy. The command must pass and a second strong model must agree. You get `CHANGE.patch`. The project itself is not touched.
- Add `--file PATH` when you already know the files: it is cheaper and sharper than a search.
- It takes one to five minutes. Run it in the background. A small job cost US$0.43 and a question about a large repository US$0.77.
- Show the user the answer, not the machinery. Use the tools below only when this line does not fit the job. `frontier.py list` names them all.

## Find the scripts

In Claude Code, invoke the installed plugin with `/datasets-frontier-bare-agents:datasets-frontier-bare-agents`. The skill directory is `${CLAUDE_SKILL_DIR}`. Resolve script and guide paths from that directory, even when the current project is elsewhere.

For a copied skill or an unexpanded placeholder, use the full path of the folder containing this `SKILL.md`, `scripts/` and `references/`. In a checkout that folder is `plugins/bare-agents/skills/datasets-frontier-bare-agents`. Use the copied skill's own name when invoking it directly. Keep job files in a separate folder.

## The handover contract

Prefetch writes files and starts no agents. Bare Agents reads those files and reaches Prefetch only by the path it is given. A packet goes in through `--packet`, `--packets-dir` or a job's `context` key. A checked workflow's `prefetch` key holds the path to Prefetch's `scripts/job_packet.py`, best given as an absolute path. An answer comes back with its receipt, a row in `results.jsonl`. A `needs_context` answer whose receipt passed can ask Prefetch for one wider packet with `--missing-from`. Either plugin can be developed and tested without the other.

Optional reading, online only: [who writes and reads each file](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/docs/architecture.md#the-handover-contract).

## Match the shape to the job

Choose the smallest route that fits. A reader can start from an existing reviewed file. If the worker needs evidence beyond the listed files, use Prefetch's `packet.py --for slice` (a small packet: the code, its callers and tests) or `--for job` (adds docs and history) and put the result in the optional `context` key.

| The job | Shape |
|---|---|
| One or two reads, or an answer a script can give | No agent |
| A targeted change to known files | A **pair**, `build-review`: one builds, another who has not seen the builder's reasons judges it |
| A targeted piece of writing or change that needs the material understood first | A **pair**, `read-write`: one reads and says what is needed, one writes it |
| A change that a check you trust can decide | `quick`, or `gated` to start cheap and climb |
| A change that also needs judgement | `review`: a reader briefs the writer, and passing proposals get independent review |
| A costly mistake, or several good answers | `adversarial` or `contest` |
| A second opinion on a change already made | One one-shot on a packet of the goal, the originals and the change: see the [drift check](references/complete-loop.md#check-for-drift-before-you-adopt) |
| Many separate units, or reports that name no file | One-shots on packets, or [an orchestrator](#hand-over-a-whole-fan-out) that fetches and fires them |
| Many doers at once (a swarm) | A [wide wave](references/wide-waves.md), after one folder passes |

A stage is one step of a workflow. A tier is one step of a chain. A pair has up to two worker stages, each with a separate start-up probe: a small paid call that measures what an agent loads before its task. It can stop early and does no automatic repair. Check the plan for the full allowance.

After each result, ask what a careful engineer would do now. Failed: find out why before anyone writes another patch. Passed first time: try to break it. Nothing breaks it: check the history and the docs the packet listed, then write it up. Stop when the user has what they asked for.

## Choose

- Skip agents for one or two known reads. Script mechanical answers.
- State the request precisely before you pay for a stronger model. On the same 12 jobs, precise requests passed 83% and vague ones 43%.
- Pick the model from [which model for which job](references/full-guide.md#which-model-for-which-job).
- Use `run_oneshot.py` to read a complete packet without tools. Supply your own text or use a [Prefetch](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/tree/main/plugins/prefetch) packet.
- Use `run_worker.py` when each packet is a JSON slice whose cited lines must be checked, or when you want every answer as one JSON line in one file. It has no free plan and no total cap, so set `--max-budget-usd`. Otherwise prefer `run_oneshot.py --contract`. See [reader workers](references/reader-workers.md).
- Use `build_slice_packet.py` to pack one function with its callers or callees from a call graph. It runs through `uv`. Use `chunk_packets.py` to pack exact line ranges, many packets from a spec file, or a whole tree, with no graph. Neither starts an agent. See [slice packets](references/slice-packet.md).
- Use `playbook.py` before you quote a cost and after a run the user found useful. `estimate` works out a range from past runs: a starting guess, not a cap. `add` writes one line from the run's receipts. Tell the user, and keep the file outside the plugin and any checkout. See [the Playbook](references/playbook.md).
- Use `frontier.py` to reach every script of both plugins from one command, or to carry one job through one folder. `list`, `help VERB` and `doctor` start nothing. Verbs marked PAID can spend. See [one system](references/one-system.md).
- Use `spend.py` to count what runs cost from local transcripts and receipts, to see which skill files workers used, and to hold a limit across several launches. Its prices are a dated table: check them first. See [count what runs spent](references/spend.md).
- Use `alive.py` before you call a quiet job dead, or to be told when it ends. It never stops a process. See [is it still running](references/alive.md).
- Use `run_tool_worker.py` for a doer that must edit or test, with its own folder and the fewest tools. To give the doer a skill, read [skilled agents](references/skilled-agents.md) first.
- Use `run_chain.py` for [one-shots across models](references/chains.md). To repeat it over a held Prefetch lane and read only the last tier's result, follow [the complete loop](references/complete-loop.md).
- Use `workflow.py` to propose a locally checked patch to known text files, by a pair or a longer recipe. See the [examples](examples/README.md).

For an uncertain or costly change, consider the [measured route](references/workflows.md#start-from-a-brief). The `brief` and `check` commands plan for free by default. Adding `--execute --cap-usd APPROVED_USD` to either starts a paid draft with its own probe. Budget each draft and the final run separately within the approved total.

1. State the whole job. `workflow.py brief` drafts a list of what to state. The user must read and correct it, then save it as the job's `brief_file`. A precise request can skip the draft.
2. Use `workflow.py check` if you need a draft check. Read it before running it. In isolation, verify it catches the fault and accepts the intended behaviour: a wrong check certifies a wrong patch, and the measured runs ran their checks unread. Set `check_model`: left unset it falls back to the job's `model`. Use Opus as `check_model` when a wrong patch is costly. In the study scripts Sonnet cost about half as much per check as Opus. Do not use Haiku to draft the check: with precise requests and Haiku drafting it, the ladder got 27 of 48 runs right and stopped 20 times.
3. Recipe `gated` with a model `ladder` then runs behind that check. The measured runs set `stop_if_baseline_passes` and `share_check_output` to `true`. Both default to `false`. The second sends check log text to a model.

The figures behind this route are in [Start from a brief](references/workflows.md#start-from-a-brief). By default `workflow.py` rejects a brief with unresolved question marks at line ends. It cannot tell whether anyone read it.

## Pick a [workflow recipe](references/workflows.md)

The table above names each recipe in code style, such as `quick`. Set it as `recipe` in the job file. Two settings the table leaves out:

- `contest` compares several writers. Add `"adversarial": true` to challenge their proposals.
- Set `stages` or `writers` to vary models, effort, budgets or instructions.

## Plan, then launch

Use the full script paths below after Claude Code expands the skill directory. For a copied skill or manual shell command, substitute the actual [skill folder](#find-the-scripts) first. Replace `WORK` with the full path to your job folder. Make it a private folder outside the project, the skill folder and any Git checkout: packets, answers and receipts hold source text and must not be committed. Use `python3` if `python` is not found.

Set up the files first:

- `steps.md` is the prompt you write for the agent. A bare agent has only this prompt and its packet and cannot ask: see [write the prompt](references/full-guide.md#run-it).
- `packet.md` is the reviewed input for a one-shot. Use its real path. This route works without installing Prefetch.
- For many packets, give `--packets-dir` a folder that holds only the packets to send, such as `WORK/packets`. Every `*.md` in that folder is one paid agent, except an earlier run's answers. Keep `steps.md`, the Prefetch brief and any wider packet (`NAME.wide.md`) out of it: one unit beside those three planned as four agents. The plan lists `packet_names` and `warnings`. Read both, and check the count equals the number of units, before you launch.
- `JOB.json` is the workflow job file you write. Read [workflows](references/workflows.md) for its keys and for the `brief` and `check` commands.

A budget is the most one agent may spend. The ceiling is the most a plan can spend. The cap is the limit you pass: at or above the ceiling and within what the user approved.

Plan for free:

```sh
python -I -B "${CLAUDE_SKILL_DIR}/scripts/run_oneshot.py" --prompt-file "WORK/steps.md" --packet "WORK/packet.md" --model sonnet --budget-usd 0.70 --cap-usd 0.75 --plan
python -I -B "${CLAUDE_SKILL_DIR}/scripts/workflow.py" plan "WORK/JOB.json"
```

The next command spends money. Replace `APPROVED_USD` with the total the user approved. Never choose it yourself. Read the list under it before you run it.

```sh
python -I -B "${CLAUDE_SKILL_DIR}/scripts/workflow.py" run "WORK/JOB.json" --execute --cap-usd APPROVED_USD
```

- Of the launchers, only `run_oneshot.py` takes `--plan`. Remove it to launch. `workflow.py` plans with its `plan` command and `run_chain.py` with `dry`. `run_tool_worker.py` and `run_worker.py` have no free plan, so their first run is paid.
- Each launcher takes different flags. Get them from [commands](references/commands.md) before you launch.
- A workflow can include an extra `context` file. Check it for private data first: every model stage sends it to a model.
- `workflow.py` does not search for the script its `prefetch` key names. Only `examples/prepare.py` does. If Prefetch is not installed, stop and ask the user to install it: `/plugin install datasets-frontier-prefetch@datasets-frontier-agent-workflows`, after `/plugin marketplace add Achillesfeel/Datasets-Frontier-Agent-Workflows` if that marketplace is not added yet.
- Fill in the [launch card](references/full-guide.md#rules-for-every-wave) and show it to the user. Check the chain's `dry` estimate against its approved cap. Tool workers have no total cap flag. Reserve one `--budget-usd` per worker and one for the probe. With `--skill`, also reserve one per folder for possible [discovery calls](references/skilled-agents.md#get-approval) outside the printed estimate. Use fresh, isolated folders because skill copies and project settings can be replaced.
- Confirm approval covers the job, data, model and total spend. Existing approval stands within its limits. Naming a skill or recipe grants none.
- Ask only for missing facts that block the work.
- Allow a nominal 5 US cents per one-shot batch for its probe, not per agent. Doers probe separately.
- Keep secrets out. Keep permission checks and guard hooks on. Report blocked work.
- Use `--contract` for one JSON object per packet, when you need `needs_context`. Ask for `PICK` lines when a script will confirm the quotes. Omit `--contract` for [grouped questions](references/commands.md#grouped-questions), which return an array for `questions.py check`.

### Limit, resume and steer a launch

Add these to a launch when you need them. Each command below is a free plan until you remove `--plan`, except the doer and `apply` lines.

```sh
python -I -B "${CLAUDE_SKILL_DIR}/scripts/run_oneshot.py" --prompt-file "WORK/steps.md" --packets-dir "WORK/packets" --out-dir "WORK/answers" --model haiku --jobs 3 --budget-usd 0.50 --cap-usd 1.55 --max-overhead-tokens 1600 --max-input-tokens 10000 --plan
python -I -B "${CLAUDE_SKILL_DIR}/scripts/run_oneshot.py" --prompt-file "WORK/steps.md" --packets-dir "WORK/packets" --out-dir "WORK/answers" --model haiku --jobs 3 --budget-usd 0.50 --cap-usd 1.55 --resume --plan
python -I -B "${CLAUDE_SKILL_DIR}/scripts/run_oneshot.py" --prompt-file "WORK/steps.md" --packet "WORK/packet.md" --model sonnet --budget-usd 0.70 --cap-usd 0.75 --system-file "WORK/role.txt" --plan
```

- `--max-overhead-tokens N` sets the most an agent may load before its task. `--max-input-tokens N` caps one agent's input and has no default. See [limit what an agent starts with](references/commands.md#limit-what-an-agent-starts-with).
- `--resume` with the same `--out-dir` skips packets that already have a good, matching answer and runs the rest. It checks each answer file against its receipt. Without it every packet is paid again. See [resume a batch](references/commands.md#resume-a-batch).
- `NAME.task` beside `NAME.md` gives that packet its own question. Leave it out of a job whose answers Prefetch checks. `--no-packet-tasks` ignores such files. See [give one packet its own task](references/commands.md#give-one-packet-its-own-task).
- `--system TEXT` or `--system-file FILE` replaces the one-line system prompt. See [replace the system prompt](references/commands.md#replace-the-system-prompt).

The next command starts paid doers at once. Allow one `--budget-usd` per worker, one for the probe and one per folder for discovery.

```sh
python -I -B "${CLAUDE_SKILL_DIR}/scripts/run_tool_worker.py" --prompt-file "WORK/task.md" --dirs "WORK/a" "WORK/b" --model sonnet --tools Bash,Read,Edit,Glob,Grep --skills on --only-skills debugging --max-overhead-tokens 18000 --stagger 2 --budget-usd 1 --jobs 2 --out "WORK/live.jsonl"
```

- `--only-skills a,b` keeps the named skills already in each folder and switches the others off. It needs `--skills on` and can be repeated. See [skilled agents](references/skilled-agents.md).
- `--max-overhead-tokens N` sets the doer's load limit for one run. The defaults are 12,000 tokens, or 15,000 with skills on.
- `--stagger SECONDS` spaces the starts. A `stagger` in a `--control` file replaces it. See [control a wide wave](references/commands.md#control-a-wide-wave).

The next commands change files in the target. They call no model. Ask first unless [applying a result](#check-the-result) allows it.

```sh
python -I -B "${CLAUDE_SKILL_DIR}/scripts/run_chain.py" apply "WORK/chain.json" --target "WORK/worktree" --skip E-A1-02
python -I -B "${CLAUDE_SKILL_DIR}/scripts/run_chain.py" apply "WORK/chain.json" --target "WORK/worktree" --only E-A1-01 E-A1-03
```

- `--skip` leaves the named decided edits out. `--only` puts in just the named ones. The ids here are examples: take the real ones from `final/<workflow>-edits.json`, and use `WORKFLOW:INDEX` when two edits share one. Never prune that file by hand: `apply` refuses it. See [chains](references/chains.md).

## Hand over a whole fan-out

One doer that holds only the Prefetch skill, the orchestrator, can run many readers for you. It does not read the project itself:

1. It builds one packet per unit with one Prefetch command.
2. It fires one no-tools reader per packet with `run_oneshot.py --contract`.
3. For each reader that answers `needs_context`, it builds one wider packet with `packet.py --missing-from` and asks a fresh reader once.
4. It hands back a table.

Measured once, with meaning packets and their wide packets in place of `--missing-from`: 11 of 12 reports placed, none wrong, in five turns and about two minutes. Get approval for its total first, because its readers spend outside its own budget. [How to launch it](references/full-guide.md#run-it)

## How much one agent can read

Keep it under about 800,000 tokens when the model has a million-token window. Use a smaller packet when the task or context limit allows less. Numbered source code runs at about 2.4 bytes a token in the original samples. Notes and logs run at about 1.7 bytes a token. Measure your input when close to the limit.

`run_oneshot.py` warns above 1.3 MB and refuses to send a packet above 2.4 MB. These limits count bytes, not tokens. A packet the script accepts can still be too big: notes and logs reach 800,000 tokens at about 1.36 MB, and numbered code at about 1.9 MB. For notes and logs, treat the warning as the limit.

An agent holding a big packet should answer in one turn with no tools: any tool call re-reads it all.

## Check the result

- Stop at a failed stage or tier. Read its error before spending again.
- A row with `model_swap` was answered by another model than the one you asked for, after a safeguards stop. It is never `ok`. Read the kept answer, then accept it by hand or run that job again on a model you name.
- Take cost from receipts. If missing, write "unknown" and reserve the full cap.
- [Match quotes to the live source](references/full-guide.md#checking-a-finding), then test behaviour.
- Run [`scripts/synthesis_check.py`](references/synthesis.md) on structured claims. The script does not read the claim's words, so a pass does not prove the wording. When two values conflict, re-read the source line. The source wins.
- Run [`scripts/rows_check.py`](references/rows-check.md) on rows or quoted items from a batch. It checks that each document was answered once and each quote is really there, and it lists the ids to ask again.
- Run [`scripts/verify_run.py`](references/verify-run.md) on the transcript folder of a finished Claude Code workflow run, to see which model and effort served each worker.
- Run [`scripts/proof.py`](references/proof.md) `take` before a doer starts and `check` after it. It names every file in the places you list that changed outside the ones you allowed.
- Run only trusted checkers. A copy is not a sandbox, so isolate generated code from credentials, private data and external access.
- **Applying a result.** No tool here applies anything by itself: a workflow writes `selected.patch`, a chain writes its edits to `final/`, and [`apply_reviewed.py`](references/apply-reviewed.md) copies reviewed files over live ones by hash, as a dry run until `--write`. Apply one without asking only when all three hold. The user asked for the change to be made. It passed a check: a workflow patch has passed the job's own check, while chain edits have passed none, so they need the [drift check and adoption gate](references/complete-loop.md#check-for-drift-before-you-adopt) or a check the user named. And it can be undone, as in a clean Git tree or a copy. Otherwise show it and ask first, and always ask when it deletes a file or touches client or private data. Then say what changed.

See the [full guide](references/full-guide.md) for more detail.
