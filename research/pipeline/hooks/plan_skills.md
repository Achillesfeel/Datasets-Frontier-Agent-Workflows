# `plan_skills`

**It reminds the chat to write a step list and name a skill on the steps. It never blocks or asks.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 24 Dec 2026 | 218 lines at first, and at most | 1 (number 3583) | Not approved to switch on. Whether a copy ever ran is not confirmed |

## How it works

```text
Step list, file edit, agent launch or Bare Agents command
 │
 ▼
Person at the chat, and not an agent? ─ no ─► quiet
 │ yes
 ▼
 ├─ 4+ steps, no skill named ─────────────► note
 ├─ Skill named but not installed ────────► note
 ├─ Step started or done, skill not loaded ► note
 ├─ 5+ steps change things, no check ─────► note
 └─ No list: 4th file or 2nd agent ───────► note
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Picking the right skills on 48 of the owner's real jobs (tests the picker, not this hook) | Word search: 32% | Opus: 87% |

## How it was tested

**The hook's own effect has not been measured.**

**1. Who should pick the skill, date not recorded**
- **Tested on:** 48 of the owner's real jobs
- **Against:** word search, compared with Opus
- **Run by:** Opus, and a word search
- **Judged by:** picking the right skills
- **Result:** word search 32%, Opus 87%. Other conditions not recorded
- **Falls short:** does not show that the hook's note helps
- **Verdict:** thin. It supports letting the chat choose, and says nothing on the hook itself
- **Source:** number 3583

**2. Telling agents apart from a person, 24 Dec 2026**
- **Tested on:** Claude Code 2.1.357
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** whether agents carry the same start-up label as the desktop app
- **Result:** agents did inherit it, so the hook uses other signs
- **Falls short:** does not show that the hook works or helps
- **Verdict:** thin. It is one observation behind a design choice
- **Source:** number 3583

## Where it broke

- By 31 Dec 2026: the setup template carried it without approval to switch it on. Fix not recorded (HK14).

## Worth keeping

- A note only, so the chat picks the skills and work is never stopped.
- Spot agents by whether the session is attended and by agent ID, not by the start-up label.
- Before switching on, check overlap with other hooks (HK24) and that the skill log path still matches.

---

## The full record

**What it was for:** On 24 Dec 2026 the owner asked for a plan always to be made for all working tasks that cannot be resolved quickly, for a certain expected tool call to invoke a plan with skills, and said this does not apply to Bare Agents (number 3583).
**Fires on:** PostToolUse, on step-list calls (update_plan, TodoWrite, TaskCreate, TaskUpdate, ExitPlanMode), file edits, Agent/Workflow launches, and Bash/PowerShell commands naming a Bare Agents launcher (number 3583). **Does:** note only, never blocks or asks. Conditions:
- A list of 4 or more steps names no skill (1 note a message).
- A list names a skill in brackets that isn't installed.
- A step that starts, or is ticked off, names a skill this chat hasn't loaded (once a skill a message).
- A list of more than 4 steps changes something and has no check step.
- No list, at the 4th different file or 2nd agent launch (number 3583).
- Quiet unless a person is at the chat (CHATS entrypoint and SESSION_ATTENDED=1), and for any agent_id (number 3583).

**The words it says:** first and last are the same (only number 3583 exists for the script).
- "This list has {n} steps and names no skill. Go through your skill list once, then send the list again with the skill on each step that has one, like "Find the cause (/debugging)". About half the steps usually need none, such as reading a few files, a small edit or telling him the result. If nothing fits, carry on. When an agent does a step, attach that step's skill to its brief."
- "No step has anyone check or attack the result. Add one if this changes something that matters."
- "This is past a quick fix ({why}) and has no step list. Write the steps now: what each one hands the next, how it gets checked, and the skill for each step that has one. When an agent does a step, attach that step's skill to its brief." ({why} is "N files changed" or "agents are going out")
- "There is no skill called /{names} here. Check the name in your skill list."
- "That step was ticked off, and /{names} was never loaded here. If an agent with that skill did it, carry on. If not, load it and do the step again."
- "This step names /{names}, not loaded in this chat yet. Load it now, or attach it to the agent doing the step." (all number 3583)

**Its settings and switch:**
- Off: "plan-skills": "off" in switches.json beside the installed script (number 3583).
- STEPS 4, FILES 4, LAUNCHES 2. A list stays good 20 minutes, or 3 hours with steps still open (number 3583).
- State is 1 file a chat in temp `claude-plan-skills`, overridden by PLAN_SKILLS_STORE. Faults are silent and logged to errors.log there (number 3583).
- Loaded skills are read from SKILL_LOG_FILE, the path in skill-log.json, or skill-loads.tsv (number 3583).
- PLAN_SKILLS_TEST=on bypasses the attended check (number 3583).

**How it went:**
- 2026-12-24: built, not installed on any login; installer (number 4628) waits on the owner's word (commit 14c03cff).
- 2026-12-24: main merged into its branch (commit b0bb0912).
- 2026-12-25: shared installer made to carry it (commit 6b82f124).
- 2026-12-25: merged through pull request #21 (commit d52d2a40).
- 2026-12-31: integration plan notes 9 commands in the template, never approved for a login (HK14).

**What was measured:**
- On 48 of the owner's real jobs, picking the right skills: word search 32%, Opus 87%. This measured the choice of picker, not the hook (number 3583).
- CLAUDE_CODE_ENTRYPOINT=claude-desktop inherited by agents: observed 24 Dec 2026, Claude Code 2.1.357 (number 3583).
- The hook's effect when running: not measured.

**What the owner ruled:** 24 Dec 2026, the request: a plan always to be made for all working tasks that cannot be resolved quickly, a certain expected tool call to invoke a plan with skills, and this not to apply to Bare Agents (number 3583). No approval to install found.

**State at the end:** not approved for any login. It is in the template, and the README says it goes on the logins once the owner says yes to `install.py plan-skills` (HK14). A lesson says the installed `plan-skills.py` names skill-loads.tsv, and live-looking `claude-plan-skills` state was written on 29 Dec, "not confirmed". So a copy may have run somewhere; the packet does not establish it.

**Worth keeping:**
- Design: a note only, with the chat choosing the skills, based on the 32% against 87% result (number 3583).
- Design: detecting agents by SESSION_ATTENDED and agent_id, not ENTRYPOINT, which agents inherit (number 3583).
- Design: a per-chat lock and silent fault logging, so it never stops work (number 3583). No run results show how well these worked.
- Problem: the template carried it although no login had approved it (HK14).
- Problem: overlap with the plugin's lanes and route hooks, key-lanes and skill-nudge is unchecked (HK24).
- Problem: it depends on the skill-loads.tsv path, so moving that file without changing the code breaks the link.

**Where:** first number 3583, best number 3583, last number 3583 (installer: number 4628).
