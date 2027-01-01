# `serve.py`

**It starts with every chat and adds five tools beside Bash: burst, find, ask, write and fix.**

| Born | Size | Versions | Now |
|---|---|---|---|
| Not recorded (in pull request #11, 2027-01-01, release 1.2.0) | First size and largest size not recorded | Not recorded | On when the plugin is on |

## How it works

```text
Chat ── JSON lines ──► serve.py
                         │
   ┌─────────────────────┴───────────────────┐
   ├─ burst ► batch: commands and file reads
   ├─ find ─► lane + pack: finds code
   ├─ ask ──► cheap agents answer questions
   ├─ write ► fresh agent writes a piece
   └─ fix ──► tries a fix in a copy
                         │
   ask, write, fix: US$2 cap per chat by default;
   FRONTIER_CAP_USD changes it
                         ▼
                 result back to chat
```

## The numbers

No measurement on record.

## How it was tested

**1. Two real chats, recorded 2027-01-01**
- **Tested on:** two real chats on Linux; the jobs are not recorded
- **Against:** nothing
- **Run by:** model not recorded
- **Judged by:** whether the chat used the helper without being asked
- **Result:** both chats used it early on
- **Falls short:** does not show it saved time or money, or gave better work
- **Verdict:** can't tell if it helps; thin evidence that chats pick it up
- **Source:** pull request #11

**2. Automatic test of all five tools, date not recorded**
- **Tested on:** a made-up three-file shop project, on Linux and Windows
- **Against:** expected replies
- **Run by:** a script, with a stand-in for the models
- **Judged by:** pass or fail checks, including that `burst` refuses a `git push` and `fix` leaves the project file unchanged
- **Result:** the checks are written down; this run's pass or fail output is not recorded
- **Falls short:** no real model, no real project, and the US$2 limit is not pushed to its edge
- **Verdict:** only shows that it runs
- **Source:** `test_the_helper_gives_a_chat_its_five_tools`

## Where it broke

No failure on record.

## Worth keeping

One place for five jobs, so a chat can reach the scripts as tools.
Use `burst` when you already know several commands or files.
The shared cap (US$2 by default; `FRONTIER_CAP_USD` changes it) holds money aside while paid jobs run side by side.

---

## The full record

- **The code:** [`serve.py`](../../../plugins/frontier-loadout/scripts/serve.py)
- **Every change to it:** `git log --follow -- plugins/frontier-loadout/scripts/serve.py`
- **Its tests:** [`tests/test_it_works.py`](../../../tests/test_it_works.py), which use a stand-in for the models
