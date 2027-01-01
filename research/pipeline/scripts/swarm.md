# `swarm.py`

**Sends many small AI workers to check small pieces of code at once.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 22 October 2026 | 317 lines at first, at most 998 | 10 | `loop.py` is listed as its home today. `tools/swarm.py` became a short pointer to a shared copy |

## How it works

Drawn from the first version. Later changes are not drawn.

```text
Python code
   ▼
Cut into small pieces (functions and classes)
   ▼
One Claude worker per piece (subscription, no API key)
   ├─ bare ──────► findings
   └─ crosstalk ─► bare wave first
                      ▼
          Second wave on pieces whose
          call neighbours had findings
   ▼
Results, summary and a list of pieces with no answer

Patch: a separate, later run
Findings file
   ▼
One worker per finding ─► one fix each
   ▼
One packaged patch: dry run, live or undo
```

## The numbers

No measurement on record.

## How it was tested

Nothing on record tests whether it helps: not speed, token cost or bugs found.

**1. Sign-in in the cloud, 22 October 2026**
- **Tested on:** the renamed token setting, in a cloud session
- **Against:** the old name, which the cloud removes before a session starts
- **Run by:** not recorded
- **Judged by:** whether sign-in worked
- **Result:** the renamed setting was confirmed working in the cloud
- **Falls short:** says nothing about the quality of reviews or patches
- **Verdict:** only shows that it runs
- **Source:** lesson note "Cloud drops Claude token variable"

**2. Who pays for the workers, record of 22 October 2026**
- **Tested on:** the code that sets up each worker
- **Against:** paying by API key
- **Run by:** not recorded
- **Judged by:** API key removed, subscription token passed in
- **Result:** marked "proven" for the code, but only "reported" for actual runs
- **Falls short:** no automatic test yet proves the key is removed. No saving was measured
- **Verdict:** thin
- **Source:** `research/billing-switch-proof-2026-12-28.md`, line 762

## Where it broke

- 22 October 2026: the cloud dropped the token setting. Fixed with a new name, but an older setup guide still gives the old one.
- Date not recorded: `crosstalk --findings` never reads the file and starts a new paid run. No fix on record.
- Date not recorded: `prove --paths` outside the default folders can send workers to files that are not there. No fix on record.

## Worth keeping

- Small pieces, one worker each, no tools: designed to save tokens, saving not measured.
- Reach for it for chunked code review with one combined patch.
- Run `check` first. If it fails, tell the owner and do not work around it.
- Swarm runs still count as paid work, even on the subscription.
- The old launchers need `--allow-paid-workers`.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|

### Every version on record: 8

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 4721 | 2026-10-22 | 318 | private original |
| 4722 | 2026-10-31 | 999 | private original |
| 6601 | 2026-11-06 | 16 | private original |
| 4720 | 2026-11-08 | 870 | private original |
| 4718 | 2026-11-09 | 998 | private original |
| 4719 | 2026-11-09 | 998 | private original |
| 4716 | 2026-11-19 | 998 | private original |
| 6600 | 2026-11-22 | 15 | private original |
