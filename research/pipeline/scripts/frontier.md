# `frontier.py`

**One front door to every tool in two plugins, plus one folder for each job.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-12-31 | 1137 lines at first, 1143 at most | 5 | `loop.py` does its job today |

## How it works

```text
you type: frontier.py <word> [options]
  │
  ├─ list / help / doctor ─► shows what is there
  ├─ do "question" ────────► do.py ─► answer, or patch
  ├─ fire / show / watch ──► engine.py ─► wave of agents
  ├─ other tool word ──────► that tool's own script
  └─ job STAGE folder
        │
        ▼
     goal ─► stage ─► pack ─► plan ─► launch
       ─► check (─► widen) ─► learn
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Time for one question or fix (`do`) | not recorded | 1 to 5 minutes |
| Cost of a small job (apparently one run) | not recorded | US$0.43 |
| Cost of a question about a large repository (apparently one run) | not recorded | US$0.77 |

## How it was tested

**1. Time and cost of `do`, date not recorded**
- **Tested on:** a small job, and a question about a large repository
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** minutes and US dollars
- **Result:** 1 to 5 minutes. US$0.43 for the small job, US$0.77 for the large repository question. Machine conditions not recorded.
- **Falls short:** apparently one run each for cost. Does not show if answers were right, or better than another way.
- **Verdict:** only shows that it runs
- **Source:** `plugins/bare-agents/skills/datasets-frontier-bare-agents/SKILL.md`, line 35 (from history)

## Where it broke

- 2026-12-31: quote marks inside f-strings broke Python older than 3.12, though 3.10 was claimed. Fixed the same day.
- 2026-12-31: engine faults, details not recorded. Fixed the same day.

## Worth keeping

One command word for each tool, with the tool's own input, output and exit code kept.
`do`: ask one thing and get a checked answer, or a tested patch.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-31 | born | 1137 | 11:07: one command for both plugins' tools, plus staged jobs with records |
| 2026-12-31 | better | 1137 | 11:25: `do` takes one question to a checked answer or tested patch |
| 2026-12-31 | worse | 1137 | 11:26: nested f-string quotes break Python before 3.12, though 3.10 is claimed |
| 2026-12-31 | better | 1142 | 12:20: fire, show, watch, stop added for waves; quote break fixed; engine faults fixed |
| 2026-12-31 | better | 1143 | 12:21: `up` loads workers ahead, spending nothing |

### Every version on record: 5

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 2251 | 2026-12-31 | 1143 | `git show 02f11980ee:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/frontier.py` |
| 2261 | 2026-12-31 | 1142 | `git show ba8a3dd2bc:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/frontier.py` |
| 2298 | 2026-12-31 | 1137 | `git show 6d13c0f65f:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/frontier.py` |
| 2303 | 2026-12-31 | 1137 | `git show 039a119126:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/frontier.py` |
| 2381 | 2026-12-31 | 1137 | `git show 86eb2c54ef:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/frontier.py` |

### What the old guides said about it: 26 lines

Commands here are the old ones, kept to read.

- **branch:** Installed `frontier-boost` 0.2.0 (marketplace datasets-frontier-boost); companion `claude-boost` 0.2.2 not installed; `boost-task-helper` (skill batch-reads, gh_batch.py) was a second helper, its Claude and Codex marketplaces removed 25 Nov (Codex config entry remains) (claude-boost.md, number 4673)
- **rule:** Prefetch gathers evidence, Bare Agents sends and checks; frontier.py makes one command and adds no second way: each verb runs one existing script as a child with arguments unchanged (one-system.md, number 2378)
- **branch:** Prefetch and Bare Agents joined into one command (`frontier.py`); Prefetch still installs and runs alone and does not know the file (one-system.md, number 2378)
- **rule:** `list` and `doctor` are free and start nothing; only PAID verbs and `job launch` cost money (one-system.md, number 2378)
- **procedure:** `python -I -B "${CLAUDE_SKILL_DIR}/scripts/frontier.py" list` / `doctor` / `help packet` / `packet --root "PROJECT" --brief "WORK/brief.md" --out "WORK/PREFETCH.md" --for slice`; use `python3` on Linux/macOS if needed (one-system.md, number 2378)
- **rule:** Returns the script's exit code; its own stops: 2 wrong argument/unknown verb, 3 refusal; `doctor` exits 1 if something needed is missing (missing `claude`/`gh` shown but not counted, free work needs neither) (one-system.md, number 2378)
- **rule:** Prefetch lookup order: `--prefetch DIR` before the verb (plugin, skill or scripts folder); `FRONTIER_PREFETCH`; job-recorded path (says so if gone, looks on); `plugins/prefetch` beside in checkout; installed sibling copy (skips `.orphaned_at`; if two remain, lists and stops). A folder named by the first two without Prefetch is an error; `doctor` prints which, jobs record it (one-system.md, number 2378)
- **procedure:** Stages: `job new DIR --root PROJECT --goal TEXT --file PATH` (job.json, steps.md, briefs); optional `job stage DIR --commands FILE` (staged.md, added to packets at next pack); `job pack DIR` (packets/); optional `job add-packet DIR FILE`; `job plan DIR --model MODEL` (`read --plan`; prompt.md, ceiling, digests); PAID `job launch DIR --cap-usd APPROVED_USD --execute` (answers/ with receipts); `job check DIR`; `job widen DIR`; `job plan`/launch again; `job learn DIR --playbook FILE`; `job status DIR` any time (stages, money, next command) (one-system.md, number 2378)
- **rule:** DIR is a new private folder outside the project and any Git checkout (packets/answers hold source); `job new` refuses one in a checkout (one-system.md, number 2378)
- **rule:** `job.json` is the only record (per stage: commands, start time, exit code, SHA-256 of reads/writes; `log` keeps earlier tries); status marks a stage stale when inputs changed, and dependent stages too (one-system.md, number 2378)
- **rule:** Replaced files are copied to `kept/` first, except repeat launch, where `read` keeps or sets aside answers by its resume rules; failed stage is recorded, rerun it; one process per job, a second is refused (one-system.md, number 2378)
- **rule:** `steps.md` is what readers are told, edit before `job plan`; `--file` takes `path`, `path:line`, `path:START-END`; with no `--file` the goal is searched; `--goal-file` for long goals (one-system.md, number 2378)
- **rule:** `job plan` remembers `--model`, `--budget-usd`, `--jobs`, `--contract`; budget is per reader, default US$0.50 (one-system.md, number 2378)
- **rule:** Launch needs `--execute` and `--cap-usd` ≥ plan ceiling, never picks a cap; refuses if no plan, if packet/prompt/steps.md/plan or packet source files changed, or a retried pack/plan failed; remakes the free plan and refuses if different; repeat launch pays only for packets lacking a good answer (one-system.md, number 2378)
- **rule:** `check` "ok" means receipt matches packet, prompt and answer bytes, never correctness; plain answers' `ITEM` lines are checked by `rows` (none: "quotes not checked"); `--contract` answers give line numbers only, check says whether lines exist, open them yourself (one-system.md, number 2378)
- **rule:** Only `--contract` answers can say `needs_context`, so only those can be widened, once per packet; `widen` says why when it cannot (one-system.md, number 2378)
- **procedure:** Worked example: `python -I -B examples/prepare.py paging "WORK/paging"`; `job new "WORK/job" --root "WORK/paging/src" --goal-file examples/paging/request.txt --file pages.py rows.py`; commands.json `[{"name":"check before the change","argv":["python","-I","-B","../check.py"]}]` (read it first, commands really run); `job stage "WORK/job" --commands "WORK/commands.json"`; `job pack`; `job plan "WORK/job" --model haiku --budget-usd 0.20 --contract`; read `job/packets`, tell user model, readers, ceiling; after approval `job launch … --cap-usd APPROVED_USD --execute`; `job check`; `job widen`, `job plan` if asked; `job learn "WORK/job" --playbook "WORK/PLAYBOOK.md"`; `job status` (one-system.md, number 2378)
- **rule:** In that example `job stage` exits 1 because the check fails before repair; the failure is evidence, so the stage counts as done and is packed (one-system.md, number 2378)
- **number:** Example plan: 2 of 2 packets, ceiling US$0.45, haiku up to US$0.20 a reader, 2 at a time, JSON answers (one-system.md, number 2378)
- **number:** Launch and later stages tested only with a stand-in Claude command, not run with a live model (one-system.md, number 2378)
- **rule:** Stage/find/pack verbs (free): `stage`→stage.py (read-only commands into a packet), `github`→prefetch.py (many GitHub reads in one call), `pull-requests`→pr_table.py, `index`→index.py, `lane`→lane.py, `holder`→holder.py (process behind a lane; start with lane), `ask`→bridge.py, `ask-many`→bridge_batch.py, `count`→count.py (count, identical files), `copies`→index_compare.py, `packet`→packet.py, `find`→meaning_packet.py, `questions`→questions.py, `whole-files`→job_packet.py, `documents`→doc_packets.py, `folder`→folder_packet.py, `chunks`→Prefetch chunk_packets.py (by line count), `ranges`→Bare Agents chunk_packets.py (ranges with tests, slice format), `slice`→build_slice_packet.py (call graph; needs Trailmark via uv) (one-system.md, number 2378)
- **rule:** Plan/launch verbs: `size`→calibrate.py, `cores`→frontier_capacity.py, `estimate`→playbook.py estimate, `read`→run_oneshot.py (PAID, --plan free), `read-strict`→run_worker.py (PAID, cited JSON, no free plan), `work`→run_tool_worker.py (PAID, no free plan), `chain`→run_chain.py (PAID, dry free), `patch`→workflow.py (PAID, plan free), `alive`→alive.py (is a long job running) (one-system.md, number 2378)
- **rule:** Check/apply/learn verbs: `claims`→synthesis_check.py, `rows`→rows_check.py, `pages`→check_pages.py (page paths and quotes), `served`→verify_run.py (model answered vs asked), `proof`→proof.py, `apply`→apply_reviewed.py (reviewed files over live by hash), `playbook`→playbook.py, `spend`→spend.py (tokens, cost, ledger); `doctor` lists missing scripts (one-system.md, number 2378)
- **rule:** Not automated: approval (get user's yes for data, model, total before launch), reading packets for private text and answers for sense, applying changes (a job never edits the project; use `patch`, `chain apply` or `apply`) (one-system.md, number 2378)
- **rule:** A job sends one-shot readers only; run `patch`, `chain`, `work` by verb; `add-packet` takes any packer's packet except grouped questions (one-system.md, number 2378)
- **rule:** `job stage` goes stale only when its list or project commit changes; `packet` staleness follows source files, not new files that should have been included (one-system.md, number 2378)
