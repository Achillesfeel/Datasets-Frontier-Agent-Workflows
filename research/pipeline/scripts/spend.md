# `spend.py`

**Counts what Claude Code runs used: tokens, list-price cost, skill files read, and a small spending record.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 31 December 2026 | 694 lines at first, and at most | 1 | Still the only version. `db.py --runs` does this job only for runs the kit recorded itself |

## How it works

```text
saved chat records, run receipts, price table (no AI model)
 │
 ├─ tokens ─► count each call once ─► tokens and cost
 ├─ skills ─► check what was used  ─► skill files read
 ├─ add    ─► take new receipts    ─► spending record
 ├─ settle ─► fill an unknown cost ─► spending record
 └─ total  ─► add up, check limit  ─► total, or refuse
 │
 ▼
counts only, never message text
bad input, limit reached or unknown cost ─► stops (code 2)
```

## The numbers

No measurement on record.

## How it was tested

Nobody tested it, as far as the records show.

## Where it broke

No failure on record.

## Worth keeping

- `tokens`: use it to see tokens and list-price cost per model.
- It is written to count a copied (forked) chat's calls only once. No test of this is on record.
- Prices come from a dated table that may be out of date. Check it before relying on a cost.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-31 | born | 694 | Token and cost counter, skill-read report and spend ledger; no earlier script |

### Every version on record: 1

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 2322 | 2026-12-31 | 694 | `git show 291d4f97bf:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/spend.py` |

### What the old guides said about it: 16 lines

Commands here are the old ones, kept to read.

- **rule:** Don't ask for each fast tracer once agents are approved; --cap-usd is the approved figure for bigger runs; if none, ask once with estimate (small loop about US$1, hard question about US$4) (SKILL.md (datasets-frontier-bare-agents), number 2204)
- **number:** Haiku US$0.30 per worker plus US$0.05 probe per launcher batch; ceilings notice US$2.70, repair US$1.75, challenged repair US$2.45, contest US$3.70 (README.md, number 2373)
- **procedure:** `python -I -B "${CLAUDE_SKILL_DIR}/scripts/spend.py" tokens --project "WORK/folder-1" "WORK/folder-2" --since 2026-12-31T00:00:00Z` (python3 on Linux/macOS; keep quotes). Or name transcript files, or --all for one config folder (CLAUDE_CONFIG_DIR, else ~/.claude, or --config-dir); --json for JSON. (spend.md, number 2273)
- **rule:** Reads local transcripts and launcher receipts, prints counts only (never message text), calls no model or agent; reports cost, skill files used and remaining limit. (spend.md, number 2273)
- **rule:** Forked chats' copied calls count once; job-1 and job_1 share a stored name, so --project and skills tell them apart by the folder written in the transcript; unreadable lines are skipped (can undercount); --project/--all include subagents, named files need --subagents (output says how many left out); --since drops earlier calls, zoneless times are UTC. (spend.md, number 2273)
- **procedure:** Check first: copy spend-prices.json (dated, hand-copied) elsewhere, compare rows with the named price page, change as_of, pass with --prices FILE, since a plugin update replaces the bundled copy. (spend.md, number 2273)
- **rule:** Reports print the price table date and a warning; unpriced models or fast-mode calls show tokens and "no price in the table" with the total saying how many are left out; a range means some calls did not say whether cache was 5 minutes or 1 hour. (spend.md, number 2273)
- **procedure:** `python -I -B "${CLAUDE_SKILL_DIR}/scripts/spend.py" skills "WORK/folder-1" "WORK/folder-2"` lists each worker folder's .claude/skills files and whether a transcript shows it read, named in a shell command or loaded by the Skill tool; folders without transcripts listed apart (can also happen with very long paths). (spend.md, number 2273)
- **rule:** tests and evals files are omitted; a command naming a file counts even if it failed; short relative paths after cd are missed, so "never used" means "not seen to be used". (spend.md, number 2273)
- **procedure:** `spend.py add --ledger "LEDGER.jsonl" --from-results "WORK/answers/results.jsonl" "WORK/answers/probes.jsonl"`, then `spend.py total --ledger "LEDGER.jsonl" --since 2026-12-31 --limit 20 --next 3`; unknown cost: `settle --ledger "LEDGER.jsonl" --id ID --cost 0.42`. (spend.md, number 2273)
- **rule:** One JSON line per receipt (ID, day, reported cost, model, run ID or label; no packet names, folders or answers), kept outside plugin and Git checkouts; append-only, re-adding adds only new receipts; also takes --out files of run_worker.py or run_tool_worker.py. (spend.md, number 2273)
- **rule:** probes.jsonl and earlier launchers' --out receipts lack run IDs, so two runs can look alike and the second is skipped (add says so): give each output folder its own --label and reuse it. (spend.md, number 2273)
- **rule:** Exit 2 when --limit is reached, when --next (most the next launch could cost) could pass it, while a receipt has unknown cost (e.g. timed-out worker), or when a line cannot be read (it may be money). (spend.md, number 2273)
- **rule:** Not a bill (ignores plans, discounts, batch prices, other platforms, web search, regional prices; receipts' reported cost is better); stops no launch and reserves nothing, so run total --limit first and still set launcher budget and cap; one config folder at a time; no chat search or display. (spend.md, number 2273)
- **rule:** Exit 0 done; 2 refused or cannot decide (wrong argument, unreadable file, no transcript, limit reached, unknown cost). (spend.md, number 2273)
- **rule:** ceiling_usd counts every possible worker budget plus US$0.05 probe per launcher batch, including exclusive branches; run refuses a cap below plan; receipts checked before each batch; cap is a launch decision, billing depends on provider; missing costs reserve the budget; missing, malformed or unexpected receipts stop (inspect charges); repeated identical receipt counted once with duplicate reserved; unpriced valid receipt reserves its limit. (workflows.md, number 2455)
