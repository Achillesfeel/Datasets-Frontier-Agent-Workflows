# `guess.py`

**A helper that guesses up to two skills from your message, even with typos.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 4 Dec 2026 | 54 lines at first, at most 64 | 7 numbers listed | Restored 7–8 Dec to serve the `route.py` hook; removal later proposed, none on record |

## How it works

```text
your message
   │
   ▼
route.py hook (runs when you send a message)
   │
   ▼
guess.py ◄── small trained word list
   │
   ├─ never offers: send, mail-desk:mail, merge, flywheel
   ▼
up to 2 skill guesses
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Skills the whole router loaded unprompted, per 100 of the owner's messages (not a test of `guess.py` alone) | 9.3, after unhooking | 16.2, while it ran |

## How it was tested

**1. Skill loads with the router on and off, date not recorded**
- **Tested on:** the owner's messages; how many is not recorded
- **Against:** the time after unhooking
- **Run by:** not recorded
- **Judged by:** unprompted skill loads per 100 messages
- **Result:** 16.2 while it ran, 9.3 after unhooking
- **Falls short:** does not show the loads were right or helpful, or that `guess.py` caused the gap. Its own accuracy was not measured.
- **Verdict:** can't tell
- **Source:** commit e888f6d8

## Where it broke

- Number 4467 fixed long-text and quiet-name problems.
- Number 4347 added handling for folded and dead skills.
- What went wrong, and how the fixes were tested, is not recorded.

## Worth keeping

The part to look at is the typo-friendly guess of up to two skills. Whether it helps has not been shown either way.

---

## The full record

**Not a hook: `guess.py` is a helper that the `route.py` UserPromptSubmit hook uses to guess up to two skills from a message, typos included, using a small trained word list (number 1523).**
It first appeared 4 Dec (number 1523), was unhooked and moved out around 5 Dec, came back 7–8 Dec when the owner said yes to restoring it (ADR-0010), then gained folded and dead skill handling (number 4347) and long-text and quiet-name fixes (number 4467); removal was later proposed, and the packet shows no removal after the restore.
Last version is number 4460 (24 Dec, only a comment changed); it never offers `send`, `mail-desk:mail`, `merge` or `flywheel`, and its own accuracy was not measured (the router's unprompted skill loads were 16.2 per 100 of the owner's messages while it ran, 9.3 after unhooking) (commit e888f6d8).
