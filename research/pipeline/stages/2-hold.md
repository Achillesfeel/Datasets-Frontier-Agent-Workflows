# Stage 2: Hold

**Read the project off the drive once, keep it in memory, and answer from there.**

```text
 PROJECT on the drive
   │
   ▼
 count ───► what is there, and what is there twice
   │
   ▼
 index + embed ──► meaning worked out, on the graphics card
   │        └─ save: written as it goes, so a stop loses nothing
   ▼
 holder ──► kept in RAM     reservation: locks it, PC stays awake
   ▲
   │ asks
 bridge, bridge_batch ◄── chats and agents
   │
   └──── lane 1.x put one front door on all of this
```

It pays from the second lot of questions on. On a small project, plain word search was quicker.

## The scripts, in the order they were born

| Script | What it does | Born | Its job today | Does it help? |
|---|---|---|---|---|
| [`count.py`](../scripts/count.md) | Counts every file in a folder tree and finds identical copies, with no AI model | 2026-12-04 | files.py | thin: one or a few runs |
| [`embed.py`](../scripts/embed.md) | Turns pieces of text into number lists, fast, so they can be searched by meaning | 2026-12-04 | lane.py | thin: one or a few runs |
| [`index.py`](../scripts/index.md) | It indexes a folder by meaning once, saves it, and redoes only what changed | 2026-12-04 | lane.py | thin: one or a few runs |
| [`save.py`](../scripts/save.md) | Saves indexing progress to disk in small pieces, so a stopped build can carry on | 2026-12-04 | lane.py | thin: one or a few runs |
| [`reservation.py`](../scripts/reservation.md) | It stops other programs changing the saved index, and asks Windows to keep it in memory and the computer awake | 2026-12-04 | nothing | not tested |
| [`holder.py`](../scripts/holder.md) | Keeps a folder's index in memory, so many questions get fast answers | 2026-12-04 | lane.py | thin: one or a few runs |
| [`bridge.py`](../scripts/bridge.md) | It asks an already-running index for code, and checks a quote is really on that line | 2026-12-04 | lane.py | thin: one or a few runs |
| [`bridge_batch.py`](../scripts/bridge_batch.md) | It asks the live code index many read-only questions in one go | 2026-12-05 | lane.py; batch.py combines them in one call | thin: one or a few runs |
| [`lane.py 1.x`](../scripts/lane-1.x.md) | It held a big job's folder open, checked what agents found, and closed with one short page | 2026-12-05 | lane.py | thin: one or a few runs |
| [`index_compare.py`](../scripts/index_compare.md) | It says which files in one folder already exist in another folder or a Git copy, and lists near-copies | 2026-12-31 | files.py --against | not tested |

## What does it today

| Script | What it does |
|---|---|
| [`lane.py`](../today/lane.md) | It reads a project once, keeps it in memory, and answers questions about it |
| [`files.py`](../today/files.md) | Shows what fills a folder, and which files are the same |
| [`prefetch.py`](../today/prefetch.md) | The first call on a job: it loads the project, runs first checks and finds the code nearest your words |

[Back to the map](../THE-MAP.md)
