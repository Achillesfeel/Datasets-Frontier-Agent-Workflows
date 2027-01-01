# `run_chain.py`

**Runs teams of AI agents over many files, checks their quotes and edits by script, then applies the edits.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 5 Dec 2026 | 585 lines at first; 1,786 at most in the version list (the summary table says 1,338) | 17 in the summary table; the version list holds more copies | `loop.py` does its job today |

## How it works

```text
config + files + written rules
        │
        ▼
 readers ──► script checks each quote (bad ones dropped)
        │
        ▼
 writers ──► script checks each edit fits exactly once
        │
        ▼
 reviewers: accept, change or reject
        │
        ▼
 deciders ──► final edits + report
        │
        ▼
 apply ──► edits written into a target folder
```

## The numbers

The 5 Dec run below was made by the owner's earlier `chain.py`, which was then turned into `run_chain.py`.

| What | Before or without | After or with |
|---|---|---|
| Cost, 5 Dec, 54 agents, nine skill pages | US$52.50 allowed (a limit, not a rival method) | US$4.92 spent |
| Time, same run | not measured | about 6 minutes (another record says 7) |
| 30 Haiku readers, same run | not measured | US$0.19, 129 s |
| 15 Sonnet writers, same run | not measured | US$1.57, 80 s |
| 6 Opus reviewers, same run | not measured | US$1.21, 76 s |
| 3 Fable deciders, same run | not measured | US$1.95, 90 s |
| Quotes confirmed on their line, same run | 78 returned | 78 confirmed |
| Edits that fitted the files, same run | 60 kept | 52 fitted, 8 did not |
| Planted faults, 31 Dec, two short files | 4 faults and 1 decoy | 3 edits covered all 4; decoy left alone |
| Start-up load per tier, 31 Dec, before any task | not measured | 674 to 699 tokens |

## How it was tested

**1. Planted faults, 31 Dec 2026**
- **Tested on:** two short guide files with 4 planted faults and 1 decoy
- **Against:** the known faults
- **Run by:** a four-tier chain of agents; models not recorded
- **Judged by:** quotes confirmed, faults covered, decoy untouched
- **Result:** 4 of 4 quotes confirmed, 3 edits covered the 4 faults, decoy left alone
- **Falls short:** one run on small files. No comparison with one agent. The record calls it "the live loop", so it may have used `loop.py`.
- **Verdict:** thin
- **Source:** `benchmarks/trials/2026-12-31-loop/README.md:10`

**2. Clean sample, 31 Dec 2026**
- **Tested on:** a sample with no faults
- **Against:** nothing
- **Run by:** the chain; models not recorded
- **Judged by:** whether it stopped early
- **Result:** stopped after the writers; no reviewer or decider started
- **Falls short:** one run. The saving was not measured.
- **Verdict:** thin
- **Source:** `references/complete-loop.md:116`

**3. Nine skill pages, 5 Dec 2026 (the earlier `chain.py`)**
- **Tested on:** nine skill pages against nine rules, in three groups
- **Against:** nothing; the US$52.50 was only a spending limit
- **Run by:** Haiku, Sonnet, Opus and Fable agents
- **Judged by:** cost, time, quotes confirmed, edits that fitted
- **Result:** US$4.92, about 6 minutes, all 54 agents answered, 52 of 60 edits fitted
- **Falls short:** does not show the findings or edits were right. One run.
- **Verdict:** only shows that it runs
- **Source:** `references/chains.md:125–138`

**4. Code tests, 28 Dec 2026**
- **Tested on:** the chain's code, with fixed replies in place of live agents
- **Against:** expected behaviour
- **Run by:** a script, no model
- **Judged by:** pass or fail
- **Result:** 350 passed, 1 skipped for the platform, at commit `58e95e0`
- **Falls short:** does not show it helps on real work
- **Verdict:** only shows that it runs
- **Source:** a private record, 28 Dec 2026, line 49 (tests at commit `58e95e0`)

## Where it broke

- 5 Dec 2026: 8 of 60 edits no longer matched exactly once (in the `chain.py` run); a fix is not recorded.
- By 22 Dec 2026: a run with a failed agent still reported success; fixed (pull request #4).
- 22 Dec 2026: a failed quote check could stop the run; fixed, the quote is now dropped and counted (pull request #5).
- 23 Dec 2026: reviews still ran for groups with no edits; fixed.
- 27 Dec 2026: answers from a swapped model counted as done; fixed in the launchers it uses (pull request #18).
- 28 Dec 2026: the chain's confirm call opened a window if the lead had no console; fixed for that call, but launcher starts in `run_chain.py` were left as they were.
- 31 Dec 2026: a 1,224-line copy lacks resume, `--skip` and `--only`; no fix recorded for that copy.

## Worth keeping

- Script checks between tiers: each quote and edit is checked against the real file.
- Reach for it when many files must be checked against written rules; today, start with `loop.py`.
- Whether it beats one good agent has not been measured.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-05 | born | 585 | Readers, writers, reviewers and deciders, with script checks between tiers, then apply. |
| 2026-12-05 | better | 651 | Bridge imported once, so picks are confirmed without one process each. |
| 2026-12-21 | bloat | 704 | Unfinished-stage marker, success-only answers, required decisions and load-probe cost accounting. |
| 2026-12-22 | bloat | 863 | Fingerprints, receipts, progress records and stricter config and path checks. |
| 2026-12-23 | bloat | 1072 | Run lock, atomic writes and applied record; stops reviewing workflows with no edits. |
| 2026-12-23 | bloat | 1224 | Through 12-31: bridge failures no longer stop runs; mostly parser, write and safety hardening. |
| 2026-12-31 | better | 1338 | Added --skip and --only; resumed stages keep answers already paid for. |
| 2026-12-31 | worse | 1224 | Added -B launch, but this bare-agents version lacks resume, --skip and --only. |

### Every version on record: 54

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 7 | 2026-12-05 | 651 | private original |
| 20 | 2026-12-05 | 585 | private original |
| 1267 | 2026-12-08 | 651 | private original |
| 4295 | 2026-12-21 | 704 | private original |
| 4312 | 2026-12-21 | 690 | private original |
| 4316 | 2026-12-21 | 669 | private original |
| 1137 | 2026-12-22 | 863 | `git show 82c1cc83f7:skills/datasets-frontier-bare-agents/scripts/run_chain.py` |
| 1165 | 2026-12-22 | 863 | `git show be492a7bea:skills/bare-agents/scripts/run_chain.py` |
| 777 | 2026-12-23 | 1234 | `git show e7a6239dd1:skills/datasets-frontier-bare-agents/scripts/run_chain.py` |
| 855 | 2026-12-23 | 1117 | `git show 15f4a7ac9e:skills/datasets-frontier-bare-agents/scripts/run_chain.py` |
| 909 | 2026-12-23 | 1112 | `git show dc481c484f:skills/datasets-frontier-bare-agents/scripts/run_chain.py` |
| 1034 | 2026-12-23 | 1072 | `git show caa6c2ba8f:skills/datasets-frontier-bare-agents/scripts/run_chain.py` |
| 1073 | 2026-12-23 | 911 | `git show 7635fabd50:skills/datasets-frontier-bare-agents/scripts/run_chain.py` |
| 706 | 2026-12-24 | 1223 | `git show ea562de877:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/run_chain.py` |
| 269 | 2026-12-28 | 1786 | private original |
| 271 | 2026-12-28 | 1770 | private original |
| 274 | 2026-12-28 | 1754 | private original |
| 277 | 2026-12-28 | 1709 | private original |
| 280 | 2026-12-28 | 1694 | private original |
| 283 | 2026-12-28 | 1680 | private original |
| 286 | 2026-12-28 | 1673 | private original |
| 289 | 2026-12-28 | 1624 | private original |
| 305 | 2026-12-28 | 1608 | private original |
| 308 | 2026-12-28 | 1600 | private original |
| 343 | 2026-12-28 | 1577 | private original |
| 345 | 2026-12-28 | 1576 | private original |
| 348 | 2026-12-28 | 1576 | private original |
| 351 | 2026-12-28 | 1566 | private original |
| 355 | 2026-12-28 | 1548 | private original |
| 359 | 2026-12-28 | 1514 | private original |
| 362 | 2026-12-28 | 1489 | private original |
| 367 | 2026-12-28 | 1488 | private original |
| 368 | 2026-12-28 | 1484 | private original |
| 370 | 2026-12-28 | 1444 | private original |
| 375 | 2026-12-28 | 1429 | private original |
| 384 | 2026-12-28 | 1391 | private original |
| 443 | 2026-12-28 | 1340 | private original |
| 449 | 2026-12-28 | 1341 | private original |
| 467 | 2026-12-28 | 1331 | private original |
| 469 | 2026-12-28 | 1332 | private original |
| 472 | 2026-12-28 | 1328 | private original |
| 515 | 2026-12-28 | 1267 | private original |
| 523 | 2026-12-28 | 1263 | private original |
| 531 | 2026-12-28 | 1248 | private original |
| 552 | 2026-12-28 | 1244 | private original |
| 579 | 2026-12-28 | 1243 | private original |
| 593 | 2026-12-28 | 1242 | private original |
| 598 | 2026-12-28 | 1224 | private original |
| 2263 | 2026-12-31 | 1338 | `git show ba8a3dd2bc:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/run_chain.py` |
| 2275 | 2026-12-31 | 1336 | `git show b5f0c4f312:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/run_chain.py` |
| 2281 | 2026-12-31 | 1295 | `git show d0bc8498c2:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/run_chain.py` |
| 2382 | 2026-12-31 | 1278 | `git show 86eb2c54ef:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/run_chain.py` |
| 2738 | 2026-12-31 | 1224 | `git show e8c0439584:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/run_chain.py` |
| 2817 | 2026-12-31 | 1224 | `git show 84c41325d4:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/run_chain.py` |

### What the old guides said about it: 63 lines

Commands here are the old ones, kept to read.

- **number:** 10 cycles of the 54-agent four-tier chain, stand-in launcher, held lane: 540 answers, 10/10 exit 0, 300/300 picks confirmed, 1.0–1.1 s harness per cycle (README.md, number 2443)
- **number:** 2 guide files, 4 planted American spellings + 1 decoy: 6/6 agents (2 Haiku, 2 Sonnet, 1 Opus, 1 Fable), 39 s reported (rounded tiers add to 38), 4/4 picks confirmed, 3 edits covered 4 faults, decoy untouched, US$0.114768 (README.md, number 2443)
- **number:** Tiers: w1 haiku×2 $0.001566, 8 s; w2 sonnet×2 $0.019678, 7 s (3 edits fit, 0 thrown out); w3 opus $0.015332, 7 s (accept 3); w4 fable $0.078192, 16 s (3 edits fit, 18-line report); 4 probes (SUMMARY.md, number 2629)
- **number:** Same files without plants: stopped after writers, no reviewer or decider started; 4/4 answered, 0 picks, w1 $0.001206 7 s, w2 $0.014362 6 s, total $0.015568 (no-fault-run-SUMMARY.md, number 2441)
- **rule:** Decider saw only lines around each edit, not whole files, so other faults could be missed; there was no second review; uniqueness of adjacent `before` lines unconfirmed (L-FINAL.md, number 2627)
- **procedure:** Start with one file: make a job folder outside the skill; put `Choose the color for the status label before you save the page.` in `source/GUIDE.md` and `R1. Use Australian spelling. Change only the misspelt word.` in `RULES.md`; copy `source` to `worktree`; save `chain.json` = {"source_root":"source","rules_file":"RULES.md","workflows":[{"name":"A","files":["GUIDE.md"]}],"tiers":{"readers":{"model":"haiku","jobs":1,"budget_usd":0.10},"writers":{"model":"sonnet","jobs":1,"budget_usd":0.30},"reviewers":{"model":"opus","jobs":1,"budget_usd":0.60},"deciders":{"model":"fable","jobs":1,"budget_usd":1.00}},"output":"chain-out","target":"worktree"}; run from the Bare Agents skill folder; add files, slices or lenses only after this passes (chains.md, number 2271)
- **procedure:** Free plan: `python -I -B scripts/run_chain.py dry "JOB/chain.json"`; expect 4 agents and a US$2.20 ceiling; check the launcher path ends in `run_oneshot.py` and the ceiling is at or under the step 2 cap, because `dry` exits 0 even above the cap (chains.md, number 2271)
- **procedure:** After spending approval: `run_chain.py run "JOB/chain.json" --cap-usd 2.20`; check readers and writers show `1/1 answered` (`w3`, `w4` only if writers made an edit; with none, skip apply, report writers' notes from `final/A-FINAL.md`, ask before a new paid run); read `final/A-FINAL.md` and `final/A-edits.json`; show every kept and `dropped` entry before applying (chains.md, number 2271)
- **procedure:** Apply: `run_chain.py apply "JOB/chain.json" --target "JOB/worktree"` on a copy first; expect at least one edit applied and `0 not`; inspect the changed file (chains.md, number 2271)
- **procedure:** Leave edits out with `--skip ID…` or keep only some with `--only ID…`, after CONFIG and `--target`; read real ids from `final/A-edits.json` (a decider giving none gets one like `F-A-01`); write a dash-leading id as `--skip=-ID`; name a shared id by place `WORKFLOW:INDEX` from 0 (`A:0`); a later `apply` without the option puts the rest in (chains.md, number 2271)
- **procedure:** Live pick check: from the Prefetch skill folder `python -I -B scripts/lane.py open "JOB/source" "LANE"` (LANE outside source, same relative paths as `source_root`); require `held` and `live` true; test `python -I -B "BRIDGE" "INDEX" confirm GUIDE.md 1 "Choose the color for the status label"` and continue only on `CONFIRMED`; add `--live-index "LANE/index" --bridge "BRIDGE"` to a run from `w1`; do not edit the source until the first tier ends (chains.md, number 2271)
- **procedure:** `apply` exit 1: list each `NOT APPLIED` line of the newest report in `final/APPLY.md` (comes first) with its reason; place by hand only if skipped for its `before` text, that text plainly moved to one place and `after` goes in unchanged; check the file, do not run `apply` on that target again (can double an edit); report other skips; make no new edits because nobody reviewed them (chains.md, number 2271)
- **procedure:** After exit 4, 5 or 6: report failed agents, ask whether to retry; subtract reported spend and unresolved allowances from the approved total; retry only if the remainder covers the `dry` ceiling of the failed tier and all later ones; e.g. `run "JOB/chain.json" w3 --cap-usd 1.70` (chains.md, number 2271)
- **procedure:** Resuming: find missing answers by comparing each tier's `packets/` with `answers/results.jsonl` and accepted answer files (including reused tiers); check `STOPPED.md` and the tier's `launch.log`; reconcile `in_flight` in `progress.json` with `spend.jsonl` before retrying (chains.md, number 2271)
- **procedure:** Custom launcher (`--launcher` or `RUN_CHAIN_LAUNCHER`, option wins; trusted Python): accept `--prompt-file --packets-dir --model --effort --jobs --budget-usd --out-dir` and `--confirm-count` above 10 packets (`--cap-usd` goes only to the built-in); write `NAME.answer.md` and `results.jsonl` rows with `packet`, `ok`, `cost_usd` to `--out-dir`; enforce budgets itself (chains.md, number 2271)
- **rule:** `dry` is free and writes nothing; `run` is paid and needs approval for data, models, agent count and ceiling, because it sends listed files and rules to models; `apply` has no model cost but edits the target, so the apply rule decides whether to ask first (chains.md, number 2271)
- **rule:** `src` in the output folder is a copy, so own files stay unchanged, but it does not sandbox scripts: anything run there can reach other files and the network (chains.md, number 2271)
- **rule:** Chain edits have passed no check of their own: ask before applying unless the user asked for the change, the edits passed a check and the target can be undone (chains.md, number 2271)
- **rule:** `--skip`/`--only` are exclusive; unknown or shared id stops `apply` with exit 2 before writing; left-out edits are listed `left out` with reason in `final/APPLY.md` and do not make exit 1; they never remove an edit already in the target (`already in`) (chains.md, number 2271)
- **rule:** Tiers: `w1` readers = lenses × slices (script confirms quoted words); `w2` writers = one per slice (each `before` found exactly once); `w3` reviewers = lenses × workflows with edits (counts accept/amend/reject); `w4` deciders = one per workflow with edits (rechecks edits, requires a report); lens 1 checks rules, lens 2 file agreement (readers) or usability (reviewers) (chains.md, number 2271)
- **rule:** Readers, writers and reviewers may partly fail and the chain continues (exit 6); every scheduled decider must succeed or no decisions are published; a workflow with no writer edits starts no reviewer or decider and its report lists writers' notes (chains.md, number 2271)
- **rule:** Config needs `source_root`, `rules_file`, `workflows`, all four `tiers`; config paths relative to config file, command-line paths to current folder; rules file = numbered rules with allowed fixes, goes whole into every packet; workflow `name` unique, letters/digits/`_`; `files` (one slice) or `slices` (list of lists), entries files, folders or `*` globs matching only files; each tier `model`, `jobs` ≥1, positive `budget_usd` per agent; `lenses` 1 or 2 for readers/reviewers (default 1); `effort` global or per tier (default `low`); `output` default `chain-out`, kept away from inputs; `editable` default `[".md"]` (chains.md, number 2271)
- **rule:** Keep each editable file in one workflow, to avoid competing decisions (chains.md, number 2271)
- **rule:** Syntax `run_chain.py {dry,run,apply} CONFIG [w1\|w2\|w3\|w4]`; tier defaults `w1`, affects only `dry`/`run`; starting at `w2`+ uses saved earlier results (chains.md, number 2271)
- **rule:** Options: `--cap-usd` default 5; `--over-cap-ok` needs explicit approval; `--live-index` and `--bridge` go together; `--target` overrides config target for `apply`; `--launcher-overhead-usd` default US$0.05 per tier, 0 only for a verified offline stub (chains.md, number 2271)
- **rule:** Ceiling = every scheduled agent's budget plus one overhead (start-up probe) per tier; not a price estimate; each resumed run gets a new cap, so check `spend.jsonl` first (chains.md, number 2271)
- **rule:** `N unknown` includes missing/unpriced worker and probe receipts: check `answers/results.jsonl` and `answers/probes.jsonl` against `spend.jsonl`, reserve the worker budget per unknown worker and probe/launcher overhead per unknown probe; if inseparable, keep the tier allowance reserved (chains.md, number 2271)
- **rule:** Set each budget as the most you would accept one agent spending, and the cap to match, since agents mostly spend far less (chains.md, number 2271)
- **rule:** Default pick check uses the `src` snapshot: words on the named line, within three lines, or in exactly one place; bridge checks up to three lines either side in a live index; bridge reads the disk now, not the snapshot; chain does not search for Prefetch, give both paths (chains.md, number 2271)
- **rule:** Run `bridge.py` only from a trusted source (runs with your permissions); a holder left running since before a Prefetch upgrade runs old code: close your own lane and open in a fresh folder, leave another chat's holder; a dead index can stop the run with exit 5 after reader spending (chains.md, number 2271)
- **rule:** Exits: 0 completed; 1 apply skipped edits, target partly edited; 2 invalid input, changed data or missing prerequisite; 3 over cap, none started; 4 launcher failed, no answers or incomplete decisions; 5 live index unavailable; 6 `final/` written but a worker failed (`final/SUMMARY.md` gives count); 11 usage limit: after reset run again from the tier `STOPPED.md` names (chains.md, number 2271)
- **rule:** A run starting at an unfinished tier keeps answers and passes `--resume` (built-in launcher, same inputs, model, effort, lenses); an earlier start moves it to `previous/`; resuming from `w2` keeps `w1` failures; the chain does not retry tiers itself; apply an exit 6 result only after identifying gaps and user acceptance (chains.md, number 2271)
- **rule:** Restart from `w1` if sources, rules, workflows or `editable` change (chains.md, number 2271)
- **rule:** Repeated `apply` on one target leaves `final/applied.json` edits as `already in`; use a fresh copy if that file is lost, the target was hand-edited, or after a new `run` (archives `final/` and record) (chains.md, number 2271)
- **rule:** Reruns move replaced tiers and `final/` to `previous/`; `apply` rejects archived, incomplete or hand-edited decisions, so use `--skip`/`--only` rather than pruning `A-edits.json`; one run at a time per output folder (chains.md, number 2271)
- **number:** Review of skill pages, 3 workflows × 5 slices, nine rules: 30 Haiku readers US$0.19/129 s; 15 Sonnet writers US$1.57/80 s; 6 Opus reviewers US$1.21/76 s; 3 Fable deciders US$1.95/90 s; 54 agents US$4.92, about 6 minutes (budgets US$52.50); all 54 answered (chains.md, number 2271)
- **number:** Same run: all 78 picks confirmed on their line; deciders kept 60 edits; 52 fitted on apply, 8 had `before` text no longer there exactly once (chains.md, number 2271)
- **rule:** A workflow gets independent proposals on a Prefetch snapshot and checks them before selection; a chain passes files through four tiers of one-shots with a script check between tiers; neither applies a proposal by itself (full-guide.md, number 2377)
- **procedure:** One-shots return `PICK \\| path \\| line \\| exact words \\| why` and a script confirms every pick before a dearer model sees it; with a live index `run_chain.py` does this (full-guide.md, number 2377)
- **procedure:** Huge note pile: Haiku one-shots read in packs, script confirms picks, Sonnet judges confirmed, Opus builds the acting script (full-guide.md, number 2377)
- **number:** Note sorting: 28 MB for about $18, 57 picks confirmed in 0.6 s (full-guide.md, number 2377)
- **number:** Chain across models: 54 agents, about 6 min, $4.92 (full-guide.md, number 2377)
- **number:** 28 Nov staged review, 19 skills, Haiku reads, Sonnet proposes exact edits, Opus reviews, all medium: $4.46, 55 edits shipped; Haiku over-reported broken paths the build rewrites; review passed all 19 as "works" and missed every fault the live test found (playbook-seed.md, number 2392)
- **rule:** The coordinator's note before the next tier mattered; quoting the exact sections each tier owned proved too narrow for live testing (playbook-seed.md, number 2392)
- **rule:** Readers, writers, reviewers, deciders with script checks between; agents via run_oneshot.py with one packet, no tools; use to check many files against rules for exact edits, else SKILL.md (chains.md, number 1126)
- **rule:** `dry` free, writes nothing; `run` paid, needs approval for data, models, count, ceiling (sends files and rules); `apply` free, needs separate edit approval (success: `final/APPLY.md` all `applied`); run success: complete `final/SUMMARY.md`; `output/src` is a snapshot, not sandbox (chains.md, number 1126)
- **procedure:** Job folder outside skill: `source/GUIDE.md` ("Choose the color for the status label before you save the page."), `RULES.md` ("R1. Use Australian spelling. Change only the misspelt word."), copy `source` to `worktree`, `chain.json` {`source_root`:"source", `rules_file`:"RULES.md", `workflows`:[{name "A", files ["GUIDE.md"]}], `tiers`: readers haiku jobs 1 $0.10, writers sonnet 1 $0.30, reviewers opus 1 $0.60, deciders fable 1 $1.00, `output`:"chain-out", `target`:"worktree"} (chains.md, number 1126)
- **procedure:** From skill folder (`python3` on Linux): `python -I -B scripts/run_chain.py dry "JOB/chain.json"`; check launcher path and ceiling vs cap (`dry` exits 0 even above cap); `run "JOB/chain.json" --cap-usd 2.20`, check each tier `1/1 answered`, read `final/A-FINAL.md`, `final/A-edits.json` (`dropped` not applied); `apply "JOB/chain.json" --target "JOB/worktree"`, expect ≥1 applied, `0 not`, inspect; only then add files, slices, lenses (chains.md, number 1126)
- **number:** Example: four agents, US$2.20 ceiling including four US$0.05 probes (chains.md, number 1126)
- **rule:** `w1` readers = lenses × slices (confirm quotes); `w2` one writer per slice (`before` found exactly once); `w3` lenses × workflows (count accept/amend/reject); `w4` one decider per workflow (recheck edits, require report); lens 1 rules, lens 2 file agreement (readers) / usability (reviewers) (chains.md, number 1126)
- **rule:** Readers, writers, reviewers may partly fail and chain continues (exit 0 ≠ all answered); every decider must succeed or no decisions published; later tiers run and cost even if readers find nothing (chains.md, number 1126)
- **rule:** Paths relative to config (CLI to cwd); require `source_root`, `rules_file`, `workflows`, four `tiers`; unique names (letters, digits, `_`); `files` (one slice) or `slices` (lists): files, folders, `*` globs matching files; each editable file in one workflow (avoid competing decisions) (chains.md, number 1126)
- **rule:** Each tier `model`, `jobs` ≥1, positive `budget_usd`; `lenses` 1 or 2 (readers, reviewers; default 1); `effort` global/per tier (default `low`); `output` away from inputs (default `chain-out`); `editable` default `[".md"]` (chains.md, number 1126)
- **rule:** `{dry,run,apply} CONFIG [w1..w4]` (stage default `w1`, only dry/run); `-h`; `--cap-usd` default 5; `--over-cap-ok` needs explicit approval; `--live-index` and `--bridge` require each other; `--target` for apply; `--launcher`; `--launcher-overhead-usd` (chains.md, number 1126)
- **rule:** Ceiling = all agent budgets plus one overhead per stage, not price estimate; each resume gets a new cap (check `spend.jsonl`); unknown cost unresolved, not zero (chains.md, number 1126)
- **rule:** Default checks snapshot: words on named line, within three lines, or at exactly one place (chains.md, number 1126)
- **procedure:** Optional: trust bridge code first (runs with your permissions); test `python -I -B "BRIDGE" "INDEX" confirm GUIDE.md 1 "Choose the color for the status label"`, continue only on `CONFIRMED`; add `--live-index "INDEX" --bridge "BRIDGE"` from `w1` (relative paths match `source_root`; later stages unused); a dead index can stop after reader spend (chains.md, number 1126)
- **rule:** Exit 0 completed; 1 apply skipped edits; 2 invalid/changed input or missing prerequisite; 3 over cap, none started; 4 launcher failed, none succeeded or decisions incomplete; 5 live index unavailable (chains.md, number 1126)
- **procedure:** On failure read `STOPPED.md` and stage `launch.log` (no auto retry), reconcile `in_flight` in `progress.json` with `spend.jsonl`, get fresh approval, rerun failed stage and later, e.g. `run "JOB/chain.json" w3 --cap-usd 1.70`; restart at `w1` if sources, rules, workflows or `editable` change (chains.md, number 1126)
- **rule:** Don't repeat `apply` on the same target (edits could apply twice; use fresh copy); reruns move replaced stages and `final/` to `previous/`; apply rejects archived, incomplete, hand-edited decisions; one run per output folder (chains.md, number 1126)
- **procedure:** Trusted script via `--launcher` or `RUN_CHAIN_LAUNCHER` (option wins): accept run_chain's run_oneshot arguments except `--cap-usd`, write `NAME.answer.md` and `results.jsonl` rows (`packet`, `ok`, `cost_usd`) to `--out-dir`, enforce budgets itself (chains.md, number 1126)
- **rule:** Overhead default US$0.05 per stage; set 0 only for a verified offline stub (chains.md, number 1126)
- **rule:** A chain of one-shots across models, with a script check between tiers and a decider at the top (full-guide.md, number 1128)
