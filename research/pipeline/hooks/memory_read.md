# `memory_read`

**It made a chat read the whole global memory file before doing any work.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 12 Dec 2026 | 78 lines at first, 294 at most | 6 | Retired and off. Claude Code loads the file itself |

## How it works

```text
Chat starts, is cleared, or is compacted (shortened)
  │
  ▼
Note to the chat: "read the whole memory file"
  │
  ▼
Chat tries to use a tool
  ├─ reading the memory file, to-do tools, helpers ─► allowed
  ├─ no memory file, or no chat record ─────────────► allowed
  ├─ the hook itself fails ─────────────► allowed, with warning
  ▼
Full read on record, matching the file as it is now?
  ├─ yes ─► tool runs
  └─ no ──► tool blocked: "read the file first"
```

This is the final version. The first had only the note, at start and after compaction.

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Live test of the note, installed on four set-ups | not recorded | 3 of them each read the file to the last line |
| One real chat with the block on | not recorded | First 2 reads refused until the memory file was read |
| Time added, on a 60 MB chat | not recorded | 314 ms first call, 72 ms after |
| Bare (stripped-down) agents on one set-up | not recorded | 8 of 13 lost their work, yet all 13 were reported as finished cleanly |
| Another run of 6 workers | not recorded | 1 never started; the others read about 10,000 tokens each |
| Crashes from bare agents with no chat record, 22 Dec | not recorded | 86 in one day |
| Global memory file in skilled workers (the file loading, not the hook alone) | not recorded | 35 to 48% of their cost |

## How it was tested

Nobody measured whether it reduced drift, as far as the records show.

**1. Did the note get the file read? Date not recorded**
- **Tested on:** live chats on set-ups with the hook installed
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** was the file read to the last line
- **Result:** yes on three set-ups. Four had it installed
- **Falls short:** no run without the hook. Does not show rules were followed better
- **Verdict:** thin
- **Source:** packet, "What was measured"; number not recorded

**2. Did the block force the read? Date not recorded**
- **Tested on:** one real chat, plus an agent that read the file first
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** were tools refused until the read, and allowed after it
- **Result:** 2 reads refused in the chat. The agent that read first passed
- **Falls short:** very small. Does not show less drift
- **Verdict:** thin
- **Source:** packet, "What was measured" and "Worth keeping"; number not recorded

**3. What it did to bare agents and workers, date not recorded**
- **Tested on:** a run of 13 bare agents, and another of 6 workers
- **Against:** nothing
- **Run by:** agents; model not recorded
- **Judged by:** work kept, workers started, tokens read
- **Result:** 8 of 13 lost their work. 1 of 6 never started
- **Falls short:** covers these runs only, not normal chats
- **Verdict:** proven harm in these runs
- **Source:** packet, "What was measured"; ADR 0013 on bare workers ignoring the message

**4. Agents with no chat record, 22 Dec**
- **Tested on:** real use by bare agents running with no screen
- **Against:** nothing
- **Run by:** bare agents; model not recorded
- **Judged by:** crash count
- **Result:** 86 crashes in one day
- **Falls short:** no count after the fix
- **Verdict:** proven failure
- **Source:** number 4646

**5. Speed of the block, date not recorded**
- **Tested on:** a 60 MB chat
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** milliseconds per tool call
- **Result:** 314 ms first, 72 ms after
- **Falls short:** says nothing about whether it helps
- **Verdict:** only shows that it runs, and how fast
- **Source:** commit db467129

## Where it broke

- 12 Dec: failures were silent. Fixed in code the same day (commit 9754c217, marked "Not installed").
- 22 Dec: a missing chat record crashed it, 86 times in a day. Changed in v1.2.1 to let the call through.
- By 22 Dec: asking the installer for help, or mistyping a check, rewrote settings with no backup. Fixed (commit 50e92a84).
- Date not recorded: it blocked bare agents and workers lost work. Ended by taking it off, 23 Dec.
- Date not recorded: blocked agents were reported as finished cleanly (a launcher fault). Fix not recorded.
- Date not recorded: it stopped a helper that had no Read tool. Way round: `MEMORY_READ_HOOK=off`.
- Date not recorded: the hook pointed to a missing file and errored, seen 2 times. Fix not recorded.
- After removal: some pages still called it live. Fix not recorded.

## Worth keeping

- Check that the read succeeded and matches the file now, not just that it was asked for (not measured live).
- Read only the new part of the chat record, to keep checks quick.
- Before using any blocking hook, test it on bare agents and give them a way through.

---

## The full record

**What it was for:**
The owner said these were the 2 hooks they wanted for the CLAUDE.md global file, and that it should keep drift from happening (number 3756; commit 4413ccd4).
It made a chat read the whole global memory file itself, at the start and after a compaction (commit 4413ccd4).

**Fires on:** SessionStart (startup, clear, compact) and PreToolUse (all tools) (number 4646). The earliest form was SessionStart only, on startup and compact (number 3874; commit 4413ccd4).

**Does:**
- SessionStart: adds a note telling the chat to Read the file. Resumed and forked chats get nothing (number 4646).
- PreToolUse: **blocks** every tool call until the transcript holds a successful full Read after the last compaction. The result must match the current file (number 4646).
- A full Read has no offset past line 1 and no limit shorter than the file (number 4646).
- Lets through: the Read of the memory file itself, `TodoWrite`, `mcp__ccd_turn__update_plan`, subagents, and chats with no memory file (number 4646).
- Missing or unreadable transcript: lets the call through, says nothing in the chat, logs once a chat (number 4646).
- Its own failure: lets the call through and tells the chat and the owner once per failure per chat. At SessionStart it still gives the directive, with a warning (number 4646).
- Which file: `CLAUDE.md` in the transcript's login folder, else `CLAUDE_CONFIG_DIR`, else the default `.claude` folder (number 4646).

**The words it says:**

Startup and clear. Same text from first version to last (numbers 3874, 4646):
> Startup directive. Before responding or doing any task work, use the Read tool to read the entire global memory file at "{path}", from the first line through to the end. Apply it before any project memory file. Read the file itself, not a preview or summary. If you cannot read it in full, stop and report the problem.

After compaction. Same text from first to last (numbers 3874, 4646):
> Directive after context compaction. Context was just compacted. Any earlier read of the global memory file no longer counts, and the summary does not carry its rules. Before responding or doing any task work, use the Read tool to read the entire file again at "{path}", from the first line through to the end. Apply it before any project memory file. Read the file itself, not a preview or summary. If you cannot read it in full, stop and report the problem.

Refusal. Added with the gate (number 3861), same in the last (number 4646):
> Memory-read hook: read the global memory file first, all of it, with the Read tool: "{path}". Other tool calls are refused until that Read is in this chat (after the last compaction, if there was one).

Warning at SessionStart, placed before the directive (numbers 3861, 4646):
> Warning from the memory-read hook: it failed ({error}) and this is its fallback. Logged in "{log}". 

Gate failure. Added in (number 3756):
> Warning from the memory-read hook: it failed ({error}), so this tool call was let through without checking that the global memory file was read. Tell [the owner]. Logged in "{log}".

The first version had no refusal and no warnings (number 3874).

**Its settings and switch:**
- `"memory-read": "off"` in `switches.json` beside the script (number 4646).
- `MEMORY_READ_HOOK=off` in the environment turns the whole hook off for that process (number 4646).
- Log: `memory-read.log`, capped around 200,000 characters. State: a `memory-read-state` folder (number 4646).
- Installer: `install_memory_read.py`. It adds both entries and upgrades the first version's entry. The SessionStart entry names a missing hook file (commit db467129).

**How it went:**
The order below follows the commits and diffs. The packet labels number 3756 "first", but its contents are a later stage than numbers 3874 and 3861.
- 12 Dec: SessionStart directive only, startup and compact. Made to stop drift (number 3874; commit 4413ccd4). Failures were silent (number 3874).
- 12 Dec: **grew**. Added the blocking gate, `/clear`, and a failure log, on the owner's card (number 3861; commit db467129).
- 12 Dec: gate failures now told to the chat and the owner. The call still goes through. The owner's card: fix the silence (number 3756; commit 9754c217, "Not installed").
- 13 Dec: installer reads one shared list of logins, after one login's account was deleted (commit 61e6cd32).
- 20 Dec: v1.2.0, **tightened**. A Read request no longer counts. It needs a successful result matching the current file (number 3635; commit 54eb9329).
- 22 Dec: docstring only. Tool workers can forward PreToolUse hooks even without user settings (number 3614).
- 22 Dec: v1.2.1, **weakened** for one case. A missing transcript no longer counts as a failure: quiet pass and one log line. Headless bare agents had crashed it (number 4646).
- 22 Dec: installer refuses unknown words. `--help` or a mistyped `--check` had rewritten every login's settings with no backup (commit 50e92a84).
- 23 Dec: **taken off** every login.
- 24 Dec: source **removed** from the private setup repository (commit f937112).

**What was measured:**
- Gate time on a 60 MB chat: 314 ms first call, 72 ms after (commit db467129).
- Bare agents on one login: 8 of 13 lost their work to the gate, while the launcher said 13/13 finished cleanly.
- Another run: 1 of 6 workers never started, and the others read about 10,000 tokens each.
- Global `CLAUDE.md` in skilled workers: 35 to 48% of their cost. This measures the file loading, not the hook alone.
- Headless bare agents with no transcript: 86 crashes in one day, 22 Dec (number 4646).
- Live test of the directive: installed on four logins; three of them each read their file to the last line.
- One chat: the gate refused its first 2 reads until the memory file was read.

**What they ruled:**
- 12 Dec: the owner said these were the 2 hooks they wanted for the CLAUDE.md global file, and that it should keep drift from happening (number 3756).
- 12 Dec: the owner said to use the global memory file line, and that the vault manual is the global file at Claude's default path (number 3756).
- 12 Dec, card: "Block until read". The card also asked to log failures and cover `/clear` (commit db467129).
- 12 Dec, CARD188: "Stay open on failure, fix the silence (Recommended)". They did not choose "Fail closed" or "Exempt bare agents" (commit 9754c217).
- Date not given: on keeping it off, the owner asked why it needed stating at all when it is done by default.
- Date not given: the owner said that memory just had to be isolated from bare agents with Claude.
- 23 Dec: the owner took the gate off every login. Their exact words were not found.

**State at the end:**
- **Off and retired**.
- By the owner's order, after it fired inside every bare worker. The reason given is that Claude Code already loads `CLAUDE.md` itself. No replacement hook is named.
- No `memory-read` entry in the four logins' `settings.json`, and the switch is `"off"`.
- An installed copy still honoured `MEMORY_READ_HOOK=off`.
- Some pages still called it live after removal.

**Worth keeping:**
- Worked: the directive got whole-file reads in a live test on three logins.
- Worked: the gate enforced the read in a real chat, and an agent that read the file first passed.
- Worked: checking the successful result against current file contents, not just the request (number 4646; commit 54eb9329). No live measurement of this is in the packet.
- Worked: reading only the new transcript bytes kept later calls at 72 ms (commit db467129).
- Wrong: it blocked bare workers, which do not obey a hook's message (ADR 0013).
- Wrong: the assumption "bare agents never get this hook" was false (number 3874 against CARD188; number 3614).
- Wrong: a blocked worker was reported as finished cleanly. This was a launcher fault that the gate exposed.
- Wrong: a headless helper with no Read tool was stopped. It needs `MEMORY_READ_HOOK=off`.
- Wrong: a missing transcript crashed it 86 times in a day (number 4646).
- Wrong: the hook command pointed to a missing `memory_read.py` and errored on Bash and Read calls, seen 2 times.
- Wrong: it forced a second load of a file Claude Code already loads.
- For new hooks: test inside bare and headless workers, and give them a way through.

**Where:**
- First: number 3874 by commit content (the packet's own "first" label is number 3756).
- Best: number 4646 (my judgement: it has the result check, the told failures and the transcript fix).
- Last: number 4646.
