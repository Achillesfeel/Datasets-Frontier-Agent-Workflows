# skill_log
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
