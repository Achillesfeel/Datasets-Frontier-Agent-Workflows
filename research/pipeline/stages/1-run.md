# Stage 1: Run

**Send many commands or look-ups in one go, so the chat waits once.**

```text
 CHAT knows several commands
   │
   ├─ one at a time ──► wait, wait, wait ... 14.3 s
   │
   └─ all in one call
        │
        ├─► files and commands   worker ─► stage ─► batch
        ├─► GitHub look-ups      gh_batch ─► prefetch 1.x ─► gh
        └─► heavy Python jobs    frontier_capacity says how many
                                 local_pool keeps them running
        │
        ▼
   every answer back together    0.52 s
```

The saving is the waiting between calls. It does not make a command itself run faster.

## The scripts, in the order they were born

| Script | What it does | Born | Its job today | Does it help? |
|---|---|---|---|---|
| [`Claude Boost`](../scripts/claude-boost.md) | The CPU helper. It stopped Windows slowing down the work Claude starts, then put everything back | 2026-11-16 | nothing | proven |
| [`worker.py`](../scripts/worker.md) | It does a whole batch of file jobs in one shell call | 2026-11-19 | batch.py | thin: one or a few runs |
| [`gh_batch.py`](../scripts/gh_batch.md) | It reads many things from GitHub at once, using the existing `gh` login. It only reads | 2026-11-21 | gh.py | thin: one or a few runs |
| [`prefetch.py 1.x`](../scripts/prefetch-1.x.md) | It reads many things from GitHub in one go, using your own GitHub sign-in | 2026-11-28 | gh.py | can't tell |
| [`local_pool.py`](../scripts/local_pool.md) | An old name that passes you to a reusable set of Python workers, now kept in `stage.py` | 2026-12-31 | nothing | thin: one or a few runs |
| [`frontier_capacity.py`](../scripts/frontier_capacity.md) | It suggests how many processes to run for CPU-heavy work | 2026-12-31 | nothing | not tested |
| [`stage.py`](../scripts/stage.md) | Runs many known reads or ordered steps in one call, and keeps what they printed | 2026-12-31 | batch.py | not tested |
| [`pr_table.py`](../scripts/pr_table.md) | Lists every open pull request for chosen owners or repositories in one table, read live from GitHub | 2026-12-31 | gh.py --prs | not tested |

## What does it today

| Script | What it does |
|---|---|
| [`batch.py`](../today/batch.md) | Runs many commands in one call, so the model does not need a turn for each |
| [`gh.py`](../today/gh.md) | Reads many things from GitHub in one go, and never changes anything there |

[Back to the map](../THE-MAP.md)
