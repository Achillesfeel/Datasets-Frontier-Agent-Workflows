# Stage 6: Build

**Join the stages, cheapest model first, and go round until it is right.**

```text
 YOUR ASK
   │
   ▼
 HAIKU many ──► SONNET fewer ──► OPUS few ──► FABLE one
   ▲                                             │
   └────────── not right yet, go round ──────────┘
                                                 │ right
                                                 ▼
                                              ONE RESULT

 run_chain   reads many files, hands back exact edits
 workflow    one change, with a test that has to pass
 engine      hundreds of small agents, kept loaded
 do          one question in, one checked answer out
 frontier    one front door for all of them
```

The full builder came out of this stage.

## The scripts, in the order they were born

| Script | What it does | Born | Its job today | Does it help? |
|---|---|---|---|---|
| [`run_chain.py`](../scripts/run_chain.md) | Runs teams of AI agents over many files, checks their quotes and edits by script, then applies the edits | 2026-12-05 | loop.py | thin: one or a few runs |
| [`workflow.py`](../scripts/workflow.md) | Paid AI workers draft a change to text files, check it, and never apply it | 2026-12-22 | loop.py with --root and --check | thin: one or a few runs |
| [`engine.py`](../scripts/engine.md) | Keeps AI workers loaded, sends them in waves, and filters their answers to one ranked list of about 10 | 2026-12-31 | loop.py | not tested |
| [`do.py`](../scripts/do.md) | You give it one question or job, and it gives back a checked answer or a tested code change | 2026-12-31 | loop.py | thin: one or a few runs |
| [`frontier.py`](../scripts/frontier.md) | One front door to every tool in two plugins, plus one folder for each job | 2026-12-31 | loop.py | only shown to run |

## What does it today

| Script | What it does |
|---|---|
| [`loop.py`](../today/loop.md) | You ask for one thing. Several models work on it in rounds until it passes, or it hands back the best so far |
| [`build.py`](../today/build.md) | Takes one request and makes one finished thing, in ten steps |

[Back to the map](../THE-MAP.md)
