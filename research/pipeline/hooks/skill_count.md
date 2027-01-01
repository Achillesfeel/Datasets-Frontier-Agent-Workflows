# `skill_count`

**It counts how often each skill was loaded, using the log made by `skill_log.py`.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 5 December 2026 | 80 lines at first, at most 80 | 3 | Run by hand. Latest version is 65 lines |

## How it works

```text
skill_log.py
     │ writes
     ▼
log of skill loads (in the running user's home by default)
     │
     ▼
skill_count  ◄─ run by hand (last 21 days by default)
     │
     ▼
for each skill:
     ├─ number of loads
     ├─ number of chats
     └─ number of accounts
```

It is a helper, not a hook. No event starts it, and it says nothing to the chat.

## The numbers

No measurement on record.

## How it was tested

**1. Logger and counter tests, date not recorded**
- **Tested on:** `skill_log.py` and `skill_count` as one set
- **Against:** not recorded
- **Run by:** not recorded
- **Judged by:** tests passed
- **Result:** 63 of 63 passed, for the whole set. Conditions not recorded
- **Falls short:** no separate score for the counter. It does not show that the counts helped anyone
- **Verdict:** only shows that it runs
- **Source:** the "Lessons" notes, as cited in this script's record

## Where it broke

No failure on record.

## Worth keeping

Use version 4552 (commit f9371123 covers that period), with `skill_log.py` and its installer.
Reach for it to see which skills get loaded. No real count from it is on record.

---

## The full record

**skill_count: not a hook but a helper,** a script run by hand that counts the skill loads logged by `skill_log.py`, per skill: loads, chats and logins, over 21 days by default (number 4060).
It fires on no event and says nothing to the chat; 3743 moved the default log into the running user's home, and 4552 took the log path from `skill_log` (numbers 3743, 4552; commits b8b51534, f9371123 cover those periods).
First number 4060, last and best to reuse number 4552 (my judgement); reuse it with `skill_log.py` and its installer (Lessons), though the packet gives no count it produced, and the 63 of 63 tests are reported for the logger-and-counter set (Lessons).
