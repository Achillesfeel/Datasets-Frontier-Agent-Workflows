# `habit_notes.py`

**It showed the AI one of the owner's working rules when it used a matching tool.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 12 Dec 2026 | 236 lines | 1 | Retired 23 Dec, removed 24 Dec 2026. No replacement hook named |

## How it works

```text
AI is about to use a tool (command, read, edit, message)
   │
   ▼
Is it switched off? ─── yes ──► nothing
   │                  (Python still starts on each matching
   │                   call; to stop that, remove the entry
   │ no                from each settings.json)
   ▼
Does it match a rule? ── no ──► nothing
   │                  (an unreadable command gets no command
   │                   note, but a PowerShell call with an
   │                   unclosed quote can still get the
   │ yes               PowerShell note)
   │              (some general notes: once a chat only)
   ▼
Short note arrives with the tool's result
   ├─ so it cannot stop that call (timing not verified)
   └─ never blocks, asks or changes anything
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Start-up time (conditions not recorded) | 107 ms, plain Python alone | 218 ms, with this script |
| Told a chat something it could not know (all five note hooks together) | not recorded | 1 in 1,290 outputs |

Whether the notes changed what the AI did: not measured.

## How it was tested

**1. Audit of the five note hooks, date not recorded**
- **Tested on:** outputs from five note hooks, this one included
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** how often a chat was told something it could not know
- **Result:** 1 time in 1,290 outputs, for all five together
- **Falls short:** no figure for this script alone. Does not show if notes helped
- **Verdict:** can't tell
- **Source:** hook audit; line or commit not recorded

**2. Speed check, date not recorded**
- **Tested on:** the script's run time
- **Against:** plain Python doing nothing
- **Run by:** not recorded
- **Judged by:** milliseconds
- **Result:** 218 ms against 107 ms. Machine and load not recorded
- **Falls short:** shows the cost, not the benefit
- **Verdict:** thin
- **Source:** not recorded

**3. Code tests, date not recorded**
- **Tested on:** three note scripts, this one included
- **Against:** expected answers
- **Run by:** not recorded
- **Judged by:** tests passed
- **Result:** 44/44, 80/80 and 75/75. Which score is this script's is not clear
- **Falls short:** does not show the notes helped
- **Verdict:** only shows that it runs
- **Source:** not recorded

**4. Install check, 13 Dec 2026**
- **Tested on:** 20 installed hook files and 3 logins
- **Against:** the source files
- **Run by:** not recorded
- **Judged by:** files matching, and hooks being registered
- **Result:** all matched; this one was marked "Live (12 Dec 2026)". Other lessons (undated) say it was never installed
- **Falls short:** records disagree, and it does not show the notes helped
- **Verdict:** can't tell
- **Source:** README; line not recorded

## Where it broke

- Date not recorded: its line-ending check read whole old files, even ones it should never open. Not fixed in its only version; script since removed.
- Date not recorded: it was slow across a wide set of tools. Fix not recorded; script since removed.
- Date not recorded: its pattern triggers missed paths built from variables, and kills inside Python. Fix not recorded; script since removed.

## Worth keeping

- A short rule shown at the matching moment, with nothing blocked. Its effect was not measured.
- For a real ban, use an ask or deny rule (the owner's call). A note cannot enforce it.
- If rebuilding, measure speed first and watch only the tools you need.

---

## The full record

**What it was for:**
It said "one of [the owner]'s working rules at the tool call it is about", taken "from his old memory" (number 3843, docstring).
The packet has no quote from the owner about its purpose.

**Fires on:**
PreToolUse for Bash, PowerShell, Read, Grep, Glob, Edit, Write, Workflow and SendMessage (number 3843).

**Does:**
Notes only. It never blocks, asks or changes a call (number 3843).
The note arrives with the call's result, so it cannot stop that call (number 3843). U37 marked this timing not verified.
A call it cannot read gets no command note. Every failure exits 0 silently (number 3843).
With an unclosed quote, a PowerShell call can still get the `powershell` note (number 3843, code).

**When each note fires** (number 3843, code):
- `closed`: a never-open path in a command word or file path, or in a Glob pattern.
- `admin`: sudo, gsudo, runas, or Start-Process with runas.
- `env`: a bare set, env or printenv; listing `Env:`; or a reference to a `[work service]_` variable.
- `signin`: claude login, logout or setup-token; gh auth login or refresh; gh repo create.
- `guards`: a shell write into a live Claude hooks folder; an Edit or Write there; or an edit of settings.json touching permissions, defaultMode, disableAllHooks or "hooks".
- `walk`: a Write of a script that walks folders and does not mention `never_open`.
- `crlf`: a Write of LF-only text over a CRLF file.
- `push`: a git push or push-preflight piped without pipefail.
- `gate`: a commit, install, copy or robocopy piped without pipefail.
- `robocopy`: robocopy run from Bash.
- `workflow`: any Workflow call.
- `powershell` (once a chat): any PowerShell call.
- `cleanup` (once a chat): a recursive delete, git clean, or a wildcard move.
- `chatting` (once a chat): any SendMessage.

**The words it says** (number 3843; first and last versions are the same):
- `closed`: "Never open [folder]\claude-web-navigation-accounts.md, the [folder] files "keys for usb.txt" and "Cloud login.txt", files named USB_* in [folder], or anything under .ssh, .gnupg, .codesign or a browser's cookie or login store. If this call opened one, copy nothing from it and tell [the owner]."
- `admin`: "Claude never runs sudo or runas or starts a process as administrator."
- `env`: "[work service]_ environment variables are credentials: never print, log or pass them on, and never list the whole environment (set, env, printenv, Get-ChildItem Env:)."
- `signin`: "Only [the owner] signs in, changes permission modes or safety checks, makes a repository or runs admin steps; bare agents use the command-line sign-in, so test one before a big run."
- `guards`: "Hard limit: leave guard hooks, switches.json and the permission mode as they are; [the owner] types credentials and approves app prompts themselves."
- `walk`: "A deny rule does not stop a script or grep -r run from a parent folder, so every inventory or clean-up script imports one never_open.py list."
- `crlf`: "Keep a file's own line ends. This file has CRLF line ends and the new text has LF only: check it after the write and put CRLF back."
- `push`: "Gate a push on the push command's own exit code; grepping push-preflight output let a failed push through three times. Run it unpiped, or with set -o pipefail."
- `gate`: "Gate every commit, install and copy on the exit code, run unpiped or with set -o pipefail, and keep error lines, since tail and grep pipes hid failures four times."
- `robocopy`: "Run robocopy from PowerShell."
- `workflow`: "Offer a workflow (agents in unison, fast, high spend, high fidelity) with its reason before it runs, because it starts in-session agents that surge usage."
- `powershell`: "Prefer the Bash tool: 5.7% of its calls errored, against 16.2% for PowerShell."
- `cleanup`: "Before a clean-up, list open sessions and look in [folder] for a lane or PICKUP: another chat moved 76 paths in a shared clean-up, and an open chat took the same files."
- `chatting`: "Keep agents on a chain rather than talking to each other: streamed agents chatting through tool calls burned millions of tokens in under an hour."

**Its settings and switch:**
- Off: `"habit-notes": "off"` in `switches.json` beside the script (number 3843).
- Off still starts Python on each matching call. To stop that, remove the entry from each `settings.json`.
- Once-a-chat marks are small files in the temp folder. `HABIT_NOTES_STORE` moves them (number 3843).
- No installer. Its entries were in the template `settings.json`.

**How it went:**
- 12 Dec 2026: built from the owner's sorted lines (U36-U39) and round 2 (R02) (commit df466ad9), merged in PR #66 (commit d6415c9a). Number 3843 is the only version.
- 13 Dec 2026: the README records all 20 installed hook files matching source, each hook registered on 3 logins, and this one "Live (12 Dec 2026)".
- Lessons (undated) disagree: they call it tested but never installed.
- 23 Dec 2026: retired after the hook audit.
- 24 Dec 2026: removed from the repo in a simplification that dropped "what is off or dead". It was then registered on no login (commit f9371123).

**What was measured:**
- Time: 218 ms, against 107 ms for bare Python.
- Audit: the five note hooks together "told a chat something it could not know about 1 time in 1,290 outputs". No figure for this hook alone.
- Tests: 44/44, 80/80 and 75/75 across act-notes, house-lines and habit-notes. The packet does not clearly assign a score to each.
- Figures quoted in its notes (their samples are not given): Bash 5.7% and PowerShell 16.2% call errors; 3 failed pushes let through; 4 hidden failures; 76 paths moved (number 3843).
- Whether the notes changed behaviour: not measured.

**What they ruled:**
None found with a date and exact words.
One lesson says the CRLF read went "against what the owner had said", without quoting them.

**State at the end:**
Retired on 23 Dec 2026 and removed on 24 Dec 2026 (commit f9371123).
The reason given is the hook audit.
No replacement hook is named. Of 18 lines from the five retired hooks that were still true and said nowhere else, all went to the conventions and failures pages. The README calls them "now retired" (the wording is unclear whether this means the pages or the hooks).

**Worth keeping:**
- Worked: a rule said at the matching call, with no blocking, so switching it off loses only reminders.
- Worked: once-a-chat marks for general advice. If the store cannot be written, it stays quiet (number 3843, code). Its effect was not measured.
- Worked: the command reader strips heredocs, here-strings and comments, looks past wrappers, and reads nested `-c` commands (number 3843, code). Lesson: tests passed.
- Wrong: a note cannot enforce a ban. Use an ask or deny rule, which is the owner's call (number 3843).
- Wrong: pattern triggers miss paths built from variables, and kills inside Python.
- Wrong: the CRLF check read whole old files, including ones under never-open folders. The code calls `read_bytes()` without checking the closed list (number 3843).
- Wrong: it was slow on a wide matcher that included Read, Grep and Glob. Measure first and keep matchers narrow.
- Unsettled: the records conflict on whether it was installed, reviewed and tried live.

**Where:**
First: number 3843. Best: number 3843 (the only version). Last: number 3843.
