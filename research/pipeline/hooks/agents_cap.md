# `agents_cap`

**Asked the owner before bare agents launched with caps totalling over USD 5.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 5 Dec 2026 | 247 lines at first, 324 at most | 8 | Retired 23 Dec 2026, no replacement named. The owner no longer wanted the budget ask, having used bare agents enough to just allow it |

## How it works

```text
Bash or PowerShell command
 │
 ▼
Names a launch script? ─ no ─► silent
 │  (one-shot, tool worker, chain, workflow)
 ▼
Add up the money caps
 │
 ▼
Over USD 5, or chain may pass its own cap? ─ no ─► silent
 │
 ▼
Owner's last message asked for the run? ─ yes ─► silent
 │
 ▼
Ask, showing the total (can be set to refuse)
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Launch count test, 11 Dec | 10 of 19 | 19 of 19 |
| Two commands on 2 lines, 11 Dec | 1 of 2 | 2 of 2 |
| Path fix tests, 12 Dec | not recorded | 107 passed |
| Checks before going live | not recorded | 73 passed |
| Live USD 6 launch | after "hello": asked | after "run the chain": started unasked, as a go word |
| Live USD 9.34 command | whole: waited 11:45 to 13:20, nothing ran | split into USD 4.95 and 4.75: both went through |

The effect on spending was not measured.

## How it was tested

**1. Live go word check, date not recorded**
- **Tested on:** a USD 6 launch with the live hook, cap USD 5
- **Against:** the owner's message "run the chain" or "hello"
- **Run by:** not recorded
- **Judged by:** asked or not asked
- **Result:** started unasked after "run the chain"; asked after "hello"
- **Falls short:** only 2 messages; does not show money saved
- **Verdict:** thin
- **Source:** packet, "What was measured"

**2. A real run held at the prompt, date not recorded**
- **Tested on:** a USD 9.34 command
- **Against:** the same work split into USD 4.95 and 4.75
- **Run by:** not recorded
- **Judged by:** whether it ran
- **Result:** whole command waited from 11:45 to 13:20 and did not run; both parts went through
- **Falls short:** shows the limit is per launch, so splitting gets under it
- **Verdict:** thin
- **Source:** packet, "What was measured"

**3. Launch count test, 11 Dec 2026**
- **Tested on:** 19 launch count cases
- **Against:** the installed hook
- **Run by:** not recorded
- **Judged by:** cases passed
- **Result:** installed hook 10 of 19, fix 19 of 19
- **Falls short:** test cases only; does not show money saved
- **Verdict:** thin
- **Source:** commit 595e69f2

**4. Two-lines test, 11 Dec 2026**
- **Tested on:** 2 launches on 2 lines
- **Against:** the hook before the fix
- **Run by:** not recorded
- **Judged by:** cases passed
- **Result:** 1 of 2, then 2 of 2
- **Falls short:** very small test
- **Verdict:** thin
- **Source:** commit 595e69f2

**5. Path fix tests, 12 Dec 2026**
- **Tested on:** the go word path fix
- **Against:** nothing recorded
- **Run by:** not recorded
- **Judged by:** tests passed
- **Result:** 107 passed
- **Falls short:** does not show it helps in real use
- **Verdict:** only shows that it runs
- **Source:** PR 77

**6. Checks before going live, date not recorded**
- **Tested on:** the hook before it was live
- **Against:** nothing
- **Run by:** checks plus a checker; model not recorded
- **Judged by:** checks passed
- **Result:** 73 passed
- **Falls short:** not tested live at that time
- **Verdict:** only shows that it runs
- **Source:** packet, "What was measured"

## Where it broke

- Date not recorded: "check the supply chain page" counted as a yes. From 20 Dec only a whole, direct launch request skips the prompt. Mentions and questions still prompt.
- 11 Dec: 2 launches on 2 lines counted as one, so nothing was asked. Fixed.
- 12 Dec: first path fix still let "look in chain/ folder" start a USD 6 run. Fixed.
- 13 Dec: the installer wrote to the wrong user folder, so live setups did not change. Fixed.
- Date not recorded: an ask stalled a run from 11:45 to 13:20. No fix recorded.
- Date not recorded: a launch through a `.ps1` wrapper script is not seen. No fix recorded.
- Date not recorded: the cap read 5 in the file and 50 in memory. No fix recorded.
- Unresolved risk, evidence conflicts: in a headless run, nobody can answer an ask.
  - A review raised it as a lead, not a run.
  - A Lessons line says it stopped bare agents.
  - A reply says nothing was refused, and no agent was launched after 18:14.

## Worth keeping

- Ask, don't refuse, and show the numbers; but an ask can stall an unattended chat.
- Count only text the owner typed; split commands on new lines outside quotes.
- Reach for it when a costly launch needs a yes first; version 4599 has all the fixes, with no measurement of its own.

---

## The full record

**What it was for:**
Ask the owner before a run of bare agents whose caps total more than USD 5. They picked the option of having a hook check the cap (number 4025).
Their limit on it: they said they did not want rules and blocks unless absolutely necessary (number 4025).

**Fires on:**
PreToolUse, Bash or PowerShell (number 4025).
Commands naming `run_oneshot.py`, `run_tool_worker.py` or `run_chain.py` (number 4025), plus `workflow.py` (number 4599).

**Does:**
Asks. It can be set to `deny`; the default is `ask` (number 4025).
It speaks when the summed caps are over the line, or a chain has `--over-cap-ok`, and the owner's last message did not ask for the run (number 4599).
How a cap is counted (number 4599):
- `run_tool_worker.py`: `--budget-usd` × folders after `--dirs`.
- `run_oneshot.py`: `--budget-usd` × packets. `--plan` counts nothing.
- `run_chain.py run`: `--cap-usd`, default 5. `dry` and `apply` count nothing.
- `workflow.py run`: `--cap-usd`, only with `--execute`.

It stays silent for helper agents, commands it cannot parse, and any error (number 4599).

**The words it says:**
First (number 4025):
> Bare agents over the cap: {N agents (models) and a chain run (its agents and models are set in its config)}, up to {total} dollars in all. The line is {line} dollars.

Last (number 4599; new wording since number 3592):
> This launch needs approval under the configured check: {who}, up to {total} dollars in all. The approval line is {line} dollars. This is a per-launch limit, not the remaining job budget.

`{who}` can also include "a workflow job (its agents and models are set in its JOB.json)" (number 4599).

Added in both versions when it applies (number 4025, number 4599):
> The chain has --over-cap-ok, so it may start even when its plan is over its own cap.

Ending for `ask`:
> You can approve it here, or type the command yourself.

Ending for `deny`:
> Not started. Ask the owner: he can type the command himself, or ask for the run in his own words.

**Its settings and switch:**
`agents-cap.json` beside the script: `{"cap": 5, "decision": "ask", "words": [...]}` (number 4025).
Default words: `bare-agents`, `bare agents`, `bare agent`, `run the agents`, `send the agents`, `doers`, `chain`, `/bare-agents` (number 4599).
Switch: `"agents-cap": "off"` in `switches.json` beside the script (number 4025).
Reads the last 4,000,000 bytes of the chat log for the owner's last message (number 4025).

**How it went:**
- 5 Dec: first version and installer, source added to the repo (number 4025, number 4026, commit 37ac7c82).
- 11 Dec: a new line now ends a launch. Before, 2 lines counted as 1 launch with the second one's flags. Installed on their word (number 3902, commit 595e69f2).
- 12 Dec: weaker matching closed. A go word counts only as its own word, in text the owner typed, on a row marked human (number 3754, commit 3dc24051).
- 12 Dec: rows with no origin mark were accepted again (number 3807). This runs against the message of commit 4babe1b5, which says a row with no origin field is not text the owner typed. The packet does not tie versions to commits.
- 12 Dec: a go word followed by a slash and more text is part of a path (number 3810, commit 0c424bd7).
- 12 Dec: fix merged (PR 77) and installed about 18:17.
- 13 Dec: installer now uses the current user's home; before, installs changed nothing on the live logins (commit b8b51534).
- 13 Dec: installers read one list of 3 logins (commit 61e6cd32).
- 20 Dec: tightened. Only a whole, direct launch request skips the prompt; mentions and questions still prompt. Unmarked rows rejected again (number 3630, commit e19bf145).
- 22 Dec: "via claude" / "through claude" accepted after "bare agents"; new prompt text (number 3592).
- 22 Dec: `workflow.py` added; `run_oneshot.py --plan` exempted (number 4599).
- 23 Dec: removed from every login by the owner.

**What was measured:**
- 73 checks passed, plus a checker, before it was live; not live-tested then.
- Launch count test: installed hook 10/19, fix 19/19 (commit 595e69f2).
- Two-lines test: 1/2, then 2/2 (commit 595e69f2).
- PR 77 fix: 107 tests passed.
- Live hook, cap USD 5: a USD 6 launch started unasked after "run the chain"; it asked after "hello".
- A USD 9.34 command waited at the prompt from 11:45 to 13:20 and nothing ran. Split into USD 4.95 and 4.75, both went through.
- The effect on spending: not measured.

**What they ruled:**
- Date not given: they chose that a hook checks the cap, and said they did not want rules and blocks unless absolutely necessary (number 4025).
- H1003, 03:15Z (the entry has no date): they said the agents cap stays.
- 8 Dec, register entry, not a quote of them: "40 agents cap **to $10** (the owner's step)".
- H1031, quoted by a chat (the entry has no date): they said all budgets for anything other than Fable were raised to $50 a run. The hook stayed at 5 until they changed it themselves.
- Card 246, tapped pick for installing 4 hooks including this one: the recommended option, that a Fable chat installs them, 1 at a time.
- 22 Dec 20:04, on all hooks: the owner told a chat, with swearing, to fix all of their hooks (commit 4498bb53).
- 23 Dec: they said they no longer wanted the budget ask, because they had now used bare agents enough to be happy to just allow it.

**State at the end:**
Retired on 23 Dec 2026. The owner took it off every login because they no longer wanted the budget ask.
No replacement is named. Git has it at `b5a8455`.

**Worth keeping:**
- Worked: asking instead of refusing, with the numbers in the question. The owner picked this (number 4025).
- Worked: splitting on new lines outside quotes. Two-lines test went from 1/2 to 2/2 (commit 595e69f2).
- Worked: counting only the owner's typed, human-marked text, never pastes, paths or notices (number 3754, number 3630).
- Worked: requiring a whole direct request, and letting doubt fall to the prompt (number 3630). No live result is recorded.
- Went wrong: loose go words. "check the supply chain page" counted as a yes.
- Went wrong: the first path fix still let "look in chain/ folder" start a USD 6 run.
- Went wrong: two launches on two lines counted as one, so nothing was asked.
- Went wrong: an `ask` stalls an unattended chat. A run sat from 11:45 to 13:20.
- Risk, evidence conflicts: headless `ask` that nobody can answer. A review raised it as a lead, not a run. A Lessons line says it stopped bare agents. The bus reply says nothing was refused, and no agent was launched after 18:14.
- Blind spot: a launch through a `.ps1` wrapper is not seen.
- Went wrong: the cap figure disagreed across places: 5 in the file, 50 in memory.
- Went wrong: the installers wrote to the old Windows user's home (commit b8b51534).

**Where:**
First: number 4025.
Best: number 4599 (my judgment: it has all the fixes; no measurement is recorded for it).
Last: number 4599.
