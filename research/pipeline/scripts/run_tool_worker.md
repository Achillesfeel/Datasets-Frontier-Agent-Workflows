# `run_tool_worker.py`

**It runs several separate Claude agents with tools, side by side, each in its own folder.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-11-28 | 238 lines at first, 1,347 at most | 31 in the summary (the saved-copy list is longer) | `doers.py` does its job today |

## How it works

This shows the latest saved copy of this script.

```text
task file + folders + model + tools + money cap
      │
      ▼
add the user's safety hooks and "never do" rules
      │
      ▼
load check: one trial agent, same command,
in the first folder ──► too heavy: nothing starts
      │
      ▼
one bare agent per folder, several at once
      ├─ took too long ──► stop it and all it started
      ▼
result.json per folder + one summary line each
```

## The numbers

These come from different jobs and dates, so do not compare rows with each other. "Doer" means an agent with tools.

| What | Before or without | After or with |
|---|---|---|
| Starting load, Sonnet, six tools, in tokens (units of text) | In-session helper: about 43,000 | 6,100. With skills too: 9,400 |
| Starting load, later guide | In-session helper: about 43,000 | 3,900 with three tools; 8,600 with one skill |
| Skilled Sonnet doer, 6 tools, 10 hooks, 12 Dec | Version 2.2.1 refused to start it | Started at 6,922 tokens with the fix (one doer) |
| 19 skill tests, Sonnet medium, 28 Nov | Not compared | All finished cleanly; $7.68; about $0.40 and 20 turns each |
| Failed tool agents in one set of receipts | Not compared | 12 of 8,472 (a "success" can still be wrong) |
| Haiku time, from 8,960 earlier doer runs (all models) | Not compared | Half within 69 s; 99 in 100 within 1,061 s |
| Sonnet medium time, same set | Not compared | Half within 222 s; 99 in 100 within 2,229 s |
| Sonnet high time, same set | Not compared | Half within 104 s; 99 in 100 within 4,253 s |
| Opus high time, same set | Not compared | Half within 234 s; 99 in 100 within 3,274 s |
| Opus extra high time, same set | Not compared | Half within 1,211 s; 99 in 100 within 5,799 s |
| Sonnet cost, mixed jobs (9,474 runs, all models) | 1–6 turns: $0.15 | 26 or more turns: $1.08 |
| Opus cost, same set | 1–6 turns: $0.14 | 26 or more turns: $4.08 |
| Fable cost, same set | 1–6 turns: $0.35 | 26 or more turns: $14.54 |
| Sonnet cost per agent | No-tools reader: $0.03 | Doer: $0.33 to $0.40 |
| Opus doer cost per agent | Not compared | High effort: $1.67. Extra high: $5.02 |
| Fable doer cost per agent | Not compared | $5.74 to $14.25 |
| Middle (median) cost, 28 Nov to 7 Dec | Haiku no-tools reader: $0.003 | Doers: Sonnet $0.18, Opus $1.13, Fable $4.34 |

## How it was tested

**1. Live runs against a reading-only review, 28 Nov 2026**
- **Tested on:** 19 design skills
- **Against:** a review that only read them ($4.46)
- **Run by:** bare Sonnet doers, medium effort, 7 at once
- **Judged by:** problems found, with 56 graded cases
- **Result:** the review passed all 19. Live runs found problems it had missed. Fixes were proven by re-runs.
- **Falls short:** one round. Number of re-runs and case pass rate not recorded.
- **Verdict:** thin
- **Source:** job records, diff `ec590496`, lines 4, 20, 24

**2. Tools against no tools on exact repair requests, date not recorded**
- **Tested on:** precise repair requests
- **Against:** Opus with one reply and no tools
- **Run by:** Opus with file tools
- **Judged by:** score and cost
- **Result:** both scored 92%. Tools cost 1.6 to 1.9 times more.
- **Falls short:** the tool agents carried a memory file they no longer load. Says nothing about jobs that need running or editing.
- **Verdict:** thin
- **Source:** bare-agents `full-guide.md`, line 107

**3. Sorting reports, date not recorded**
- **Tested on:** 12 reports that named no file
- **Against:** nothing
- **Run by:** one doer using Prefetch (a file-finding skill), with Haiku readers
- **Judged by:** reports placed correctly
- **Result:** 11 of 12 placed, none wrong, 5 turns, about 2 minutes
- **Falls short:** one job. Does not separate the script's part from the skill's.
- **Verdict:** thin
- **Source:** bare-agents `SKILL.md` line 109; `full-guide.md` line 128

**4. Work in a separate copy of a code project, about 20 Dec 2026**
- **Tested on:** one file-writing job
- **Against:** nothing
- **Run by:** one Haiku doer
- **Judged by:** the file was written and the change showed up
- **Result:** it worked, once the folder was given as a full path
- **Falls short:** does not show it helps
- **Verdict:** only shows that it runs
- **Source:** pull request #220

**5. Code tests, 28 Nov to 22 Dec 2026**
- **Tested on:** the script and the tools around it
- **Against:** nothing
- **Run by:** a script, no model
- **Judged by:** pass or fail
- **Result:** 8 offline tests at birth; 20 passed on 29 Nov; 149 across bare-agents on 3 Dec; full suite passed on Windows on 22 Dec
- **Falls short:** does not show it helps. Later totals cover more than this script.
- **Verdict:** only shows that it runs
- **Source:** commits `aa6a2540`, `fdb54651`; pull requests #37 and bare-agents #5

No measurement of speed gained by running agents side by side is on record.

## Where it broke

- 29 Nov 2026: a mistyped task file path crashed with a raw error. Fixed (commit `a0e98557`).
- 12 Dec 2026: 8 of 13 doers were blocked and did nothing, but the run said "finished cleanly". The false report was fixed (pull request #64): a doer whose every tool call is refused is now reported as failed.
- 12 Dec 2026: skilled doers would not start, loading 17,000 to 20,000 tokens against a 15,000 limit. A fix started one at 6,922.
- About 27 Dec 2026: a run answered by a swapped-in model could count as done. Fixed (bare-agents pull request #18).
- 30 Nov to 4 Dec 2026: 157 doers cut off mid-call cost $272.98.
- 17 one-shots stopped by a limit cost $122.70. With the cut-off doers, about $396 in all.

## Worth keeping

- Bare agents with only the named tools: a much lighter start than an in-session helper.
- Use it when the job must run, build or edit things, not just answer.
- Keep the safety hooks, the money cap and the "blocked means failed" check.
- The script has no free dry run or total cap flag. Work out the spending ceiling and get approval first, then try one folder.
- A later job-ledger option can set a total cap: `--job-ledger FILE` and `--job-budget-usd AMOUNT`. Check first that those changes were merged.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-11-28 | born | 238 | Bare tool workers in parallel: short system prompt, named tools, one template. |
| 2026-12-03 | better | 437 | Added --skill, --only-skills and progress pulse; also guards and environment filtering. |
| 2026-12-04 | better | 759 | Wide waves: 16 jobs, per-key limits, stagger, live control, process-tree kill. |
| 2026-12-04 | same | 642 | Back to basics: dropped load limit, --only-skills, stagger and model check. |
| 2026-12-12 | bloat | 807 | Transcript reading to spot refused workers; parent memory files excluded. |
| 2026-12-22 | better | 931 | Skill discovery runs up to four folders at once, amid added wrapper code. |
| 2026-12-23 | better | 1024 | Identical skill folders share one discovery start; parsed JSON answers added. |
| 2026-12-23 | bloat | 1183 | Link-safe file writing, atomic replaces, worker-file preservation, many edge checks. |
| 2026-12-31 | bloat | 1283 | Restored load cap, --only-skills, stagger; added settings restore and run IDs. |

### Every version on record: 58

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 127 | 2026-11-28 | 238 | private original |
| 95 | 2026-11-29 | 392 | private original |
| 104 | 2026-11-29 | 383 | private original |
| 1573 | 2026-11-29 | 388 | private original |
| 1575 | 2026-11-29 | 383 | private original |
| 1585 | 2026-11-29 | 322 | private original |
| 1362 | 2026-12-02 | 392 | private original |
| 1371 | 2026-12-03 | 431 | private original |
| 1378 | 2026-12-03 | 437 | private original |
| 31 | 2026-12-04 | 642 | private original |
| 75 | 2026-12-04 | 759 | private original |
| 1474 | 2026-12-04 | 641 | private original |
| 1488 | 2026-12-04 | 705 | private original |
| 1493 | 2026-12-04 | 715 | private original |
| 1502 | 2026-12-04 | 715 | private original |
| 1506 | 2026-12-04 | 759 | private original |
| 1511 | 2026-12-04 | 759 | private original |
| 1563 | 2026-12-04 | 759 | private original |
| 1268 | 2026-12-08 | 643 | private original |
| 1209 | 2026-12-12 | 781 | private original |
| 1211 | 2026-12-12 | 778 | private original |
| 1221 | 2026-12-12 | 777 | private original |
| 1227 | 2026-12-12 | 746 | private original |
| 1230 | 2026-12-12 | 744 | private original |
| 1233 | 2026-12-12 | 718 | private original |
| 1237 | 2026-12-12 | 665 | private original |
| 1199 | 2026-12-13 | 807 | private original |
| 1180 | 2026-12-16 | 807 | private original |
| 1094 | 2026-12-22 | 931 | `git show 49ab4d8ec4:skills/datasets-frontier-bare-agents/scripts/run_tool_worker.py` |
| 1139 | 2026-12-22 | 888 | `git show 82c1cc83f7:skills/datasets-frontier-bare-agents/scripts/run_tool_worker.py` |
| 779 | 2026-12-23 | 1183 | `git show e7a6239dd1:skills/datasets-frontier-bare-agents/scripts/run_tool_worker.py` |
| 857 | 2026-12-23 | 1071 | `git show 15f4a7ac9e:skills/datasets-frontier-bare-agents/scripts/run_tool_worker.py` |
| 911 | 2026-12-23 | 1024 | `git show dc481c484f:skills/datasets-frontier-bare-agents/scripts/run_tool_worker.py` |
| 1036 | 2026-12-23 | 931 | `git show caa6c2ba8f:skills/datasets-frontier-bare-agents/scripts/run_tool_worker.py` |
| 1075 | 2026-12-23 | 855 | `git show 7635fabd50:skills/datasets-frontier-bare-agents/scripts/run_tool_worker.py` |
| 650 | 2026-12-25 | 1187 | `git show d0b2ba5d4d:skills/datasets-frontier-bare-agents/scripts/run_tool_worker.py` |
| 2881 | 2026-12-26 | 1214 | `git show ea562de877:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/run_tool_worker.py` |
| 636 | 2026-12-27 | 1192 | `git show 931d8e6888:skills/datasets-frontier-bare-agents/scripts/run_tool_worker.py` |
| 321 | 2026-12-28 | 1347 | private original |
| 341 | 2026-12-28 | 1329 | private original |
| 424 | 2026-12-28 | 1320 | private original |
| 438 | 2026-12-28 | 1317 | private original |
| 451 | 2026-12-28 | 1310 | private original |
| 462 | 2026-12-28 | 1296 | private original |
| 480 | 2026-12-28 | 1289 | private original |
| 488 | 2026-12-28 | 1277 | private original |
| 505 | 2026-12-28 | 1209 | private original |
| 511 | 2026-12-28 | 1207 | private original |
| 517 | 2026-12-28 | 1202 | private original |
| 525 | 2026-12-28 | 1200 | private original |
| 533 | 2026-12-28 | 1197 | private original |
| 581 | 2026-12-28 | 1196 | private original |
| 615 | 2026-12-28 | 1196 | private original |
| 6521 | 2026-12-28 | 1209 | private original |
| 2265 | 2026-12-31 | 1283 | `git show ba8a3dd2bc:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/run_tool_worker.py` |
| 2276 | 2026-12-31 | 1283 | `git show b5f0c4f312:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/run_tool_worker.py` |
| 2384 | 2026-12-31 | 1279 | `git show 86eb2c54ef:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/run_tool_worker.py` |
| 2818 | 2026-12-31 | 1215 | `git show 84c41325d4:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/run_tool_worker.py` |

### What the old guides said about it: 113 lines

Commands here are the old ones, kept to read.

- **procedure:** One doer: `run_tool_worker.py --prompt-file "WORK/task.md" --dirs "WORK/one" --model sonnet --effort medium --tools Read,Edit,Write --budget-usd 0.60 --max-turns 40 --timeout 2700 --jobs 1 --out "WORK/live.jsonl"`; starts immediately; allow US$1.20 (worker plus probe) (commands.md, number 2376)
- **procedure:** Git jobs: `git -C "CLONE" worktree add --detach "FOLDER" COMMIT` (fresh absolute path, verified revision); record base, diffs, untracked work, receipts; check ignored files; verify recoverability before cleanup (commands.md, number 2376)
- **procedure:** Before removing a worktree: `git -C "FOLDER" switch -c wave/NAME` (unique per folder), add and commit; copy `result.json` and `stderr.txt` to a folder under `WORK`; `git worktree remove --force` also drops its `.claude/` and uncommitted changes; before removing the clone verify commits are reachable in the kept repository (commands.md, number 2376)
- **procedure:** Wide wave: prove one folder first; `--dirs "WORK/a" "WORK/b" "WORK/c" --model sonnet --tools Read,Edit,Write --budget-usd 0.60 --jobs 2 --key-file KEY.txt --per-key 1 --control "WORK/wave.json" --out "WORK/wave.jsonl"` (allow US$2.40); control file `{"jobs":2,"per_key":1,"stagger":2,"pause":false}` (commands.md, number 2376)
- **procedure:** Skilled wave: `--dirs "WORK/a" "WORK/b" --model sonnet --tools Bash,Read,Edit,Glob,Grep --skills on --only-skills debugging --max-overhead-tokens 18000 --stagger 2 --budget-usd 1 --jobs 2 --out "WORK/live.jsonl"` (allow US$3 plus US$2 discovery) (commands.md, number 2376)
- **rule:** No `--plan` or `--cap-usd`: a valid launch starts at once; `--skill` discovery is extra beyond the printed estimate; budgets are CLI limits, not a final bill (commands.md, number 2376)
- **rule:** Give each doer a fresh isolated folder with only job inputs, start with one folder and fewest tools, check existing files/settings before `--skill`; get specific permission to publish or remove anything (commands.md, number 2376)
- **rule:** Required `--prompt-file --dirs --model --tools --budget-usd --jobs`; `{DIR}`/`{NAME}` substituted; >10 folders need `--confirm-count` (full count); `--max-turns` 100, `--timeout` 2,700 s (probe ≤300 s), `--pulse-seconds` 120 (max 3,600, 0 off); `--out` one row per worker, parent must exist, opened before skills/probe; session vars like `CLAUDECODE` never pass (commands.md, number 2376)
- **rule:** Permission checks stay on, named tools (and `Skill`) auto-allowed; user `permissions.deny` and `PreToolUse` hooks apply, allow/ask not carried; hook group count printed, stop if none when expected (commands.md, number 2376)
- **rule:** `ANTHROPIC_API_KEY`/`AUTH_TOKEN` pass to workers, used over subscription and readable from their shell (launcher warns) (commands.md, number 2376)
- **rule:** A copied folder is not a sandbox (Bash reaches outside); a doer starting another launcher spends outside its cap, so approve and cap separately; after forced kill on Linux/macOS check leftovers; workers set `BARE_AGENTS_WORKER=1`; keep guards, include authorised required first step in task, report unresolved refusals (commands.md, number 2376)
- **rule:** `--skills on` loads folder `.claude/skills/` (default off); `--skill FOLDER` needs fresh folders, replaces same-name skill, repeatable; `--only-skills a,b` keeps named existing/built-in, switches others off in `.claude/settings.json`, copies nothing, runs discovery, refused if skills off, combined with `--skill` keeps both (commands.md, number 2376)
- **rule:** `--skill` can clear an off switch before discovery, disables others after all lists pass, changes may persist after failure; discovery 120 s per read, ≤4 at once and ≤`--jobs`; identical siblings share a read, folders with own `.git` separate (commands.md, number 2376)
- **rule:** Discovery calls may be under way when stopped and are excluded from estimate and receipts: for N folders reserve N worker budgets + 1 probe + N for discovery (each `--budget-usd`); no total cap; folders must not nest or overlap a skill source; memory files and `.claude/rules` above the job are excluded, instructions inside the job are not (commands.md, number 2376)
- **rule:** Tool calls ordered by invocation order, else result order; else reported denials counted and other calls estimated from turns (commands.md, number 2376)
- **rule:** Probe limit 12,000 tokens, 15,000 with skills; `--max-overhead-tokens` overrides (commands.md, number 2376)
- **rule:** Each worker writes `result.json`, `stderr.txt`; `--out` rows: status, turns, report, cost, models, tool calls, refusals; `model_swap` (`from`,`to`,`why`) after a safeguards stop makes row not ok (one-shot too; `run_chain.py`/`workflow.py` see only a not-ok row) (commands.md, number 2376)
- **rule:** `answer_form` = `whole`/`fence`/`embedded`/null, doesn't change `ok`; `--json-answer` adds `answer`, `answer_recovered`, `answer_note` (chars dropped); zero or several objects give none (commands.md, number 2376)
- **rule:** Check `refused` even when ok (`refusals_inferred` = estimate); check diff, new files, tests: ok does not prove correct (commands.md, number 2376)
- **rule:** No full receipt: skill discovery none; doer probe cost only on stderr; timed-out doer unknown cost, `result.json` rewritten with `timed_out:true`, `partial_text`, `session_id`, models; never-started folder has no row (skipped one-shot packet does) (commands.md, number 2376)
- **rule:** `--key-file` first line is folder's group label (not API key), missing file = own key; `--per-key` needs it; `--control` read about once a second, overrides flags; `jobs` 1–16, `per_key` ≥1, `stagger` 0–3,600 s (default 0, control replaces `--stagger`); `pause` stops new starts only; good change prints one `control` line, never stops running; bad/missing keeps last good values with warning (commands.md, number 2376)
- **rule:** Doer launcher has no `--resume`: list unfinished folders yourself; inspect partial edits before rerun, prefer fresh copy; allow another probe and discovery per retry (commands.md, number 2376)
- **number:** 390 full copies used 20 GB in one run (commands.md, number 2376)
- **rule:** A doer works in a fresh folder with needed tools and an optional task skill, and may inspect context or edit its copy; the folder is not a sandbox (Bash reaches other files and the network), so keep a way back (full-guide.md, number 2377)
- **rule:** The user's guard hooks go with every doer; the launcher prints how many (full-guide.md, number 2377)
- **rule:** For N doers reserve N worker budgets and one probe, plus up to N for discovery with `--skill`, each `--budget-usd`; printed estimate excludes discovery (no receipt); doers have no combined cap flag (full-guide.md, number 2377)
- **procedure:** Doer prompt: name files not to touch; report `BLOCKED` instead of guessing when a needed file is missing, task clashes with the no-touch list or success cannot be checked; report status (done/partial/BLOCKED), files changed, each check with last output line, decisions and why, what is left; then verify its claims (full-guide.md, number 2377)
- **rule:** If a guard hook needs a first step (e.g. reading the memory file), put it first in the prompt as your own instruction; doers don't obey hook messages, an all-refused doer is reported failed, and the launcher doesn't add the step (full-guide.md, number 2377)
- **procedure:** Launch with model, `--jobs`, `--budget-usd`, `--cap-usd` for one-shot batches; doers' allowance includes probe and discovery; a named skill can replace a same-name copy and change the worker folder's project settings (full-guide.md, number 2377)
- **rule:** Doer prompt lines where apply: write report as you go; time limit on long commands; forward slashes on Windows; run only tests covering your change (full-guide.md, number 2377)
- **rule:** Repository review: read-only commands (`git --no-optional-locks -C "PROJECT" status --short`), respect ownership warnings, check remote access is authorised; GitHub only via `gh api` GET, `gh repo view`, `gh pr list`, `gh pr view` (full-guide.md, number 2377)
- **procedure:** Coordinator doer: `--tools Bash,Read,Write --skill "PREFETCH_SKILL"`; give full skill path, the one permitted `run_oneshot.py` command, max batches, time limit, and have it do each step with one script (launchers don't limit batch count); it builds packets and collects a results table (full-guide.md, number 2377)
- **rule:** Child launches spend outside the doer's budget; approved total and brief include doer, discovery, every probe and reader batch (full-guide.md, number 2377)
- **number:** Opus with file tools also 92% on precise requests at 1.6–1.9× the cost (excluding a memory file those workers carried) (full-guide.md, number 2377)
- **number:** Avg run cost over 9,474 mixed runs at 1–6/7–12/13–25/26+ turns: Sonnet $0.15/0.17/0.25/1.08; Opus $0.14/0.26/0.70/4.08; Fable $0.35/0.65/2.75/14.54 (full-guide.md, number 2377)
- **rule:** Split work that would pass 25 turns, as each turn re-reads the last (full-guide.md, number 2377)
- **procedure:** Known bugs at volume: Haiku doers with `Bash,Read,Write`, a code packet and project copy each (full-guide.md, number 2377)
- **number:** 53 of 55 passed a hidden test and the project's full check (full-guide.md, number 2377)
- **rule:** Live-test skills or "it works" claims with Sonnet doers, because they run the thing and read-only review does not (full-guide.md, number 2392)
- **rule:** Hand off long autonomous work to an Opus or Fable doer, since Sonnet tends to stop at boundary choices and wait, raising usage (seen, not measured); continuity work runs best in a normal interactive chat (full-guide.md, number 2377)
- **procedure:** Missing agent: read its transcript in the login's `projects` folder (last tool call without result is what it waited on); for `"ok": false` "every tool call was refused", read the hook message in `tool_result`, give the required step, rerun that folder; several silent at once with no command pending: suspect usage/rate limit (exit 11 rule) (full-guide.md, number 2377)
- **number:** 28 Nov: 2 Opus doers, ten skills' open script bugs, skill-testing skill, six tools, medium, 84 and 105 turns, $11.03; reproduced each bug, proved fixes with previously failing tests, found more (playbook-seed.md, number 2392)
- **rule:** Merge doers' changes file by file: copying whole folders let an untouched copy overwrite another's fixes (playbook-seed.md, number 2392)
- **number:** 29 Nov: 1 Fable doer, low, five review findings across six skills: all fixed plus dead code removed, 38 commits each tested (cost not recorded) (playbook-seed.md, number 2392)
- **number:** 29 Nov: Sonnet debugger, two skills, five tools, medium, 9,886 start tokens, 7 turns, $0.08; loaded both skills, proved fix by reinserting the bug (playbook-seed.md, number 2379)
- **number:** 29 Nov: Sonnet scanner doers, 169 files, medium, about ten turns each: finished but missed two real holes (playbook-seed.md, number 2392)
- **rule:** Sonnet scanners are triage, not sign-off, as they miss real holes (playbook-seed.md, number 2392)
- **number:** 28 Nov live test: 19 Sonnet doers, one skill folder each, skill-testing skill, six tools, medium, --jobs 7, ~20 turns, $7.68; 56 graded cases, every skill got real text fixes proven by re-runs, several had been silently broken (playbook-seed.md, number 2392)
- **procedure:** Live test: method comes from the skill, only the target from the prompt; doers may edit only the text under test, script bugs return as follow-up notes (playbook-seed.md, number 2392)
- **number:** 3 Dec tracing: 2 Opus doers across ~ten projects, high, Bash/Read/Glob/Grep/Write, three skills, ~11,100 start tokens, $18.44, 1 answered: one 102 turns $8.60, 12/12 spot-checks held; other stopped at default 100 turns with 3 of 7 parts ($9.84), second run 77 turns $4.81 (not in total) (playbook-seed.md, number 2392)
- **rule:** Default is 100 turns; set `--max-turns` and `--timeout` to fit a doer meant to carry a whole task (playbook-seed.md, number 2392)
- **number:** 3 Dec: Opus doer reviewed a session from text alone, high, Read/Glob/Grep/Write, two skills, 9,210 start tokens, 30 turns, $2.93 (playbook-seed.md, number 2392)
- **number:** 29 Nov: Fable doer did a cited research review, low effort, research skills and web tools, one run (playbook-seed.md, number 2392)
- **rule:** `--skill PATH` replaces same-name skill, discovers, switches off others, repeatable, may invoke without prompting (preferred); `--skills on` uses job's `.claude/skills/`, hides nothing; `--skills on --only-skills a,b` keeps named existing/built-in ones, copies nothing (for skills already in the job or built-ins); neither: no skills or slash commands (skilled-agents.md, number 2379)
- **rule:** `--only-skills`: listed names, comma-separated, repeatable and cumulative; unlisted name exit 5 before probe, settings restored; needs skills on else exit 2; combines with `--skill`; runs discovery and writes off switches to `.claude/settings.json`; linked `.claude`/settings refused; worker not told it may start them, so lead with `/name` (skilled-agents.md, number 2379)
- **branch:** Older flags' short forms still mean them: `--max` is `--max-turns`, `--o` is `--out`; write newer flags at least as far as `--max-o`, `--on`, `--st` (skilled-agents.md, number 2379)
- **procedure:** `--prompt-file "<jobs>/task.md" --dirs "<jobs>/trial" --model sonnet --effort medium --tools Bash,Read,Edit,Glob,Grep --skills on --only-skills debugging --budget-usd 1 --jobs 1 --out "<jobs>/trial.jsonl"` (skilled-agents.md, number 2379)
- **rule:** Fresh isolated folder per worker, only needed files, apart from valued repos, other workers, skill sources; check job `CLAUDE.md`/`.claude` (skilled workers can load them; parent memory and rules exclusion is requested) (skilled-agents.md, number 2379)
- **rule:** Before discovery `--skill` removes same-name `.claude/skills/<name>`, copies the skill, may change settings and disable others; persists even on failed launch, so use a new folder (skilled-agents.md, number 2379)
- **rule:** Minimal tools (agent uses them unasked; launcher adds Skill): Reader `Read,Glob,Grep`; Reporter +`Write`; Inspector `Bash,Read,Glob,Grep`; Fixer `Bash,Read,Edit,Glob,Grep`; Builder `Bash,Read,Write,Edit,Glob,Grep` (skilled-agents.md, number 2379)
- **rule:** No dry run: valid launch prints plan and proceeds; `--help` and local reads are free; approval covers model, data, folders, changes, tools, total; printed figure = one budget per worker + probe; with `--skill`/`--only-skills` reserve another budget per folder for discovery (some share a read; may bill before stop; no receipt) (skilled-agents.md, number 2379)
- **rule:** Include authorised child launches (no combined cap); push, post, delete or act outside copy needs specific permission; write approved actions in the task and have agent stop if more is needed (skilled-agents.md, number 2379)
- **procedure:** Trial: check `--help`; task.md `/debugging {NAME} fails its tests. Find the cause, fix it and prove it. Stay in this folder. Stop and report if you need approval.` (launcher fills `{NAME}`); copy failing project to `<jobs>/trial`; run with `--tools Bash,Read,Edit,Glob,Grep --skill "<skills>/debugging" --model sonnet --effort medium --budget-usd 1 --jobs 1` (skilled-agents.md, number 2379)
- **number:** One-folder `--skill` trial at budget $1: allow US$3 (plan shows $2 worker+probe, $1 discovery) (skilled-agents.md, number 2379)
- **procedure:** Verify use: `skills kept` and `load check passed` on stderr (setup only); exit 0, `"ok": true`, check `refused` even if ok (if set, not passed; narrow or ask); check `result.json` and tool calls; if needed and authorised, that `session_id` transcript; review diff, rerun tests; scale only after all pass and approval covers total (skilled-agents.md, number 2379)
- **rule:** New folders after `--dirs`, space-separated; above 10 add `--confirm-count` (skilled-agents.md, number 2379)
- **rule:** Exits: 2 bad args, missing SKILL.md, duplicate folders, skill-source overlap; 4 unreadable prompt, output unopenable, `--per-key` without `--key-file`; 5 missing/nested jobs, linked settings/skills, wrong count, no CLI, discovery failed; 10 failed/timeout/refusal; 11 usage limit; 12 probe failed or load over 15,000 (skills on) or override (skilled-agents.md, number 2379)
- **procedure:** Fixes: unlisted skill, match folder name to listed name; extra skills/load, use `--skill` with fresh copy or `--only-skills`; known cause (long CLAUDE.md), read `load check` line then raise `--max-overhead-tokens` (higher lets other things through; defaults 12,000/15,000) (skilled-agents.md, number 2379)
- **rule:** `--stagger SECONDS` default 0, max 3,600; a `stagger` in `--control` replaces it mid-wave (skilled-agents.md, number 2379)
- **procedure:** Skilled wave: `--dirs "<jobs>/one" "<jobs>/two" "<jobs>/three" … --skill "<skills>/debugging" --max-overhead-tokens 18000 --stagger 5 --budget-usd 1 --jobs 3 --out "<jobs>/wave.jsonl"` (skilled-agents.md, number 2379)
- **rule:** Never remove a guard to clear a refusal; narrow the task or ask the user (skilled-agents.md, number 2379)
- **rule:** Wide waves suit agents that start small and mostly use local tools; otherwise follow SKILL.md. Run from the skill folder (python3 on Linux/macOS), WORK outside project and skill folders. (wide-waves.md, number 2380)
- **procedure:** Write WORK/task.md and one fresh isolated folder per worker, with a project name on line 1 of project.key (the folder's key, not a secret; without it a folder gets its own key, silently not counted with its project). (wide-waves.md, number 2380)
- **number:** Two agents on one project fought over its shared temp files (reason for per-key limits). (wide-waves.md, number 2380)
- **rule:** Confirm approval covers folders, data, model, tools, width and total spend including reruns, since the launcher prints a plan and proceeds without waiting; allow --budget-usd per folder plus one for the probe (paid load check per launch), plus one per folder with --skill (discovery, excluded from printed figure); no total cap flag; sum trial, waves, child launches. (wide-waves.md, number 2380)
- **rule:** Name only needed tools: workers use them unprompted and Bash can reach outside the folder; a copied folder does not stop that. (wide-waves.md, number 2380)
- **procedure:** Check one folder first (allow US$1 incl. probe): `python -I -B scripts/run_tool_worker.py --prompt-file "WORK/task.md" --dirs "WORK/a" --model haiku --tools Read,Grep --budget-usd 0.50 --jobs 1 --timeout 600 --out "WORK/check.jsonl"`; expect `load check passed`, `1/1 finished cleanly`, exit 0, expected hooks on the `guards` line; read WORK/a/result.json (clean finish is not correctness). (wide-waves.md, number 2380)
- **rule:** Workers still run the user's PreToolUse hooks (checks before each tool call); the launcher does not change them. (wide-waves.md, number 2380)
- **procedure:** Wave: save UTF-8 WORK/control.json `{"jobs":2,"per_key":1,"stagger":5,"pause":false}` (overrides flags; jobs at once, per key, seconds between starts, hold new starts); then `python -I -B scripts/run_tool_worker.py --prompt-file "WORK/task.md" --dirs "WORK/b" "WORK/c" "WORK/d" --model haiku --tools Read,Grep --budget-usd 0.50 --jobs 2 --key-file project.key --per-key 1 --control "WORK/control.json" --confirm-count 3 --timeout 600 --out "WORK/live.jsonl"` (allow US$2, or US$3 with trial). (wide-waves.md, number 2380)
- **rule:** One launch per wave, because each launch pays for a probe; --confirm-count equals the number of --dirs, required above 10 folders but checked whenever given (wrong exits 5); keep jobs ≤16. (wide-waves.md, number 2380)
- **number:** Launching one agent at a time ran the load check 198 times, median 36 s before each agent started work. (wide-waves.md, number 2380)
- **procedure:** Resize by editing during the wave (read about once a second); look for `control: jobs 2 -> 3`; lowering jobs lets running workers finish; compare completions per minute, not CPU, and narrow if they stall or fall. (wide-waves.md, number 2380)
- **rule:** A bad value is not applied (old settings may persist, including pause) and each distinct warning prints once, so fix at once and rely on nothing from that edit until fixed. (wide-waves.md, number 2380)
- **number:** On i7-13620H (6 fast, 4 efficiency cores) Windows put below-normal processes on slow cores: guard hook 0.6–0.8 s at normal priority vs 21–48 s below-normal; block time 3–5 min fell to 1–2.5 at normal. Start the launcher at normal priority. (wide-waves.md, number 2380)
- **procedure:** Set pause true (running finish, launcher waits); Ctrl+C stops launcher and worker trees; with no terminal, pause, let workers finish or hit --timeout and tell the user an interrupt is still needed; changed files stay changed; avoid force-kill on Linux, as workers can survive. (wide-waves.md, number 2380)
- **rule:** Rerun only verified unfinished folders with approval: check the latest row across all the wave's --out files; with no row, inspect changes and receipts (no record does not prove no work); retry in fresh folders; the launcher appends and does not skip finished work, so give each launch its own --out file and keep earlier ones. (wide-waves.md, number 2380)
- **rule:** 4 unreadable prompt, --per-key without --key-file, or unopenable --out (stops before discovery/launch); 5 setup problem (missing folder, wrong count); 10 a worker failed (error in --out); 11 usage limit: stop, tell user reset time from worker error, or from the `no worker started` line if the probe hit it (no row); relaunch only after reset with approval, ask when if none; 12 probe failed or loaded too many tokens, no worker. (wide-waves.md, number 2380)
- **rule:** A timeout stops the worker tree, cost unknown; result.json is rewritten with "timed_out": true and partial output so no older file remains. (wide-waves.md, number 2380)
- **procedure:** Doer run: `python -I -B scripts/run_tool_worker.py --prompt-file WORK/task.md --dirs WORK/one --model sonnet --effort medium --tools Read,Edit,Write --budget-usd 0.60 --max-turns 40 --timeout 1200 --jobs 1 --out WORK/live.jsonl` (printed ceiling US$1.20: worker plus probe); start with one folder and fewest tools (commands.md, number 1127)
- **rule:** Has no --plan or --cap-usd: prints a plan line then starts, without waiting for approval (there is no dry run) (commands.md, number 1131)
- **rule:** Required: --prompt-file, --dirs, --model, --tools, --budget-usd, --jobs. {DIR} and {NAME} in the task become folder path and name; list each folder if the shell does not expand wildcards; --confirm-count equals folder count above 10; --effort optional; --max-turns 100; --timeout 2,700 s; --pulse-seconds 120 (max 3,600, 0 off); --out appends a row per worker (create its parent first, as it is opened after the paid probe); --pass-env NAME adds a variable, the session's own variables never pass (commands.md, number 1127)
- **rule:** Permission checks stay on; tools are granted by name and pre-approved; never pass --dangerously-skip-permissions; the user's PreToolUse hooks go unchanged to every worker and the group count is printed (stop if none when some expected); never remove a guard to clear a refusal, narrow the task or ask (commands.md, number 1131)
- **rule:** A copied folder is not a sandbox: Bash can reach other files and the network. A doer that starts another launcher spends outside its cap, so approve and cap it separately (commands.md, number 1131)
- **rule:** Timeout, normal interruption (Ctrl+C) or launcher exit stops each worker's process tree; changed files stay changed. After a forced kill on Linux or macOS check for leftover processes (commands.md, number 1131)
- **rule:** --skills on loads each folder's .claude/skills/ and hides nothing (built-ins stay listed); default off, with no skills or slash commands. --skill FOLDER (repeatable, preferred) copies the skill into every folder, turns skills on, switches off every other listed skill in that folder's .claude/settings.json (user settings unchanged) and tells the agent to start named skills without asking; other approval rules hold (commands.md, number 1129)
- **rule:** With --skill, one discovery process per folder lists skills and is stopped at initialisation; it runs before the probe, 120 s limit, outside the printed ceiling. With skills on, working folders cannot nest or overlap a skill source (commands.md, number 1129)
- **rule:** Receipts: skilled launch excludes detected ancestor memory files (not instructions in the job); refusals checked in stream order, result-only replies look up the matching run, and without tool results a count may be inferred from turns (inspect the basis); each finished worker writes result.json and stderr.txt; --out rows hold status, turns, report, cost, models, tool calls, refusals; a refused call fails the worker unless a successful final call recovers (check `refused` even when ok); "ok": true does not prove correctness, so check diff, new files and tests (commands.md, number 1131)
- **rule:** No full receipt for: skill discovery (none), doer probe (cost to stderr only), timed-out doer (unknown cost, no new result.json, ignore older one), work never started (no row) (commands.md, number 1131)
- **procedure:** Wide wave: `--prompt-file WORK/task.md --dirs a b c --model sonnet --tools Read,Edit,Write --budget-usd 0.60 --jobs 2 --key-file KEY.txt --per-key 1 --control WORK/wave.json --out WORK/wave.jsonl`, control file `{"jobs":2,"per_key":1,"stagger":2,"pause":false}`; prove one folder first (commands.md, number 1127)
- **rule:** --key-file NAME reads a folder's key from its first line (a folder without it is its own key, no warning); --per-key limits workers sharing a key and needs --key-file (commands.md, number 1131)
- **rule:** --control JSON is read about once a second and overrides flags; jobs 1–16, per_key ≥1, stagger 0–3,600 s, pause stops new starts while running workers finish (false resumes); good change prints a `control` line and never stops a running worker; missing file or bad value warns (each distinct warning once) and keeps last good values (commands.md, number 1131)
- **procedure:** Before a wide wave: run calibrate.py and check battery_saver and on_mains; write task.md and work folders with project name on line 1 of project.key; agree folders, tools, width, total cap (--budget-usd × (folders+1)). Check one folder: `--dirs work/a --model haiku --tools Read,Grep --budget-usd 0.50 --jobs 1 --timeout 600 --out live.jsonl` ($1 cap incl. probe); confirm `load check passed`, `1/1 finished cleanly`, exit 0, `guards` line; read work/a/result.json (wide-waves.md, number 1131)
- **procedure:** Bounded wave: UTF-8 control.json `{"jobs":2,"per_key":1,"stagger":5,"pause":false}`, then `--dirs work/b work/c work/d --budget-usd 0.50 --jobs 2 --key-file project.key --per-key 1 --control control.json --confirm-count 3 --timeout 600 --out live.jsonl` ($2 cap). Resize by editing the file; stop starts with pause true; rerun only folders lacking "ok": true in live.jsonl (launcher does not skip finished ones) (wide-waves.md, number 1131)
- **rule:** Use one launch per wave (each pays a probe); keep jobs ≤16; compare completions per minute, not CPU, and narrow if they stall or fall; get approval for every launch and rerun and before exceeding any limit (wide-waves.md, number 1131)
- **rule:** Merge: run only relevant tests in each worker, full suite after each merged batch; apply overlapping fixes one at a time; update shared derived lines once, at merge (wide-waves.md, number 1131)
- **rule:** A bare agent cannot ask, so a doer prompt names files not to touch and when to report BLOCKED instead of guessing (needed file missing, task clashes with no-touch, cannot check success); report shape: status (done/partial/BLOCKED), files changed, each check with last output line, each decision and why, what is left; then verify its claims (full-guide.md, number 1128)
- **rule:** Where applicable tell doers: write the report as you go, time-limit long commands, use forward slashes on Windows, run only tests covering the change (full-guide.md, number 1128)
- **rule:** Isolate: copy the job to a fresh folder away from valued repos; no nested or overlapping job folders; check the copy's .claude/settings.json and CLAUDE.md (both can load); parent memory files are left out; use a fresh copy when changing skills (old files and off switches persist) (skilled-agents.md, number 1129)
- **rule:** Minimal tools (Skill is added by launcher): Reader Read,Glob,Grep; Reporter +Write; Inspector Bash,Read,Glob,Grep; Fixer Bash,Read,Edit,Glob,Grep; Builder Bash,Read,Write,Edit,Glob,Grep (skilled-agents.md, number 1129)
- **rule:** Free: --help, reading skills, preparing files, checking results. Explicit approval for model, job count, ceiling, data sent; separate approval to push, post, delete or touch outside the copy; write approved actions into the task and tell the agent to stop and report if it needs more (skilled-agents.md, number 1129)
- **procedure:** Trial skilled job: check `--help`; task.md "/debugging {NAME} fails its tests. Find the cause, fix it and prove it. Stay in this folder. Stop and report if you need approval."; after approval `--prompt-file <jobs>/task.md --dirs <jobs>/trial --model sonnet --effort medium --tools Bash,Read,Edit,Glob,Grep --skill <skills>/debugging --budget-usd 1 --jobs 1 --out <jobs>/trial.jsonl` (up to $2: probe and worker, not discovery) (skilled-agents.md, number 1129)
- **procedure:** Check skill use: look for `skills kept` and `load check passed` (prove setup only); confirm exit 0 and "ok": true; take session_id from result.json and open the transcript under `projects` in the Claude config folder; find core skill instructions and a Skill call per helper; review diff and rerun tests. Broaden only after all five, listing folders and approving the new ceiling (skilled-agents.md, number 1129)
- **rule:** Skilled failures: exit 2 bad args, missing SKILL.md, overlap; 4 unreadable prompt; 5 missing/nested job, unconfirmed count, missing CLI, unlisted skill (match folder name to listed name); 10 worker failed, timed out or ended on refusal; 11 usage limit; 12 probe failed or load over 15,000. Extra skills or excess load: switch to --skill with a fresh copy (skilled-agents.md, number 1129)
