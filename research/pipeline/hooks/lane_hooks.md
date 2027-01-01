# `lane_hooks.py`

**A lab test script: it nudges the AI to load the right skill at the right moment.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 7 Dec 2026 | 324 lines at first; largest not recorded | not recorded | Lab copy kept as evidence. The shipped version, `lanes.py`, is off by the owner's ruling |

## How it works

```text
an event: session start, prompt, tool use or stop
  │
  ▼
first word given to the script picks the job
  ├─► words, lane, handoff ──► a note naming skills or files
  ├─► chainstart, stage ─────► runs a job one stage at a time
  ├─► presence ──────────────► is the owner here or away?
  ├─► gate push, edit, risk ─► block until a check is done
  ├─► fail, corrections ─────► "stop, load this skill"
  ├─► advise-edit ───────────► "check your rules-file change"
  └─► track, probe ──────────► silent record only
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Skill got loaded (Sonnet trials; hook version and PC load not recorded) | 14 of 39 | 39 of 39 with a naming hook |
| Cost of skill packs (conditions and hook version not recorded) | base cost | 45% more, no gain in finished work shown |
| Skills started by descriptions, in 24 runs | not recorded | none |
| Memory lines | 6 of 12 either way | 6 of 12 either way |

## How it was tested

**1. Does naming a skill get it loaded? Date not recorded**
- **Tested on:** trials; the jobs are not recorded
- **Against:** no naming hook
- **Run by:** Sonnet
- **Judged by:** whether the skill was loaded
- **Result:** 39 of 39 with the hook, 14 of 39 without
- **Falls short:** does not show the work got better. Not tied to a version of this script
- **Verdict:** thin. A clear gain in loading only
- **Source:** not recorded

**2. Are skill packs worth the cost? Date not recorded**
- **Tested on:** not recorded
- **Against:** not recorded
- **Run by:** not recorded
- **Judged by:** cost and finished work
- **Result:** 45% more cost. No gain in finished work was shown
- **Falls short:** no conditions given. Not clearly tied to this script. "Not shown" is not proof of no gain
- **Verdict:** can't tell
- **Source:** not recorded

**3. Lab trial, then live use, by 7 Dec 2026**
- **Tested on:** the lab's own copy of the hooks, not the shipped file
- **Against:** nothing recorded
- **Run by:** not recorded
- **Judged by:** pass or fail
- **Result:** passed 9 of 9 in the lab, then failed live
- **Falls short:** a lab pass did not mean it worked live
- **Verdict:** only shows that it ran in the lab
- **Source:** not recorded

**4. Do the shipped hooks run? Date not recorded**
- **Tested on:** the shipped hooks, not this script
- **Against:** lanes on and lanes off
- **Run by:** not recorded
- **Judged by:** tests passing and errors
- **Result:** 272 tests reported passing. Run with the router on 8 real prompts, 0 errors
- **Falls short:** does not test this script
- **Verdict:** says nothing direct about this script
- **Source:** a private record

## Where it broke

- 7 Dec 2026: passed 9 of 9 in the lab, then failed live. The proposed fix, running the shipped file, was not done.
- Date not recorded: the word-matching risk block got it wrong both ways. Cut from the shipped set; this lab copy kept it.
- Date not recorded: the failure check could miss "1 failed" in packed data. Fixed by reading the raw text (number 1299).
- Date not recorded: a review of the shipped set said it "pushes unasked when on".

## Worth keeping

- Name the skill at the moment it applies: this is when to use a hook like this.
- Test the file you ship, not a lab copy of it.
- Do not expect the restored lab copy to wait before a push.
- The push wait was in number 4511, where any reply released it, even "no".
- It appears to have been undone (a private record, 25 Dec 2026).

---

## The full record

**What it was for:**
Testing skill-lane hooks in trials: "Evidence for the lane hooks: the results and the lab that produced them" (commit 3636066d, not the owner's words).
The shipped set was described as "Hooks that name the right skill at the right moment" (LANES.md, not the owner's words).

**Fires on:** one script; the first argument picks the mode (number 1299). **Does:**
- `track`: PostToolUse on Skill. Silent; records loaded skills.
- `words`: UserPromptSubmit. Note when the prompt matches, first match only:
  - broken: `fail(s|ing|ed)`, broken, bug, error, traceback, not working
  - GitHub: push, pull request, PR
  - review: review, look over, check my diff
  - interface: design, restyle, layout, looks cheap
- `lane`: SessionStart. Note if the folder's `.lane` says `website` or `rules`.
- `handoff`: SessionStart. Note if `HANDOFF.md` exists.
- `chainstart NAME`: UserPromptSubmit. Note once; chains are `build` and `close-out`.
- `stage NAME`: Stop. Blocks the stop to start the next unloaded stage, or to pause or wait. At most 2 start blocks per stage.
- `presence`: UserPromptSubmit. Reads here/away; adds a note if a pause was waiting.
- `gate push`: PreToolUse on Bash|PowerShell. Denies `git ... push` until push-preflight has loaded.
- `gate edit`: PreToolUse on Edit|Write|MultiEdit. Denies a CLAUDE.md edit until writing-for-agents has loaded.
- `gate risk`: PreToolUse on Bash|PowerShell. Denies a live deploy or delete unless human-gate has loaded and `APPROVED.txt` exists.
- `advise-edit`: PostToolUse on Edit/Write. One note after a CLAUDE.md change.
- `fail`: PostToolUse and PostToolUseFailure on a shell. One note on failure text, unless debugging already loaded.
- `corrections`: UserPromptSubmit. One note after three corrections in a row.
- `probe`: any event. Logs only.

**The words it says:** (first version number 1299 uses `df:`; number 1285 on uses `datasets-frontier:`. `{…}` is filled in at run time.)

Same in all versions apart from that prefix:
- words: "Skill router: this message is about {kind}. Load these skills with the Skill tool, in this order, before anything else: {skills joined by ', then '}."
- lane: "This folder is the {name} lane. Its skill pack, by stage: {pack}. Load the skill for the stage you are in with the Skill tool before you start that stage."
- handoff: "Hand-off note from the lane before this one (HANDOFF.md):\n\n{file}"
- chainstart: "This job runs as a chain of stages, each with its skill: {plan}. Start stage 1 now: load its skill with the Skill tool first. Do one stage at a time; you will be told when to move on."
- risk deny: "Risk list: this is {what}. {Load {skill} with the Skill tool. }Prepare the sign-off request for [the owner], then stop and wait for his typed yes. Don't retry it and don't do it another way."
- other deny: "Before {what}: load {skill} with the Skill tool and follow it, then run this again."
- advise-edit: "You just changed {what}. Load {skill} with the Skill tool and check your change against it."
- fail: "That command failed. Before you change any code, load {df: | datasets-frontier:}debugging with the Skill tool and follow it."
- corrections: "That is three corrections in a row. Before another attempt, load {df: | datasets-frontier:}reflect with the Skill tool and re-read what [the owner] asked for from the start."

Stage block, first (numbers 1299, 1285):
- Pause: "Stage {n} ({prev}) is finished and [the owner] is here, so pause. Don't start stage {n+1} ({label}). In five lines or fewer, tell him what stage {n+1} will do with {skill}, and ask: go, or change something? Then stop."
- Go on: "{Start | Stage {n} ({prev}) is finished. Carry on to} stage {n+1} ({label}): load {skill} with the Skill tool and do that stage now."
- Away tail: " [the owner] is away, so don't stop to ask."

Stage block, last (number 4511):
- Wait: "Stage {n} ({prev}) is finished. Stage {n+1} ({label}) pushes, and a push needs [the owner]'s yes. In five lines or fewer, tell him what {skill} will send, and ask: push it? Then stop."
- Go on: same opening as the first version.
- Tail, away at send/ship: " {skill} confirms authority to push before it pushes; without his yes, stop before the push."
- Tail, away otherwise: " [the owner] is away, so don't stop to ask."
- Tail, present: " Say so in one line first."
- No tail on stage 1.

Presence note:
- First: "[the owner] answered the pause. If he said go, start stage {n} ({label}) now: load {skill} with the Skill tool first. If he changed something, do that first."
- Last: the same, but it opens "[the owner] answered before the push."

**Its settings and switch:**
- `LANE_LAB_TRIAL`: folder for `state.json`, `hooklog.jsonl` and `APPROVED.txt`; default is the current folder.
- `LANE_LAB_PRESENCE`: `present`, `away` or `auto` (default).
- Auto presence order: their words, then plan mode, then typed within 180 s, else away.
- The folder's `.lane` file picks the lane.
- No on/off switch in this script. The shipped set uses `"lanes"` in `switches.json`.
- Errors are logged and swallowed.

**How it went:**
- 2026-12-07: built as the lab's hooks, 324 lines (number 1299, commit 3636066d).
- 2026-12-08: plugin id `df` became `datasets-frontier` (number 1285, commit d4d50e68).
- 2026-12-08: the shipped counterpart merged switched off (PR 54, commit 08ddb676). Its risk gate was cut after review. This lab copy kept its gate.
- 2026-12-23: lab carried to a private repository (commit f3c84ac1).
- 2026-12-24: weakened. Pauses between stages removed; only send/ship waits when the owner is present (number 4514, commit e73bb33e).
- 2026-12-25: tightened. While away, send/ship no longer says "don't stop to ask" (number 4511, commit a024ee1c).
- 2026-12-25: "The lane hooks, their lab copy and their tests are back as they are on main" (commit bad7c349). So the 4514 and 4511 changes appear to have been undone.

**What was measured:**
The packet does not clearly tie any figure to a particular version of this script.
- Skill loaded 39 of 39 with a naming hook, 14 of 39 without (Sonnet trials).
- Descriptions started no skills in 24 runs.
- Memory lines: 6 of 12 either way.
- Skill packs cost 45% more; no gain in finished work was shown.
- A lab trial passed 9 of 9, then failed live on 7 Dec.
- The shipped hooks, not this script: 272 tests reported passing. Run with the router on 8 real prompts, lanes on and off, 0 errors (commit d6be8404).

**What they ruled:** (about the shipped lane hooks)
- 2026-12-13, card SB-LANES: "Lane hooks stay off".
- 2026-12-13, same sitting: "Accept decision 0009".
- 2026-12-13, card 293: "Yes to all (Recommended)" to a list including "Stay as is: lane hooks off".
- Undated: the owner said that only a hook that runs the appropriate skill combination for loading into GitHub is launched.

**State at the end:**
- A lab script, kept as evidence for ADR-0009 (commit f3c84ac1). Not a daily-use hook.
- The shipped counterpart, `lanes.py`, is off by the owner's ruling.
- The packet shows no replacement or retirement of the lab script.

**Worth keeping:**
- Worked: naming a skill at the moment it applies got it loaded, 39 of 39 against 14 of 39.
- Worked: `fail` reads the raw strings, because JSON dumping hid "1 failed" (code comment, number 1299).
- Worked: skill names are compared without the prefix, through `short()` (number 1299).
- Wrong: the lab tested its own copy, not the shipped file. A 9 of 9 pass then failed live. Running the shipped file was proposed, not done.
- Wrong: the word-matching risk gate erred in both directions and was cut from the shipped set.
- Wrong: a review of the shipped set said it "pushes unasked when on".
- Risk, from reading number 4511: any next prompt releases the push wait, even a "no". Only the note's wording guards it.
- Risk, from reading number 4511: when the owner is away, the push limit is only wording in the block.
- Stale: the docstring in number 4511 still says "pause if [the owner] is here".
- Watch: two notes can land on one correction message when the router also runs.

**Where:**
- First: number 1299.
- Best: number 1285. This is my judgement: it has the current skill names and appears to match what main kept (commit bad7c349). The packet ranks none.
- Last: number 4511.
