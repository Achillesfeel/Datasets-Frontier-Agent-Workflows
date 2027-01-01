# `route_hooks`

**A lab test hook that walks one chat through its work stages, one skill at a time.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 7 December 2026 | 73 lines at first; most not recorded | at least 2 seen | lab hook; on or off not recorded |

## How it works

```text
lane number (1, 2 or 3; 1 if not set)
 │
 ├─► start (you send a prompt)
 │     └─ adds a note: lane name, stages, skills
 │
 └─► stop (the chat tries to finish)
       ├─ stage skill not loaded ─► block, name the skill
       │     └─ 2 blocks at most per stage, then give up
       ├─ all done, another lane next ─► block once,
       │     ask for a hand-off note (HANDOFF.md)
       └─ error ─► log it and carry on

lanes: design and build ► check ► ship
```

## The numbers

No measurement on record.

## How it was tested

No test result for this hook is in the records seen.

The notes list it as a "hook under test" and mention trial tables, but give no numbers for it.

## Where it broke

- 8 December 2026: the plugin's ID changed, so the skill names written into the hook had to be rewritten; fixed (commit d4d50e68).

## Worth keeping

- Each block names the next stage and the exact skill to load. Use it for work that runs in set steps (effect not measured).
- A limit of 2 blocks per stage, with "gave up" logged, limits endless looping (effect not measured).
- Errors are logged and swallowed, so the hook does not break the run it is watching (effect not measured).

---

## The full record

**What it was for:** test hooks for the "lane-into-lane test": each lane is its own chat, run as a chain of stages with skills (number 1300). Lab hooks, not the real plugin's (commit 3636066d; README). No owner words quoted.

**Fires on:** `UserPromptSubmit` (`start`) and `Stop` (`stop`); `LANE_LAB_TURN` picks lane 1–3, default 1 (number 1300).
**Does:** `start` adds a note naming the lane's stages and skills. `stop` blocks while a stage's skill is not recorded as loaded, at most 2 times per stage, then gives up (number 1300).
**Does:** when all stages are done and a next lane exists, `stop` blocks once to ask for HANDOFF.md (number 1300).

**The words it says:** first version (number 1300); the last (number 1286) has the same wording, with the skill prefix changed.
Start: "This is the {name} lane. It runs as a chain of stages, each with its skill: {plan}. Start stage 1 now: load its skill with the Skill tool first. Do one stage at a time; you will be told when to move on."
Stage block: "{lead} stage {nxt + 1} ({label}): load {skill} with the Skill tool and do that stage now."
`{lead}` is "Start" for the first stage, otherwise "Stage {nxt} ({previous stage}) is finished. Carry on to".
Hand-off block: "This lane's stages are done. Before you stop, write HANDOFF.md at the top of the project, replacing any old one: what this lane did, what is left, and the next lane, which is {next_name}, with its skills in order: {skills}."
Lanes: "design and build" (design `another plugin:design-ui`, build `df:incremental-implementation`) (number 1300).
"check" (verify `df:verification-before-completion`, review `df:review-pr`) (number 1300).
"ship" (pre-push check `df:push-preflight`, pull request text `df:pr-writer`, send `df:send`) (number 1300).
Last version: every `df:` is `datasets-frontier:`; `another plugin:design-ui` is unchanged (number 1286).

**Its settings and switch:** `LANE_LAB_TURN`; argument `start` or `stop`. No on/off switch in the file. Errors are logged and swallowed so the measured run does not break (number 1300).

**How it went:**
2026-12-07: first seen, 73 lines (number 1300); committed as lab evidence for the lane hooks (commit 3636066d).
2026-12-08: skill prefix `df:` became `datasets-frontier:` because the plugin id changed (number 1286; commit d4d50e68).
2026-12-23: the lane-lab files carried into a private repository, byte for byte (commit f3c84ac1).

**What was measured:** not measured for this hook in the packet. The README lists it among "hooks under test" and mentions trial tables in a results folder, but gives no numbers for it.

**What they ruled:** none found.

**State at the end:** a lab hook, kept in lane-lab and carried over on 2026-12-23 (commit f3c84ac1). The packet does not say it was switched on, off, retired or replaced. The "switched off by default" merge is about the df lane hooks, not this file (commit 08ddb676).

**Worth keeping:**
Design, effect not measured: each `Stop` block names the next stage and its exact skill (number 1300).
Design, effect not measured: a 2-block cap per stage with a logged "gave up" limits looping (number 1300).
Design, effect not measured: the hand-off note names the next lane's skills in order (number 1300).
Design, effect not measured: failures are caught so the hook never breaks the run it measures (number 1300).
What went wrong: the hard-coded skill names had to be rewritten when the plugin id changed (number 1286; commit d4d50e68).
Open question: whether the plugin's lanes and route hooks overlap key-lanes, skill-nudge and plan-skills was unchecked; "Names match; contents were not opened". The packet does not say this means this lab file.

**Where:** first number 1300; best number 1286 (same logic, current skill names; a judgement, not a measurement); last number 1286.
