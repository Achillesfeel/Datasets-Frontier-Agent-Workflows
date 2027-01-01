# `reservation.py`

**It stops other programs changing the saved index, and asks Windows to keep it in memory and the computer awake.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-12-04 | 102 lines at first, 164 at most | 5 | nothing |

## How it works

```text
index folder + the program holding it (the "holder")
   │
   ├─► lock finished files ──► others can read, not change
   ├─► one add-only handle ──► new file records go in here
   ├─► ask to keep in RAM ───► less chance of being paged out
   └─► ask for no sleep ─────► computer stays awake
   │
   ▼
notes on what worked and what was refused
   │
   ▼
holder ends ──► all holds released
(not Windows: nothing locked, records still added)
```

## The numbers

No measurement on record.

## How it was tested

Nobody tested it, as far as the records show.

## Where it broke

On 2026-12-23 the sleep request needed a fix.
It was moved to its own thread.
The same day, a change let file records still be added when there is no lock handle.

## Worth keeping

The file lock: use it when others need to read an index but must not change it (Windows only, not proven by a recorded test).
Check the notes, because Windows can refuse part of the request.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-04 | born | 102 | Locks index files, holds one append handle, pins memory, blocks sleep. Windows only. |
| 2026-12-23 | bloat | 108 | 06:49: notes for refused reservations; blocked() tests existing files without creating them. |
| 2026-12-23 | better | 118 | 09:35: records still append without a handle; clearer write errors. |
| 2026-12-23 | bloat | 163 | 14:43: sleep request fixed to its own thread; lock test and notes grew much. |
| 2026-12-28 | same | 164 | Docstring only: bridge replaces tunnel, and reservations can be partly refused. |

### Every version on record: 5

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 194 | 2026-12-04 | 102 | `git show 70ccd2136a:skills/datasets-frontier-prefetch/scripts/reservation.py` |
| 3186 | 2026-12-23 | 163 | `git show 16ac0908d4:skills/datasets-frontier-prefetch/scripts/reservation.py` |
| 3264 | 2026-12-23 | 118 | `git show a49cc0d741:skills/datasets-frontier-prefetch/scripts/reservation.py` |
| 3442 | 2026-12-23 | 108 | `git show b17f8a3c28:skills/datasets-frontier-prefetch/scripts/reservation.py` |
| 2920 | 2026-12-28 | 164 | `git show ea562de877:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/reservation.py` |
