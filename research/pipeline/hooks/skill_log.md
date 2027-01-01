# `skill_log`

**It quietly writes one line each time a skill is loaded.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 5 Dec 2026 | 100 lines at first, 162 at most | 9 | On (listed "Live"). An "off for now" note from 8 Dec is still open. Installed on all 3 accounts on 13 Dec. Found in settings on all 3 on 16 Dec |

**8 Dec: the owner ruled to keep it, while other hooks were removed.**
Why: the owner was still assessing how often their skills from the rebuild are used.

## How it works

```text
Chat loads a skill          Person types /name
        └──────────┬──────────────┘
                   ▼
         Switched off? ──► yes: stop
                   ▼ no
   Work out the account (paying body first, folder second)
                   ▼
   Take a lock (wait 2 s at most, then write anyway)
                   ▼
   Add 1 line: time, account, chat, skill, who, how
                   ▼
   Says nothing, blocks nothing ──► counted later by hand
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Lines lost when 12 writes landed at once (11 Dec) | 1 lost with no lock (another record says "1 of 13") | All 12 kept with the lock |

How often skills get used, going by this log: not measured on record.

## How it was tested

**1. Many writes at once, 11 Dec**
- **Tested on:** 12 writes to the log at the same moment
- **Against:** the same log with no lock
- **Run by:** not recorded
- **Judged by:** lines kept
- **Result:** 1 line lost without the lock, none with it
- **Falls short:** small count, and the two records differ (12 or 13 lines)
- **Verdict:** thin. It does show a real loss and that the lock helped in this test
- **Source:** commit 595e69f2, number 3913

**2. Lock proof tests across several hooks, date not recorded**
- **Tested on:** several hooks, including runs before and after the lock
- **Against:** no lock
- **Run by:** not recorded
- **Judged by:** checks passed out of 4
- **Result:** 3/4, 3/4 and 2/4 before, 4/4 each after
- **Falls short:** which figure belongs to this hook is not recorded
- **Verdict:** can't tell for this hook on its own
- **Source:** commit 595e69f2

**3. Code test set, date not recorded**
- **Tested on:** the hook's tests, including 16 copies writing at once
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** pass or fail
- **Result:** 63 of 63 passed
- **Falls short:** does not show the log helps the owner judge skill use
- **Verdict:** only shows that it runs
- **Source:** not recorded

**4. Catching a typed /name, date not recorded**
- **Tested on:** made-up input
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** whether the typed skill was caught
- **Result:** passed
- **Falls short:** not tried live. It is also untested whether a typed skill gets logged twice
- **Verdict:** only shows that it runs
- **Source:** number 4061

## Where it broke

- 11 Dec: writes at the same moment lost a line. Fixed with a lock.
- 11 Dec: a fresh install put back old hooks from before fixes. Fixed by using the installed copies as the source.
- 13 Dec: the install pointed at an old user, so the live accounts did not change. Fixed.
- 25 Dec: desktop app chats were logged under the wrong account. Fixed, but an unknown paying body still falls back to the folder name.
- 31 Dec: the note inside the code still says the account comes from the folder. No fix on record.

## Worth keeping

Logging with no model, so no chat has to remember to do it.
Catching typed /name as well as chat loads (tested with made-up input only).
A short lock when many chats share one file: wait 2 s at most, then write anyway.

---

## The full record

**What it was for:** A hook logs every load (number 4061). The owner said they were still assessing how often their skills from the rebuild are used.
**Fires on:** PostToolUse for tool Skill; UserPromptExpansion with expansion_type slash_command (number 4061). **Does:** neither notes, asks nor blocks. It silently appends one line per skill load to a TSV file and always exits 0 (number 4561).
**The words it says:** none, in first and last versions ("It never prints anything") (number 4061, number 4561).
Line written: time, login, chat, skill, by (agent or chat), how (tool or typed) (number 4561).
File header: `time\tlogin\tchat\tskill\tby\thow` (number 4561).
**Its settings and switch:**
Switch: `"skill-log": "off"` in switches.json beside the script (number 4561).
Log path: SKILL_LOG_FILE, else "log" in skill-log.json, else `skill-loads.tsv` under the user's home (number 4561).
The first version's default was `skill-loads.tsv` under one fixed user's home (number 4061).
Counter: `skill_count.py --days 21`, run by hand.

**How it went:**
5 Dec: added with source, tests and installer (number 4061; commit 37ac7c82).
8 Dec: login folder names changed to match renamed account folders (number 3954; commit 2f04af51, c1ebd1df).
8 Dec: ruled kept while other hooks were removed. The settings register also records "off for now" (the owner's step).
11 Dec: grew a file lock, because every login writes the same file; installed on the owner's word (number 3913; commit 595e69f2).
13 Dec: login list dropped and the name taken from the folder; default path moved to the user's home (number 3744; commits 61e6cd32, b8b51534).
13 Dec: a version with the old default path appears again; the packet does not say why (number 3765).
13 Dec: new skill-log installed on the 3 logins from the card "Install all 4".
24 Dec: "The owner's decision" wording removed and home path restored (number 4591; commit 42afa4d1 reworded old choices).
25 Dec: wording put back (commit 1678693c). Login now comes from the paying organisation id first, folder second, because desktop app chats got the wrong name (number 4573; commit 3b0d6d17).
26 Dec: another login's organisation id added (number 3586; commit 317893d7).
31 Dec: only a comment's path to logins.json changed (number 4561).
The docstring still says the login comes from the folder, which is no longer the first source (number 4561).

**What was measured:**
Tests: 63 of 63 passed, including 16 hooks writing at once.
Unlocked log, simultaneous writes: lost 1 of 12 lines; with the lock all 12 were kept.
Another entry gives the loss as "1 line of 13" with 12 writes at once.
Lock proof tests across several hooks: 3/4, 3/4, 2/4 before, 4/4 each after; which figure is skill-log's is not said (commit 595e69f2).
A typed skill also firing PostToolUse: not tested live.
How often skills were used, from this log: not measured in the packet.

**What they ruled:**
Date not given in the packet: a hook logs every load (number 4061).
8 Dec (date from Lessons), 03:15Z: the owner said to keep skill-log, as they were still assessing how often their skills from the rebuild are used.
8 Dec, recorded without the owner's exact words: "skill log **off for now**" (the owner's step).

**State at the end:** on, going by the latest records: listed "Live".
It was found in settings on all 3 logins on 16 Dec.
Whether the "off for now" command was ever run is left open.

**Worth keeping:**
Worked: logging with no model and nothing for a chat to remember (number 4061).
Worked: UserPromptExpansion catches typed /name, which bypasses PreToolUse (number 4061). This was passed with fake input only.
Worked: a lock in the temp folder, waiting at most 2 s and then writing anyway, so it never hangs a chat or drops its line (number 3913).
Wrong: simultaneous writes without a lock lost a line (commit 595e69f2).
Wrong: naming the account from the folder logged app chats billed to one login as another login (number 4573). An unknown organisation id still falls back to the folder (number 4561).
Wrong: the installer and default path pointed at the old Windows user, so an install changed nothing on the live logins (commit b8b51534).
Wrong: a fresh install from the repo source put back pre-fix hooks, until the installed copies were taken as the sources (commit 595e69f2).

**Where:** first number 4061; best number 4561; last number 4561.
