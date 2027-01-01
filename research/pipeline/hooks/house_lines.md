# `house_lines`

**It reminded a chat of one of the owner's working rules just as that rule applied.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 12 Dec 2026 | 230 lines at first, 236 at most | 2 | Retired 23 Dec, removed 24 Dec. No replacement named |

## How it works

```text
Chat starts, a prompt is sent, or a tool is used
        │
        ▼
Switch on? ── off ──► says nothing
        │
        ▼
Does this step match a rule? ── no ──► says nothing
        │
        ▼
Said already? (start-up rules repeat each start)
        │
        ▼
Adds the rule as a note. Never blocks or changes anything
  └─ if it fails, it stays silent
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Time per call, middle value (sample and PC load not recorded) | 107 ms, bare Python | 251 ms with this hook (slowest 508 ms) |
| Told a chat something it could not know (five note hooks together) | not recorded | About 1 in 1,290 outputs. No figure for this hook alone |

Whether it changed how a chat behaved was not measured.

## How it was tested

**1. Audit of five note-giving hooks, date not recorded**
- **Tested on:** outputs from this hook and four others
- **Against:** what a chat could already know
- **Run by:** not recorded
- **Judged by:** how often a note told a chat something it could not know
- **Result:** about 1 time in 1,290 outputs, for the group
- **Falls short:** no score for this hook alone. Does not show if reminders changed behaviour
- **Verdict:** thin
- **Source:** packet, "What was measured". Number not recorded

**2. Speed check, date not recorded**
- **Tested on:** calls to the hook. Job and sample not recorded
- **Against:** bare Python
- **Run by:** not recorded
- **Judged by:** time per call
- **Result:** middle value 251 ms, slowest 508 ms. Bare Python 107 ms. PC load not recorded
- **Falls short:** shows cost only, not help
- **Verdict:** thin
- **Source:** packet, "What was measured". Number not recorded

**3. Code tests, date not recorded**
- **Tested on:** this hook and two other note hooks
- **Against:** expected test results
- **Run by:** not recorded
- **Judged by:** tests passed
- **Result:** 44/44, 80/80 and 75/75. Which count is this hook's is not recorded
- **Falls short:** no live trial shown. Records disagree on whether it was independently reviewed
- **Verdict:** only shows that it runs
- **Source:** packet, "What was measured". Number not recorded

## Where it broke

- Date not recorded: slow for a hook that fired on many tools. No fix on record; later retired.
- Date not recorded: the group audit found little new information. The hook was retired.
- Date not recorded: tested but left uncommitted in unit copies, with no live trial. It was later added to the repo.
- 22 Dec 2026: a weak spot, as the first version matched bare words, even quoted or withdrawn ones. Filtered in the last version; no live result.

Whether it ever ran live is unclear. At removal it was not registered on any login.

## Worth keeping

- Notes only, silent if it fails, and one switch: use this for reminders that must never block work.
- Say each rule once a chat, and reset after a clear or compaction. Effect not measured.
- Keep the list of tools it fires on narrow, to limit the time cost.

---

## The full record

**What it was for:** "says one of [the owner]'s working rules, in their words, at the moment the act it covers comes up." (the file's own description, not a quote from the owner) (number 3845)
Rules were sorted from the owner's old memory to "hook" on 10 Dec 2026, each keeping its old-memory id (number 3845)

**Fires on:** SessionStart, UserPromptSubmit, PreToolUse, and PostToolUse and PostToolUseFailure for Bash and PowerShell (number 3845)
PreToolUse matcher: Bash, Edit, Glob, Grep, PowerShell, Read, WebFetch, WebSearch, Write, mcp__.*
**Does:** notes only. It never blocks, asks or changes a call (number 3845)
Each line is said once a chat; a helper agent counts apart (number 3845)
SessionStart lines are said at every start. A compaction or clear resets what has been said (number 3845)
Every failure exits 0 silently (number 3845)
It keeps one JSON file per session and agent in `claude-house-lines` under temp; `HOUSE_LINES_STORE` overrides this (number 3845)
It opens no file the call names (number 3845)

Conditions, by line (number 3845, number 3610):
- SessionStart: M0275, M0387, M0388, M0389, M0410, and M0390 in the first version only. M0389-1 is added on resume or compact.
- M0262-1: the prompt says clean-up or tidy.
- M0465: the prompt says restart or reboot, or a command segment starts with `shutdown … /r`, `Restart-Computer` or `reboot`.
- M0395-3: a pipe into `xargs rm` or `Remove-Item`; or a delete, push, PR merge or repo/release delete sharing a command with other work (`cd`, `echo` and the like don't count).
- M0312: `--no-verify`, `--dangerously-skip-permissions`, `--admin`, a force push, or `dangerouslyDisableSandbox`.
- M0310-4: a command that writes and names `switches.json` or `disableAllHooks`; or a Write/Edit to switches or settings JSON that sets a guard off.
- M0414: `claude mcp add/add-json/remove`, `claude plugin install/uninstall/enable/disable/update`, or a Write/Edit to a skill, plugin, hook, settings or MCP config path.
- M0433-2: a command, or a Read/Grep/Glob/Edit/Write path, naming `.env`, credentials, key or certificate files, or an `AS…nnnn….pdf` standard.
- M0442: a command runs tests (pytest, unittest, `node --test`, `npm test`, `test_*.py`, `*.test.js`).
- M0263: a Write of a new script that is a numbered copy of a neighbour, or a new `helper` script beside other scripts.
- M0488: a Write of a new document that is a numbered copy of a neighbour.
- M0501, M0502: a Write of any new script (first version only).
- M0437: an `mcp__` tool whose name has send, upload, share, delete or trash.
- M0438: WebSearch or WebFetch.
- M0363: a check-like command fails, or its output shows no tests, 0 rows or a missing analyser.

Command matching mostly strips heredocs and quoted text, and keeps what a shell wrapper is given (number 3845)
M0310-4, M0433-2 and the dangerouslyDisableSandbox test do not rely on that stripped text (number 3845)
The last version's prompt matching also ignores quoted or code text, and negated, withdrawn or "explain" requests (number 3610)

**The words it says:** sent as `additionalContext`. Header, then one `- ` line per rule (number 3845):
`[the owner]'s rule for this step:`

Same in both versions (number 3845, number 3610):
- M0262-1: "In a clean-up, reuse what already does the job and make no derivative."
- M0263: "Prevent derivative files (sibling `helper.py` tools, numbered copies) in the work itself, since a restricting reuse hook may breed cheating and is unmeasured."
- M0275: "Look for an existing plan before building, such as [folder]\ONE-PLACE.md."
- M0310-4: "Never switch a guard off to stop a card."
- M0312: "Leave a deliberate block in place unless their word names the override, since an approval covers only what it names (Wave 0 went round five of nine deliberate push blocks on a general yes)."
- M0363: "Treat a check that errors, reads zero rows or loses its analyser as unknown or failed, never as an answer."
- M0387: "Before acting or researching, read the files, notes and handovers that say where the work is at."
- M0388: "Before changing a repo, read its status files (where work is at, outstanding items) rather than its history for its own sake."
- M0389-1: "After pickup, restore any format that drifted and pick the task back up."
- M0395-3: "Run a delete, push or other hard-to-undo step alone, after reading what it depends on."
- M0410: "One chat edits a folder at a time: ask who has a job and split it by folder, since three chats on one job nearly undid each other."
- M0414: "Before changing skills, plugins, MCP servers, hooks or settings, back up to `[folder]` and log the change with its undo in `CHANGES-OUTSIDE.md`."
- M0433-2: "For a credentials file or protected standards document, record only its name, size and date."
- M0437: "Connectors may read to identify; send, upload, share or delete only when [the owner] names the account and the action."
- M0438: "Keep web queries generic, with no name, email, GitHub account, repo or project name in them, and no sign-up, sign-in or download of runnable files."
- M0442: "Use fakes for live services such as the [storage service] fetch, and call a live service only on [the owner]'s typed yes."
- M0465: "Before a restart, commit work in progress on its branch or list it in the handover with its worktree path; a reboot left two chats' work uncommitted."
- M0488: "Add lists and notes to the existing document so it stays the one copy, folding any numbered copies back into it."

M0389, first (number 3845): "On pickup or after compaction, read the newest handover or status file, rules and format in full before acting."
M0389, last (number 3610): "Match a handover to the active job ID, version and revision. Check current scope and permission."

First version only (number 3845):
- M0390: "Start a session by reading the hand-over the restart command points at; a go already given stands."
- M0501: "Search for existing tools by purpose (what the code does, the data it reads), not name, then extend the closest file."
- M0502: "Before writing a script or guard, search GitHub for an established one that already does it."

**Its settings and switch:** `"house-lines": "off"` in `switches.json` beside the script (number 3845)
On by default; the key was never added to `switches.json`
Switching off "exposes nothing: the hook only notes"

**How it went:**
- 12 Dec 2026: added with 22 lines, from the sorted-lines work (df466ad9; merged d6415c9a, PR #66) (number 3845)
- 22 Dec 2026: weakened to 19 lines. M0390, M0501 and M0502 dropped, M0389 reworded, prompt matching narrowed. Commit: "Keep startup and hook advice scoped to the active request" (75fb7131; merged 576962f6, PR #147) (number 3610)
- 22 Dec 2026: its entry in CONVENTIONS-AND-FAILURES was reworded, and the old wording cut (75fb713)
- 23 Dec 2026: retired after the hook audit
- 24 Dec 2026: removed from the repo with other off or dead hooks (f9371123)

Whether it ran live is unclear:
- Lessons say it was built and tested but not installed
- The catalogue row ends "yes | yes", with no column headings in the packet
- At removal, "None is registered on a login" (f9371123)

**What was measured:**
- Time per call for house-lines: median 251 ms, maximum 508 ms. The sample is not stated
- For comparison, bare Python took 107 ms
- Audit of advisory, act-notes, habit-notes, house-lines and line-notes together: "they told a chat something it could not know about 1 time in 1,290 outputs". No figure for this hook alone
- Tests: "44/44, 80/80 and 75/75" across act-notes, house-lines and habit-notes. Which count is this hook's is not stated
- Effect on a chat's behaviour: not measured.

**What they ruled:** none found.

**State at the end:** retired and removed (f9371123).
The audit found its group of hooks rarely told a chat anything it could not know
"The 18 lines still true and said nowhere else" from that group went to the conventions and failures pages, since retired
No replacement hook is named.

**Worth keeping:**
- Note-only design with silent failure and a one-key switch, so switching off exposes nothing
- Once-a-chat delivery, reset on compaction or clear. It is in the code; its effect was not measured (number 3845)
- Not letting a quoted or withdrawn request use up the reminder. The first version matched the bare words; the last filters them. No live result (number 3610)
- Went wrong: slow, at a 251 ms median on a wide matcher. "keep the matcher narrow"
- Went wrong: little new information, per the group audit figure above
- Went wrong: tested but left uncommitted in unit copies, with no live trial
- Went wrong: the lessons disagree on review. One says "reviews agreed" and "independently reviewed"; another says no independent review was recorded

**Where:** first is number 3845. Best is number 3610 (my judgement: narrower prompt matching; not measured). Last is number 3610.
