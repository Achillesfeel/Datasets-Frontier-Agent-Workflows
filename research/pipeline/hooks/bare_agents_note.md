# `bare_agents_note.py`

**Gives a chat a one-time, short reminder of how to use bare agents.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 5 December 2026 | 67 lines at first, 67 at most | 1 | Home today recorded as "nothing"; on or off not recorded |

## How it works

```text
bare-agents skill loads  OR  launcher command is run
                     │
                     ▼
          First time in this chat?
           ├─ yes ► show one short note
           └─ no  ► say nothing
                     │
                     ▼
      Work carries on (the note never blocks)

If the hook itself fails ► it stays silent
```

## The numbers

No measurement on record.

## How it was tested

Nobody tested it, as far as the records show.

## Where it broke

No failure on record.

## Worth keeping

The one-time, non-blocking note: a reminder at the moment bare agents are about to be used. Whether it helps has not been measured.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-05 | born | 67 | Once per chat, non-blocking advice at bare-agents skill load or launcher command. |

### The page the records made

**What it was for:**
The owner asked for a hook for bare-agents to be wired in before firing it, following the latest recommended approach, and for these bare agents to be used once there is a plan or one is being followed, since they work best with targeted briefs (number 4040).

**Fires on:** whichever comes first in a chat, once only (number 4040):
- PostToolUse for Skill, when the skill is `bare-agents` or ends with `:bare-agents`.
- PreToolUse for Bash or PowerShell, when the command names `run_oneshot.py`, `run_tool_worker.py` or `run_chain.py`.

**Does:** note only.
- Sends `additionalContext` and exits 0. It never returns a permission decision and never blocks (number 4040).
- Stays silent for helper agents (input has `agent_id`), bad input, or any failure (number 4040).

**The words it says:** first and last version are the same (number 4040).

> Bare agents: follow the bare-agents page as it stands now. It is the latest recommended approach.
> If the page was loaded long ago in this chat, load it again.
> Fire bare agents once you have a plan or are following one.
> They work best with targeted briefs, one for each agent: name what it reads,
> what it hands back or changes, and what checks it.
> This is a note, not a block.

**Its settings and switch:** (number 4040)
- Switch: `"bare-agents-note": "off"` in `switches.json` beside the script.
- Store: one small file per chat, by default in `claude-bare-agents-note` under the temp folder.
- `BARE_AGENTS_NOTE_STORE` overrides the store's place.
- The mark is saved before the note is printed, so a store that fails says nothing.

**How it went:**
- 2026-12-05: installed on all four logins while showing 59 passed, 1 failed, because a pipe hid the result.
- 2026-12-05: wording fixed, then 60 checks passed on the source and the installed copy. The earlier wording is not in the packet.
- 2026-12-05: source, tests and installer put in the hooks folder of the private setup repository (commit 37ac7c82, merged 25d1bb32, PR #25).
- 2026-12-08: removed from that hooks folder (`fire-note`) with five other hooks, on the owner's word (commit a3ed441c, merged b9646b15, PR #46). No reason is given.
- 2026-12-10: the new login did not run it.
- 2026-12-31: no login ran any hook. All 4 had `disableAllHooks` true, no hook entry and no hooks folder.

**What was measured:**
- 59 passed, 1 failed: the hook's tests at the first install.
- 60 checks passed: on the source and the installed copy.
- 67 lines: the script (number 4040).
- Effect on how chats briefed or fired bare agents: not measured.

**What they ruled:**
- Date not given: they said they did not want rules and blocks unless absolutely necessary (number 4040).
- Date not given: they said to use these bare agents once there is a plan or one is being followed, since they work best with targeted briefs.
- 2026-12-08, removal: done on the owner's word (commit a3ed441c). Their exact words are not in the packet.

**State at the end:** retired.
- Removed from the setup on 2026-12-08 on the owner's word (commit a3ed441c). No replacement is named.
- Lessons that call it live or say to reuse it describe the earlier state.

**Worth keeping:**
- Worked: a non-blocking note matched their request. It went onto all four logins and passed 60 checks.
- Design to reuse: once per chat, two trigger points, helper agents skipped, silent on failure, off switch (number 4040). The packet has no record of how these behaved in real chats.
- Went wrong: it was installed with a failing test because the output was piped through `tail`. Check the test's own exit code and failed count before installing.
- Went wrong: documentation described hooks that no login was running. Check what is actually registered.

**Where:** first number 4040; best number 4040; last number 4040 (the only version).
