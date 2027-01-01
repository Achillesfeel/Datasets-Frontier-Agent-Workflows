# `watch_gate`

**It watched a shared message file and woke the chat when new text arrived.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-12-05 | 26 lines | 1 | Retired 2026-12-12. `gate.py wait` does its job |

## How it works

```text
bus file
   │
   ▼
watch in the background (no model calls)
   │
   ├─ file grows ──► print only the new text ──► exit 0
   │                                             (wakes chat)
   └─ time runs out (3600 s by default) ──► exit 3
```

## The numbers

No measurement on record.

## How it was tested

Nobody tested it, as far as the records show.

## Where it broke

No failure on record.

## Worth keeping

The idea: wait on a file without model calls, then pass on only the new text. For that job now, use `gate.py wait`.

---

## The full record

It watched a bus file without model calls; on growth it printed only the new text and exited 0 to wake the chat, and exited 3 on timeout (default 3600 s) (number 3864). No measurements or lessons are recorded.
Retired to an archive folder on 2026-12-12 on the owner's word (the owner said yes, to retire them), because `gate.py wait` does its job; the installer stopped copying it (commit cb8103fe), and the installed copy `bus-watch.py` was zipped. Only version: number 3864.
