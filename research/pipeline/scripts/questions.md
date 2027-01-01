# `questions.py`

**Groups short code questions for fewer readers, then checks their quotes on your own computer, with no model.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-12-22 | 154 lines at first, 682 at most | 9 | `send.py` does its job today |

## How it works

```text
code questions + their packets (from one project)
        │
        ▼
pack: group them (up to 4 per reader at birth) ◄────────────┐
        │                                                   │
        ▼                                                   │
a model answers (started outside this script)               │
        │                                                   │
        ▼                                                   │
check: match each answer to its job                         │
       ├─ by digests (fingerprints), or by file name only   │
       └─ is the quoted line really there, and is it code?  │
        │                                                   │
        ▼                                                   │
quote_checked │ needs_context │ invalid │ non_code_citation │
                      └─────── retry: pack again ───────────┘
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Another packet's answer passed as checked, 10 real cases | 4 of 10 wrong (Prefetch 1.14.0) | all 10 fixed with "pick the newest receipt, then verify" |
| Job plan when the search pattern was `*` or `**/*` and picked up this script's marker file | 2 agents, $0.25 planned | 1 agent, $0.15 |

No measurement on record of whether grouping saves money or tokens, or keeps answers as good.

## How it was tested

**1. Wrong answer passing the check, 2026-12-28**
- **Tested on:** 10 real cases
- **Against:** released Prefetch 1.14.0
- **Run by:** not recorded
- **Judged by:** whether the right answer was matched to the job
- **Result:** 4 of 10 went wrong before. The new rule fixed all ten.
- **Falls short:** does not show that the answers themselves were correct
- **Verdict:** proven, for answer matching only
- **Source:** lesson "Checker passed another packet's answer"; commit a89d57b1

**2. Marker file read as a packet, 2026-12-28**
- **Tested on:** a packet folder holding the `.prefetch-array` marker
- **Against:** the code before the fix
- **Run by:** the fault was found by Codex. Who ran the tests is not recorded.
- **Judged by:** tests failing then passing, and the planned agents and cost
- **Result:** 3 failed before, passed after. The default `*.md` search was not affected.
- **Falls short:** planned cost only. The fix was in the folder search that reads this script's output.
- **Verdict:** proven, for this fault
- **Source:** commit 90b8587b

**3. Full test suite, 2026-12-23**
- **Tested on:** the whole Prefetch package, on Windows
- **Against:** nothing
- **Run by:** test suite; a second reader also reviewed every changed script
- **Judged by:** tests passing
- **Result:** 743 passed, 3 skipped
- **Falls short:** not run on Linux or macOS. Does not show that grouping helps.
- **Verdict:** only shows that it runs
- **Source:** Prefetch pull request #6

## Where it broke

- 2026-12-23: packets from an older release with a lone line-break character were refused. Fixed in 1.11.1.
- 2026-12-23: quotes that were not code could pass. Changed so they fail.
- 2026-12-23: one bad receipt could sink other batches. Fixed.
- 2026-12-28: another packet's answer could pass, as could changed answers, missing digests and outside paths. A fix was written.
- 2026-12-28: the marker file was counted as a packet. Fixed.
- 2026-12-28: one new receipt could make earlier paid answers unreadable. Fixed 2026-12-31.
- 2026-12-31: the digest fields it read were written by no release. Fix made in 1.15.4 with Bare Agents 2.8.13; the merge is not recorded.

## Worth keeping

Never match an answer to a job by file name alone: pick the newest receipt for that exact input, then verify it.
Check each quoted line against the packet without using a model.
Do not move or copy a job folder after its run if its receipts carry the new digest fields (written from Bare Agents 2.8.13), or the check will refuse it.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-22 | born | 154 | Packs up to four questions per reader, retries needs_context, checks quotes without models. |
| 2026-12-22 | bloat | 248 | Manifest hashes and strict validation added; retry also reads PowerShell-encoded check output. |
| 2026-12-23 | bloat | 321 | Non-code citations now fail check; quoting clipped long lines whole is accepted. |
| 2026-12-23 | better | 366 | Fenced or BOM-prefixed JSON replies accepted; failures name their cause. |
| 2026-12-23 | bloat | 473 | Elaborate comment and docstring detection; one bad receipt no longer sinks other batches. |
| 2026-12-28 | worse | 655 | Digest receipt matching added; one new receipt could invalidate earlier paid answers. |
| 2026-12-31 | bloat | 662 | Result now reports whether answers were matched by digest or name. |
| 2026-12-31 | better | 682 | Receipt route chosen per batch, so earlier paid answers stay readable. |

### Every version on record: 13

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 3503 | 2026-12-22 | 248 | `git show 290e729b48:skills/datasets-frontier-prefetch/scripts/questions.py` |
| 3524 | 2026-12-22 | 114 | `git show 70ccd2136a:benchmarks/questions.py` |
| 3541 | 2026-12-22 | 154 | `git show 70ccd2136a:skills/datasets-frontier-prefetch/scripts/questions.py` |
| 3564 | 2026-12-22 | 114 | `git show 23e6f32ea0:benchmarks/questions.py` |
| 2893 | 2026-12-23 | 123 | `git show ea562de877:plugins/prefetch/benchmarks/questions.py` |
| 3070 | 2026-12-23 | 473 | `git show 78a7b077ff:skills/datasets-frontier-prefetch/scripts/questions.py` |
| 3185 | 2026-12-23 | 415 | `git show 16ac0908d4:skills/datasets-frontier-prefetch/scripts/questions.py` |
| 3263 | 2026-12-23 | 366 | `git show a49cc0d741:skills/datasets-frontier-prefetch/scripts/questions.py` |
| 3441 | 2026-12-23 | 321 | `git show b17f8a3c28:skills/datasets-frontier-prefetch/scripts/questions.py` |
| 3480 | 2026-12-23 | 281 | `git show 7a522b7c68:skills/datasets-frontier-prefetch/scripts/questions.py` |
| 2919 | 2026-12-28 | 655 | `git show ea562de877:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/questions.py` |
| 2704 | 2026-12-31 | 682 | `git show d28a3550a9:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/questions.py` |
| 2736 | 2026-12-31 | 662 | `git show 9ac47751ac:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/questions.py` |

### What the old guides said about it: 29 lines

Commands here are the old ones, kept to read.

- **procedure:** Grouped questions: from Prefetch folder `meaning_packet.py --root "PROJECT/src" --reports-dir "WORK/reports" --out-dir "WORK/packets" --keywords-only --code-first --max-bytes 8000 --wide-bytes 24000`, then `questions.py pack "WORK/packets" "WORK/job" --size 4`; check every packet row; plan from Bare Agents: `run_oneshot.py --prompt-file "WORK/job/steps.txt" --packets-dir "WORK/job/in" --out-dir "WORK/job/out" --model claude-opus-5-6 --effort low --jobs 4 --budget-usd 0.70 --cap-usd 4.25 --plan` (up to six readers); approve, remove `--plan`, add `--confirm-count` if given; check exit code and rows (commands.md, number 2376)
- **procedure:** Check: `questions.py check "WORK/packets" "WORK/job" --root "PROJECT/src" > "WORK/checked.json"` (UTF-8 redirect); if missing context, `questions.py pack "WORK/packets/wide" "WORK/second" --retry "WORK/checked.json"`, plan with `WORK/second`, check with `questions.py check "WORK/packets/wide" "WORK/second" --root "PROJECT/src" > "WORK/checked-second.json"`, stop (no third pass); inspect source for invalid rows; keep original reports, packets, answers (commands.md, number 2376)
- **procedure:** Grouped questions (array reply, no --contract): `questions.py pack` on meaning packets, keep the manifest and JOB/out/results.jsonl, `questions.py check PACKETS JOB --root PROJECT` against original packets and project, then `--retry` with the checked result to pack questions still missing evidence (HISTORY.md, number 2300)
- **procedure:** Same grouped pack/check/retry steps. Drop any answer whose quote does not match and tell the user which, recheck behaviour since a matching quote can support a wrong conclusion, and rerun a reader only with approval (full-guide.md, number 2410)
- **rule:** 1.15.0 checked receipts for prompt and answer digests that no Bare Agents release wrote, so it fell back to the answer name and an edited answer passed. Bare Agents 2.8.13 first writes them. 1.15.4 reports `digests`, `name only` or `mixed`, chosen per batch (HISTORY.md, number 2300)
- **rule:** Run check before moving or copying a job folder, because new receipts name the run folder and check refuses a moved one (HISTORY.md, number 2300)
- **rule:** 1.15.3 keeps grouped check output in the private job folder (HISTORY.md, number 2300)
- **procedure:** Check reader quotes with `questions.py check`; recheck one live-index line with `bridge.py confirm` (check-pages.md, number 2334)
- **rule:** Keep inputs, steps and receipts together; checker rejects changed inputs/steps and mismatched packet names (meaning-packets.md, number 2414)
- **rule:** Fresh job and own `JOB/out` per launch; `check` before moving/archiving (receipts recording input refuse moved/copied folders); keep completed answers; authorised retry = new job for unfinished questions only, `--retry` for checked rows needing context; never copy an old `out` (meaning-packets.md, number 2414)
- **branch:** Prefetch 1.14.0 and earlier can accept a stale answer from a reused folder (meaning-packets.md, number 2414)
- **branch:** Bare Agents 2.8.13+ writes identified receipts (`packet_path`, `run_id`, `prompt_sha256`, `answer_name`, `answer_sha256`, `answer_bytes`); 2.8.12 and earlier wrote `packet`, `answer`, `run_id` without prompt/answer digests (meaning-packets.md, number 2414)
- **rule:** Identified receipts: newest matching attempt must succeed, prompt and answer compared, conflicting identities rejected, unattributable/partial/mixed = `invalid`; choose route by fields present, never version (meaning-packets.md, number 2414)
- **rule:** Name-only receipts: exactly one matching success and successful last attempt; conflicting locations or multiple answers rejected; can't verify original bytes; `packet.py --missing-from` checks length if recorded (same-length edit undetected) (meaning-packets.md, number 2414)
- **rule:** `receipts` starts `digests`, `name only` or `mixed` (last two also on stderr), chosen per batch (any new-field receipt holds batch to digests); name-only is weaker, keep one launch per job folder (meaning-packets.md, number 2414)
- **rule:** Fix failed rows first (pack can't see missing packets); one project and permission boundary per job; pack only implementation packets; build test/doc reports into their own output and read yourself (`check` exits 1 on answers citing tests/docs) (meaning-packets.md, number 2414)
- **procedure:** `python -I -B "${CLAUDE_SKILL_DIR}/scripts/questions.py" pack PACKETS JOB --size 4`; expect exit 0, `questions` = count of `ok` main packets; `JOB` must not exist (meaning-packets.md, number 2414)
- **procedure:** Plan (free): `python -I -B "BARE_AGENTS_SKILL/scripts/run_oneshot.py" --prompt-file "JOB/steps.txt" --packets-dir "JOB/in" --out-dir "JOB/out" --model haiku --jobs 4 --budget-usd 0.20 --plan`; check against approval and allowance, after user approval rerun without `--plan`; `--cap-usd` refuses over the total; `BARE_AGENTS_SKILL` is in a clone `plugins/bare-agents/skills/datasets-frontier-bare-agents` (meaning-packets.md, number 2414)
- **procedure:** `questions.py check "PACKETS" "JOB" --root "PROJECT" > "JOB/checked.json"`, same `--root` as `meaning_packet.py` (meaning-packets.md, number 2414)
- **rule:** `quote_checked` = quote matches packet and current file (still judge conclusion); `needs_context` = packet lacked answer (exit 0 possible); `invalid` → exit 1 (failed launch, malformed reply, changed packet, false quote); `non_code_citation` → exit 1 (cites test, manual, comment, docstring); exit 2 = couldn't run, often missing results (meaning-packets.md, number 2414)
- **procedure:** Second pass: `pack "PACKETS/wide" "SECOND" --retry "JOB/checked.json"`; run free `--plan`, launch like JOB if approval and allowance cover it, else ask; `check "PACKETS/wide" "SECOND" --root "PROJECT" > "SECOND/checked.json"` (meaning-packets.md, number 2414)
- **rule:** Check outputs can hold paths, quotes, answers: keep private in job folders, fresh names; `--retry` reads UTF-8 (BOM optional) or UTF-16 with BOM (meaning-packets.md, number 2414)
- **rule:** Stop after second pass; `--retry` skips `invalid`, so recover those and leftovers by searching a symbol, opening the source and confirming there (meaning-packets.md, number 2414)
- **procedure:** Grouped questions from Prefetch folder: `meaning_packet.py --root PROJECT/src --reports-dir WORK/reports --out-dir WORK/packets --keywords-only --code-first --max-bytes 8000 --wide-bytes 24000`, check every row (pack cannot see missing packets), then `questions.py pack WORK/packets WORK/job --size 4` (JOB must not exist) (commands.md, number 3530)
- **procedure:** From Bare Agents: `run_oneshot.py --prompt-file WORK/job/steps.txt --packets-dir WORK/job/in --out-dir WORK/job/out --model claude-opus-5-6 --effort low --jobs 4 --budget-usd 0.70 --cap-usd 4.25 --plan` (fits up to six readers, no --contract); after approval remove --plan, add --confirm-count if the plan gives one; check exit and rows (commands.md, number 3530)
- **procedure:** `questions.py check WORK/packets WORK/job --root PROJECT/src > WORK/checked.json`; only if needs_context: `questions.py pack WORK/packets/wide WORK/second --retry WORK/checked.json`, plan separately, check against packets/wide, stop (no third pass) (commands.md, number 3530)
- **rule:** Group short independent questions on one project; keep different permissions, unrelated clients and conflicting tasks apart; one question per reader for independent judgement; include second pass and its probe in the approved budget (it can cost more than individual reads); keep original reports, packets, answers (commands.md, number 3530)
- **rule:** quote_checked = quote matches packet and current file, not that the conclusion is right; needs_context can come with exit 0; invalid (failed launch, malformed reply, changed packet, false quote) gives exit 1; exit 2 check could not run (often missing launch results). --retry skips invalid rows, so recover those directly: search a symbol from the report, open source, confirm (meaning-packets.md, number 3526)
- **rule:** Save checked.json as UTF-8 without BOM; older Windows PowerShell redirection writes UTF-16, which --retry refuses (meaning-packets.md, number 1127)
