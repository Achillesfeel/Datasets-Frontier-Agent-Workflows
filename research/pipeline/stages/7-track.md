# Stage 7: Track

**Know what is still running, what it cost, and what worked.**

```text
 A RUN
   │
   ├─► alive      is it still going?
   ├─► spend      tokens, dollars, which skills were read
   └─► playbook   keeps the good runs, prices the next one
   │
   ▼
 db ──► all of it in one place today
```

## The scripts, in the order they were born

| Script | What it does | Born | Its job today | Does it help? |
|---|---|---|---|---|
| [`spend.py`](../scripts/spend.md) | Counts what Claude Code runs used: tokens, list-price cost, skill files read, and a small spending record | 2026-12-31 | db.py --runs | not tested |
| [`playbook.py`](../scripts/playbook.md) | It logs useful agent runs, one line each, and quotes the cost of the next lot | 2026-12-31 | db.py --runs and --sql | not tested |
| [`alive.py`](../scripts/alive.md) | Says whether a long job is still running, and can wait for it to end | 2026-12-31 | nothing | not tested |

## What does it today

| Script | What it does |
|---|---|
| [`db.py`](../today/db.md) | It searches what has been measured and learnt, and lists your own past runs |

[Back to the map](../THE-MAP.md)
