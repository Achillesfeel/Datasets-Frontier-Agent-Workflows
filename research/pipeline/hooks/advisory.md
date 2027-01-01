# `advisory`

**It ran four reminder checks in one go before a tool was used, adding notes but never blocking.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 21 Dec 2026 | 78 lines (only size) | 1 | Retired. Removed 24 Dec 2026 (README table says 23 Dec). No hook replaced it |

## How it works

```text
Tool about to run
       │
       ▼
advisory (one process)
       ├─► act_notes    ─┐
       ├─► habit_notes   ├─ each gets its own copy of the input
       ├─► house-lines   │  a crash is skipped silently
       └─► line-notes   ─┘
       │
       ▼
Keep notes only (any decision is thrown away)
       │
       ▼
Join notes ─► shown to the chat
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Starts before tool use (4 successful reads, 2 paired trials) | 20 | 8 |
| Notes that told a chat something it could not know (all 4 checks and the runner together) | not recorded | 1 in 1,290 outputs |

## How it was tested

**1. Were the notes useful? (hook audit, date not recorded)**
- **Tested on:** 1,290 note outputs from `advisory` and its four checks
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** whether a note told a chat something it could not know
- **Result:** 1 in 1,290, for the group as a whole
- **Falls short:** no separate figure for `advisory`; the job mix and judging method are not recorded
- **Verdict:** thin
- **Source:** the packet's hook audit result; file or commit not recorded

**2. Fewer starts (paired trials, date not recorded)**
- **Tested on:** 4 successful reads in Claude Code
- **Against:** the setup without the shared runner (20 starts)
- **Run by:** Claude Code; model not recorded
- **Judged by:** number of starts before tool use, and whether notice types remained
- **Result:** 8 starts instead of 20; all expected notice types remained
- **Falls short:** small sample, reads only; does not show the notes helped
- **Verdict:** thin
- **Source:** packet "What was measured"; file or commit not recorded

**3. End-to-end speed (date not recorded)**
- **Tested on:** not recorded
- **Against:** not recorded
- **Run by:** not recorded
- **Judged by:** end-to-end speed
- **Result:** a gain was not shown; conditions not recorded
- **Falls short:** no timings on record
- **Verdict:** can't tell
- **Source:** packet "What was measured"; file or commit not recorded

**4. Wiring check, 21 Dec 2026**
- **Tested on:** hook wiring across profiles
- **Against:** not recorded
- **Run by:** not recorded
- **Judged by:** whether the wiring was correct
- **Result:** wiring verified
- **Falls short:** does not show the notes helped
- **Verdict:** only shows that it runs
- **Source:** PR #144, commit 90803323

## Where it broke

No failure on record.

## Worth keeping

One shared process: starts fell from 20 to 8 in a small read-only trial.
Reach for it when several note-only checks fire on the same tool.
Notes cannot block. A hard rule needs exit 2, a permission rule or branch protection.

---

## The full record

**What it was for:** One PreToolUse process for four independent, note-only reminder handlers (number 3627). No words from the owner are quoted.

**Fires on:** PreToolUse only (number 3627).
- `act_notes.py`: Bash, PowerShell, WebSearch, WebFetch, Write, Edit.
- `habit_notes.py`: Bash, PowerShell, Read, Grep, Glob, Edit, Write, Workflow, SendMessage.
- `house-lines.py`: Bash, PowerShell, Read, Grep, Glob, Edit, Write, WebSearch, WebFetch, `mcp__*`.
- `line-notes.py`: Bash, PowerShell, Write, Edit, Read, `mcp__*`.

**Does:** Notes only, never asks or blocks (number 3627).
- Runs each matching handler in the same process, each with its own copy of the input.
- Passes on only a pure `additionalContext` PreToolUse result, joined by newlines. Anything else, including a decision, is discarded.
- A handler that crashes or exits is skipped silently, so the other notes still arrive.

**The words it says:** It has no text of its own. It relays its handlers' text, which the packet mostly does not give. First and last versions are the same (number 3627).
- On web tools it drops the first message if that is exactly `Keep names out of web queries.` and the second contains `Keep web queries generic, with no name` (number 3627).

**Its settings and switch:**
- No switch of its own appears in the code. "Each handler keeps its own switch and once-only state" (number 3627). Switch names are not given.
- The handler files must sit in the same folder as the runner (number 3627).
- Rollback advice: restore the original per-login hook arrays and their matching scripts from the same backup; do not copy a whole login over another.

**How it went:**
- 21 Dec 2026: added to combine advisory checks and keep per-profile clock and flag behaviour (commit 79cd2354).
- 21 Dec 2026: merged as PR #144, sharing four checks and verifying hook wiring across profiles (commit 90803323).
- 22 Dec 2026: carried into a newer private repository (commit 3fcdaceb).
- 23 Dec 2026: retirement date in the README table.
- 24 Dec 2026: removed from the repo with its four handlers, as part of dropping what was off or dead (commit f9371123).

**What was measured:**
- Pre-tool starts: 8 instead of 20, for 4 successful reads in 2 paired Claude Code trials. All expected notice types remained.
- End-to-end speed: a gain was not shown.
- Usefulness: notes told a chat something it could not know about 1 time in 1,290 outputs. This is one figure for `advisory`, `act-notes`, `habit-notes`, `house-lines` and `line-notes` together.

**What they ruled:** None found.

**State at the end:** Retired.
- Why: the hook audit's 1 in 1,290 result.
- Replaced by: no hook. 18 lines still true and said nowhere else went to the conventions and failures pages, which are now retired too.
- None of these hooks was registered on a login at removal (commit f9371123).

**Worth keeping:**
- Worked: one shared process cut pre-tool starts from 20 to 8 while keeping every expected notice type.
- Design: separate stdin per handler, caught failures, and decisions kept out of the runner (number 3627). This is the code's design; the packet reports no live result for these points.
- Went wrong: the notes it carried rarely told a chat anything new, 1 in 1,290 across the group.
- Limit: text cannot block a command; a hard rule needs exit 2, a permission rule or branch protection.

**Where:** first number 3627, best number 3627, last number 3627 (the only version).
