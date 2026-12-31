# Changelog

From 2.8.10 the plugin was released from two repositories, and the same version number can describe different changes. Where the notes differ, **Standalone repository.** marks the text from the earlier Datasets-Frontier-Bare-Agents repository and **Combined repository.** marks the text from this one, Datasets-Frontier-Agent-Workflows. Both are quoted as written. An entry without labels reads the same in both. Pull request numbers such as #23 belong to the earlier standalone repository.

## 2.9.0

- The engine: loaded workers that stay up, and waves of haiku, sonnet, opus and fable fired at them. `engine.py`, or `frontier.py fire`, `show`, `watch` and `stop`. See `references/engine.md`.
- `do`: one line from a question to a checked answer or a tested patch.
- About a dozen faults that a 1,000-wide wave found in these scripts are fixed.

This release restores capabilities lost in earlier rewrites, most of them on 4 December 2026, and adds new ones. A run of an existing launcher without the new flags behaves as before, except as noted under task files. No paid run was part of this release.

**One-shot readers, `run_oneshot.py`.** [Guide](skills/datasets-frontier-bare-agents/references/commands.md#limit-what-an-agent-starts-with)

- `--max-overhead-tokens N` is back. It was cut on 4 December 2026. It sets the load check limit, which stays 3,000 by default, and the plan shows it as `max_overhead_tokens`.
- `--resume` is back. The reader launcher that had it was removed on 4 December 2026. With the same `--out-dir` it skips each packet whose latest row in `results.jsonl` is ok and still matches the packet, the prompt and the system prompt, and whose answer file is still there and still matches the row's `answer_sha256`. It runs the rest and says how many it skipped. The plan shows the split as `resume.skipped` and `resume.to_run`. The ceiling, `--cap-usd`, `--jobs` and `--confirm-count` count only what is left. A changed `--model` or `--effort` does not cause a rerun.
- Per-packet task files are back. They went with the same launcher on 4 December 2026. `NAME.task` beside `NAME.md` is added to that packet's prompt under `PACKET TASK`. It is covered by `prompt_sha256`, named in the row as `packet_task` and listed in the plan as `packet_tasks`. **Behaviour to know:** a `.task` file is never sent as a packet, so a folder whose packets are themselves named `*.task` no longer works, and `--packet` refuses one with exit 2. `--no-packet-tasks` turns task files off and sends `.task` files as packets, as before. A launch prints one line for each packet that got a task, and the suffix can be in any case. Prefetch rebuilds `prompt_sha256` from the steps and the packet alone, so do not add task files to a job whose answers Prefetch checks.
- `--system TEXT` is back, cut on 4 December 2026, and `--system-file FILE` is new. Either replaces the one-line system prompt. With `--contract` the contract's system text still follows. When the default line was replaced every row of the run records `system_sha256`, rows for packets that were not sent included. A system prompt over 30,000 bytes is refused with exit 2, by `--plan` too.
- `--max-input-tokens N` is new to this launcher. The earlier reader launcher had an input cap until 4 December 2026. There is no default. The plan lists packets estimated over it, at prompt bytes divided by 2.4, in `over_input_cap` with a warning, and exits 10. A launch gives those packets a failed row without sending them, runs the rest and exits 10. A reply that reports more input than the cap is flagged `over_input_cap` with a warning and stays ok.

**Doers, `run_tool_worker.py`.** [Guide](skills/datasets-frontier-bare-agents/references/skilled-agents.md)

- `--max-overhead-tokens N` is back, cut on 4 December 2026. It sets the start-up load limit for one run. The defaults stay 12,000 tokens, or 15,000 with skills on.
- `--only-skills a,b` is back, cut on 4 December 2026. With skills on it keeps the named skills already in each worker folder, or built in, and switches the others off in the folder's `.claude/settings.json`. It works with `--skill` and is refused when skills are off.
- `--stagger SECONDS` is back as a launch flag, cut on 4 December 2026. The default is 0 and the most is 3,600. A `stagger` in a `--control` file still overrides it while the wave runs.
- `--only-skills` can be repeated, and the names of every use are kept. A launch that stops before the probe puts each job's `.claude/settings.json` back as it was. The short forms `--max` for `--max-turns` and `--o` for `--out` still work beside the new flags.
- A linked `.claude` folder, skills folder or settings file is now refused for `--only-skills` as it is for `--skill`. The error for a name no folder lists now starts `--skill or --only-skills names not found`.

**Chains, `run_chain.py`.** [Guide](skills/datasets-frontier-bare-agents/references/chains.md)

- New: `apply --skip ID [ID ...]` leaves out the decided edits you name, and `apply --only ID [ID ...]` puts in only the ones you name. The two do not go together, and neither goes with `dry` or `run`. Until 2.5.0 on 22 December 2026 you could prune the decision file by hand. That is still refused, so use these options instead of editing `final/<workflow>-edits.json`.
- Each edit left out by choice is listed as `left out` with the reason in `final/APPLY.md` and in the printed summary, and does not make the exit code 1. A later `apply` without the option puts the rest in.
- Where two decided edits share an id, `apply` stops with exit 2 and lists them. Name one by its place, `WORKFLOW:INDEX` from 0 (`A:0`).
- `--skip` and `--only` never take an edit out of the target. One that an earlier `apply` put in is listed as `already in`. `--o` still means `--over-cap-ok`.
- An id that no decided edit has stops `apply` with exit 2 before anything is written, and lists the decided ids.

**The reader launcher, `run_worker.py`.** [Guide](skills/datasets-frontier-bare-agents/references/reader-workers.md)

- `run_worker.py` is back. It was removed on 4 December 2026, when readers were folded into `run_oneshot.py --contract`. The flags and exit codes are the same: `--task`, `--packet` or `--packets-dir`, `--model`, `--effort`, `--jobs`, `--max-input-tokens`, `--max-overhead-tokens`, `--confirm-count`, `--timeout`, `--out`, `--resume`, `--pass-env` and `NAME.task` files.
- It starts workers through the shared launcher core, so a timeout or an interrupt stops a worker's whole process tree. Each result carries the receipt fields one-shots write.
- New: text packets. A `.json` file is a slice packet as before. Any other file, such as a Prefetch `.md` packet, is sent as text, and `--packets-dir` takes `*.json` and `*.md`.
- `--max-budget-usd` is back as an optional cap per worker. It was dropped from this launcher on 27 November 2026. The plan line says so when workers have no cap, and the summary counts workers whose cost is unknown. There is no free plan and no total cap.
- `--resume` runs a packet again when it was interrupted, or when its earlier result was for another task or model. One run at a time may write to a results file.
- **Behaviour change from the old script:** a cut-off answer, the CLI's own message, a contract field of the wrong type and an answer from a model that was not asked for are not valid (exit 10). No worker starts when another model answers the load check. `--resume` without `--out` is a usage error, and a resume with nothing left exits 0 without a load check.

**Slices, `build_slice_packet.py` and `chunk_packets.py`.** [Guide](skills/datasets-frontier-bare-agents/references/slice-packet.md)

- `build_slice_packet.py` is back. It packs one function and the code its call graph reaches, with the modes `neighborhood`, `upstream`, `downstream`, `path` and `entrypoint`. It needs Trailmark 0.6, pinned in `scripts/slicer`. Without it the script exits 2 and prints the exact `uv run` command.
- New in it: `--out FILE`, `md` as a spelling of `markdown`, and JSON for usage errors. A name that fits both a module and a function is refused as ambiguous. Python decorators stay with their function. A warning names callers the graph could not link. Lines are counted by line feed only, and Markdown shows a lone carriage return instead of passing it through.
- `chunk_packets.py` is back. It packs named line ranges, a spec file of packets or a whole tree, as JSON or, new, as Markdown with `--format md`. It needs no graph and no dependency.
- `chunk_packets.py` never opens files whose names look like secrets, lists what a whole-tree cut skipped, and refuses output inside the source tree. A flag the mode does not use is refused, and a tree with nothing to cut exits 3. Prefetch has a different script of the same name: the guide says when to use which.

**The Playbook, `playbook.py`.** [Guide](skills/datasets-frontier-bare-agents/references/playbook.md)

- New script for a section the skill page carried until 4 December 2026. `add` appends one dated line built from a run's receipts, with your note. `list` prints the lines. `estimate` quotes a cost range for a model and a number of agents from past lines, or says there are none. It calls no model.
- An estimate says how many past agents are behind it, leaves out runs that cost nothing and names runs that mixed models. `add` refuses a run already recorded, a file that is not UTF-8, and a path inside the plugin or a Git checkout unless `--allow-inside` is given.
- The [seed](skills/datasets-frontier-bare-agents/references/playbook-seed.md) holds the runs the skill page carried from 27 November to 3 December 2026, dated and marked as reported.

**Checks, applying and spend.** Six new scripts. None calls a model.

- `rows_check.py` ([guide](skills/datasets-frontier-bare-agents/references/rows-check.md)) checks `TAG | id | cell` rows against the id list their packets were built from: each document answered once, quotes really in an unchanged document, allowed values and time marks. `--out` keeps the rows that hold and `--retry` lists the ids to ask again.
- `rows_check.py --items` confirms `ITEM | path:line | exact words` lines against the real file, within two lines of the cited one, and gives a reason for each one it rejects.
- `verify_run.py` ([guide](skills/datasets-frontier-bare-agents/references/verify-run.md)) reads the transcript folder of a Claude Code workflow run and compares the model and effort each worker asked for with what served it. `--require` sets what each phase must have run on. `--shard` hashes the files named in a `TESTS.md` again.
- `proof.py` ([guide](skills/datasets-frontier-bare-agents/references/proof.md)) takes a hash list before a run and names every file that changed, went or appeared afterwards, apart from the places you allow.
- `apply_reviewed.py` ([guide](skills/datasets-frontier-bare-agents/references/apply-reviewed.md)) plans, checks and applies reviewed files over live ones only when every sha256 matches. It is a dry run until `--write`, can pin the Git head with `--head`, and keeps a backup and a receipt.
- `spend.py` ([guide](skills/datasets-frontier-bare-agents/references/spend.md)) counts tokens and list-price cost per model from local transcripts, each API call once. It also shows which skill files workers used. `add`, `settle` and `total --limit` keep an append-only ledger from launcher receipts, and `total` exits 2 when the limit is reached or a cost is unknown.
- **Check the prices.** `spend.py` uses `references/spend-prices.json`, a table copied by hand and dated 10 December 2026. It was not compared with the live price page for this release.
- `alive.py` ([guide](skills/datasets-frontier-bare-agents/references/alive.md)) says whether a long job is still running and shows the last line of its output with likely secrets hidden. With `--wait` it returns when the job ends.

**One front door, `frontier.py`.** [Guide](skills/datasets-frontier-bare-agents/references/one-system.md)

- New: one command that reaches every script of both plugins. `list` shows the verbs by stage, `help VERB` shows a tool's own help and `doctor` says what is missing. A verb passes its arguments, output and exit code through.
- `frontier.py job STAGE DIR` carries one piece of work in one folder: goal, packets, plan, launch, checks, wider packets and the Playbook line. Only the verbs marked PAID and `job launch --execute` can spend.

**Codex files.**

- `.codex-plugin/plugin.json` and the skill's `agents/openai.yaml` are back from the first skill, with today's name, version and description. A test holds them equal to the Claude manifest. Nobody has loaded the plugin in Codex: [docs/CODEX.md](docs/CODEX.md) says what is untested. The workers are still Claude Code.

**Pages.**

- The skill page has a section on limiting, resuming and steering a launch, with commands to copy. The command guide, the skilled agents guide, the chain guide, the full guide and the wide waves guide name the flags. The catalogue lists them.
- The example job maker also pairs 2.9.0 with Prefetch 1.16.0.

**Not restored.** In `run_oneshot.py`, the old default input limit and an inline `--task TEXT`, which `run_worker.py` has. In chains, re-entering at a later tier after a hand edit.

## 2.8.13

What differs: the standalone account below is also in the combined repository's entry, word for word. The combined repository then added the bullets under its own label.

**Standalone repository.**

- `run_oneshot.py` records what each receipt is about: `packet_path`, `answer_name`, `prompt_sha256` and, when the answer was written, `answer_sha256`. Prefetch 1.15.0 already checked these fields, but no release wrote them, so its checks fell back to the answer's name and an answer edited after its run passed. Earlier receipts stay readable. **Behaviour to know:** with these fields, Prefetch's `questions.py check` refuses a job folder that was moved or copied after its run, because the receipt names the folder the run used. Run `check` before moving a job folder.
- `run_oneshot.py --plan` lists `packet_names` and `warnings`. It warns when the prompt file, a brief or a wider packet (`NAME.wide.md`) is among the packets: one unit beside those three planned as four paid agents. A launch prints the same warnings. Nothing is left out or refused.
- `run_chain.py` starts its launcher with `-B`, so a chain run no longer writes `__pycache__` into the skill folder. One test's `--help` runs did the same and now pass `-B` too.
- The guides carry again what the 2.8.11 rewrite dropped: workers spend on the login `CLAUDE_CONFIG_DIR` names, do not use Haiku to draft a check and an unset `check_model` falls back to `model`, check a `context` packet for private data, name the one launcher an orchestrator may call, keep worker folders away from any repository, and commit a worktree's changes on a named branch before it goes.
- The guides say to keep the job folder private and outside any Git checkout, to give `--packets-dir` a folder that holds only packets, and that a batch whose adoption was interrupted is paid again.
- With `--contract`, a row records how many `missing_context` entries its answer lists, and the summary says how many `complete` answers have one. In one job of 13 readers, two answered `complete` and were wrong only because their packets left out the test file.
- The command guide says that one prompt file serves the whole batch, and that a launch never skips a packet that already has an answer.
- A rerun into the same `--out-dir` no longer deletes the earlier answer before it starts. The answer is set aside under a `.part` name, replaced by a good new one, and kept and named as `earlier_answer` in the row when the new attempt fails.
- New guide, [the complete loop](skills/datasets-frontier-bare-agents/references/complete-loop.md): a chain repeated over a held Prefetch lane, with only the last tier's result read by the conductor. `examples/loop/stand_in.py` rehearses it without a model. The guide adds a drift check, where an adversarial reviewer holds the original goal and is proved on planted cheats, and an adoption gate, where an independent reviewer passes or blocks each edit before anything is applied. Each has a prompt file under `examples/loop/` and was tried once. A test now pins the key lesson lines of the skill page and guides, so a rewrite that drops one fails.
- The example job maker also pairs 2.8.13 with Prefetch 1.15.4.

**Combined repository.**

- The skill page has one recipe table, with rows for `review`, a second opinion on a change already made and a wide wave. It points to the launch card, to checking a finding and to writing the prompt, and says what a probe, a budget, a ceiling and a cap are. The study figures for the measured route moved to the workflow guide, labelled study scripts or shipped commands. The complete loop guide keeps approval to one cycle at a time, says adopted edits must reach `source_root` before the next cycle, and leaves model choice to the model guide. The chain guide says what a workflow is in a chain. Guide wording only: no script changed.
- This plugin's history, contributor notes and changelog accounts were brought in from the earlier standalone repository: [docs/HISTORY.md](docs/HISTORY.md), [CLAUDE.md](.claude/CLAUDE.md) and the two labels in this file. The [handover contract](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/docs/architecture.md#the-handover-contract) with Prefetch is stated. Docs only: no script changed.
- The guides give the installed route to Prefetch's scripts and the install command, say what a held lane and the rehearsal's cap need, and name the `examples/loop/` folder. The plugin's pages link the contract, the offline checks and the root page. The README counts a copy from either earlier marketplace as the same plugin. Wording only: no script changed.

## 2.8.12

- Correct the one-shot timeout help, distinguish unknown worker and probe costs, and explain inferred recovery and failures retained across chain retries. Recognise the Prefetch 1.15.3 installation alongside earlier pairs.

## 2.8.11

What differs: both releases carry the interrupted-copy fix, the receipt rule and the Prefetch 1.15.2 pairing. The standalone account also lists its guide changes and older pairings.

**Standalone repository.**

- Document how Claude Code locates this skill, what a supplied file can do on its own and how to hand a checked job to Prefetch 1.15.2. Keep the 2.8.10, 2.8.9 and 2.8.7 pairings available.
- Report the potential discovery charge and the effect of selecting a skill on an existing worker folder. Keep earlier output files for retry decisions.
- Preserve the completed-copy check from #23 and the single wider packet guidance from #22. A pending adoption cannot be reused. The [development history](docs/HISTORY.md) records the earlier trials and their limits.

**Combined repository.**

Preserve the standalone fix for interrupted reuse. The copying run now marks a batch pending, then accepted only after the copy completes. A later run rejects an unfinished copy. Pair the examples with Prefetch 1.15.2 and require a successful matching receipt for a runner-produced context request.

## 2.8.10

What differs: the same number names two releases. The standalone one released the interrupted-copy guard. The combined one paired the examples with Prefetch 1.15.1 and did not have that guard until 2.8.11.

**Standalone repository.**

- A copied batch stays pending until adoption finishes. A later run refuses to reuse it if adoption was interrupted.
- The guides explain how to check the latest matching receipt before handing one wider packet to a fresh reader.

**Combined repository.**

- Example preparation recognises Prefetch 1.15.1 alongside Bare Agents 2.8.10. In a combined checkout it prefers the bundled Prefetch. Explicit paths and earlier pairs still work.
- The guides cover Claude Code invocation, copied skills, paid drafting and the extra allowance for skill discovery. They explain which worker files the launcher can replace.
- The patch summary now repeats the skill's instruction to ask before deleting a file.
- Chain help shows live confirmation at the reader stage. The benchmark guide gives commands from the repository root.

## 2.8.9

- A workflow check that can't be resumed frees its build name, so the next run can use it.
- Workers keep child processes they start early inside their job, so those stop when the worker stops.
- The user's deny rules reach the workers. Rules that can't be read are reported, not skipped.
- An `ANTHROPIC_API_KEY` or `ANTHROPIC_AUTH_TOKEN` in the environment is passed to workers ahead of a subscription sign-in, so the launcher now warns about it.

## 2.8.8

- The skill page: a checked patch that deletes a file now waits for the user's yes, even when the user asked for the change and the check passes. Cameron, 29 Dec 2026: small edits while building are the agent's call; deleting never is.

## 2.8.7

- A run answered by a model nobody asked for is no longer counted as done. After a safeguards stop, Claude Code can retry on another model and keep it for the rest of the session, and the result still reads success. `run_oneshot.py` and `run_tool_worker.py` now read the CLI's own swap event. The row gets `ok: false`, a `model_swap` list (`from`, `to`, `why`) and an error naming both models. The answer is kept for a person to read.
- A one-shot is also caught when two models answered and no swap event was written. A tool worker's helper may run on another model by design, so for a worker only the event counts.
- Found on 26 December 2026: 43 run logs held the event, and every one had passed as done.

## 2.8.6

- `run_oneshot.py` keeps a finished answer that it cannot move into place, such as when another program locks the answer file on Windows while the agent runs. The row names the `.part` file that holds it, and a later run does not send that file as a packet. It used to delete the only copy of a paid answer.
- With skills on, `run_tool_worker.py` leaves out the `.claude/rules` folders above a job. A real worker used to load them, although `CLAUDE.md` files above the job were left out.
- The guides say to give Haiku a skill only when the job needs it, that stopping a chat's shell may not stop its launcher, and what to do with a `.part` file.
- A test now checks every local link in the guides. No link was broken. The example job maker looks for Prefetch 1.13.2.

## 2.8.5

- The skill page, the examples and each run's summary say when `selected.patch` may be applied without asking: the user asked for the change to be made, the check passes, it can be undone and it touches no client or private data. A run still only writes a proposal.
- When a drafted check is wrong or a decision is missing, the workflow guide says to settle it from what the user typed, and to ask only when it is not there. Drafting again still needs approved spend. An undecided run's summary says the same.
- When `run_chain.py apply` skips an edit, the chain guide says when the same approved edit may be placed by hand: its text has plainly moved to one place and it goes in unchanged. Every other skipped edit is reported and left, and `apply` is not run on that target again.
- The example job maker looks for Prefetch 1.13.1. Apart from the summary wording, no script changed.

## 2.8.4

No script changed, except the version pair the example job maker looks for: Prefetch 1.13.0.

- 183 test files are now 12, in `tests/` instead of the skill's `scripts/` folder. 19 tests that only checked other tests are gone.
- The README and the benchmark page are shorter. Older entries here now link to their full lists of small fixes.

## 2.8.3

- The skill description now names the ways people ask for agents: a budget, a swarm, one-shots, or a number of agents on a named model. No script changed.

## 2.8.2

- **Behaviour change:** one one-shot run at a time may use an answers folder. A second is refused with exit 5 before it spends. Two at once could delete and overwrite each other's paid answers.
- **Behaviour change:** a challenger's or adjudicator's quote counts only when it is the whole cited line or at least 8 characters of it. A single letter used to pass.
- **Behaviour change:** `synthesis_check.py` prints `CASE DIFFERS` when a claim and its row name paths that differ only by upper and lower case. Paths with a drive or a share are Windows paths and are still compared without case.

## 2.8.1

- Every page now covers the two pairs, the job key `context` and Prefetch's one-command fetch: the README, the full guide, the workflow, command and chain pages, and the plugin description. 2.8.0 described them on the skill page and in parts of two reference pages.
- The guides say what to do when a check is wrong: correct it and add `--reuse`, which keeps the paid build.
- No script changed, except the version pair the example job maker looks for.

## 2.8.0

- **New: two pairs in `workflow.py`** for a small, targeted job. `build-review` is one builder and one independent reviewer. `read-write` is one reader and one writer. Each is two calls with no repair. When it stops, `reason` says why.
- **New: the job key `context`** gives every stage the packet Prefetch fetched for the job: callers, tests, docs and history beside the original files. `--reuse` pays again when it changed.
- **Behaviour change:** one-shots run with prompt caching off. Each makes one call and never reads its cache back, and on a subscription Claude Code writes the 1-hour cache at twice the price of plain input. The same 15,300-token packet on Sonnet cost $0.062 before and $0.031 after, at list price, in one run each. `DISABLE_PROMPT_CACHING=0` with `--pass-env DISABLE_PROMPT_CACHING` turns it back on. Whether plan limits count cache writes the same way is not documented. The budget table in the guides comes from runs with the cache on, so it is on the high side for one-shots.
- The skill opens with how to match the shape to the job, and the orchestrator is back near the front.

## 2.7.3

No script changed, except the version pair the example job maker looks for. The guides now carry figures from 60,851 recorded runs:

- Which model to start with, from runs on the same 12 jobs, and what one correct answer cost.
- A budget for each packet size. Running out of budget was the main way a one-shot failed.
- What a tool worker costs as its turns add up.
- Corrected times for one-shots. The old table said 99 in 100 finish within 65 seconds. Opus takes up to 140 and Fable up to 480.

## 2.7.2

- **Behaviour change:** a reply whose JSON is cut off or broken in its outer object now gives no answer. An object nested inside it is no longer taken as the answer.
- **Behaviour change:** in a chain, an edit's `before` text must match whole lines of the file. Missing indentation or trailing spaces are still tolerated. Text found only inside a longer line is dropped.
- **Behaviour change:** a witness counts as a match only when its whole last line is `WITNESS: MATCH`. A traceback that merely ends in those words no longer approves a patch.
- **Behaviour change:** a chain tier's `jobs` must be a whole number. "3", 2.0 and true are refused at start with exit 2.
- On Windows with an npm claude.cmd shim, a system prompt that cmd.exe would read again is refused (exit 2), including under --plan, instead of running with tools on and no budget cap.
- A failed or interrupted write keeps the earlier result, answer, settings or state file whole.
- The guides, README, benchmark page and earlier change notes were corrected against the code, mostly approval, resume, retry and stop conditions.
- [82 smaller fixes](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/1b533f36953c6361fe8f38a38d81f4298098a524/CHANGELOG.md#272). They have been run on Windows only.

## 2.7.1

- **Behaviour change:** `--reuse` does not match reader stages from runs made before 2.7.1. Those reader stages run again and are paid for again. The reader is now asked for its requirements and risks instead of a brief reason.
- When the cost records of a finished batch cannot be read, the workflow report now counts the batch's start-up check and every worker at their full budget, marked as unknown cost. Before, it left them out.
- [40 smaller fixes](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/1b533f36953c6361fe8f38a38d81f4298098a524/CHANGELOG.md#271). Each code fix has a test that failed before the fix.

## 2.7.0

- **Behaviour change:** run_tool_worker.py reports a tool call as refused only when Claude Code or a guard hook refused it. A command that ran and failed, for example with the operating system's 'Permission denied', no longer counts.
- **Behaviour change:** Update scripts and tests that match the `## Request N: <do>` header exactly. bridge_batch.py now ends each header with a per-run `[TOKEN]` and prints each REFUSED reason on one line. Quoted content or an echoed path can no longer forge a header or a verdict line.
- **Behaviour change:** When the bridge refuses, crashes or times out on a pick, run_chain.py now drops that pick, counts it with its reason in the summary and in w1/bridge_failures.json, and carries on instead of silently discarding it or dying with a traceback.
- **Behaviour change:** A check or witness that runs past the timeout now has its whole process tree stopped and is recorded as a failed check with `check_exit` set to the string "timeout", instead of ending the run with a traceback.
- **Behaviour change:** in the one-function form, `workflow.py check` accepts one bare `def check(m):` and nothing beside it. A line beside it runs when the script loads and could make the check pass for every patch. All 100 one-function drafts saved from earlier runs meet the rule. A draft that does not is saved with `compiles` false and a warning.
- **Behaviour change:** a `witness_check` clears a candidate only with exit 1 and `WITNESS: MATCH` as its last printed line. A Python script that crashes also exits 1, so a broken witness used to approve the patch. Add that line to an existing witness script.
- **Behaviour change:** `run_tool_worker.py --skill` exits 5 before copying or starting anything when a worker's `.claude`, its `skills` folder or its `settings.json` is a link. It used to switch skills off in the project the link pointed to.
- A second review fixed 136 more faults: in the code, in the guides, in the way the two tools meet, and in running on Linux and macOS. Each code fix has a test that failed before it. The Linux and macOS cases were simulated on Windows. They have not been run on Linux or macOS.
- [All 85 smaller fixes](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/1b533f36953c6361fe8f38a38d81f4298098a524/CHANGELOG.md#270).

## 2.6.0

- New `workflow.py brief JOB.json` drafts a targeted brief in one capped call for the user to correct, and the new job key `brief_file` shows the confirmed brief beside the request in every prompt. Optional `brief_model` picks the drafting model.
- New `workflow.py check JOB.json` drafts an acceptance check from the confirmed brief in one capped call, for the user to read before using it. The draft is never executed. Optional `check_model` picks the drafting model.
- `workflow.py check` asks for one function `check(m)` and supplies the loader itself when every job file is a `.py` file with its own module name. `CHECK.draft.py` stays one standalone script. Other jobs keep the whole-script prompt, and the new job key `check_form` (`"function"` or `"script"`) forces a form.
- New `gated` workflow recipe: the check runs first on the untouched files, at no model cost. Then the first model in your list (the model ladder) writes a patch, and the next, stronger model is paid for only after a failed check. No review stage. The check log goes to a repair only with `"share_check_output": true`. A check that cannot start stops the run before any paid call.
- One-shot `--contract`: an answer with exactly one valid JSON object inside prose stays `ok: false`, gains `contract.recoverable` and a `NAME.recovered.json` beside it. `--accept-embedded-json` accepts it with a warning. Nothing is repaired silently.
- Doer rows gain `answer_form` (`whole`, `fence`, `embedded` or `null`). `--json-answer` adds the parsed object as `answer`, with `answer_recovered` and `answer_note`. `ok` never changes.
- A usage-limit stop is read only from stderr, an error result or an assistant API-error event. A `429` in a model's own text, in raw stream output or in a retry notice no longer stops a batch.
- After a limit stop every packet that never started gets a row. A timed-out doer keeps its partial output and replaces an older `result.json`.
- `run_chain.py` stops before paying reviewers and deciders when no writer produced an edit.
- A `run_chain.py` run in which any agent failed exits 6 instead of 0, and the packets and the summary name each failed agent. **Behaviour change: callers that treat only exit 0 as success will see these runs as failures.**
- The stagger test reads the launcher's own start times, so machine load cannot fail it.
- Every worker's environment holds `BARE_AGENTS_WORKER=1`, so a guard hook written for the user's own chat can let workers through.
- With `--skill`, the launcher first asks Claude Code for each folder's skill list (skill discovery). Folders that share a parent and have byte-for-byte the same `.claude` content now share one such request instead of one each. Every other folder still gets its own.
- `commands.md` and the full guide now give the same `needs_context` advice: one retry by a fresh agent with the original packet plus the missing material.
- SKILL.md gives the measured route for a vague change: a brief the user has corrected, a check drafted by Opus or Sonnet (`check_model`; Haiku could not) for the user to read, then `gated` with a model ladder. Measured on 24 jobs run twice with a simulated user, with `stop_if_baseline_passes` and `share_check_output` set to `true` (both default to `false`): 47 of 48 correct, one stopped, no wrong patch delivered. Nobody read the drafted checks in any measured run. With the draft brief left unread, 48 runs gave 14 correct patches, 30 wrong patches and 4 that stopped without one.
- `workflow.py plan` and `run` take an opt-in `--reuse PRIOR_OUTPUT`. A rerun into a fresh `output` keeps every finished stage whose inputs are identical (file bytes, request, brief, recipe, model, effort, prompt text and earlier evidence) and pays only for the rest. Reused stages are marked in `result.json` and `SUMMARY.md` and left out of the new cost. If reuse the plan relied on fails at run time, the run stops with exit 4 before paying for that stage.
- In `review` and `adversarial`, a reader verdict of unchanged now runs the check once on the untouched files at no model cost. If it passes, no writer is called and the verdict goes to the reviewer as candidate `reader`. If it fails, the writer runs and is told what the check found. If it cannot start, the run ends with exit 4 before any writer is paid. The reader's brief reaches every reviewer, and `"stages": {"read": false}` drops the reader in `review`. **Behaviour change:** `selected` can now be `reader`.
- On Windows (tested), every `claude` start, the load-check probe included, is stopped as a whole process tree on `--timeout` or Ctrl+C, also behind an npm `claude.cmd` shim. A 5 second timeout used to wait 40 seconds for the agent.
- **Not yet run on Linux or macOS:** the timeout, Ctrl+C and `nohup` cases. The code is written to stop the whole process tree there too. It leaves a signal that is already ignored as ignored, so a batch under `nohup` should outlive its terminal.
- **Behaviour changes:** a probe that times out on a usage limit now exits 11 (a usage limit stopped the run), not 12 (the load check failed). The doer's probe now gets the `--timeout` limit, at most 300 seconds. Before, it always got 300 seconds, so a shorter `--timeout` did not stop it sooner.
- `workflow.py brief` accepts a job without `check`, as `workflow.py check` does. `plan` and `run` still require it.
- `workflow.py check` treats an `UNDECIDED:` first line as undecided in any letter case, also behind `#`, `*`, backticks or spaces. Before, such a reply was saved as a check that could pass everything.
- Shared skill discovery recognises `.claude/settings.json` and `settings.local.json` in any letter case, so folders whose settings hold more than `skillOverrides` are never grouped.
- `workflow.py check`, `plan` and `run` exit 2 before any model call when a line of `brief_file` ends with a question mark. The mark means the line is a guess. **Behaviour change: a confirmed brief that keeps such a line is now refused.** Confirm or correct the line, then remove the mark. To run with the marks left in, set the new job key `allow_unconfirmed_brief` to `true`. The plan and `result.json` then record `unconfirmed_brief_lines`. `workflow.py brief` says how many lines end with a question mark.
- Fixed [60 faults](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/1b533f36953c6361fe8f38a38d81f4298098a524/CHANGELOG.md#260). All 60 are code fixes, and each has a test that failed before the fix.

## 2.5.2

- Requested skills are discovered in up to four folders at a time. All lists are validated before overrides are written, and child processes are stopped on exit.
- One-shot contracts reject ambiguous JSON. Partial or duplicated billing records are accounted for before any further stage.
- The examples are paired with Prefetch 1.9.2.

## 2.5.1

Use `datasets-frontier-bare-agents` for the plugin and its skill. Repository links, examples and checks now use the Datasets Frontier names. Existing Python file names and job fields still work.

The example `prepare.py` finds Prefetch's `job_packet.py` in a sibling clone or in a matching installed pair, 2.5.1 beside Prefetch 1.9.1. Pass `--prefetch` for any other layout. `workflow.py` reads the path from the job and does not search.

## 2.5.0

First release in [Datasets-Frontier-Bare-Agents](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/commit/be492a7beab02f9a0fd5c7fbefc13a821e26f5da). The public predecessor, the `bare-agents` repository, ended at 2.2.0. Its last commit is `7d3690236fd6533ea835436cd4140c09f5295e2f`, which belongs to that predecessor and is not in this repository's history. The MIT licence and command names carry over.

- A batch can be planned before spending, including its load check. Missing receipts are tracked and an empty chain stage is stopped.
- The quick, review, adversarial and contest workflows run on Prefetch snapshots. A selected proposal is rechecked before the patch is written.
- Claims are reviewed against structured evidence. Refused worker calls are detected, and parent memory files are left out when task skills are loaded.
- Windows CLI shims and Linux resource signals are supported. Two worked examples and eight matched review fixtures are added.

## 1.0.0 to 2.2.0

These came out under the earlier `bare-agents` name. [Their release notes as kept in this repository's history](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/12df774181bb4de952c1d62f307903fa7cd893f9/CHANGELOG.md#earlier-public-releases). The predecessor's own changelog was at commit `7d3690236fd6533ea835436cd4140c09f5295e2f` of the `bare-agents` repository.
