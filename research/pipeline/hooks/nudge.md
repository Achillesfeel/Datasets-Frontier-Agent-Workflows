# `nudge`

**An installer (`install_nudge.py`) that put the Prefetch nudge on each login; it is not itself a hook.**

| Born | Size | Versions | Now |
|---|---|---|---|
| not recorded (first number 4056) | not recorded | not recorded (last number 3615) | Nudge off since 23 Dec 2026; `skill_nudge.py` took its place 25 Dec |

## How it works

```text
install_nudge.py
   │
   ▼
Read one list of logins
   │
   ▼
Put prefetch_nudge.py on each login (no-shell entries)
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Times the nudge was followed, in the owner's chats (date of count not recorded) | not recorded | 0 of 29 |

## How it was tested

**1. Was the nudge followed, date not recorded**
- **Tested on:** the owner's chats
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** times the nudge was followed
- **Result:** 0 of 29 in the owner's chats
- **Falls short:** tests the nudge it installed, not the installer. Does not show why it was not followed, or anything outside those chats.
- **Verdict:** thin
- **Source:** the hook or helper page for `nudge`

## Where it broke

The Prefetch nudge it installed was followed 0 times in 29 in the owner's chats and was switched off on 23 Dec 2026; `skill_nudge.py` took its place on 25 Dec.

## Worth keeping

not recorded

---

## The full record

**nudge: not a hook but an installer** (`install_nudge.py`), which puts `prefetch_nudge.py` on each login; first number 4056, last number 3615.
It changed to no-shell entries (number 3999), added `Write` for the script list note (number 3895), read one list of logins (number 3737) and dropped `Write` (number 3615).
The Prefetch nudge it installed was switched off on 23 Dec 2026 after being followed 0 times in 29 in the owner's chats, and `skill_nudge.py` took its place on 25 Dec.
