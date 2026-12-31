# One system

Prefetch gathers evidence. Bare Agents sends it to agents and checks what comes back. `scripts/frontier.py` makes the two into one command, and `frontier.py job` carries one piece of work through every stage in one folder.

It adds no second way to do anything. Each verb runs one existing script as a child process, with your arguments unchanged. The guides for those scripts still hold.

- Start with `list` and `doctor`. Both are free and start nothing.
- Prefetch still installs and runs alone, and does not know this file.
- Everything here is free except the verbs marked PAID and `job launch`.

## Run it

Use the full path to this skill's `scripts/frontier.py`: see [find the scripts](../SKILL.md#find-the-scripts). Use `python3` on Linux and macOS if `python` is not found.

```sh
python -I -B "${CLAUDE_SKILL_DIR}/scripts/frontier.py" list
python -I -B "${CLAUDE_SKILL_DIR}/scripts/frontier.py" doctor
python -I -B "${CLAUDE_SKILL_DIR}/scripts/frontier.py" help packet
python -I -B "${CLAUDE_SKILL_DIR}/scripts/frontier.py" packet --root "PROJECT" --brief "WORK/brief.md" --out "WORK/PREFETCH.md" --for slice
```

A verb gives back the script's own exit code. When `frontier.py` itself stops, it exits 2 for a wrong argument or an unknown verb and 3 for something it refuses. `doctor` exits 1 when something needed is missing. A missing `claude` or `gh` is shown and does not count, because the free work needs neither.

### Where it finds Prefetch

The first of these that names one is used. `doctor` prints which, and a job records it.

1. `--prefetch DIR`, before the verb. Give the plugin folder, the skill folder or the `scripts` folder.
2. The `FRONTIER_PREFETCH` environment variable, with the same kinds of folder.
3. The path the job recorded. If that folder is gone, a job says so and looks on.
4. `plugins/prefetch` beside this plugin, in a checkout.
5. The copy installed beside this one. A version Claude Code has marked as replaced (`.orphaned_at`) is passed over. If two are left, it lists them and stops. Name one.

A folder named by 1 or 2 that holds no Prefetch is an error. It does not search past your choice.

## One job, stage by stage

| Stage | Command | Runs | What it leaves in the job folder |
|---|---|---|---|
| Start | `job new DIR --root PROJECT --goal TEXT --file PATH` | Nothing | `job.json`, `steps.md`, a brief for each file |
| Stage, optional | `job stage DIR --commands FILE` | `stage` | `staged.md`, added to every packet by the next `job pack` |
| Pack | `job pack DIR` | `packet` | `packets/`, one packet for each `--file` |
| Pack, optional | `job add-packet DIR FILE` | Nothing | A copy of a packet made some other way |
| Plan | `job plan DIR --model MODEL` | `read` with `--plan` | `prompt.md`, the ceiling and the digest of each packet |
| Launch, PAID | `job launch DIR --cap-usd APPROVED_USD --execute` | `read` | `answers/`, with a receipt for each |
| Check | `job check DIR` | `read` with `--plan`, and `rows` | What is missing, asked for or wrong |
| Widen, if asked | `job widen DIR` | `packet` with `--missing-from` | One wider packet for each answer that asked for more |
| Learn | `job learn DIR --playbook FILE` | `playbook` | A line for each run in your Playbook |
| Any time | `job status DIR` | Nothing | Prints every stage, the money and the exact next command |

- **DIR** is a new private folder outside the project and any Git checkout. Packets and answers hold source text. `job new` refuses a folder in a checkout.
- **`job.json` is the only record.** Each stage keeps its commands, start time, exit code, and the SHA-256 of what it read and wrote. Its `log` keeps earlier tries.
- **Stale.** `job status` compares those digests with the files now. A stage whose inputs changed is stale, and so are the stages that rest on it.
- **Nothing is thrown away.** A file about to be replaced is copied to `kept/` first. The one exception is a repeat launch, where `read` keeps or sets aside earlier answers by [its own rules](commands.md#resume-a-batch).
- **A failed stage** is recorded as failed. Run it again. One process works on a job at a time, and a second is refused.
- **`steps.md`** is what every reader is told. Edit it before `job plan`. `prompt.md` is made from it.
- **`--file`** takes `path`, `path:line` or `path:START-END`. With no `--file`, the goal is searched for. `--goal-file FILE` reads a long goal.
- **`job plan`** remembers `--model`, `--budget-usd`, `--jobs` and `--contract`. The budget is for one reader and is US$0.50 if you give none.

### What launch refuses

It sends nothing without `--execute` and a `--cap-usd` at or above the plan's ceiling. It never picks a cap. It refuses when there is no plan, when a packet, the prompt, `steps.md` or the plan changed since the plan, when project files a packet came from changed, and when a pack or plan was tried again and failed. It then makes the free plan once more and refuses if that differs. A repeat launch pays only for packets with no good answer yet.

### What check can say

`ok` means the receipt matches the packet, the prompt and the answer's bytes. It never means the answer is right.

- A plain answer has its `ITEM` lines held against the files by `rows`. An answer with none reads "quotes not checked".
- A `--contract` answer gives line numbers and copies no words. `check` says whether those lines exist and that the quotes are not checked. Open the lines yourself.
- Only a `--contract` answer can say `needs_context`, so only those can be widened. A packet is widened once. `job widen` says why when it cannot.

## A worked example

This is the [paging example](../examples/README.md): two small functions, each with a fault. `WORK` is a private folder outside any checkout. Run these from this skill's folder. Everything up to the launch is free and has been run as written.

```sh
python -I -B examples/prepare.py paging "WORK/paging"
python -I -B scripts/frontier.py job new "WORK/job" --root "WORK/paging/src" --goal-file examples/paging/request.txt --file pages.py rows.py
```

To show readers the failing check, save this as `WORK/commands.json`. Read a list before you run it: its commands really run.

```json
[{"name": "check before the change", "argv": ["python", "-I", "-B", "../check.py"]}]
```

```sh
python -I -B scripts/frontier.py job stage "WORK/job" --commands "WORK/commands.json"
python -I -B scripts/frontier.py job pack "WORK/job"
python -I -B scripts/frontier.py job plan "WORK/job" --model haiku --budget-usd 0.20 --contract
```

`job stage` exits 1 here, because the check fails before the repair. That failure is the evidence, so the stage is done and the packets hold it. The plan then prints this, and the launch line to use.

```text
2 of 2 packet(s) to send, ceiling US$0.45
model haiku, up to US$0.20 a reader, 2 at a time, answers as one JSON object
  01-pages-py.md
  02-rows-py.md
```

Read both files in `WORK/job/packets`. Tell the user the model, the two readers and the ceiling. **The next line spends money.** Run it only once they approve a total, and put that total in place of `APPROVED_USD`.

```sh
python -I -B scripts/frontier.py job launch "WORK/job" --cap-usd APPROVED_USD --execute
python -I -B scripts/frontier.py job check "WORK/job"
```

If a reader asked for more, `check` lists it. Then widen, plan and launch again. The first answers are not paid for twice.

```sh
python -I -B scripts/frontier.py job widen "WORK/job"
python -I -B scripts/frontier.py job plan "WORK/job"
```

Last, keep what the run taught you.

```sh
python -I -B scripts/frontier.py job learn "WORK/job" --playbook "WORK/PLAYBOOK.md"
python -I -B scripts/frontier.py job status "WORK/job"
```

The launch and the stages after it have been tested with a stand-in for the Claude command. They have not been run here with a live model.

## Every verb

| Verb | Stage | Script | Paid | What it does |
|---|---|---|---|---|
| `stage` | stage | Prefetch `stage.py` |  | Run a list of read-only commands once, into a packet |
| `github` | stage | Prefetch `prefetch.py` |  | Many GitHub reads in one call |
| `pull-requests` | stage | Prefetch `pr_table.py` |  | Every open pull request in one table |
| `index` | find | Prefetch `index.py` |  | Build, tune or search a saved index of a tree |
| `lane` | find | Prefetch `lane.py` |  | Hold a tree's index open for a long job |
| `holder` | find | Prefetch `holder.py` |  | The process behind a lane. Start one with lane |
| `ask` | find | Prefetch `bridge.py` |  | Ask a held lane one thing, or confirm one quote |
| `ask-many` | find | Bare Agents `bridge_batch.py` |  | Ask a held lane many things in one call |
| `count` | find | Prefetch `count.py` |  | Count a tree and find identical files |
| `copies` | find | Prefetch `index_compare.py` |  | Which files of one folder are also in another |
| `packet` | pack | Prefetch `packet.py` |  | The code a brief names, who uses it, its tests and history |
| `find` | pack | Prefetch `meaning_packet.py` |  | The code behind reports that name no file |
| `questions` | pack | Prefetch `questions.py` |  | Group questions for one reader, then check the quotes |
| `whole-files` | pack | Prefetch `job_packet.py` |  | Whole files with a hash list, for a checked patch |
| `documents` | pack | Prefetch `doc_packets.py` |  | Every text file of a folder, whole and once |
| `folder` | pack | Prefetch `folder_packet.py` |  | A folder's tree and the start of each file |
| `chunks` | pack | Prefetch `chunk_packets.py` |  | Every line of a tree, cut by line count |
| `ranges` | pack | Bare Agents `chunk_packets.py` |  | Line ranges with their tests, in the slice format |
| `slice` | pack | Bare Agents `build_slice_packet.py` |  | Code picked by call graph. Needs Trailmark, through uv |
| `size` | plan | Bare Agents `calibrate.py` |  | How many agents this machine can run at once |
| `cores` | plan | Prefetch `frontier_capacity.py` |  | How many local processes to run at once |
| `estimate` | plan | Bare Agents `playbook.py` `estimate` |  | A cost range for the next run, from past ones |
| `read` | launch | Bare Agents `run_oneshot.py` | PAID | Readers with no tools, one packet each. --plan is free |
| `read-strict` | launch | Bare Agents `run_worker.py` | PAID | Readers held to a cited JSON answer. No free plan |
| `work` | launch | Bare Agents `run_tool_worker.py` | PAID | Agents with tools, one folder each. No free plan |
| `chain` | launch | Bare Agents `run_chain.py` | PAID | Read, write, review and decide in four tiers. dry is free |
| `patch` | launch | Bare Agents `workflow.py` | PAID | A checked patch by a recipe. plan is free |
| `alive` | launch | Bare Agents `alive.py` |  | Is that long job still running |
| `claims` | check | Bare Agents `synthesis_check.py` |  | A summary's evidence against its finders' |
| `rows` | check | Bare Agents `rows_check.py` |  | Rows and quoted items against the documents |
| `pages` | check | Prefetch `check_pages.py` |  | A page's paths and quotes against the files |
| `served` | check | Bare Agents `verify_run.py` |  | Which model answered, against the one asked for |
| `proof` | check | Bare Agents `proof.py` |  | A hash list now, and what changed since |
| `apply` | apply | Bare Agents `apply_reviewed.py` |  | Copy reviewed files over the live ones, by hash |
| `playbook` | learn | Bare Agents `playbook.py` |  | One line a run, read when planning the next |
| `spend` | learn | Bare Agents `spend.py` |  | Tokens, cost and a spend ledger |

`doctor` lists any script that is not in your copy yet.

## What is not automated

- **Approval.** It asks nobody. Get the user's yes for the data, the model and the total before `job launch`.
- **Reading.** Nobody has read the packets for private text, or the answers for sense, until you do.
- **Applying a change.** A job never edits the project. Follow [applying a result](../SKILL.md#check-the-result), then use `patch` for a checked patch, `chain apply` for a chain's edits or `apply` for reviewed files.
- **Other shapes.** A job sends one-shot readers only. Run `patch`, `chain` and `work` by their verbs, with [their own records](workflows.md). `job add-packet` takes a packet from any packer except grouped questions.
- **Command results going out of date.** `job stage` is marked stale when its list or the project's commit changes. It cannot see any other reason a command would now print something else.
- **What `packet` did not read.** Staleness follows the files a packet came from. A new file that should have been in it is not noticed.
