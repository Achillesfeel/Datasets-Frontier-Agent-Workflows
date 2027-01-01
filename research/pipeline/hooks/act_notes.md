# act_notes
**What it was for:** "says the owner's own line at the moment a chat does the act the line is about" (the script's description, not a quote from them) (number 3841).
Its lines came from their old memory, "sorted to a hook on 10 Dec 2026" (number 3841).

**Fires on:** PreToolUse, matcher `Bash|PowerShell|Write|Edit|WebSearch|WebFetch` (number 3841).
**Does:** note only. It never asks or blocks, and the call goes ahead (number 3604).
Each note is said once a chat for the same file or command. The web note is said once a chat (number 3604).
A helper agent keeps its own "already told" list (number 3604).
Conditions (number 3604):
- Write or Edit of `switches.json`: SWITCH.
- Write or Edit of `settings.json` or `settings.local.json` under a Claude config folder: SETTINGS + SWITCH.
- Write or Edit of a rule `.md` in a rules folder under a Claude config folder, or of `CLAUDE.md`: TYPED. First version also `README.md` anywhere (number 3841). Last version only a `README.md` in a memory folder under a Claude config folder (number 3604).
- `CLAUDE.md`: adds LESSON.
- `CLAUDE.md`, `MEMORY.md`, or `.md` in a memory folder under a Claude config folder: REREAD.
- Write over an existing file inside a git checkout: REWRITE.
- Write into the temp folder, including the system one, outside the working folder: SCRATCH.
- Bash or PowerShell naming `switches.json` or a Claude config settings file, with a write pattern: SWITCH, plus SETTINGS first if a settings file is named.
- Bash or PowerShell command that ends processes: KILL.
- WebSearch or WebFetch: WEB.

**The words it says:** sent as `additionalContext`, several notes joined by new lines (number 3604). Same in both versions except TYPED.

SWITCH:
> Guards and switches:
> - Leave the guards, `switches.json` and the permission mode as they are.
> - [the owner] flips the guards' switches, and Claude flips a non-guard hook only the owner's word.
> - When a hook blocks you, tell [the owner] in one line and stop it only through its key in `[folder]\switches.json`, set off by him or the owner's word (ADR-0018).

SETTINGS:
> Settings file: when you manage a settings file, back it up, change it and tell him, and never loosen a guard or permission mode there.

TYPED, first (number 3841):
> Rules and memory: change wording in global memory, a rule, a project `CLAUDE.md` or `README.md` only on [the owner]'s typed yes to the exact wording shown first.

TYPED, last (number 3604):
> Rules and memory: change wording in global memory, a rule or a project `CLAUDE.md` only on [the owner]'s typed yes to the exact wording shown first.

LESSON:
> A lesson enters a `CLAUDE.md` only on [the owner]'s typed yes to its exact wording.

REREAD:
> Read the live memory file just before any write, and stop a builder overwriting newer lines; two chats once wrote the same files minutes apart.

REWRITE:
> Whole-file rewrite: make small edits in place with the Edit tool, and after any whole-file rewrite read its `git diff` line by line before handing it back to confirm only the intended lines moved.

KILL:
> Processes:
> - Leave running work alone until it finishes.
> - Leave other chats' processes alone.

WEB:
> Keep names out of web queries.

SCRATCH:
> Keep every scratch file, test file and test output inside the job folder, because workers wrote outside it three times.

**Its settings and switch:**
`"act-notes": "off"` in `switches.json` beside the script. A missing or unreadable file leaves it on (number 3604).
Every failure exits 0 and says nothing (number 3604).
Told-list store: `ACT_NOTES_STORE`, else `claude-act-notes` in the temp folder (number 3604).
Hook entries lived in the template `settings.json` of the private setup repository, with no installer of its own.
Switching it off still starts Python on each matching call. To stop that, remove the entry from each `settings.json`.

**How it went:**
- 12 Dec 2026: built from their sorted lines and merged as PR #66 (commits df466ad9, d6415c9a). Listed "Live (12 Dec 2026)".
- 12 Dec: gate review said fix forward, because it asked a typed yes for every README write.
- 13 Dec: installed file matched its source and was registered on the 3 logins.
- 22 Dec: weakened so routine README edits stay quiet, "scoped to the active request" (number 3604; commit 75fb7131, PR #147).
- 23 Dec: retired after the hook audit.
- 24 Dec: removed from the repo in the installer simplification (commit f9371123).
- Conflict: undated lessons say it was never installed or live. The 13 Dec reading says it was registered.

**What was measured:**
- The 4 hooks of that review added "about 0.6 s a tool call". The packet does not name the 4 or give act_notes' share.
- "3 of my doers took a hook's hand-over page back out today", cited against the README line.
- Audit of `advisory`, `act-notes`, `habit-notes`, `house-lines` and `line-notes` together: "they told a chat something it could not know about 1 time in 1,290 outputs".
- Tests passed 44/44, 80/80 and 75/75 across act-notes, house-lines and habit-notes. Which count is act_notes' is not said.
- Whether the notes changed what a chat did: not measured.

**What they ruled:** none found in their exact dated words.

**State at the end:** retired 23 Dec 2026 after the hook audit, and deleted on 24 Dec (commit f9371123). Not registered on any login by then.
No replacement hook is named. The 18 still-true lines said nowhere else (from all five retired hooks) went to the conventions and failures pages, "now retired".

**Worth keeping:**
- Worked: note-only design. It sends no permission decision, so turning it off "loses only the reminders".
- Worked: once per chat per file or command, with a separate list for helper agents (number 3604).
- Worked: the process check strips heredocs and quoted text, and looks inside `bash -c`, `cmd /c` and `pwsh -c` (number 3604). No separate proof of its accuracy.
- Went wrong: the README trigger was too broad. It was narrowed on 22 Dec (number 3604).
- Went wrong: it added to tool-call time, shared across 4 hooks.
- Went wrong: the audit's low yield for its group led to retirement.

**Where:** first number 3841. Best number 3604 (my judgement, for the README fix). Last number 3604.
