# `hook.py`

**It fetches project facts and matching code for a chat, without being asked.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2027-01-01 (pull request #11, release 1.2.0) | not recorded | not recorded | on in every chat, unless switched off |

## How it works

```text
chat opens or message sent
 │   switched off, or a worker agent? ──► nothing
 │   not in a project? ──► nothing
 ├─ chat opens ─► start holding project in memory (lane.py)
 │                │
 │                ▼
 │             add where it stands + last 5 saved changes
 └─ message ───► too short, or starts / ! < ? ──► nothing
                  │
                  ▼
               ask lane.py for nearest code (1.5 s limit)
                  ▼
               add up to 3,000 characters to the message
error inside the hook ──► the message still goes through
```

## The numbers

No measurement on record.

## How it was tested

**1. Fetches and stays out of the way, date not recorded**
- **Tested on:** a made-up shop project with three files, on Linux and Windows, with a stand-in for the models
- **Against:** nothing
- **Run by:** a script, no real model
- **Judged by:** pass or fail
  - the right text appears, or nothing appears
  - no error output
- **Result:** the test checks these cases:
  - says nothing before the project is held
  - reports where things stand when a chat opens
  - finds the matching file for a message about it
  - stays quiet for an unrelated message, a command, or when switched off
- **Falls short:** does not show that it makes chats faster, cheaper or better. The packet has no test of a slow or failing fetch.
- **Verdict:** only shows that it runs
- **Source:** `test_the_hooks_fetch_and_never_get_in_the_way`

## Where it broke

No failure on record.

## Worth keeping

Fetch quietly: never ask, block or remind.
If it is slow or fails, let the message through.
Use it when a chat could start with the right code already in front of it.

---

## The full record

- **The code:** [`hook.py`](../../../plugins/frontier-loadout/scripts/hook.py)
- **Every change to it:** `git log --follow -- plugins/frontier-loadout/scripts/hook.py`
- **Its tests:** [`tests/test_it_works.py`](../../../tests/test_it_works.py), which use a stand-in for the models
