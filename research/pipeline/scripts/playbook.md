# `playbook.py`

**It logs useful agent runs, one line each, and quotes the cost of the next lot.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 31 December 2026 | 474 lines at first, 493 at most | 2 | Its job is done by `db.py --runs` and `--sql`, fed by `remember()` in `loop.py` |

## How it works

```text
run receipts (results.jsonl) + your note
 │
 ▼
add ─ refuses: repeat run, runs it cannot tell apart,
 │    a file inside the plugin or Git (unless allowed)
 ▼
Playbook file: one dated line per run
 │
 ├─► list ───── shows past runs, oldest first
 │
 └─► estimate ─ model + number of agents
                 │
                 ▼
               cost range, or "no entry to go on"
```

## The numbers

No measurement on record.

## How it was tested

Nobody tested it, as far as the records show.

## Where it broke

No failure on record.

## Worth keeping

Quote cost from your own past runs of the same model, and show how many agents and failures the quote rests on.
The cost is what agents reported. A launch's load check is extra.
Recorded seconds add up each agent's time. They are not time on the clock.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-31 | born | 474 | add, list and estimate: history lines from receipts, cost quotes per model |
| 2026-12-31 | better | 493 | Also reads run_worker.py receipts; adds another refusal for indistinguishable runs |

### Every version on record: 2

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 2274 | 2026-12-31 | 493 | `git show b5f0c4f312:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/playbook.py` |
| 2398 | 2026-12-31 | 474 | `git show 2e9097e31c:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/playbook.py` |

### What the old guides said about it: 16 lines

Commands here are the old ones, kept to read.

- **rule:** Seed figures are "as reported" (hand-written, not from receipts; prices and models have moved): a first guess, replaced by your own runs (playbook-seed.md, number 2392)
- **procedure:** Use the seed: copy wanted lines to your own file outside plugin and checkout, or `python -I -B scripts/playbook.py list --file references/playbook-seed.md` and `estimate --file references/playbook-seed.md --model sonnet --kind doer --agents 19` (playbook-seed.md, number 2392)
- **rule:** Entries lacking `agents`, `cost_usd`, `costed` give no estimate; kind=oneshot is run_oneshot.py, doer run_tool_worker.py, staged run_chain.py; unrecorded fields are left out (playbook-seed.md, number 2392)
- **rule:** Playbook = one dated line per useful run (slice, model, prompt shape, cost, misses); read when planning and quote expected cost; calls no model, starts no agent (playbook.md, number 2272)
- **rule:** Keep it outside plugin and any Git checkout as it holds run history; `add` refuses inside (exit 2) unless `--allow-inside`; folder must exist, file made on first add (playbook.md, number 2272)
- **procedure:** From the skill folder: `python -I -B scripts/playbook.py list --file "PLAYBOOK.md" --model haiku --last 5` and `estimate --file "PLAYBOOK.md" --model haiku --agents 40`; list is oldest first, `--model` substring, `--kind oneshot\\|doer`, `--last N`, `--json`; estimate takes `--kind`, `--json` (playbook.md, number 2272)
- **rule:** Estimate: each entry's cost / agents that reported one, lowest/middle/highest × `--agents`; prints range, entry count, agents behind, costed and failed; warns it may be low when some lack cost (timed-out may be dear) (playbook.md, number 2272)
- **rule:** Entries costing 0 are excluded and counted (limit/login refusals); mixed-model entries used with a warning; no entry: exit 1, run a small sample first (playbook.md, number 2272)
- **rule:** Quote is a guess, not a cap; omits load check and `--skill` discovery; bigger packets/longer tasks cost more; still set `--budget-usd` and `--cap-usd`; add `--kind` when reader and doer entries both match (playbook.md, number 2272)
- **procedure:** Add when user confirms usefulness or a run taught something, and tell the user: `add --file "PLAYBOOK.md" --from-results "WORK/answers/results.jsonl" --note "…"`; reads run_oneshot.py results.jsonl or run_worker/run_tool_worker `--out`; note kept on one line (playbook.md, number 2272)
- **rule:** `add` takes the latest run; `--run-id ID` or `--all-runs`; duplicate run refused exit 2 (edit by hand); `--model`, `--kind`, `--date YYYY-MM-DD` override (playbook.md, number 2272)
- **rule:** Old worker files lack run IDs: repeated folder/packet gives exit 2 (split or `--all-runs`), else counted as one run; same agents/cost as existing warns but adds (playbook.md, number 2272)
- **rule:** Playbook must be UTF-8; otherwise refused exit 2, file unchanged (playbook.md, number 2272)
- **rule:** Line: `- DATE \\| kind \\| model \\| agents \\| answered \\| failed \\| [not_sent] \\| cost_usd \\| costed \\| seconds \\| median_in \\| median_out \\| run \\| note:`; model = all IDs joined `+` (swap, check); agents = reached a model; not_sent = over cap, unreadable, no start, post-limit; seconds = summed agent time, not clock; missing fields omitted; doer summaries lack times, tokens, run ID (playbook.md, number 2272)
- **rule:** Other lines are ignored; one line per entry; indented or `*`/`+` bullets read; unreadable dated lines or costed>agents are named on stderr and left out (playbook.md, number 2272)
- **rule:** Exits: 0 done; 1 no costed entry above 0; 2 bad argument, unreadable/non-UTF-8, refused path, duplicate or inseparable runs (playbook.md, number 2272)
