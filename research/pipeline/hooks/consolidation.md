# `consolidation`

**The installer that set up a start-of-session reminder called `consolidation-due.py`.**

| Born | Size | Versions | Now |
|---|---|---|---|
| not recorded (first record: number 4037) | not recorded | count not recorded (numbers 4037, 3936, 3881, 3725 are on record) | reminder retired 28 Dec 2026; replaced by a newer one (name not recorded) |

## How it works

```text
install_consolidation.py ─ also has: --check, --remove
 │
 ├► copies consolidation-due.py (the reminder)
 ├► copies consolidate.py
 └► adds a startup | resume | clear entry to each account
          │
          ▼
 session starts ► reminder ("consolidation-due" switches it off)
```

## The numbers

No measurement on record.

## How it was tested

Nobody tested it, as far as the records show.

## Where it broke

- Date not recorded: the reminder's gather step "never ran to the end". No fix on record; the reminder was retired on 28 Dec 2026.

## Worth keeping

The installer pattern: one script to add, check and remove a hook, with an off switch (number 3725).
The owner agreed to retire the reminder because the new one is simpler and better.

---

## The full record

It copied the reminder and `consolidate.py`, added a `startup|resume|clear` entry to each login, and had `--check`, `--remove` and a `consolidation-due` off switch (number 3725); later versions changed only the login names, home folder and login list (number 3936, number 3881, number 3725).
The reminder was retired on 28 Dec 2026, the owner agreeing to retire the old one because the new one is simpler and better; its gather "never ran to the end".
