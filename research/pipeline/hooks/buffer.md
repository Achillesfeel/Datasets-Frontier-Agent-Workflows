# `buffer`

**It told a chat, once, to save its work before a compact (when the chat gets squashed to free room).**

| Born | Size | Versions | Now |
|---|---|---|---|
| 5 Dec 2026 | 86 lines at first, 105 at most | 2 on record (a later wording change has no number) | Retired. The milestone hook does the job. |

## How it works

```text
tool used │ message sent │ chat about to stop
        ▼
switch off? ─► do nothing
        ▼
read chat size from the end of the transcript (no model)
        ▼
size at window minus buffer? ─ no ─► do nothing
        ▼ yes, and not yet told this climb
"save files, check outputs" note
        ├ tool or message: note is added
        └ stop: blocked once, chat sent back
re-arms after size falls below 80% of the stop point
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Background: cost of long chats (why stop at 300,000) | one chat read 62 million cached tokens in 104 minutes, four fifths of them after passing 300,000 | not recorded |
| Live firing (set to stop at 300,000) | not recorded | fired at 300,848 tokens |
| Output check it asked for | not recorded | found 7 uncovered files and 15 other gaps, about 21 cents |
| 2 tests for auto-compact turned off | fail on the old hook | pass (13 of 13 tests pass) |

## How it was tested

**1. Output check by small agents, date not recorded**
- **Tested on:** the outputs of a chat
- **Against:** nothing
- **Run by:** bare agents (the note asks for one Haiku and one Sonnet)
- **Judged by:** files and gaps missed, and cost
- **Result:** 7 uncovered files and 15 other gaps, about 21 cents
- **Falls short:** one result on record, with nothing to compare it to. The job and chat size for it are not recorded.
- **Verdict:** thin
- **Source:** number not recorded

**2. Code tests, 6 Dec 2026**
- **Tested on:** the hook's code, including auto-compact turned off
- **Against:** the old hook
- **Run by:** a script, no model
- **Judged by:** pass or fail
- **Result:** 13 pass, 3 of them new. The 2 "off" cases fail on the old hook.
- **Falls short:** does not show that it helps a chat keep its work
- **Verdict:** only shows that it runs
- **Source:** commit d5c3009a

**3. Live firing, date not recorded**
- **Tested on:** a real chat
- **Against:** nothing
- **Run by:** model not recorded
- **Judged by:** whether it fired, and at what size
- **Result:** fired at 300,848 tokens
- **Falls short:** does not show what was saved or lost
- **Verdict:** only shows that it runs
- **Source:** number not recorded

## Where it broke

- Date not recorded: "stop and wait" kept halting long runs. Wording changed to "keep working"; the result is not recorded.
- Date not recorded: on Opus 5.5, a 1M window outranked the 350k setting, so the two compact points did not match. Fix not recorded.
- When noted, auto-compact at 350,000 had not been seen to fire by itself. Both compacts until then were typed by the owner.
- Date not recorded: at one point the hook was reported switched off in a chat (a private record, H0953).
- Records clash: one says it was never installed, another says it was live on all four set-ups and fired.

## Worth keeping

- Read chat size straight from the transcript, with no model call.
- Have bare agents check that every output made it into the job's files, before a compact.
- Let the chat carry on working; do not make it stop and wait.

---

## The full record

**What it was for:** the owner asked for a note in the autocompact buffer hook to make sure all outputs are collected (H0868).
It told a chat, once, to stop new work and save its state before a compact (number 4031).

**Fires on:** PostToolUse, UserPromptSubmit and Stop; no tool filter is shown in the hook source (number 1334).
**Does:**
- Acts when chat size reaches window minus buffer (number 1334).
- PostToolUse and UserPromptSubmit: adds a note as context (number 1334).
- Stop: blocks once and sends the chat back with the note (number 1334).
- Notes once per climb. It re-arms when size falls below 80% of the stop point and the hook runs (number 1334).
- Reads size from the last 600,000 bytes of the transcript, with no model call, skipping sidechains (number 1334).
- Every failure exits 0 silently (number 1334).

**The words it says:**
First version (number 4031):
```
Stop point. This chat is at {size:,} tokens and compacts at {window:,}.
Finish the step in hand, then start no new work. Use the room that is left to get ready:
1. Update the job's files: the one file of completed work, the lessons file, and the pick-up note. The pick-up note holds everything still open and all you need to carry on.
2. Collect every output and trace it. Fetch the folder by script (prefetch). Then start two bare agents (bare-agents), one Haiku and one Sonnet, each given the Read and Write tools only, to check that every output this chat made is in those files. Fix what they find.
3. Tell [the owner] you are primed for the compact, and stop.
```
Last version shown (number 1334): the same, except the first line:
```
Stop point. This chat is at {size:,} tokens and {end} {window:,}.
```
`{end}` is "compacts at", or "is full at" when auto-compact is off (number 1334).

A later wording said to keep working and carry on. Its text and version number are not in the packet.

**Its settings and switch:**
- `compact-buffer.json` beside the script: window 350,000, buffer 50,000, so the stop is 300,000 (number 4031).
- "off" limits: window 1,000,000, buffer 100,000, so the stop is 900,000 (number 1334).
- The "off" limits apply when the login's `settings.json` has `"autoCompactEnabled": false`. The login folder is `CLAUDE_CONFIG_DIR`, else the default Claude folder (number 1334).
- Switch: `"compact-buffer": "off"` in `switches.json` beside the script (number 4031).
- Once-only marks go in `COMPACT_BUFFER_STORE`, else the temp folder `claude-compact-buffer` (number 4031).
- Installer: `install_buffer.py`; removal is `remove <login folder>`. Its source (number 4033) is not shown.

**How it went:**
- 5 Dec: first version, 350k with 50k buffer (number 4031).
- 5 Dec: installed with the other new hooks, tests passing.
- 5 Dec: hook sources, tests and installers went into the private setup repository (commit 37ac7c82).
- 6 Dec: a second, higher stop point added for logins with auto-compact off, because the owner said to switch it off (number 1334, commit d5c3009a).
- 7 Dec: they asked for the milestone hook, which replaced this one. Its installer takes the buffer off.
- Date not given: wording changed to "keep working", because the hook kept making the chat stop and wait.
- 8 Dec: the 6 Dec branch was merged (commit 36ad58ed).
- 8 Dec: removed as dead on their word.
- 11 Dec: the removal of the sources was committed (commit 68b3d0c2).

**What was measured:**
- 13 tests pass, 3 of them new. The 2 off-login cases fail on the old hook (commit d5c3009a).
- Live firing at 300,848 tokens.
- The trace it prompted found 7 uncovered files and 15 other gaps, for about 21 cents.
- Background cost of long chats: one chat read 62 million cached tokens in 104 minutes, four fifths of them after passing 300,000.
- Auto-compact at 350,000 had not been seen to fire by itself when noted; both compacts until then were typed by the owner.

**What they ruled:**
- Date not given (H0868, 11:59): they told a chat to set its autocompact buffer to 400k with a 50k buffer so it could do the full file update, and to put a note in its autocompact buffer hook to make sure it collects all outputs. That may require a trace by a Haiku bare agent and a Sonnet bare agent, both instructed at their start to have read and write only. The chat was then to tell it to fire prefetch / bare-agent to do it.
- Date not given (H0953, 23:39): they said it is a hook, that the chat's hook was switched off, and that there should be a note saying 350k compaction and a buffer of 50k. They then said to do option 1, running most of the agents with the Prefetch lane held open, plus bare agents.
- 6 Dec: they said to switch off the autocompact switch (commit d5c3009a).
- Date not given: they gave as the reason that they cannot control the flow if they see a long run achieving good work that a compaction could unravel.
- Date not given: they asked the chat to continue and stop stopping, to let autocompact do what it does, and to pick up from the work afterwards.
- 8 Dec: they said to remove the dead list too.
- A later note found their requests in conflict (no autocompact hook, or 350k with 50k). Confirm the compaction setup with the owner before changing it.

**State at the end:** Retired.
- Replaced by the milestone hook, which fires every 250,000 tokens, reviews, writes lessons and carries on.
- Sources removed; they remain in git history.
- Conflict: the archive says none of the removed items was installed on any login. The lessons say this hook was live on all four and fired.

**Worth keeping:**
- Worked: reading size from the transcript and firing live, at 300,848 tokens.
- Worked: the output trace by bare agents found 7 uncovered files and 15 other gaps.
- Worked: reading each login's auto-compact setting, with tests that fail on the old hook (commit d5c3009a).
- Went wrong: "stop and wait" interrupted long runs, and the owner told it to stop stopping.
- Went wrong: a per-model window (Opus 5.5 at 1M) outranked the 350k setting, so the compact point did not match the hook's.
- Went wrong: at one point they reported it switched off (H0953).

**Where:**
- First: number 4031.
- Best: the packet names none. My pick of the versions shown is number 1334, which handles auto-compact off but still has the "stop" wording.
- Last: number 1334 is the last shown. The later "keep working" edit has no number.
