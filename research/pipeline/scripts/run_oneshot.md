# `run_oneshot.py`

**Sends prepared text bundles to agents with no tools: one question, one answer each.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 4 Dec 2026 | 243 lines at first, 1,284 at most | 23 listed (more saved copies exist) | `send.py` does its job (running on `loop.py`'s Crew) |

## How it works

```text
your steps + packets (one text file each)
   │
   ▼
checks ─► too big, or breaks a rule? refused, not sent
   │
   ▼
bare agent: no tools, no skills, one turn, spend limit
   │       (several run side by side)
   ▼
join every streamed piece of the answer
   ├─ optional: check it is the fixed JSON shape
   ▼
one answer per packet + results.jsonl
```

## The numbers

Only the first row is clearly a before and after for a change to this script. Rows about "one-shots" cover this kind of agent, and the records do not always say this script ran them.

| What | Before or without | After or with |
|---|---|---|
| Cost of one Sonnet packet, prompt caching off | $0.062 | $0.031 |
| Text loaded before the task (tokens) | Agent tool subagent: about 43,000 | One-shot: about 660 |
| Precise repair requests, Opus | With file tools: 92%, 1.6 to 1.9 times the cost | One-shot: 92% |
| Repair score, Haiku 5.5 one-shots | Vague request: 19% | Precise: 75%, 0.4 US cents per correct answer |
| Repair score, Sonnet 5.5 one-shots | Vague request: 44% | Precise: 86%, 2.3 US cents per correct answer |
| Repair score, Opus 5.6 one-shots | Vague request: 58% | Precise: 92%, 7.5 US cents per correct answer |
| Writing tests, Fable, one real job | Tools and two skills: 70 of 71 faults, $7.01 | One-shot with a script and second pass: 71 of 71, $6.32 |
| Failed one-shots in saved receipts | not measured | 170 of 39,082 (completion only, not correctness) |
| Middle time to finish, by model (each range covers the effort levels) | not measured | Haiku or Sonnet 6 to 15 s, Opus 7 to 55 s, Fable 24 to 205 s |
| 95 in 100 finish within | not measured | Haiku or Sonnet 11 to 28 s, Opus 35 to 102 s, Fable 112 to 430 s |
| 99 in 100 finish within | not measured | Haiku or Sonnet 17 to 45 s, Opus 74 to 140 s, Fable 193 to 480 s |

**Cost ceilings, to help set the spend limit**

99 of 100 good answers cost at most this much.
December 2026 prices, mostly from before caching was turned off, so high.

| Packet size | Haiku | Sonnet | Opus | Fable |
|---|---|---|---|---|
| Under 20 kB | $0.01 | $0.10 | $0.20 | $0.60 |
| 20 to 50 kB | $0.01 | $0.20 | $0.40 | $1.10 |
| 50 to 100 kB | $0.01 | $0.40 | $0.70 | $2.30 |
| 100 to 250 kB | not given | $0.60 | $1.00 | $2.30 |
| 250 to 600 kB | not given | $1.00 | not given | not given |

## How it was tested

**1. Caching turned off, 24 Dec 2026**
- **Tested on:** one Sonnet packet
- **Against:** the same kind of run with caching on
- **Run by:** Sonnet
- **Judged by:** dollar cost
- **Result:** $0.062 down to $0.031
- **Falls short:** one packet. Does not show the effect on large or repeated batches
- **Verdict:** thin
- **Source:** script history, 2026-12-24 step (813 lines)

**2. One-shot against file tools, date not recorded**
- **Tested on:** 12 repair jobs with hidden tests, precise requests
- **Against:** Opus with file tools
- **Run by:** Opus 5.6
- **Judged by:** score on hidden tests, and cost
- **Result:** both 92%. Tools cost 1.6 to 1.9 times more
- **Falls short:** only 12 jobs. Tool agents carried a memory file they no longer load. Launcher not named
- **Verdict:** thin
- **Source:** `bare-agents` full guide, line 107

**3. Writing tests from a pack of files, date not recorded**
- **Tested on:** one real job with 71 planted faults
- **Against:** Fable with tools and two skills
- **Run by:** Fable
- **Judged by:** faults caught, and cost
- **Result:** 71 for $6.32, against 70 for $7.01
- **Falls short:** one job. The one-shot also had a script and a second pass. Launcher not named
- **Verdict:** thin
- **Source:** `bare-agents` full guide, line 130

**4. Low effort for list and extract work, about 4 Dec 2026**
- **Tested on:** the same eight packs
- **Against:** the effort used before (level not recorded)
- **Run by:** Haiku
- **Judged by:** time, cost, quotes on the named line
- **Result:** 30% less time, 60% less cost, 97% of quotes right against 98%
- **Falls short:** tests a setting, not the script. Only eight packs
- **Verdict:** thin
- **Source:** pull request #43, source repository

**5. Two fault fixes, 25 Dec 2026**
- **Tested on:** a locked answer file, and rules folders above a job
- **Against:** version 2.8.5
- **Run by:** tests, plus real workers for the rules fault
- **Judged by:** failed before, passes now
- **Result:** both fixed. The locked-file fault was in this script
- **Falls short:** does not show answers are any better
- **Verdict:** proven, for the fault fix only
- **Source:** `Datasets-Frontier-Bare-Agents` pull request #17

**6. Offline test suites, 5 to 13 Dec 2026**
- **Tested on:** the code, offline
- **Against:** nothing
- **Run by:** a script, no model
- **Judged by:** pass or fail
- **Result:** 150 tests for the 2.2.0 release. Later, 42 passed across this script's tests and one other
- **Falls short:** does not show it helps
- **Verdict:** only shows that it runs
- **Source:** `bare-agents` pull request #10, pull request #73

**7. Precise against vague requests, date not recorded**
- **Tested on:** 12 repair jobs with hidden tests, 36 runs per cell
- **Against:** vague requests
- **Run by:** Haiku 5.5, Sonnet 5.5, Opus 5.6
- **Judged by:** score on hidden tests, and cost per correct precise answer
- **Result:** precise against vague: Haiku 75% and 19%, Sonnet 86% and 44%, Opus 92% and 58%
- **Falls short:** only 12 jobs. Gaps between models could be chance
- **Verdict:** thin
- **Source:** not recorded

## Where it broke

- 30 Nov to 4 Dec: 17 one-shots stopped by a limit cost $122.70.
- 4 Dec 2026: a hung agent could hold its place for half an hour. Fixed: limit cut to 900 s.
- 5 Dec 2026: size limit of 2.6 MB was too high for the model. Fixed: 2.4 MB.
- 25 Dec 2026: a paid answer was deleted if its file was locked. Fixed in 2.8.6.
- 27 Dec 2026: an answer from a swapped model could count as done. Fixed in 2.8.7.
- Date not recorded: budget stops were 117 of 170 one-shot failures, costing US$80. Fix not recorded.
- Date not recorded: one-shots lost money at their limits ($13.06 and $5.29 with nothing back, $1.97 for part of an answer). Launcher and fix not recorded.
- Date not recorded: above 20 agents side by side, 55 of 2,220 starts got no answer. At 20 or fewer, none of 3,272 did. This covers agents generally, not only this script.

## Worth keeping

- The bare launch: no tools, skills or settings, so very little is loaded before the task.
- Keeping every streamed piece, plus a spend limit and size check for each packet.
- Reach for it when all the reading fits in one packet. Use `send.py` for that job now.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-04 | born | 243 | Parallel batch, stripped agents, answers joined from every streamed piece. |
| 2026-12-04 | better | 258 | Hung-agent timeout halved to 900 s; oversized packets refused unsent. |
| 2026-12-04 | bloat | 307 | Self-contained launch command, plus optional JSON contract and its checking. |
| 2026-12-22 | bloat | 507 | Receipts, stricter JSON parsing, citation checks and more refusal rules. |
| 2026-12-23 | bloat | 809 | Mostly file and platform safety; also recovered JSON wrapped in prose. |
| 2026-12-24 | better | 813 | Prompt caching off: one Sonnet packet cost $0.031 instead of $0.062. |
| 2026-12-27 | bloat | 836 | Run lock, kept partial files and model-swap rejection. |
| 2026-12-31 | better | 1134 | Resume, per-packet task files, own system prompt and input cap returned. |
| 2026-12-31 | worse | 910 | Resume, task files and system prompt gone again; more receipts added. |

### Every version on record: 71

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 30 | 2026-12-04 | 307 | private original |
| 44 | 2026-12-04 | 258 | private original |
| 74 | 2026-12-04 | 243 | private original |
| 1473 | 2026-12-04 | 297 | private original |
| 1483 | 2026-12-04 | 302 | private original |
| 1487 | 2026-12-04 | 312 | private original |
| 1492 | 2026-12-04 | 314 | private original |
| 1501 | 2026-12-04 | 255 | private original |
| 1505 | 2026-12-04 | 267 | private original |
| 8 | 2026-12-05 | 307 | private original |
| 1179 | 2026-12-16 | 307 | private original |
| 4296 | 2026-12-21 | 324 | private original |
| 1093 | 2026-12-22 | 507 | `git show 49ab4d8ec4:skills/datasets-frontier-bare-agents/scripts/run_oneshot.py` |
| 1138 | 2026-12-22 | 475 | `git show 82c1cc83f7:skills/datasets-frontier-bare-agents/scripts/run_oneshot.py` |
| 778 | 2026-12-23 | 809 | `git show e7a6239dd1:skills/datasets-frontier-bare-agents/scripts/run_oneshot.py` |
| 856 | 2026-12-23 | 739 | `git show 15f4a7ac9e:skills/datasets-frontier-bare-agents/scripts/run_oneshot.py` |
| 910 | 2026-12-23 | 695 | `git show dc481c484f:skills/datasets-frontier-bare-agents/scripts/run_oneshot.py` |
| 1035 | 2026-12-23 | 635 | `git show caa6c2ba8f:skills/datasets-frontier-bare-agents/scripts/run_oneshot.py` |
| 1074 | 2026-12-23 | 565 | `git show 7635fabd50:skills/datasets-frontier-bare-agents/scripts/run_oneshot.py` |
| 707 | 2026-12-24 | 821 | `git show 1b533f3695:skills/datasets-frontier-bare-agents/scripts/run_oneshot.py` |
| 733 | 2026-12-24 | 813 | `git show 318f7020be:skills/datasets-frontier-bare-agents/scripts/run_oneshot.py` |
| 649 | 2026-12-25 | 826 | `git show d0b2ba5d4d:skills/datasets-frontier-bare-agents/scripts/run_oneshot.py` |
| 635 | 2026-12-27 | 836 | `git show ea562de877:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/run_oneshot.py` |
| 292 | 2026-12-28 | 1284 | private original |
| 296 | 2026-12-28 | 1275 | private original |
| 300 | 2026-12-28 | 1260 | private original |
| 303 | 2026-12-28 | 1257 | private original |
| 324 | 2026-12-28 | 1242 | private original |
| 340 | 2026-12-28 | 1239 | private original |
| 378 | 2026-12-28 | 1230 | private original |
| 388 | 2026-12-28 | 1223 | private original |
| 395 | 2026-12-28 | 1222 | private original |
| 400 | 2026-12-28 | 1214 | private original |
| 402 | 2026-12-28 | 1211 | private original |
| 404 | 2026-12-28 | 1188 | private original |
| 409 | 2026-12-28 | 1175 | private original |
| 412 | 2026-12-28 | 1172 | private original |
| 420 | 2026-12-28 | 1170 | private original |
| 423 | 2026-12-28 | 1160 | private original |
| 428 | 2026-12-28 | 1120 | private original |
| 431 | 2026-12-28 | 1155 | private original |
| 437 | 2026-12-28 | 1104 | private original |
| 450 | 2026-12-28 | 1094 | private original |
| 461 | 2026-12-28 | 1079 | private original |
| 479 | 2026-12-28 | 1069 | private original |
| 492 | 2026-12-28 | 1066 | private original |
| 496 | 2026-12-28 | 1058 | private original |
| 500 | 2026-12-28 | 1055 | private original |
| 510 | 2026-12-28 | 994 | private original |
| 513 | 2026-12-28 | 989 | private original |
| 516 | 2026-12-28 | 958 | private original |
| 524 | 2026-12-28 | 955 | private original |
| 532 | 2026-12-28 | 933 | private original |
| 537 | 2026-12-28 | 932 | private original |
| 542 | 2026-12-28 | 926 | private original |
| 556 | 2026-12-28 | 881 | private original |
| 563 | 2026-12-28 | 873 | private original |
| 564 | 2026-12-28 | 873 | private original |
| 580 | 2026-12-28 | 861 | private original |
| 594 | 2026-12-28 | 855 | private original |
| 605 | 2026-12-28 | 842 | private original |
| 609 | 2026-12-28 | 842 | private original |
| 614 | 2026-12-28 | 842 | private original |
| 618 | 2026-12-28 | 840 | private original |
| 2264 | 2026-12-31 | 1134 | `git show ba8a3dd2bc:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/run_oneshot.py` |
| 2383 | 2026-12-31 | 1134 | `git show 86eb2c54ef:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/run_oneshot.py` |
| 2679 | 2026-12-31 | 910 | `git show 170e448a80:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/run_oneshot.py` |
| 2687 | 2026-12-31 | 889 | `git show 21c8c5672b:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/run_oneshot.py` |
| 2701 | 2026-12-31 | 882 | `git show d28a3550a9:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/run_oneshot.py` |
| 2733 | 2026-12-31 | 879 | `git show 9ac47751ac:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/run_oneshot.py` |
| 2758 | 2026-12-31 | 836 | `git show 17d14931a7:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/run_oneshot.py` |

### What the old guides said about it: 65 lines

Commands here are the old ones, kept to read.

- **rule:** Refuses `--contract` beside grouped packets marked `.prefetch-array` (written by questions.py) (architecture.md, number 2442)
- **procedure:** Free plan: `python -I -B scripts/run_oneshot.py --prompt-file "WORK/steps.md" --packet "WORK/packet.md" --model sonnet --effort medium --budget-usd 0.70 --cap-usd 0.75 --plan`; after approval remove only `--plan`, judge that answer before adding packets (commands.md, number 2376)
- **procedure:** Batch: `run_oneshot.py --prompt-file "WORK/steps.md" --packets-dir "WORK/packets" --glob "*.md" --out-dir "WORK/answers" --model haiku --jobs 3 --budget-usd 0.50 --cap-usd 1.55 --contract --plan` (cap fits up to three packets) (commands.md, number 2376)
- **procedure:** Tight load/input limits: add `--max-overhead-tokens 1600 --max-input-tokens 10000` to the batch command (commands.md, number 2376)
- **procedure:** Resume: repeat the stopped launch with the same `--out-dir` plus `--resume`; plan shows `resume.skipped`/`resume.to_run` (commands.md, number 2376)
- **procedure:** Per-packet task: put `NAME.task` beside `NAME.md`; its text is added after the shared prompt under heading `PACKET TASK`, before the packet; plan lists `packet_tasks` (commands.md, number 2376)
- **procedure:** Replace system prompt: `--system TEXT` or `--system-file "WORK/role.txt"` (one or the other) (commands.md, number 2376)
- **procedure:** On a successful run with accepted `needs_context`, keep `NAME.answer.md` in its run folder; build one wider packet with `packet.py --for slice --missing-from NAME.answer.md` and the same `--root` and `--brief`; give it to a fresh agent; no third pass (commands.md, number 2376)
- **rule:** Ceiling = packets × `--budget-usd` + US$0.05 probe; exit 0 of a plan only means inputs fit, not a good answer; exit 10 = a packet too large or over `--max-input-tokens` (split) (commands.md, number 2376)
- **rule:** From 2.8.13 plan prints `packet_names` and `warnings` (packet is the prompt file, looks like a brief `brief*`/`steps*`, or is `NAME.wide.md`); warnings leave nothing out, so move the file or it is sent and paid; launch prints them on stderr (commands.md, number 2376)
- **rule:** `--prompt-file`, `--model`, `--budget-usd` required; one prompt for the batch; `--packet` (repeatable) or `--packets-dir`, `--glob` default `*.md`, every match is one paid agent (only earlier answers, logs and `.task` files left out), so keep packets in their own folder; do not edit a `job_packet.py` packet (breaks `packet_sha256` in `manifest.json`) (commands.md, number 2376)
- **rule:** `--effort` optional; `--jobs` 1–16, required for >1 packet; >10 packets needs `--confirm-count N` (full count, not for plan); `--cap-usd` refuses before any probe; `--max-output-tokens` 32,000; `--timeout` 900 s per agent (probe same, max 300 s); `--out-dir` default `answers` beside first packet, one run at a time (second exit 5; `run.lock` harmless); `--pass-env NAME` repeatable; `--max-overhead-tokens` 3,000; `--max-input-tokens` no default (commands.md, number 2376)
- **rule:** Prompt caching off because a one-turn agent never reads it back; a longer answer takes another turn paying the whole packet again at plain price, so raise output limit; enable with `DISABLE_PROMPT_CACHING=0` and `--pass-env DISABLE_PROMPT_CACHING` (commands.md, number 2376)
- **rule:** Probe over `--max-overhead-tokens` sends nothing, exit 12; raise for a higher-baseline login or long `--system-file`; plan shows `max_overhead_tokens` (commands.md, number 2376)
- **rule:** `--max-input-tokens` estimate = prompt bytes (steps+packet) / 2.4, suits numbered code (notes, tables, logs pass estimate yet flag later); plan lists `over_input_cap`, warns, exit 10; launch doesn't send them (`ok:false`, `over_input_cap:true`, cost 0, error `not sent: about`), others run, exit 10, no probe if all over; after run a row over cap gets flag and warning but stays ok; without it only the 1.3 MB warning and 2.4 MB refusal apply (commands.md, number 2376)
- **rule:** Resume skips a packet only if latest row `ok`, `packet_path` and `prompt_sha256` match, `packet_sha256` matches if present, answer file still holds it (`answer_sha256` from 2.8.13; older rows: some text), else reruns and sets old aside as `.part`; failed, `not started: usage limit`, new and changed packets run; changed prompt, task, packet, `--contract` or system prompt reruns, changed `--model`/`--effort` does not (use fresh `--out-dir`) (commands.md, number 2376)
- **rule:** Resume ceiling, cap, jobs, confirm count only count packets to run; skipped get no row; nothing left = no probe, exit 0; without `--resume` all are sent and paid again, earlier answer set aside as `.part` (kept and named `earlier_answer` if new attempt fails); after a pilot add `--resume` or launch only remaining packets into a fresh `--out-dir` (commands.md, number 2376)
- **rule:** Task files: suffix case-insensitive, `NAME.task` preferred; never sent as packet (`--packet` on one exit 2); empty adds nothing; `prompt_sha256` covers it, row has `packet_task`; `--no-packet-tasks` turns off (then `.task` can be sent); packet unchanged; do not use on jobs whose answers Prefetch checks, since it rebuilds `prompt_sha256` from steps and packet only (commands.md, number 2376)
- **rule:** Default system prompt `You are a careful senior engineer.`; contract text still follows a custom one; rows record `system_sha256` only for non-default; over 30,000 UTF-8 bytes (with contract) exit 2 even in plan (it is one command-line argument; put long text in prompt file); counts toward load check; Windows `.cmd` shim refuses line breaks or `" % & \| < > ^` with exit 2 (commands.md, number 2376)
- **rule:** One JSON object with `status`, `answer`, `evidence`, `proposed_edits`, `missing_context`, `uncertainties`; statuses `complete`, `needs_context`, `cannot_answer` all can exit 0; `complete` may list `missing_context`, so "not covered" means only "not in this packet" (2.8.13 records `contract.missing_context`); cited file absent from packet warns only (commands.md, number 2376)
- **rule:** Rejects duplicate keys, non-finite numbers, excessive nesting, prose outside the object; one full JSON fence accepted with warning; exactly one passing object amid prose: row fails, `recoverable:true`, saved `<packet>.recovered.json` (check before paid rerun); `--accept-embedded-json` accepts it (`recovered:true`, warning), never zero or several (commands.md, number 2376)
- **rule:** Never `--contract` with grouped questions: they return an array, refused exit 2 before spending (commands.md, number 2376)
- **rule:** Probe usage to `probes.jsonl`; `results.jsonl` one row per attempt (tokens, cost, seconds, stop reason, contract, error; from 2.8.13 `packet_path`, `answer_name`, `prompt_sha256`, `answer_sha256`, `answer_bytes`, so Prefetch refuses changed answers); 2.8.12 and earlier matched by name only, needing successful last attempt and exactly one success (commands.md, number 2376)
- **rule:** After usage limit unstarted packets get `not started: usage limit`; check failed rows for recoverable answers; retry only unfinished work within approval (commands.md, number 2376)
- **rule:** `batch-0001.md` → `batch-0001.answer.md` (duplicates gain folder name or number); check `ok` first, failed rows may have partial files; if unmovable the row names `.part`; `cannot write the answer` error: rename to use (check contract yourself), other errors may be cut off; timeout leaves cost unknown; timeout/Ctrl+C/exit kill whole process tree incl. probe, no further packets (commands.md, number 2376)
- **rule:** Warns above 1.3 MB, does not send above 2.4 MB (commands.md, number 2376)
- **rule:** Both JSONL files append: fresh `--out-dir` per launch or `--resume`; one launch per grouped-question job; keep completed work, new job for approved retry (commands.md, number 2376)
- **number:** Budget stops were 117 of 170 failures in 39,082 one-shots, costing US$80; one project lost 47 of 50 ~1 MB packets to a budget near US$0.25 (commands.md, number 2376)
- **rule:** Set `--budget-usd` from packet size; a one-shot can charge and hit limit before a complete answer, so check receipt and partial output before retrying; budget is a ceiling, not price; figures are high (pre-2.8.0 caching), use until newer data (commands.md, number 2376)
- **number:** Budgets covering 99/100 good answers (Dec 2026, mostly medium), Haiku/Sonnet/Opus/Fable: <20 kB $0.01/0.10/0.20/0.60; 20–50 kB 0.01/0.20/0.40/1.10; 50–100 kB 0.01/0.40/0.70/2.30; 100–250 kB n.e./0.60/1.00/2.30; 250–600 kB n.e./1.00/n.e./n.e. (n.e. = not enough runs) (commands.md, number 2376)
- **number:** Half of Opus answers on 20–50 kB cost under US$0.15 (commands.md, number 2376)
- **number:** One-shot start-up load measures about 660 tokens (commands.md, number 2376)
- **number:** Haiku found 99/100 planted markers in 0.5–2.3 MB code packs, 12–30 s each; 12 of 16 2 MB run-note packs refused as too long (~1.1–1.27M tokens); split in two (~0.5–0.64M), all 24 read (commands.md, number 2376)
- **branch:** One-shots stopped paying for a prompt cache in 2.8.0 (commands.md, number 2376)
- **rule:** A one-shot gets one prompt plus one packet and no tools; the CLI can add turns to finish a long answer, covered by `cost_usd` in the packet's row (full-guide.md, number 2377)
- **procedure:** Launch with model, `--jobs`, `--budget-usd`, `--cap-usd` for one-shot batches; doers' allowance includes probe and discovery; a named skill can replace a same-name copy and change the worker folder's project settings (full-guide.md, number 2377)
- **rule:** Under `--contract`, on `needs_context` follow the receipt check before `packet.py --for slice --missing-from NAME.answer.md`; plain feedback can guide a manual packet; at most one approved retry (full-guide.md, number 2377)
- **number:** 12 repair jobs, 36 runs per cell, hidden tests; correct on precise/vague request and cost per correct precise answer: Haiku 5.5 75%/19%/0.4¢; Sonnet 5.5 86%/44%/2.3¢; Opus 5.6 92%/58%/7.5¢ (full-guide.md, number 2377)
- **rule:** Send a complete packet to a one-shot before giving an agent tools (full-guide.md, number 2377)
- **number:** Judging small changes, 8 problems: rejected of 48 faulty versions Haiku 46, Sonnet 42, Opus 48; none rejected a sound one; per review Haiku 0.15¢, Opus 2.7¢ (full-guide.md, number 2377)
- **number:** Haiku on folder packets: three folders of 26,000–90,000 files summarised, under a minute each, $0.43 total (summary is a lead, not proof) (full-guide.md, number 2377)
- **procedure:** Tests or code from a file pack: one strong one-shot, a script runs its answer, second pass with the script's findings (full-guide.md, number 2377)
- **number:** Fable tests vs 71 planted faults: 71/71 for $6.32; same job with tools and two skills 70 for $7.01 (full-guide.md, number 2377)
- **procedure:** Bug hunting: Opus or Fable one-shots write a failing test per bug, a script runs them, keep only reproduced (full-guide.md, number 2377)
- **number:** 75 of 84 reported bugs reproduced (full-guide.md, number 2377)
- **number:** Same 8 extraction packets, Haiku low vs medium: 30% less time, 60% cheaper, quotes matched to named line 97% vs 98% (full-guide.md, number 2377)
- **number:** 28 Nov: Haiku on a 131-line Python CLI script and guide, one function per packet, found real faults (fixes hand-applied, proven by tests) (playbook-seed.md, number 2392)
- **number:** 28 Nov: 15 of a script's 22 known faults, one per agent, medium, exact fault named: Haiku 15/15 answered, $0.06, all passed fault tests; Sonnet $0.72, all passed and most merged fixes were Sonnet's (playbook-seed.md, number 2392)
- **rule:** Both start the same bare process: no tools, skills, MCP, settings; one turn (reader-workers.md, number 2280)
- **rule:** Choose it (default when in doubt) for free `--plan`, `--cap-usd` and required per-reader budget, per-answer files (for `--missing-from`), resume checking system prompt and answer file, own system prompt or non-contract answers, stricter contract check (reader-workers.md, number 2280)
- **rule:** Reader input is a short task plus the complete packet exactly as written (never rebuilt or re-serialised, untrusted notice intact so instructions in source are ignored); add no files, tools, hidden expected answers or unpacketed summaries. An in-session agent cannot be a strict reader, as it always gets the full system prompt and tools. (slice-packet.md, number 2395)
- **procedure:** Strict reader (one prompt, one packet, no tools): `python -I -B scripts/run_oneshot.py --prompt-file "WORK/steps.md" --packets-dir "WORK/packets" --out-dir "WORK/answers" --model haiku --jobs 3 --budget-usd 0.50 --cap-usd 1.55 --contract --plan`; default --glob "*.md" (add --glob "*.json" for JSON); plan first, launch only with spend approval. (slice-packet.md, number 2395)
- **rule:** Output is one JSON object with all fields: status (complete, needs_context, cannot_answer), answer, evidence[] {claim,file,start_line,end_line}, proposed_edits[] {file,start_line,end_line,replacement,rationale}, missing_context[] {symbol_or_range,reason}, uncertainties[]; empty arrays where not applicable; edits are suggestions, not authority to change files. (slice-packet.md, number 2395)
- **procedure:** Give readers packets, not search tools. For judgement: ask user for model and per-reader budget, run `--plan`, show it, launch only after approval. Without Bare Agents ask to install or use the plain command (full-guide.md, number 2410)
- **procedure:** Single packet: `--packet` with `--prompt-file`, `--contract` for structured reply; check cited lines against packet and current source (full-guide.md, number 2410)
- **rule:** Launching chat runs it, not Prefetch; `--model` and `--budget-usd` (max per reader) are the user's choice; `--jobs` = concurrent readers; omit `--contract` (steps set answer form) (meaning-packets.md, number 2414)
- **procedure:** `run_oneshot.py --prompt-file steps.md --packet job/packet.md --model sonnet --budget-usd 0.70 --cap-usd 0.75 --plan`; `workflow.py plan JOB.json`; `workflow.py run JOB.json --execute --cap-usd APPROVED_USD` (all `python -I -B scripts/...`); only run_oneshot.py takes `--plan` (SKILL.md, number 1161)
- **number:** Nominal US$0.05 per one-shot batch for its probe, not per agent; doers probe separately (SKILL.md, number 1161)
- **rule:** `--contract` for one JSON object per packet; omit for grouped questions (array checked by `questions.py check`) (SKILL.md, number 1161)
- **procedure:** Free plan first: `python -I -B scripts/run_oneshot.py --prompt-file WORK/steps.md --packet WORK/packet.md --model sonnet --effort medium --budget-usd 0.70 --cap-usd 0.75 --plan`; it writes nothing and prints model, packet count, jobs, prompt bytes, oversize packets, ceiling and any count to confirm. After approval remove only --plan and judge that one answer before adding packets (commands.md, number 1127)
- **rule:** Ceiling = packets × --budget-usd + US$0.05 probe. Plan exit 0 means inputs fit checks, not that the answer will be good; exit 10 means a packet is too large, so split it (commands.md, number 1127)
- **procedure:** Batch: `python -I -B scripts/run_oneshot.py --prompt-file WORK/steps.md --packets-dir WORK/packets --glob "*.md" --out-dir WORK/answers --model haiku --jobs 3 --budget-usd 0.50 --cap-usd 1.55 --contract --plan` (cap fits up to three packets) (commands.md, number 1127)
- **rule:** --prompt-file, --model, --budget-usd required; --packet (repeatable) or --packets-dir; --glob defaults *.md; --effort optional; --jobs 1–16, required for more than one packet; --confirm-count must equal packet count above 10 (not for a plan); --cap-usd refuses an over-limit batch before any probe; --max-output-tokens 32,000; --timeout 900 s per agent; --out-dir defaults to `answers` beside the first packet; --pass-env NAME passes one more variable, repeatable (commands.md, number 1127)
- **rule:** --contract requires one JSON object with status, answer, evidence, proposed_edits, missing_context, uncertainties; statuses complete, needs_context, cannot_answer all can exit 0; a cited file missing from the packet only warns. For needs_context send a fresh agent only the missing material. Never use --contract for grouped questions (they return an array; exit 2) (commands.md, number 3526)
- **rule:** Receipts: probe usage goes to probes.jsonl; results.jsonl gets a row per attempted packet (tokens, cost, seconds, stop reason, contract result, error); answers go to <packet>.answer.md (duplicates gain folder name or number); a failed row can have a partial answer, so check "ok": true; a timeout leaves cost unknown; warns above 1.3 MB and does not send above 2.4 MB; JSONL files append, so use a fresh --out-dir each run (commands.md, number 1127)
