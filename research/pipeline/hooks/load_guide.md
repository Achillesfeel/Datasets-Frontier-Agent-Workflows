# `load_guide`

**When a chat starts using a studio app, it hands the chat that app's guide.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-11-20 (first seen) | 113 lines | 1 | Removed from this repo on 2026-11-25. No replacement named |

## How it works

```text
Chat is about to use a tool
          │
          ▼
In one of 5 studio folders? ─ no ─► silent
          │ yes
          ▼
Right app tool or script?   ─ no ─► silent
          │ yes   (command is read, never run)
          ▼
Guide file found?           ─ no ─► silent
          │ yes
          ▼
Add full guide text to the chat (never asks or blocks)
```

## The numbers

No measurement on record.

## How it was tested

Nobody tested it, as far as the records show.

## Where it broke

No failure on record.

## Worth keeping

Give a guide only when both the folder and the tool match, so other work gets nothing.
From reading the code only: it can repeat guides on every matching call, and a command it cannot read gets none.
It has no off switch, and a moved studio folder gets nothing.

---

## The full record

**What it was for:** No words from the owner in the packet. From the code: give the chat an app guide when it starts using that app in one of five studio folders (number 1930).

**Fires on:** `PreToolUse` only, with a `cwd` at or under one of five folders in a parent folder dated 2026-11-19 (number 1930).
- Studio 1: `mcp__<app A>__*`, or Bash running app A's script. Guide: A.
- Studio 2: same triggers. Guides: A and B.
- Studio 3: `mcp__<app C>__*`, or Bash running app C's script or `verify.py`. Guide: C.
- Studio 4: same as studio 3, plus an effect check script. Guides: C and D.
- Studio 5: only app E's batch MCP version tool; or Bash running `check_mcp.py`, app E's verify script, or app E's program with `-batch` and `-script` (directly or through `Start-Process -FilePath`). Guide: E.
- Scripts count only when run by `py`, `python`, `python3[.x]` or app C's own Python. `verify.py` and `check_mcp.py` count only under app C's Python (number 1930).

**Does:** Note. It adds the guide text as `additionalContext`. It never asks or blocks. It stays silent if no guide file is found (number 1930).

**The words it says:** The full contents of `<name>.md` from the guides folder, joined by a blank line. There is no wording of its own. The guide texts are not in the packet. First and last versions are the same (number 1930).

**Its settings and switch:**
- The studio table and parent folder are hard-coded (number 1930).
- No off switch in the script (number 1930).
- Its registration, matcher and timeout are not in the packet.

**How it went:**
- 2026-11-20: first seen, 113 lines, one version only (number 1930). It sits in a learned-notes folder (number 1930). That day's commit added 105 copied files to that folder; it does not name this one (commit 6db22dda, merged in b5864124).
- 2026-11-25: the repo was cut to artwork and one plugin. Hooks and learned notes were removed, on the owner's instruction (commit 8800aae7).
- The "design hook" on `UserPromptSubmit` in commit 6db22dda is described separately from this script's `PreToolUse` event.

**What was measured:** Not measured. The 24 prompt tests in commit 6db22dda belong to the design hook.

**What they ruled:** None found in the owner's exact words. Commit 8800aae7 (2026-11-25) reports removing hooks and learned notes on the owner's instruction. It does not name this hook.

**State at the end:** Removed from this repo on 2026-11-25 with the cut to artwork and one plugin (commit 8800aae7). No replacement hook is named. The packet does not say whether the original plugin stayed installed or running elsewhere.

**Worth keeping:**
No run, test or complaint is recorded. These points come from reading the code only (number 1930).
- Design: it parses the proposed command and never runs it.
- Design: it is scoped by both studio folder and tool, so other work gets nothing.
- Design: it reads literal variable assignments, so a script path held in a variable can still match.
- Limit: Bash commands are read with the PowerShell parser. Any parse error means silence.
- Limit: it checks only top-level statements in the end block.
- Limit: it keeps no record of what it has sent, so each matching call adds the guides again.
- Limit: the hard-coded, dated parent folder means a moved studio gets nothing.
- Limit: in studio 5, app E's other batch MCP tools get no guide.

**Where:** first: number 1930. Best: number 1930 (the only version). Last: number 1930.
