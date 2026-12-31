---
name: datasets-frontier-prefetch
description: "Fetch a head start on a job before work starts, in one command: the code, who uses it, its tests, docs and recent history. It does not find everything the job will touch, so check for gaps. Use before a fix, a review or a brief for an agent, to find the code behind a bug, pack known files, understand a folder, count a big tree, recheck a finding or prepare evidence for a checked patch. Also use for repeat searches of one tree (a lane keeps the index warm), commit subjects in a local clone, or three or more GitHub reads. Skip it for one or two known reads, writing or step-by-step debugging. It prepares evidence and never starts agents."
---

# Prefetch

Fetch first, then work. Choose the smallest useful set of evidence. Preparing it alone grants no authority to launch workers, spend, share files or edit the project.

Why: a tool-using chat pays for its whole context again on every turn, so a job costs its turns times its context. Reading done by a script first costs no turns.

Claude Code supplies the skill directory as `${CLAUDE_SKILL_DIR}`. Resolve `scripts/` and `references/` there. If the variable is unavailable, use the directory containing this SKILL.md. The target project and private output folder are separate paths.

## Fetch for every step at once

Before the first edit, think through the steps you can already see coming: fix it, test it, try to break it, check the history, correct the docs, write it up. Fetch for all of them now, so the work never stops to go looking. Check the result for gaps before opening more files.

```sh
python -I -B "${CLAUDE_SKILL_DIR}/scripts/packet.py" --root "PROJECT" --brief "WORK/brief.md" --out "WORK/PREFETCH.md" --for job
```

- Substitute the full path of the skill folder when running this manually. On Linux and macOS, use `python3` where the shell has no `python`. `PROJECT` is the absolute project path and `WORK` is a private directory outside it that already exists.
- The brief is a line or two in plain words. Name a `path:line`, an exact range as `path:START-END`, or a function if you know one: it makes the biggest difference. A range is shown exactly as asked. If you know neither, say what goes wrong, in the code's own words where you can, and the code is searched for. Check that it is the code you mean: the packet says when it searched. For a review, name each changed `path:line`.
- `--for job` fetches the whole function, who uses it, what it calls and reads, the same lines in other files, its tests, the files that change with it, the docs that mention it, its history and how changes are written up here.
- `--for slice` is for a small, targeted change that needs only a builder and a reviewer. It leaves out docs, history and write-up. A slice here is this small packet. It is not a slice in a Bare Agents chain, which is a list of files.
- Add `--depth 2` (at most 4) to also fetch who uses the users and what the called code calls. Each hop is matched by name, so it shows where to look and does not prove who calls what. See [more than one hop out](references/packets.md#a-head-start-on-a-job).
- For history, `--for job` looks two weeks back and widens only until it finds a change to that code. The JSON row it prints says how far it looked (`looked_back_days`).
- `PREFETCH.md` is the packet: one file of numbered source lines. Read it, then start. `PREFETCH.wide.md` is there when anything had to be left out. If the row has a `note`, the file at that name is not shown to be this packet's wider packet (for example one an earlier version wrote): do not read it as this packet's. Open a file only for what both lack.
- For a single job or slice, a structured `needs_context` reply can supply `--missing-from ANSWER.md`. Use the answer saved by the run. Check its receipt (the answer's row in `results.jsonl`, written by Bare Agents) and any recorded digest. A matching name or length alone cannot confirm an older answer. An answer whose last run failed, or a recovered object that run did not accept, is refused. Keep [grouped retries](references/meaning-packets.md#grouped-questions) separate.
- The brief, `PREFETCH.md` and `PREFETCH.wide.md` sit together in `WORK`. Before a Bare Agents `run_oneshot.py --packets-dir` run, put only the packets to send in a folder of their own: every `*.md` in that folder is sent as one paid agent each, except an earlier run's answers.

If a slice misses related work, fetch again with `--for job`. [What it finds and misses](references/packets.md#a-head-start-on-a-job)

## Choose

- Read one or two known places directly.
- Pack whole known files with [`job_packet.py`](references/job-packets.md). A reader can only judge what the packet holds: for "is this tested", "what covers this" or "who calls this", use `packet.py --for job`, or list the tests and the CI workflow too. A reviewer's packet must also hold the change under review: a packet carries no proposed change, so add the diff or the changed files yourself.
- Pack only the places a brief names with [`packet.py`](references/packets.md), without `--for`.
- Find unnamed code for several reports at once with `meaning_packet.py --code-first`. For one job, `packet.py --for` searches by itself.
- Group code questions with `questions.py pack`, then run `questions.py check` on the answers. See [grouped questions](references/meaning-packets.md#grouped-questions).
- Survey a folder with [`folder_packet.py`](references/full-guide.md#folder-packet). It shows only the start of each file.
- Cut a whole tree into packets that together hold every line, or pack one exact line range, with `chunk_packets.py`. See [chunk packets](references/chunk-packets.md).
- Pack every text file of a folder or repository whole and once, with an id list that answers can be checked against, with `doc_packets.py`. See [whole documents](references/doc-packets.md).
- Do several known local reads in one call with `stage.py run`: commands, whole files, commit subjects or GitHub requests, written as one packet that a reader with no tools can use. `stage.py steps` runs known steps in order and stops at the first failure. See [staged commands](references/staged-commands.md). It refuses a list that plainly deletes, pushes or installs, but it is not a sandbox. In `run`, list only commands that read. Run `--plan` first, and read the packet before you share it.
- Group known local steps into few tool calls with [batch local work](references/batch-local-work.md). Hard-to-undo steps keep a call of their own. `stage.py width` suggests how many Python workers to run at once.
- Count a big tree with `count.py build`, then `count.py report`. See [live directory](references/live-directory.md) for the arguments. The report also says which files have a copy. While it prints `unverified` or a `still to hash` above 0, report copy status as unverified.
- Say which files of one counted folder have an identical copy in another folder or in a local Git clone, or list near-copies, with `index_compare.py`. See [compare folders](references/index-compare.md).
- For repeat searches, use a lane: a folder outside the project that holds a count, a saved index and logs. Its holder is the process that keeps the index in RAM. Read [live directory](references/live-directory.md) first.
  - Follow [work a lane from open to close](references/live-directory.md#work-a-lane-from-open-to-close). It covers who may open, share and close one, and running both `changed` and `check` before you use a finding.
  - The index and the GPU are local and free, so opening a lane needs no approval. Say that you opened it.
  - Use the index only when `held` is true and `live` is true in `lane.py status`.
  - A held lane can also confirm the picks of a Bare Agents chain: its complete loop guide (`references/complete-loop.md` in that skill) has the steps.
- `bridge.py confirm` re-reads a cited file. Search may miss same-size edits with unchanged timestamps. A holder left running since before an upgrade of this skill still runs the old code, so do not rely on its confirmations. If another chat opened it, leave it running, open a new lane directory of your own and say that the old one is out of date. If it is yours, restart it: run `lane.py close`, then `lane.py open` on a new lane directory. If `close` exits 3 and names an earlier version, follow the steps it gives, which are also in [live directory](references/live-directory.md).
- Search a saved index once, with no holder running, with [`index.py query`](references/live-directory.md#search-a-saved-index-once). It gives ranked pointers, not code, as old as the last build. Use a held lane for more than a question or two.
- Before a long index on a new machine, time it with [`index.py tune`](references/live-directory.md#tune-the-index).
- Use [local Git](references/local-git.md) for commit subjects in a clone.
- Batch [independent GitHub reads](references/github-reads.md) with `prefetch.py` when there are three or more. Run the batch directly. If every row fails, stop and run `gh auth status` to check for a login error before retrying. Keep sign-in decisions with the user.
- List the open pull requests of named owners or repositories in one table, with merge state and checks, with `pr_table.py`. See [pull request table](references/pr-table.md).

## Run

The commands below are examples. `PROJECT` and `WORK` are the full paths described above.

```sh
python -I -B "${CLAUDE_SKILL_DIR}/scripts/job_packet.py" --root "PROJECT" --files "WORK/files.json" --out "WORK/job"
python -I -B "${CLAUDE_SKILL_DIR}/scripts/meaning_packet.py" --root "PROJECT" --reports-dir "WORK/reports" --out-dir "WORK/packets" --code-first --max-bytes 8000 --wide-bytes 24000
```

Only the places a brief names, with the test command copied into the packet. `--command` is printed, never run.

```sh
python -I -B "${CLAUDE_SKILL_DIR}/scripts/packet.py" --root "PROJECT" --brief "WORK/BLOCK.md" --out "WORK/PREFETCH.md" --command "python -m unittest tests.test_x"
```

An overview of folders. Add `--max-bytes 60000` when this chat reads the packet itself.

```sh
python -I -B "${CLAUDE_SKILL_DIR}/scripts/folder_packet.py" --out-dir "WORK/packets" "FOLDER1" "FOLDER2"
```

Every line of a tree, in parts of at most 300 lines. `WORK/chunks` must be new or empty. Read `packets` and `bytes` in the summary row before you plan readers.

```sh
python -I -B "${CLAUDE_SKILL_DIR}/scripts/chunk_packets.py" --root "PROJECT" --chunk-lines 300 --include "*.py" --out-dir "WORK/chunks"
```

The output of read-only commands as one packet. The first line prints what would run and runs nothing.

```sh
python -I -B "${CLAUDE_SKILL_DIR}/scripts/stage.py" run --commands "WORK/commands.json" --cwd "PROJECT" --plan
python -I -B "${CLAUDE_SKILL_DIR}/scripts/stage.py" run --commands "WORK/commands.json" --cwd "PROJECT" --out "WORK/STAGED.md"
```

One search of a saved index. `LANE/index` is an index built earlier and `MODEL` is the local model folder.

```sh
python -I -B "${CLAUDE_SKILL_DIR}/scripts/index.py" query "LANE/index" "where the upload size is checked" --top 8 --model "MODEL"
```

Three or more GitHub reads in one call: commit subjects, then pull request states. The last line is the free quota check.

```sh
python -I -B "${CLAUDE_SKILL_DIR}/scripts/prefetch.py" --jq .commit.message --first-line "repos/OWNER/REPO/commits/REF1" "repos/OWNER/REPO/commits/REF2"
python -I -B "${CLAUDE_SKILL_DIR}/scripts/prefetch.py" --jq .state "repos/OWNER/REPO/pulls/NUMBER1" "repos/OWNER/REPO/pulls/NUMBER2"
python -I -B "${CLAUDE_SKILL_DIR}/scripts/prefetch.py" --jobs 1 --jq .resources.core.remaining rate_limit
```

For `job_packet.py`:

- List project-relative paths in `files.json`, for example `["src/main.py"]`.
- Name a new `job` folder outside the project. The command refuses an existing one.

For `meaning_packet.py`:

- Use one Markdown file per question in `reports/`.
- Each `reports/NAME.md` gives `packets/NAME.md` and `packets/wide/NAME.md`.
- Read `packets/NAME.md` first. Use the wide packet only when evidence is missing.
- It searches by meaning on the graphics card (GPU) and by keywords, then merges the two. `--device auto` is the default. It times each device once and uses the fastest.
- Run heavy text ranking on the GPU, not the processor (CPU). On one laptop a small model processed 95 chunks/s on the GPU and 10 on the CPU. See [device measurements](references/meaning-packets.md).
- While another program keeps an NVIDIA card busy, such as a game, a run leaves the card alone, uses the processor and says so in `note`. Set `PREFETCH_DEVICE=dml:1` (the name it gives) to use the card anyway, or `cpu` to stay off it.
- Check `ran_on` in the output. With no GPU it uses the processor. With no local model, or one that does not load, it uses keywords alone and says why in `note`.
- Add `--keywords-only` for a few quick questions about a small tree, where loading the model takes longer than the search.

## Hand over

**The handover contract.** Prefetch writes files and starts no agents. Bare Agents reads those files and reaches Prefetch only by the path it is given. A packet goes in through `--packet`, `--packets-dir` or a job's `context` key. A checked workflow's `prefetch` key holds the path to Prefetch's `scripts/job_packet.py`, best given as an absolute path. An answer comes back with its receipt, a row in `results.jsonl`. A `needs_context` answer whose receipt passed can ask Prefetch for one wider packet with `--missing-from`. Either plugin can be developed and tested without the other.

Optional reading, online only: [who writes and reads each file](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/docs/architecture.md#the-handover-contract).

- To give a packet to a reader, see [Ask a reader](references/full-guide.md#ask-a-reader). Two ready lines are at the end of this section.
- For checked workflows, use [Bare Agents](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/tree/main/plugins/bare-agents). Its installed command is `/datasets-frontier-bare-agents:datasets-frontier-bare-agents`. Set the job’s `prefetch` key to the resolved absolute path of `${CLAUDE_SKILL_DIR}/scripts/job_packet.py` from this Prefetch skill. The workflow calls that script itself. If Bare Agents is not installed, stop and ask the user to install it. The command is `/plugin install datasets-frontier-bare-agents@datasets-frontier-agent-workflows`, after `/plugin marketplace add Achillesfeel/Datasets-Frontier-Agent-Workflows` if the marketplace is not added yet.
- **A doer that carries this skill.** A doer is a Bare Agents worker with tools. One that holds only this skill, the orchestrator, may build packets, run the one `run_oneshot.py` command its brief permits, send one approved wider packet for each `needs_context` answer after the receipt check, and hand back a table. It does not read the project itself. It stays inside the batch limit, time limit and approved total in its brief, because its readers spend outside its own budget. See [Ask a reader](references/full-guide.md#ask-a-reader).
- For a small, targeted change use the Bare Agents `build-review` or `read-write` pair. Name the packet from `packet.py --for slice` in the job's `context` key, so both agents see the callers and tests. For a bigger job use `--for job` and one of its longer recipes.
- Run Bare Agents' `workflow.py plan` first. Execution needs explicit approval for data, model and spend.
- Proposals go to a new folder and nothing is applied for you. Apply one without asking only when all three hold: the user asked for the change to be made, it passed the job's check, and it can be undone, as in a clean Git tree. Otherwise show it and ask first, and always ask when it deletes a file or touches client or private data. Then say what changed.
- Use only checks the user named or that already exist in the project unchanged by the proposal. A check that executes the proposed code runs in a copy outside the project. If you cannot do that, stop and ask the user.

The two lines below are for the chat that launches the readers. Prefetch runs neither.

```sh
python -I -B "BARE_AGENTS_SKILL/scripts/run_oneshot.py" --prompt-file "WORK/steps.md" --packets-dir "WORK/packets" --out-dir "WORK/answers" --model haiku --jobs 4 --budget-usd 0.20 --plan
```

`BARE_AGENTS_SKILL` is the full path of the Bare Agents skill folder. With `--plan` the line is free: it prints an estimate and starts no reader. Remove `--plan` only after the user approves the model and the spend.

```sh
claude -p --model haiku --tools "" --disable-slash-commands --strict-mcp-config --mcp-config '{"mcpServers":{}}' --setting-sources "" --system-prompt "You are a careful reader." --max-turns 1 --max-budget-usd 0.2 < prompt.md > answer.md
```

One reader [without Bare Agents](references/full-guide.md#without-bare-agents), with the instructions and the packet joined in `prompt.md`. This line is paid: it needs the user's approval first.

## Check

- Confirm each packet covers the task: for each question in the task, name the packet lines that answer it. A question with no lines is a gap to fill or report.
- Remove private material from the packet output, not from the project. For a `job_packet.py` packet, take the file off `files.json` and rebuild into a new folder, so the manifest still matches. For other packets, edit the packet file. [Secret screening](references/packets.md) checks names, not contents, so read each packet for keys, tokens and personal data.
- If you report a cost, copy it from a receipt. If there is no receipt, say the cost is unknown.
- Check each quote against the current file on disk, with `bridge.py confirm` or by opening the file. Then, for a claim about what the code does, run an existing test or command that exercises it and report the result. If none exists, report the behaviour as untested.
- Before you hand over a guide, plan or report, run `check_pages.py` on it. It checks that every file the page names exists and, when asked, that every quote is in the source it names. See [check pages](references/check-pages.md).
- Before calling anything missing, say where you looked. Read every page of a listing, every branch and a packet's last line. See [GitHub reads](references/github-reads.md#before-calling-anything-missing).
- Read errors before retrying.
- Ask only for missing facts that block the job.

See the [full guide](references/full-guide.md) for setup and limits.
