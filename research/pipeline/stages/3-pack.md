# Stage 3: Pack

**Put everything a job needs in one file, so nobody goes looking.**

```text
 THE JOB
   │
   ├─ you can name the file or line ──► packet + around
   │                                    code, callers, tests
   ├─ you can only describe it ───────► meaning_packet
   ├─ whole listed files ─────────────► job_packet
   ├─ a big folder, in outline ───────► folder_packet
   ├─ every line of many files ───────► doc_packets, chunk_packets
   ├─ follow the calls ───────────────► build_slice_packet
   └─ many short questions ───────────► questions
   │
   ▼
 ONE FILE ──► a bare agent
```

A job packet held about half of the other files a change went on to touch. Much better than without, and still not all.

## The scripts, in the order they were born

| Script | What it does | Born | Its job today | Does it help? |
|---|---|---|---|---|
| [`build_slice_packet.py`](../scripts/build_slice_packet.md) | It gathers the code around one named function or line range into a size-limited bundle for an agent to read | 2026-11-26 | pack.py | can't tell |
| [`chunk_packets.py`](../scripts/chunk_packets.md) | Cuts chosen lines, or a whole folder of code, into small bundles for AI readers that cannot open files | 2026-11-27 | pack.py; lane.py read for exact ranges | can't tell |
| [`packet.py`](../scripts/packet.md) | Puts the code and tests that a task note names into one file for an agent | 2026-12-04 | pack.py | proven |
| [`meaning_packet.py`](../scripts/meaning_packet.md) | It picks the code a plain-words bug report is probably about, when the report names no file | 2026-12-04 | pack.py with words | thin: one or a few runs |
| [`folder_packet.py`](../scripts/folder_packet.md) | It packs a folder overview into one size-limited text file, for an AI reader with no tools | 2026-12-04 | pack.py --fill packs whole files and files.py shows sizes; n | thin: one or a few runs |
| [`job_packet.py`](../scripts/job_packet.md) | It packs a list of whole files into one numbered document, with a separate copy of each file | 2026-12-22 | pack.py --whole | only shown to run |
| [`questions.py`](../scripts/questions.md) | Groups short code questions for fewer readers, then checks their quotes on your own computer, with no model | 2026-12-22 | send.py | only shown to run |
| [`around.py`](../scripts/around.md) | It gathers the code and history around a job before the work starts | 2026-12-24 | pack.py | not tested |
| [`doc_packets.py`](../scripts/doc_packets.md) | Packs a folder's text files into bundles for an AI reader that has no tools to open files | 2026-12-31 | pack.py --fill | not tested |

## What does it today

| Script | What it does |
|---|---|
| [`pack.py`](../today/pack.md) | It gathers what one job needs into one file that a bare agent can read |

[Back to the map](../THE-MAP.md)
