# `workflow.py`

**Paid AI workers draft a change to text files, check it, and never apply it.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 22 Dec 2026 | 759 lines at first, up to 2409 (summary table says 2046) | 12 on the summary; 30 saved copies listed | `loop.py` with `--root` and `--check` does its job today |

## How it works

```text
Vague request ─► brief (AI drafts) ─► a person corrects it
                                          │
                       check (AI drafts one) ─► a person reads it
                                          │
Job file ─► plan (free) ─► run --execute, with a spend cap
                                          │
           Pick a recipe: quick, review, contest,
           adversarial, gated and others
                                          │
           gated: run the check first (free)
           then cheap model ─► stronger ─► strongest
                                          │
           selected.patch (not applied), or a stop
```

## The numbers

"Right" means judged correct. The 48-run tests are 24 repair jobs, each run twice, with a pretend (simulated) user.

| What | Before or without | After or with |
|---|---|---|
| Corrected brief, Opus check, model ladder | One-shot: 40 and 42 of 48 right | 47 of 48 right, 1 stopped, 0 wrong patches |
| Same, Sonnet drafts the check | Opus drafts: 47 of 48 | 45 of 48 |
| Full precise request, ladder | Sonnet check: 46 of 48 | Opus check: 45 of 48 |
| Precise request, Haiku drafts the check | Sonnet check: 46 of 48 | 27 of 48, 20 stopped |
| Draft brief used without reading it | Corrected brief: 47 of 48 | 14 of 48, 30 wrong patches |
| Precise requests that needed a fix | Sonnet or Opus one-shot: 36 of 36 | Check plus ladder: 34 of 36, 2 stopped |
| Precise requests needing no change, 6 runs | Left alone: Sonnet 2, Opus 4 | Left alone: 6 |
| Which model made the patch (corrected brief, Opus check) | 35 runs ended in a patch | 32 of the 35 came from Haiku, the cheapest |
| Cost, corrected brief route | not recorded | About US$0.12 a job |
| Cost, ladder alone when a check already exists | not recorded | About US$0.01 a job |
| Quick recipe, 36 attempts: right / wrong / stopped | nothing | 20 / 14 / 2, US$0.57 total |
| Review recipe, same jobs | Quick: 20 / 14 / 2 | 22 / 11 / 3, US$3.13 |
| Contest recipe, same jobs | Quick: 20 / 14 / 2 | 20 / 11 / 5, US$5.04 |
| Adversarial recipe, same jobs | Quick: 20 / 14 / 2 | 18 / 2 / 16, US$5.57 |
| Adversarial: right among answers it gave | 18 of 36 attempts right | 18 of 20 delivered right |
| Penalty points, wrong and stop count 1 each (lower is better) | Quick: 16 | Review: 14 |
| Penalty points, wrong counts double a stop | Review: 25 | Adversarial: 20 |
| Removing a 12-line limit the brief never gave | 1 quick and 1 contest result marked wrong | Both marked right |
| Form of saved one-function check drafts | not recorded | 100 of 100 met the rule |

## How it was tested

**1. Brief, check and ladder, date not recorded**
- **Tested on:** 24 repair jobs, each twice.
- **Against:** one-shot answers from a corrected brief.
- **Run by:** Haiku, Sonnet and Opus.
- **Judged by:** right, stopped and wrong patches.
- **Result:** 47 of 48, against 40 and 42. A corrected brief and an Opus check were used.
- **Falls short:** the user was pretend. Drafted checks were not read.
- **Verdict:** thin.
- **Source:** `benchmarks/README.md` lines 53–64; `CHANGELOG.md` line 146.

**2. Precise requests, date not recorded**
- **Tested on:** 18 jobs, each twice. 3 of them needed no change.
- **Against:** Sonnet and Opus one-shots.
- **Run by:** Sonnet, Opus and the ladder.
- **Judged by:** jobs fixed, and good files left alone.
- **Result:** no gain where a fix was needed (34 against 36 of 36). Better where nothing should change (6 of 6).
- **Falls short:** only 6 no-change runs.
- **Verdict:** thin.
- **Source:** `benchmarks/README.md` line 71.

**3. Who drafts the check or brief, date not recorded**
- **Tested on:** the 24 repair jobs, each twice.
- **Against:** stronger drafters and a corrected brief.
- **Run by:** Haiku, Sonnet and Opus.
- **Judged by:** right, stopped and wrong patches.
- **Result:** Haiku checks caused many stops. An unread draft brief gave 30 wrong patches.
- **Falls short:** the unread-brief check was drafted from the same wrong brief. The user was pretend.
- **Verdict:** thin.
- **Source:** `benchmarks/README.md` lines 54–60.

**4. Four recipes side by side, date not recorded**
- **Tested on:** 6 jobs, 2 wordings, 3 repeats.
- **Against:** each other.
- **Run by:** not recorded.
- **Judged by:** right, wrong, stopped and cost, on the original grading.
- **Result:** quick was cheapest per right answer. Adversarial gave fewest wrong but stopped most.
- **Falls short:** only 6 jobs. The best choice depends on how a stop is scored.
- **Verdict:** can't tell which recipe is best overall.
- **Source:** `docs/evidence.md` lines 49–58.

**5. Code tests and check screening, 23 Dec 2026 and undated**
- **Tested on:** the code's test suite and saved check drafts.
- **Against:** nothing.
- **Run by:** a script, no model (saved drafts came from earlier model runs).
- **Judged by:** pass or fail, and draft form.
- **Result:** 481 passed and 7 skipped across the package. 100 of 100 drafts had the right form.
- **Falls short:** does not show the patches or checks are right.
- **Verdict:** only shows that it runs.
- **Source:** commit `fb0dd9ba`; `CHANGELOG.md` line 237.

## Where it broke

- 23 Dec 2026: a review found 60 faults across the package, not all in this script. Fixed (`fb0dd9ba`).
- Version 2.7.0, about this script's checks: a crash could count as a pass. Fixed (pull request #5).
- Version 2.7.0: timed-out checks needed their whole process tree stopped. Fixed (pull request #5).
- 28 Dec 2026: starting a launcher could still open a console window. Left unfixed then (`66f0a952`).
- 31 Dec 2026: packaged release 2.8.10 lacks the reuse guard that 2.8.11 has. Fix to that package not recorded.
- Date not recorded: Prefetch's guide leaves out the `prefetch` setting this script needs. Fix not recorded.

## Worth keeping

- A person corrects the brief before any patch is made.
- Run the check first, then start with the cheapest model. Draft checks with Sonnet or Opus.
- Reach for it when some files may need no change. For a clear fix, a one-shot did as well in testing.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-22 | born | 759 | Plan and run; quick, review, contest, adversarial recipes; parallel workers, spend cap |
| 2026-12-22 | bloat | 777 | Stricter receipt parsing and charge attribution; no speed or output gain |
| 2026-12-23 | better | 1646 | Model ladder, reuse, brief and check drafting, baseline skips; size more than doubled |
| 2026-12-23 | bloat | 1894 | 2.7.0-2.7.1: signal, spelling, timeout, stub and witness guards |
| 2026-12-23 | bloat | 1973 | 2.7.2: mostly edge cases and report hardening; longer closing code fences now accepted |
| 2026-12-24 | better | 2033 | Two-call build-review and read-write pairs; prefetched context handed to workers |
| 2026-12-25 | same | 2037 | Stricter quote citations; guidance now lets safe, requested patches apply without asking |
| 2026-12-30 | bloat | 2046 | Reuse requires a completed adoption record |
| 2026-12-31 | same | 2037 | Packaged release 2.8.10 lacks the adoption guard, unlike 2.8.11 |

### Every version on record: 30

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 1096 | 2026-12-22 | 777 | `git show 49ab4d8ec4:skills/datasets-frontier-bare-agents/scripts/workflow.py` |
| 1149 | 2026-12-22 | 759 | `git show 82c1cc83f7:skills/datasets-frontier-bare-agents/scripts/workflow.py` |
| 835 | 2026-12-23 | 1973 | `git show e7a6239dd1:skills/datasets-frontier-bare-agents/scripts/workflow.py` |
| 889 | 2026-12-23 | 1894 | `git show 15f4a7ac9e:skills/datasets-frontier-bare-agents/scripts/workflow.py` |
| 1017 | 2026-12-23 | 1810 | `git show dc481c484f:skills/datasets-frontier-bare-agents/scripts/workflow.py` |
| 1070 | 2026-12-23 | 1646 | `git show caa6c2ba8f:skills/datasets-frontier-bare-agents/scripts/workflow.py` |
| 1077 | 2026-12-23 | 1587 | `git show 7635fabd50:skills/datasets-frontier-bare-agents/scripts/workflow.py` |
| 712 | 2026-12-24 | 2037 | `git show 1b533f3695:skills/datasets-frontier-bare-agents/scripts/workflow.py` |
| 743 | 2026-12-24 | 2033 | `git show 318f7020be:skills/datasets-frontier-bare-agents/scripts/workflow.py` |
| 664 | 2026-12-25 | 2037 | `git show ea562de877:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/workflow.py` |
| 315 | 2026-12-28 | 2409 | private original |
| 332 | 2026-12-28 | 2404 | private original |
| 338 | 2026-12-28 | 2377 | private original |
| 364 | 2026-12-28 | 2366 | private original |
| 373 | 2026-12-28 | 2342 | private original |
| 382 | 2026-12-28 | 2319 | private original |
| 389 | 2026-12-28 | 2293 | private original |
| 407 | 2026-12-28 | 2289 | private original |
| 417 | 2026-12-28 | 2250 | private original |
| 452 | 2026-12-28 | 2151 | private original |
| 475 | 2026-12-28 | 2147 | private original |
| 485 | 2026-12-28 | 2138 | private original |
| 534 | 2026-12-28 | 2083 | private original |
| 568 | 2026-12-28 | 2079 | private original |
| 590 | 2026-12-28 | 2054 | private original |
| 601 | 2026-12-28 | 2062 | private original |
| 624 | 2026-12-28 | 2051 | private original |
| 2782 | 2026-12-31 | 2046 | `git show a6b5de6b4b:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/workflow.py` |
| 2819 | 2026-12-31 | 2037 | `git show 84c41325d4:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/workflow.py` |
| 4452 | 2026-12-31 | 2046 | private original |

### What the old guides said about it: 88 lines

Commands here are the old ones, kept to read.

- **procedure:** Put absolute path of job_packet.py in job `prefetch`, packet in `context` (relative paths resolve from job file folder); set `editable` (omitted = every path in `files`; context adds none); run `workflow.py plan` before paid execution; check candidate with trusted tests, look at refusals and incomplete replies, compare proposal to real files before applying; return outcome, diff, evidence; keep index while needed; record lane and worker status separately (architecture.md, number 2442)
- **rule:** Conductor keeps goal, amendments, decisions; reviewer gets baseline and result, forwards original with own judgement; preserve minority findings; failed workers stay visible; allocate files per experiment, keep current and best verified state, save untracked work separately; stop on success, limit, authority question or no progress; cleanup needs own evidence and permission (architecture.md, number 2442)
- **number:** 6 jobs, 2 wordings, 3 repeats (correct/wrong/stopped/US$): quick 20/14/2/0.57; review 22/11/3/3.13; contest 20/11/5/5.04; adversarial 18/2/16/5.57; removing a 12-line limit absent from brief turned one quick and one contest wrong to correct (evidence.md, number 2443)
- **rule:** Wrong = stop = 1 point: review 14, quick 16; wrong twice a stop: adversarial 20, review 25; quick cheapest per correct; specific to this study (evidence.md, number 2443)
- **procedure:** From Agent Workflows root (Python 3.10+): `python -I -B .../examples/prepare.py notice\|paging ../job-dir` then `python -I -B .../scripts/workflow.py plan ../job-dir/JOB.json`; creates JOB.json, src/, check.py; fresh name per copy; planning is free and writes nothing; prepare again after moving job or machine (local paths) (README.md, number 2373)
- **procedure:** After approval of files, model and total (replan after changes): `workflow.py run JOB.json --execute --cap-usd APPROVED_USD`; cap below plan ceiling_usd exits 3 before any paid call; results in result/ (SUMMARY.md, builds/ logs, selected.patch); originals stay in src/; no apply command (README.md, number 2373)
- **procedure:** A job runs once (result/ must not exist); to keep finished stages set output in JOB.json to a new folder and add --reuse <earlier result/> to plan and run; unchanged stages are not paid again (README.md, number 2373)
- **rule:** Verify check and recovery path before applying a patch; get specific permission for deletion or changes to client or private data; sending or posting a notice needs separate approval (README.md, number 2373)
- **procedure:** Build `JOB.json` from the examples; `workflow.py plan "WORK/JOB.json"`; execute with `run` plus `--execute` and `--cap-usd` ≥ planned `ceiling_usd`; after a stop set a fresh `output` and add `--reuse PRIOR_OUTPUT` to `plan` and `run` (finished stages with unchanged inputs are not re-paid) (commands.md, number 2376)
- **rule:** A workflow gets independent proposals on a Prefetch snapshot and checks them before selection; a chain passes files through four tiers of one-shots with a script check between tiers; neither applies a proposal by itself (full-guide.md, number 2377)
- **procedure:** One small fix built and judged: `build-review` on a `--for slice` packet, Sonnet builds, Opus reviews; `--reuse` keeps a paid build (full-guide.md, number 2377)
- **number:** build-review: 26¢, 44 s; fix held on 20,000 unseen test cases; first check was wrong and stopped it (full-guide.md, number 2377)
- **rule:** Use for changes to a known set of text files that a local check can judge; for lookups read the files, for mechanical changes use a script; a stage is one step (read, write, review), chain steps are tiers. (workflows.md, number 2455)
- **rule:** quick: one writer, failed check stops (precise change, strong check). build-review: writer, then one independent reviewer if check passes; no reader or repair. read-write: reader then writer, check decides; no review or repair. review: reader briefs writer and reviewer, passing proposals reviewed. adversarial: review plus challenger with concrete input, runner verifies and resolves. contest: shared reading, 2–10 writers, check each, independent reviews, blind judge. gated: check originals free, one writer per model rung, first pass wins, no review. (workflows.md, number 2455)
- **rule:** A rejection, failed check or writer needing more exits 6 with `reason`: fetch what's missing, correct the request or use a longer recipe; a read-write reader saying no change with a passing check calls no writer. (workflows.md, number 2455)
- **rule:** Check is repeated on a fresh copy before emitting a patch; a passing unchanged proposal gives a summary, no patch. review/adversarial/contest allow one repair total, only if nothing qualifies, from a rejection or failed check, restarting from originals (missing evidence alone pays for none). Reviewers see the reader's brief, never writer explanations; the judge sees unnamed patches, picks only existing options, and is skipped with one or identical eligible patches. (workflows.md, number 2455)
- **rule:** In review/adversarial the check runs free on untouched files (builds/reader/): pass → no writer, reader verdict reviewed (and challenged) as candidate `reader`, approval = `unchanged`, rejection uses the repair (a check alone cannot show the request is met); fail/timeout → overruled, writer runs with the finding; cannot start → exit 4 before paying a writer. SUMMARY.md says which; ceiling_usd covers all three; contest writers run regardless. (workflows.md, number 2455)
- **procedure:** Place beside source dir; keys e.g. `{"root":"src","files":["label.txt"],"editable":["label.txt"],"output":"result-01","request":"Replace Closed with Open and retain the final newline.","prefetch":"<path to Prefetch job_packet.py>","check":["python","-I","-B","-c","from pathlib import Path; raise SystemExit(Path('label.txt').read_text() != 'Open\\n')"],"recipe":"quick","model":"haiku","effort":"low","budget_usd":0.30,"jobs":1}` (src/label.txt holds `Closed` and newline). (workflows.md, number 2455)
- **rule:** workflow.py does not search for Prefetch: name job_packet.py (absolute or job-relative; trusted full clone or installed skill's scripts/; don't copy it alone). root, output, prefetch are job-relative or absolute; files/editable use forward slashes relative to root and must exist; writers only replace existing lines (create placeholder line for new file); editable defaults to files, keep references/tests out of it; output fresh and outside root, keep prior attempts. (workflows.md, number 2455)
- **rule:** Trusted argument list, no shell, run in each candidate copy; program on PATH or job-relative (python3 if needed); other args literal, relative paths resolve in the copy, external checkers absolute; exit 0 passes; check_timeout default 60 s. (workflows.md, number 2455)
- **rule:** Failed check sends the exit code to repair; share_check_output (default false in every recipe) sends last 2,000 log bytes, true only if safe. (workflows.md, number 2455)
- **rule:** Optional text file ≤300,000 bytes shown to every stage, from Prefetch packet.py --for slice (small) or --for job, so agents see callers, tests, docs, history; evidence only, add files that must change to editable. (workflows.md, number 2455)
- **rule:** jobs 1–16; a batch groups workers with same model, effort, budget, each batch starting one small paid load probe; default effort low. (workflows.md, number 2455)
- **rule:** User must trust job, checker, executables and Prefetch; a copy protects the target but is no sandbox; a checker importing proposed modules runs model-written code (use static checker or restricted disposable environment without private data, credentials or external access); checkers outside editable; treat all output as untrusted; no credentials, private files or publish/apply/deploy instructions in a job. (workflows.md, number 2455)
- **rule:** Use a brief when files, behaviour or boundaries are open or a wrong patch is costly; otherwise skip (quick with sonnet or opus often suffices). An unread brief is worse than none. (workflows.md, number 2455)
- **number:** Uncorrected briefs: 48 runs delivered 30 wrong patches, each passing its check. (workflows.md, number 2455)
- **number:** Best route (corrected brief, simulated user, study scripts): 47/48 runs right at about US$0.12 a job. (workflows.md, number 2455)
- **rule:** Best-route keys: recipe gated, ladder ["haiku","sonnet","opus"], check_model opus (Sonnet about half the cost per check; not Haiku), stop_if_baseline_passes and share_check_output true (both default false; the latter sends logs to a model). (workflows.md, number 2455)
- **number:** 24 jobs, simulated user, shipped commands: Opus drafting 23 correct, 0 wrong, 1 stopped; Sonnet 19 correct, 3 wrong, 1 stopped, 1 refused. (workflows.md, number 2455)
- **number:** Vague requests: Opus alone 22/48 right. Precise requests: Sonnet alone fixed all 36 repair runs (18 jobs twice); ladder helped on six no-change runs. Unread drafts 14/48 correct, 30 wrong; one typed line 25 correct; a paragraph 32. (workflows.md, number 2455)
- **procedure:** `python -I -B scripts/workflow.py brief JOB.json` plans a draft and probe free (no check needed); add `--execute --cap-usd APPROVED_USD` to pay; brief_model optionally replaces model. Correct BRIEF.draft.md in output with the user in their own words, settle every line ending in ?; no later command reads the draft (--reuse is plan/run only). Save confirmed text (≤4,000 bytes), set brief_file (job-relative), fresh output, add or draft a check, plan, run; the brief follows the request in every prompt. (workflows.md, number 2455)
- **rule:** Ticks, lettered answers or one example showed no clear gain over an unread draft, so get corrections in the user's words. (workflows.md, number 2455)
- **number:** Guess marks left in all 48 unread Sonnet drafts, all 24 Opus drafts, and 1 of 48 user-corrected briefs. (workflows.md, number 2455)
- **number:** 144 briefs rewritten by a chat from partial replies had no marks left, and 61 of those runs delivered a wrong answer. (workflows.md, number 2455)
- **rule:** Boolean, default false; true only if the user, told 30/48 uncorrected-brief runs gave wrong passing patches, asks anyway (data/model/spend approval does not cover it); plan and result.json then carry unconfirmed_brief_lines. (workflows.md, number 2455)
- **rule:** Function form when all files are .py: model writes only check(m), m mapping names without .py to loaded modules, workflow.py adds loader and call; otherwise, or with duplicate module names, whole script. Leave check_form unset; forcing "function" with non-.py or duplicates exits 2; "script" forces whole. CHECK.draft.py is one complete script run from the job files' folder; function form exits 0 only if check(m) returns, else prints one line, exits 1. (workflows.md, number 2455)
- **number:** In 48 test briefs the function form would certify a wrong result in 4 (Sonnet) and 6 (Opus), vs 12 and 9 for whole script. (workflows.md, number 2455)
- **procedure:** With brief_file set, `python -I -B scripts/workflow.py check JOB.json` plans free; `--execute --cap-usd APPROVED_USD` within approval; set check_model opus or sonnet (else falls back to model). Compare each CHECK.draft.py assert with the brief; if one disagrees or "compiles" is false, don't use it: settle from the user's words or ask, add to brief, redraft (paid, needs approved spend, say what was added). Then set check to ["python","-I","-B","/absolute/path/CHECK.draft.py"], fresh output, plan, run. (workflows.md, number 2455)
- **number:** With Haiku drafting the check, the ladder stopped 20 of 48 times (so do not use Haiku). (workflows.md, number 2455)
- **rule:** Draft is model-written code and a build copy is no sandbox; the command never runs it; compiles true means only it parses; false means unparseable or (function form, with warning) the reply is not just the function. (workflows.md, number 2455)
- **rule:** Exit 6 verdict `undecided`: a decision is missing, no script written; settle from user's words or ask, add to brief, redraft (paid, only within approval). (workflows.md, number 2455)
- **procedure:** `python -I -B scripts/workflow.py plan JOB.json` (no checker, builder, model or writes); review inputs, account, models, instructions, total with user, replan after any job edit; only after explicit approval of data, model, spend: `python -I -B scripts/workflow.py run JOB.json --execute --cap-usd APPROVED_USD`. Run from the skill folder (in checkout plugins/bare-agents/skills/datasets-frontier-bare-agents). (workflows.md, number 2455)
- **rule:** ceiling_usd counts every possible worker budget plus US$0.05 probe per launcher batch, including exclusive branches; run refuses a cap below plan; receipts checked before each batch; cap is a launch decision, billing depends on provider; missing costs reserve the budget; missing, malformed or unexpected receipts stop (inspect charges); repeated identical receipt counted once with duplicate reserved; unpriced valid receipt reserves its limit. (workflows.md, number 2455)
- **number:** Example plans one worker and one probe for US$0.35. (workflows.md, number 2455)
- **procedure:** Set a fresh output, then `plan JOB.json --reuse PRIOR_OUTPUT` and `run JOB.json --reuse PRIOR_OUTPUT --execute --cap-usd APPROVED_USD`; earlier approval covered only the earlier run: show new ceiling_usd beside earlier reported_usd and reserved_usd and get new approval. (workflows.md, number 2455)
- **rule:** A stage is reused only with identical file bytes, request, brief, context, recipe, model, effort, prompt text and earlier evidence (changes repay it and any later stage with different evidence); budget_usd, jobs, check and ladder length may change (only added rungs paid). Per batch: every worker needs ok receipt and (outside gated) usable reply, else whole batch repaid, as with malformed replies, invalid edits or evidence. A valid verdict, even a run-ending one like insufficient, is kept. Local checks always rerun; with share_check_output, logs with times/paths change the repair prompt and repay it. (workflows.md, number 2455)
- **rule:** Plan adds reuse: stages, pays_from (first repaid and why), full_ceiling_usd, ceiling_if_checks_repeat_usd; ceiling_usd/agents/probes omit only stages no check can affect plus the reader-unchanged writer; depends_on_checks stages are reused if inputs match but cap must cover them. (workflows.md, number 2455)
- **rule:** After reader `unchanged` the free check reruns: pass keeps review, no writer; same overrule outcome keeps the writer; that writer is outside ceiling_usd (reused, unneeded, or run stops on a new failure). An excluded stage that cannot be reused stops the run exit 4 before paying; resume from that new output. (workflows.md, number 2455)
- **rule:** result.json marks "reused": true, omits reused from calls; reported_usd, unknown, reserved_usd, tokens cover new calls; reuse records original costs (don't add to earlier total); reused <stage>/<batch>/ holds copied answers/ and reused.json; earlier folder only read; resumed runs can be resumed. (workflows.md, number 2455)
- **rule:** reused.json is "pending" before copy, "accepted" after; if stopped mid-copy a later reuse repays that batch; the source run still holds it, but batches the stopped run paid itself are only in its output: plan against each and resume from the one repeating less. (workflows.md, number 2455)
- **rule:** An alias like haiku counts as the same model even if the provider moved it; omit --reuse after a Bare Agents update or if alias identity is unconfirmed. (workflows.md, number 2455)
- **procedure:** On a failed check read its log before blaming the writer; if the check is wrong, fix it, fresh output, --reuse: the writer's reply is kept and only later stages paid. (workflows.md, number 2455)
- **procedure:** Optional `"writers":[{"instruction":"Prioritise the smallest change."},{"model":"sonnet","budget_usd":0.60,"instruction":"Work from the edge cases."}]` and `"stages":{"review":{"effort":"medium","instruction":"Check backwards compatibility."},"contest":{"model":"sonnet","budget_usd":0.60}}`. (workflows.md, number 2455)
- **rule:** Per-stage settings replace defaults; writer settings override write; instructions supplement the role, never the reply format; omitting writers gives two default prompts. Active roles only: read, write, review, challenge, adjudicate, repair, contest (the judge). `"stages":{"read":false}` drops a precise review job's reader and probe; build-review has write/review, read-write read/write; stronger reviewer e.g. `{"review":{"model":"opus","budget_usd":1.0}}`; repeated review/challenge inherits; model and effort names follow the launcher. (workflows.md, number 2455)
- **procedure:** recipe gated, ladder of 1–10 cheapest-first models or objects (model, effort, budget_usd, instruction); stages.write sets rung 1, stages.repair later rungs. Check originals free in builds/baseline/ (with stop_if_baseline_passes a pass exits 0 `already_passes`, no spend; cannot start → exit 4, no spend). Rung 1 writes, pass selects, no reviewer; on failure next rung gets request, originals, failed proposal, exit (plus 2,000 log bytes if shared) and writes a complete repair against originals. (workflows.md, number 2455)
- **rule:** Malformed reply, invalid edits, insufficient, failed check or timeout fails the rung; after the last, exit 6; launch, receipt or budget faults stop instead of climbing. ceiling_usd counts every rung and probe; result.json adds baseline_exit, passed_rung, ladder (outcome, failure, cost, reserve); SUMMARY.md shows the table and notes an originals pass. (workflows.md, number 2455)
- **rule:** Don't use without a trustworthy check, since a weak check accepts wrong work unreviewed; use review or adversarial. (workflows.md, number 2455)
- **procedure:** recipe adversarial or "adversarial": true on a contest; challenger sees request, original and proposed files (no writer explanation or verdict), returns status, input, expected, observed (a prediction; values may be native JSON), file, line, quote, reason; quote must be on that line in the proposed copy, whole line or ≥8 characters; clear needs expected=observed, challenge a mismatch; malformed/insufficient evidence blocks. Without a witness, an adjudicator traces each objection on the same input with a cited sustain or rebut; script checks citation, input, verdict (logic rests on the models). (workflows.md, number 2455)
- **rule:** Trusted argument list like check; replaces the paid adjudicator and checks every challenge, even clear; gets challenger JSON on stdin (UTF-8) in a fresh copy; derive the answer independently, validate input, handle errors. Exit codes reverse check: 0 mismatch reproduced (exclude candidate; contradicting a clear claim stops); 1 with last line `WITNESS: MATCH` clears (uncaught errors also exit 1, so without it the run stops); other stops. (workflows.md, number 2455)
- **rule:** Prefetch writes numbered input/packet.md, input/src/ and SHA-256 manifest, verified before use; its exclusions and limits apply before any paid step; files must fit 300,000 bytes including line numbers (else split); context kept as context.md. (workflows.md, number 2455)
- **rule:** One JSON object, bare or in one complete ``` fence (no label or json); outside prose or extra objects stop the run; original kept, fence removal recorded; job files and receipts need plain JSON. Writer: exactly status, edits, reason; fix must change content; edits have file, 1-based original line, text with indentation (newline adds a line, empty blanks); duplicate targets fail; unchanged and insufficient take no edits; reviewer uses unchanged to approve, fix to reject. (workflows.md, number 2455)
- **procedure:** Read plan.json, SUMMARY.md, result.json (attempts, verdict, costs, reservations, tokens; probes report input tokens only), <stage>/<batch>/answers/, builds/<name>/check.log (names w1, w2, retry, reader, rung1…; repairs get fresh recheck, rechallenge, readjudicate); review selected.patch against originals; there is no apply, send or publish command. (workflows.md, number 2455)
- **rule:** 0 success, 2 invalid config or missing authorisation, 3 over budget, 4 failed execution or invalid evidence, 6 unresolved, 11 usage limit, 12 failed load check; on a failed launch inspect launch.log before spending again. (workflows.md, number 2455)
- **procedure:** From plugins/bare-agents: `python -m pytest tests/test_workflow.py` (fixture-only, trusted Python stub via --launcher with one-shot flags and local JSON receipts); normal approved runs use sibling run_oneshot.py. (workflows.md, number 2455)
- **procedure:** Recipes: `quick` (precise change, strong check), `review` (reader plus independent review), `adversarial` (also seeks a breaking input), `contest` (several writers; add `"adversarial": true`); `stages`/`writers` vary models, effort, budgets, instructions (SKILL.md, number 1161)
- **procedure:** `run_oneshot.py --prompt-file steps.md --packet job/packet.md --model sonnet --budget-usd 0.70 --cap-usd 0.75 --plan`; `workflow.py plan JOB.json`; `workflow.py run JOB.json --execute --cap-usd APPROVED_USD` (all `python -I -B scripts/...`); only run_oneshot.py takes `--plan` (SKILL.md, number 1161)
- **procedure:** Start in the kit dir holding `Frontier-Prefetch/` and `Frontier-Bare-Agents/`, Python 3.10+; `python -I -B Frontier-Bare-Agents/skills/bare-agents/examples/prepare.py notice notice-job` (or `paging paging-job`), then `.../scripts/workflow.py plan <job>/JOB.json`; each makes fresh `JOB.json`, `src/`, `check.py`; `--prefetch PATH/TO/job_packet.py` if skills installed apart; re-prepare after moving (README.md, number 1162)
- **procedure:** Notice job: two writers, only `notice.txt` changes, checker compares three lines with brief and the opening question (reviewers judge wording, new promises). Paging job: archive skips first ten rows and drops last partial page; fix both functions; checker compiles and evaluates permitted arithmetic for five page sizes, never imports candidate (README.md, number 1162)
- **procedure:** Try checker: copy `src/` to sibling `trial/`, run `python -I -B ../check.py` inside (initial fails; changing the notice date must fail; 21 records at 10/page must give pages at rows 0, 10, 20) (README.md, number 1162)
- **number:** Default Haiku limit US$0.30/worker; ceilings: notice US$2.70, paging repair US$1.75 (incl. probes, conditional steps), challenged repair US$2.45, challenged contest US$3.70 (README.md, number 1162)
- **rule:** Approve files, model, total before launch; replan after changes; run `workflow.py run <job>/JOB.json --execute --cap-usd APPROVED_USD`; read `result/SUMMARY.md` and build logs; `result/selected.patch`, originals stay; separate permission to apply, send or post (README.md, number 1162)
- **rule:** Use for a change to known text files judged by a local check; for lookups read the files; for mechanical changes use a script (workflows.md, number 1164)
- **rule:** Recipes: quick (one writer, strong checker, failed build stops); review (reader briefs writer, passing proposals independently reviewed); adversarial (plus challenger with a concrete input, evidence checked, objections resolved); contest (shared reading, 2–10 writers, each built and reviewed, blind judge among distinct eligible; no judge call for sole or identical) (workflows.md, number 1164)
- **rule:** Finishes locally: repeats check on a fresh copy before emitting a patch; passing unchanged proposal gives summary only; review/adversarial/contest allow one repair total, only if none qualifies, from a concrete rejection or failed build, from originals with checks repeated; missing evidence alone triggers none; reviewers never see writer's explanation; judge sees unnamed patches (workflows.md, number 1164)
- **procedure:** JOB.json beside source dir: root, files, editable, output (fresh), request, prefetch (path to job_packet.py), check (argument list), recipe, model, effort, budget_usd, jobs. Example: src/label.txt "Closed\n", request replace with Open, check `["python","-I","-B","-c","from pathlib import Path; raise SystemExit(Path('label.txt').read_text() != 'Open\\n')"]`, quick, haiku, low, 0.30, jobs 1 (plans US$0.35) (workflows.md, number 1164)
- **rule:** Paths relative to job file; files/editable use forward slashes relative to root and must exist (placeholder for new draft); only listed lines edited; editable defaults to files, keep references and tests out of it; output outside root, new directory per attempt, keep prior and compare (workflows.md, number 1164)
- **rule:** check runs without shell in each candidate's copy; program on PATH or relative to job; other args literal, relative ones resolve in the copy (use absolute for external scripts); 0 passes; check_timeout 60 s; repair worker gets exit code, and last 2,000 log bytes only if share_check_output true and safe; jobs 1–16; batch = same model, effort, budget, one load probe each; effort defaults low (workflows.md, number 1164)
- **rule:** User must trust job, checker, executables, Prefetch script; a copy is no sandbox and a checker importing proposed modules runs model code, so use static checks or a restricted disposable environment without private data, credentials or external access; keep checkers outside editable paths; treat all output as untrusted; no credentials, private files or publish/apply/deploy instructions in a job (workflows.md, number 3565)
- **procedure:** `python -I -B workflow.py plan JOB.json` (validates; runs nothing, writes nothing); confirm inputs, account, models, instructions, total; after explicit approval `workflow.py run JOB.json --execute --cap-usd APPROVED_USD` (or scripts/workflow.py from skill folder) (workflows.md, number 1127)
- **rule:** ceiling_usd = every possible worker budget (incl. conditional branches, retries, model checks) + US$0.05 per launcher batch; recheck after editing job; run refuses a lower cap; receipts checked before next batch; missing cost reserves the budget; missing/failed receipt stops; billing depends on provider (workflows.md, number 1127)
- **rule:** Contest keys: writers[{instruction,model,budget_usd}] (omit for two default prompts) and stages per role among read, write, review, challenge, adjudicate, repair, contest (active only); stage settings replace defaults, writer settings override write; instructions supplement role, never reply format; repeated review/challenge inherits settings (workflows.md, number 1164)
- **rule:** Challenger (recipe adversarial, or "adversarial": true in contest) sees request, originals, proposal only; returns status, input, expected, observed (prediction), file, line, quote, reason; quote must be on that line of proposed copy; clear needs expected=observed, challenge needs mismatch; bad evidence blocks. Without witness, adjudicator gives cited sustain/rebut on same input; logic still rests on model judgement (workflows.md, number 1164)
- **rule:** witness_check (trusted argv) replaces the paid adjudicator and checks every challenge, even clear; challenger JSON on stdin in a fresh copy; derive answer independently, validate, handle errors. Exit 0 mismatch reproduced (exclude; contradictory clear stops run); 1, reserved solely, verified match (clear candidate); other inconclusive, stop (workflows.md, number 1164)
- **rule:** Prefetch writes input/packet.md, input/src/, SHA-256 manifest, verified before use; reply is one JSON object, bare or in one complete ``` fence unlabelled or json (removal recorded), outside prose/extra objects stop; job files and receipts need plain JSON (workflows.md, number 1164)
- **rule:** Writer reply exactly status, edits, reason; fix must change content; edit = file, one-based original line, text with indentation (newline adds line, empty blanks it); duplicate targets fail; unchanged/insufficient have no edits; reviewer unchanged=approve, fix=reject (workflows.md, number 1164)
- **procedure:** Inspect plan.json, SUMMARY.md, result.json; <stage>/<batch>/answers/; builds/<name>/check.log (w1, w2, retry; repair gets recheck, rechallenge, readjudicate); review selected.patch against originals (no apply/send/publish command; applying needs separate approval) (workflows.md, number 3565)
- **rule:** Exit 0 success, 2 bad config/authorisation, 3 over budget, 4 failed execution or invalid evidence, 6 unresolved, 11 usage limit, 12 load check; read launch.log before spending again (workflows.md, number 1164)
- **procedure:** Offline tests: `python -I -B test_workflow.py` (fixtures, trusted stub via --launcher); normal runs use sibling run_oneshot.py (workflows.md, number 1164)
