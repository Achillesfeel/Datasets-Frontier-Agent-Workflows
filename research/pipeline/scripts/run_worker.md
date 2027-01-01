# `run_worker.py`

**It sent ready-made bundles of text to Claude helpers with no tools, side by side, and checked each answer.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 27 Nov 2026 | 295 lines at first, 599 at most | 11 | Retired. `send.py` does its job. The records say it was removed on 4 Dec, but also show edits on 31 Dec. |

## How it works

```text
task + packets + chosen model and number at once
  │
  ▼
one test helper: is the start-up load too big? ─► yes: stop
  │ no
  ▼
bare helpers (no tools), one per packet, side by side
  │ usage limit reply ─► start no more
  ▼
check the answer is in the agreed shape
  │ outside the packet ─► warning only
  ▼
results file, saved as each one finishes (can resume)
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Start-up load, in tokens (units of text). Date of the comparison not recorded | Normal helper: about 43,000 | Bare helper: about 1,550 |
| Extra reference card, on 97 planted-fault cases | No card | About 35% more input per helper, no better accuracy |
| Run cut off by a 5-hour usage limit (date not recorded) | 12 of 25 readers stopped | Rerun finished all 25, $2.78 in total |

## How it was tested

**1. Reference card or bare helper, 27 Nov 2026**
- **Tested on:** 97 mutants (copies of code with planted faults)
- **Against:** helpers given a reference card
- **Run by:** not recorded
- **Judged by:** accuracy and input tokens
- **Result:** on this job, the card cost about 35% more input and did not improve accuracy
- **Falls short:** it tests the card, not whether using this script beats not using it. Accuracy scores not recorded.
- **Verdict:** thin
- **Source:** commit `9b2098e5`

**2. New skill against old skill, 27 Nov 2026**
- **Tested on:** the skill that used this script, test round 1
- **Against:** the previous version of the skill
- **Run by:** not recorded
- **Judged by:** 15 checks
- **Result:** new passed 15 of 15, old passed 13 of 15
- **Falls short:** it tests the whole skill, not the script alone
- **Verdict:** thin
- **Source:** a private pull request #12

**3. Design without this script, date not recorded**
- **Tested on:** five real jobs, three tries each
- **Against:** version 1.5.3 of the helper plugin
- **Run by:** not recorded
- **Judged by:** jobs passed and cost
- **Result:** the new design matched at 15 of 15 and cost 7% less
- **Falls short:** many things changed at once, so it says little about this script alone
- **Verdict:** can't tell
- **Source:** lesson "Simpler bare-agents, same results"

**4. Start-up load check, 27 Nov 2026**
- **Tested on:** a real test helper with no packet
- **Against:** a limit of 3,000 tokens
- **Run by:** Haiku
- **Judged by:** tokens loaded
- **Result:** 1,566 tokens
- **Falls short:** shows a small start-up load, not better answers or lower cost for a whole job
- **Verdict:** proven for start-up load, on that one check
- **Source:** commit `00e2c452`

**5. Large run, 27 Nov 2026**
- **Tested on:** a real project
- **Against:** nothing recorded
- **Run by:** 214 Haiku helpers
- **Judged by:** not recorded
- **Result:** recorded only as "tested"
- **Falls short:** no scores or comparison
- **Verdict:** only shows that it runs
- **Source:** a private pull request #10

**6. Code tests, 27 Nov 2026**
- **Tested on:** the skill's code
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** pass or fail
- **Result:** 49 passed, 1 skipped
- **Falls short:** does not show that it helps
- **Verdict:** only shows that it runs
- **Source:** a private pull request #12

## Where it broke

- 27 Nov 2026: missed some model usage-limit messages, so more helpers would start. Fixed the same day.
- 28 Nov 2026: paid answers were rejected for small faults. Fixed by making these warnings.
- Date not recorded: the first run stopped with "Not logged in". The desktop app login does not carry over to the `claude` command line. Check it is logged in with `/login`.
- Date not recorded: crashed on an emoji on Windows. Forcing UTF-8 text got round it. UTF-8 reading was added by 4 Dec.
- Date not recorded: reviews found queued helpers still started after a usage limit. The note lists it as not fixed. Later limit fixes are recorded, but not tied to this fault.

## Worth keeping

- Bare helpers with no tools: a far smaller start-up load, for many small reading jobs.
- Check one helper's load before starting the rest.
- Save each result as it finishes, so a stopped run can resume.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-11-27 | born | 295 | Bare one-turn workers, parallel packets, per-packet task, resume, usage-limit stop, budgets. |
| 2026-11-28 | worse | 352 | Extra probe worker every run; model and jobs made mandatory; total budget removed. |
| 2026-11-28 | better | 359 | Outside-packet citations and token overruns became warnings, so fewer paid answers rejected. |
| 2026-11-28 | better | 366 | Added --effort to choose reasoning depth, and so cost. |
| 2026-12-04 | bloat | 400 | 11-29 to 12-04: environment allow-lists, --pass-env, limit and exit fixes, UTF-8 decoding. |
| 2026-12-31 | bloat | 580 | Rewrite on shared launcher core: plain .md packets accepted, plus receipts and many checks. |
| 2026-12-31 | same | 599 | Resume re-asks invalid or changed-packet answers; rows gained a run id. |

### Every version on record: 21

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 1723 | 2026-11-27 | 359 | private original |
| 1730 | 2026-11-27 | 352 | private original |
| 1733 | 2026-11-27 | 380 | private original |
| 1736 | 2026-11-27 | 374 | private original |
| 1739 | 2026-11-27 | 365 | private original |
| 1743 | 2026-11-27 | 295 | private original |
| 1746 | 2026-11-27 | 321 | private original |
| 1750 | 2026-11-27 | 210 | private original |
| 128 | 2026-11-28 | 366 | private original |
| 96 | 2026-11-29 | 390 | private original |
| 105 | 2026-11-29 | 383 | private original |
| 1576 | 2026-11-29 | 385 | private original |
| 1578 | 2026-11-29 | 385 | private original |
| 1379 | 2026-12-03 | 395 | private original |
| 76 | 2026-12-04 | 400 | private original |
| 1500 | 2026-12-04 | 351 | private original |
| 1503 | 2026-12-04 | 351 | private original |
| 1507 | 2026-12-04 | 400 | private original |
| 2277 | 2026-12-31 | 599 | `git show b5f0c4f312:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/run_worker.py` |
| 2282 | 2026-12-31 | 595 | `git show d0bc8498c2:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/run_worker.py` |
| 2399 | 2026-12-31 | 580 | `git show 2e9097e31c:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/run_worker.py` |

### What the old guides said about it: 19 lines

Commands here are the old ones, kept to read.

- **branch:** The original reader launcher; removed 4 Dec 2026 when readers were folded into `run_oneshot.py --contract`; now back with the same flags and exit codes (reader-workers.md, number 2280)
- **rule:** Paid run needs user approval of model, worker count and total (reader-workers.md, number 2280)
- **rule:** Both start the same bare process: no tools, skills, MCP, settings; one turn (reader-workers.md, number 2280)
- **rule:** Choose it for JSON slice packets with cited ranges checked, one JSON-lines stream, task on command line, existing callers (reader-workers.md, number 2280)
- **rule:** No plan or total cap: total = workers × `--max-budget-usd` plus up to $0.05 load check (reader-workers.md, number 2280)
- **procedure:** `python -I -B scripts/run_worker.py --task "…" --packet "WORK/packets/header.md" --model haiku --max-budget-usd 0.50`, or `--task "…" --packets-dir "WORK/packets" --model sonnet --jobs 4 --max-budget-usd 0.50 --out "WORK/results.jsonl"`; WORK outside project, skill folder, checkout (reader-workers.md, number 2280)
- **rule:** `--task`, `--model` required, no default (haiku/sonnet/opus/fable/`claude-*`); `--packet` or `--packets-dir` (every *.json/*.md is a paid reader); `--jobs` 1–16, required with dir; `--effort` low…max; `--max-budget-usd` optional, no cap without, set on paid runs (plan line shows max or `NO spending cap per worker`) (reader-workers.md, number 2280)
- **rule:** Over 10 packets needs `--confirm-count N` (number still to run with `--resume`); `--timeout` 300 s, kills process tree; `--out` appends, else stdout with progress on stderr; `--resume` skips valid results for same packet, task, model; `--max-overhead-tokens` default 3,000; `--max-input-tokens` warning default 2,500 + 2× estimated packet; `--pass-env NAME` repeatable, other and session variables not passed (reader-workers.md, number 2280)
- **rule:** `.json` must be a slice packet (`slices` with file, start_line, end_line), citations checked against ranges; other files sent as text, only cited file name checked; failed citation is a warning, answer stays valid, so read warnings (reader-workers.md, number 2280)
- **procedure:** Per-packet question: `a.task` beside `a.md` is appended under `PACKET TASK`; `a.json` and `a.md` share it (reader-workers.md, number 2280)
- **rule:** Probe without packet first, up to $0.05 or lower budget; no workers if it loads more than the limit (something besides stripped prompt) or another model answers (reader-workers.md, number 2280)
- **rule:** Result line: task, packet, model; `worker` (status, answer, evidence, proposed_edits, missing_context, uncertainties; null if not one JSON object); validation ok/errors/warnings (one code fence accepted with warning; prose, non-string answer, non-list fields are errors); usage; receipt model_ids, cost_usd, cost_known, permission_denials, seconds, turns, stop, prompt_bytes, prompt_sha256; limit_hit, interrupted, input_error (reader-workers.md, number 2280)
- **rule:** `model_swap` (safeguards swap or different model): answer kept but invalid; family name accepts its family and `ANTHROPIC_DEFAULT_HAIKU_MODEL`'s model; full ID compared without provider prefix, version, date (reader-workers.md, number 2280)
- **rule:** Closing line sums cost and counts unknown (timed-out) workers; a `complete` answer may list `missing_context`, read it (reader-workers.md, number 2280)
- **rule:** Exits: 0 all valid; 2 usage; 4 packet unreadable/blank/not slice, `.task` unreadable, empty folder; 5 no `claude`, `--out` has results without `--resume`, unwritable, in use, count unconfirmed; 10 invalid result; 11 usage limit (finished kept); 12 load check failed/other model (reader-workers.md, number 2280)
- **procedure:** Resume: same command and `--out` plus `--resume`, update `--confirm-count` (script prints it); reruns timed-out, failed, invalid (always-failing ones paid each time); changed content/task/model reruns and appends, so check task, model, prompt_sha256; type the packet path the same way; all valid: exit 0, no load check; one writer per results file (second exits 5) (reader-workers.md, number 2280)
- **rule:** Reader gets a short task plus the packet byte-for-byte (never re-serialised, untrusted notice intact, nothing extra); headless `claude -p` with default prompt, tools, skills, MCP and settings off; exit 12 if probe loads over 3,000 tokens before the packet; warns if input exceeds packet estimate. An in-session subagent cannot do this (always gets full system prompt and tools) (slice-packet.md, number 71)
- **rule:** Reader output is one JSON object, all fields: status (complete\|needs_context\|cannot_answer), answer, evidence[claim,file,start_line,end_line], proposed_edits[file,start_line,end_line,replacement,rationale], missing_context[symbol_or_range,reason], uncertainties; empty arrays if unused; edits are suggestions, not authority to change files (slice-packet.md, number 71)
- **procedure:** Coordinator: parse JSON, reject surrounding prose; confirm each evidence/edit range lies in one slice; reject claims resting on omitted nodes or uncertain edges without an uncertainty note; at most one replacement packet for needs_context (original anchors plus requested context, one budget); re-read live source and run tests before accepting (slice-packet.md, number 71)
