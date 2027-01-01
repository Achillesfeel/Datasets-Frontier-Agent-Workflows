# Stage 4: Send

**Start bare agents, give each one its packet, and collect the answers.**

```text
 PACKETS
   │
   ▼
 calibrate ──► how many this PC can run at once
   │
   ▼
 bare ──► a model with almost nothing loaded
   │
   ├─ no tools, one answer ──► swarm ─► run_worker ─► run_oneshot
   └─ has tools, own folder ─► run_tool_worker
   │
   ▼
 ANSWERS, with the cost of each
```

Cheap and wide. An answer coming back is not proof that it is right, which is what the next stage is for.

## The scripts, in the order they were born

| Script | What it does | Born | Its job today | Does it help? |
|---|---|---|---|---|
| [`swarm.py`](../scripts/swarm.md) | Sends many small AI workers to check small pieces of code at once | 2026-10-22 | loop.py | thin: one or a few runs |
| [`run_worker.py`](../scripts/run_worker.md) | It sent ready-made bundles of text to Claude helpers with no tools, side by side, and checked each answer | 2026-11-27 | send.py | thin: one or a few runs |
| [`run_tool_worker.py`](../scripts/run_tool_worker.md) | It runs several separate Claude agents with tools, side by side, each in its own folder | 2026-11-28 | doers.py | thin: one or a few runs |
| [`bare.py`](../scripts/bare.md) | Shared safety and set-up parts used by the scripts that start worker agents | 2026-12-04 | loop.py | thin: one or a few runs |
| [`run_oneshot.py`](../scripts/run_oneshot.md) | Sends prepared text bundles to agents with no tools: one question, one answer each | 2026-12-04 | send.py | thin: one or a few runs |
| [`calibrate.py`](../scripts/calibrate.md) | It suggests how many agents to run at once on your computer | 2026-12-04 | nothing | thin: one or a few runs |

## What does it today

| Script | What it does |
|---|---|
| [`send.py`](../today/send.md) | Asks one question about many files at once, using many AI helpers that have no tools |
| [`doers.py`](../today/doers.md) | Sends AI helpers, each with tools and a folder, to do a whole job |
| [`crew.py`](../today/crew.md) | It keeps bare AI helpers (no tools) loaded, so each can answer, be wiped and take the next job |
| [`trace.py`](../today/trace.md) | It sends small AI helpers (Haiku) to answer questions about a project's code |

[Back to the map](../THE-MAP.md)
