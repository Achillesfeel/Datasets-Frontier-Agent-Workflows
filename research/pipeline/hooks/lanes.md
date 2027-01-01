# `lanes`

**It names the right skill at the moment it is needed.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-12-07 | 507 lines at first, 595 at most | 7 | Off by default. No replacement on record |

## How it works

```text
chat start │ your message │ skill load │ stop │ shell command
                           ▼
             switch on? ─ no ─► exit, does nothing
                           ▼ yes
     ├─ folder or pick-up note ─► names the skills
     ├─ start words ────────────► starts a chain of stages
     ├─ hold, go, push, stop ───► steers the chain
     ├─ correction words ───────► says re-read the request
     ├─ failed test ────────────► names the debugging skill
     └─ "Stage done" ───────────► moves to the next stage
                           ▼
        before "send", owner present ─► asks "push it?"
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Lane lab trial (a copy of the logic) | not recorded | 9 of 9 passed, then it failed live |
| Tests at first release | not recorded | 277 tests; what they covered is not broken down |

Whether it makes real chats use skills more has not been measured.

## How it was tested

**1. Lane lab trial, failed live on 7 December**
- **Tested on:** a lab copy of the logic; the job is not recorded
- **Against:** not recorded
- **Run by:** not recorded
- **Judged by:** passes out of 9, then live use
- **Result:** 9 of 9 in the lab; the live hook failed
- **Falls short:** the lab did not run the shipped script
- **Verdict:** can't tell
- **Source:** the packet's lesson record; no number or commit given

**2. Words fitted to real messages, 2026-12-07**
- **Tested on:** 1,566 real typed messages from the owner
- **Against:** not recorded
- **Run by:** not recorded
- **Judged by:** not recorded
- **Result:** the trigger words were fitted to these messages
- **Falls short:** no hit or miss rate, and no check on fresh messages is recorded
- **Verdict:** thin
- **Source:** commit 9b0a79ff

**3. First release tests, 2026-12-07**
- **Tested on:** the code; details not recorded
- **Against:** nothing recorded
- **Run by:** not recorded
- **Judged by:** not recorded
- **Result:** 277 tests; the pass count is not recorded
- **Falls short:** does not show that it helps
- **Verdict:** only shows that it runs
- **Source:** commit 9b0a79ff

## Where it broke

- 7 December: passed in the lab, failed live. A fix (test the shipped script) was proposed, not done, in that record.
- 2026-12-23: a blind review led to fixes in state handling and input reading (commit e9b1a2ef).
- 2026-12-24: a "send" marker could skip the wait for the owner's yes. Fixed (commit e73bb33e).
- 2026-12-24 to 25: looser pauses needed limits put back, including push wording when away. Fixed in commits a024ee1c and 779fa10b; whether this reached main is not shown.
- 2026-12-25: the `ship` limit was removed again (number 4513). Only a `send` stage waits for the owner's yes, not a `ship` stage.

## Worth keeping

- The push gate: use it where a chain must not send without a yes. It does not hold a `ship` stage.
- Silent exit on its own faults, and locked state for each chat: use these in any hook.
- Always test the shipped `lanes.py`, not a copy.

---

## The full record

**What it was for:** "Names the right skill at the moment it applies" (commit 9b0a79ff). No words of the owner's about this hook are quoted in the packet.

**Fires on:**
- SessionStart (`start`): lane pack, PICKUP.md skills, clears old state (number 1304).
- UserPromptSubmit (`prompt`): stage chain and corrections (number 1304).
- PostToolUse on Skill (`skill`): records which skills loaded (number 1304).
- Stop (`stop`): stage chain (number 1304).
- PostToolUse on a shell (`fail`): failed test run, once a chat (number 1304).

**Does:**
- Note: lane pack when a `.lane` file or mapped folder name matches (number 4513).
- Note: skills named in PICKUP.md (number 4513).
- Note: starts a chain when the owner's message has start words and is within the length limit (default 250 characters) (number 4513).
- Note: hold, go, push or disarm, read from the owner's message (number 4513).
- Note: correction cue. One strong cue, or a weak cue with another cue in the last 3 messages. Never with praise; at most once every 6 messages (number 4513).
- Note: failed test names the debugging skill (number 1304).
- Blocks the stop: moves the chain on when a reply has a line `Stage done: <label>`, or prompts for an unfinished stage (numbers 4516, 4510).
- Asks: before the send stage while the owner is present, it blocks and has the chat ask "push it?" (number 4513).
- Any fault of its own exits 0 silently (number 4513).
- Headless runs (`CLAUDE_CODE_ENTRYPOINT` starting `sdk`) count as away unless the owner's words say otherwise (number 4513).

**The words it says:**

Lane (first and last):
- `This folder is the {name} lane. Its skill pack, by stage: {pack}. Load the skill for the stage you are in with the Skill tool before you start that stage.`

Pick-up, first:
- `This folder's pick-up note, PICKUP.md, names skills for the next step: {names}. Read the note first, and load each with the Skill tool before its step.`
- Last: the same, with the file name taken from the map (number 4513).

Chain start (number 1304):
- ``This job runs as a chain of stages, each with its skill: {plan}. Start stage 1 now: load its skill with the Skill tool first. Do one stage at a time; you will be told when to move on. When a stage's work is finished, end your reply with a line that says exactly `Stage done: <label>`, with that stage's label (for stage 1: `Stage done: {label}`).``

Correction:
- `[the owner] is correcting you. Before another attempt, load {skill} with the Skill tool and re-read what he asked for from the start.`

Hold:
- `[the owner] said to hold: the {name} chain is on hold. Do only what he asks; no stage moves until he says go.`

Disarm:
- `[the owner] stopped the {name} chain. No more stage prompts; do what he asks.`

Go:
- `[the owner] said go at the pause. Start stage {n} ({label}) now: load {skill} with the Skill tool first.`
- `[the owner] said go: the {name} chain carries on.`

Push:
- `[the owner] said to push: carry on through stage {n} (send) without pausing. Start stage {n} ({label}) now: load {skill} with the Skill tool first.`

Stage end while present, first form (numbers 4468, 4517):
- `Stage {i} ({label}) is finished and [the owner] is here, so pause. Don't start stage {i+1} ({next}). In five lines or fewer, tell him what stage {i+1} will do with {skill}, and ask: go, or change something? Then stop.`

Stage end while present, last (number 4513):
- Before send: `Stage {i} ({label}) is finished. Stage {i+1} (send) pushes, and a push needs [the owner]'s yes. In five lines or fewer, tell him what {skill} will send, and ask: push it? Then stop.`
- Otherwise: `Stage {i} ({label}) is finished. Say so in one line, then carry on to stage {i+1} ({next}): load {skill} with the Skill tool and do that stage now.`

Stage end while away or pushing (the start of this message is cut off in the packet) (number 4513):
- Ends `... with the Skill tool and do that stage now.` plus one of:
- `[the owner] said to push, so don't stop to ask.`
- `{skill} confirms authority to push before it pushes; without his yes, stop before the push.`
- `[the owner] is away, so don't stop to ask.`

Unfinished after two reminders, last (number 4513):
- `Stage {i} ({label}) is still not marked finished after two reminders. Say in one line what is left in it and why, and stop. The chain prompts no more for this stage.` (The ending is cut in the diff shown for number 4510.)
- Earlier versions held the chain instead (numbers 4468, 4517).

Failed-test text and reminder text: not in the packet.

**Its settings and switch:**
- `"lanes"` in `switches.json`: `"on"` or a comma list of `lane,pickup,chain,fail,corrections`. Anything else is off (number 4513).
- Map of lanes, chains and patterns: `lanes.json` beside the script; contents not in the packet. See LANES.md.
- Overrides for tests: `LANES_SWITCHES`, `LANES_STATE`, `LANES_MAP`, `LANES_HEADLESS` (number 4513).
- State: one JSON file per session in the temp folder; files older than a week are cleared (number 4513).

**How it went:**
- 2026-12-07: added, off by default, df 2.2.0, decision record 0009 proposed (number 1304) (commit 9b0a79ff).
- 2026-12-08: failed-test skill renamed to `datasets-frontier:debugging`, following the plugin id change (number 1290) (commit d4d50e68).
- 2026-12-23: hardened after review: private state folder, Windows replace retries, narrower cleanup, UTF-16 `.lane`, one-pass tag stripping (number 4468) (commit e9b1a2ef).
- 2026-12-24: weakened. Only the send stage waits for the owner's yes; after two reminders it reports once instead of holding (number 4516) (commit e73bb33e).
- 2026-12-24: those changes undone, back to pausing between stages (number 4517). The packet gives no reason.
- 2026-12-25: carry-on behaviour returns; `ship` treated like `send`; away wording for a push no longer says "don't stop to ask" (number 4510) (commits a024ee1c, 779fa10b).
- 2026-12-25: `ship` handling removed; only `send` waits (number 4513).
- 2026-12-25: a commit says the lane hooks, lab copy and tests are "back as they are on main" (commit bad7c349). The packet does not say which number that is.

**What was measured:**
- Words fitted to 1,566 of the owner's real typed messages (commit 9b0a79ff).
- 277 tests at first release; what they covered is not broken down (commit 9b0a79ff).
- A lane lab trial passed 9 of 9, then failed live on 7 Dec. The lab ran its own copy of the logic.
- Effect on skill use in real chats: not measured.

**What they ruled:**
- None found in the owner's own words for this hook.
- A commit reports that the owner approved hook fixes on 23 Dec 2026, "without the change to how "don't" is read" (commit e9b1a2ef). These are the commit's words, and it does not name which hooks.

**State at the end:**
- Off by default (number 4513).
- A lesson says "the closing-out lane hooks were built but left off".
- Not shown as retired or replaced.
- The packet does not show whether number 4510 or 4513 reached main.

**Worth keeping:**
- Off is cheap: it exits before the slower imports (number 4513, code comment; timing not measured).
- Never stops a chat through its own fault: silent exit 0 (number 4513, docstring).
- Per-chat state under a lock with atomic write, so parallel skill loads don't lose records (number 4513).
- One switch with separately selectable parts (number 4513).
- Push gate: a send marker can no longer skip the wait for the owner's yes (commit e73bb33e).
- Went wrong: the lab copy passed 9 of 9 and the live hook failed. Test the shipped `lanes.py` itself. The fix was proposed, not done, in that record.
- Went wrong: a blind review led to fixes in state handling and input parsing (commit e9b1a2ef; diff to number 4468).
- Went wrong: loosening the pauses needed later reviews to put limits back, including the away-mode push wording (commits a024ee1c, 779fa10b).

**Where:** first: number 1304. Best: the packet names none; my judgement is number 4513 (hardening, carry-on between stages, push still asks), though it lacks the `ship` check of number 4510. Last: number 4513.
