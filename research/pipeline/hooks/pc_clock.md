# pc_clock (later `clock.py`)
**What it was for:** stop chats writing dates and times from memory. On 5 Dec the owner asked whether their task bar should not be read, so that it is known and dated to this PC (number 3582).

**Fires on:**
- First version: SessionStart and UserPromptSubmit always; PostToolUse (any tool) only if 5 minutes or more since it last spoke in that chat. **Does:** note only. Helper agents get nothing (number 4029).
- Last version: UserPromptSubmit, at the first prompt and then after 15 minutes or more; a helper agent counts as its own chat. **Does:** note (number 3582).
- Last version: PreToolUse on Write, Edit, MultiEdit. **Does:** note, never asks or blocks. It fires on a newly added stamp dated today or later that is ahead of the clock or more than 10 minutes behind (number 3582).
- Left out: bus files, UTC stamps, earlier days, and stamps already in the file (number 3582).

**The words it says:**
- First: `PC clock: {date}, {clock}. Use this for any date or time you write. Never guess one.` (number 4029)
- Last, on a prompt: `PC clock: {now:%a} {now:%Y-%m-%d %H:%M}. Copy any date or time you write from here.` (number 3582)
- Last, before a write: `PC clock: {"; ".join(bad)} of the clock. If it means now, use {now:%Y-%m-%d %H:%M} (the clock), and fix the line.` (number 3582)
- Each item in `bad`: `{stamp} is {n} minute(s) ahead` or `{stamp} is {n} minutes behind` (number 3582).

**Its settings and switch:**
- Switch, both versions: `"pc-clock": "off"` in `switches.json` beside the script. Every failure exits 0 silently (number 4029, number 3582).
- First: `pc-clock.json` `{"minutes": 5}`; `PC_CLOCK_STORE`; `PC_CLOCK_NOW`; one state file per chat in the temp folder (number 4029).
- Last: fixed values of 15 minutes quiet, 10 minutes late and 1 day of state kept; `CLOCK_NOW` for tests; state in `pc-clock-state` beside the script (number 3582).

**How it went:**
- 5 Dec: first version and installer entered the repo (number 4029, number 4028, commit 37ac7c82).
- 7 Dec: installer changed to start the hook with no shell; live entries on all four logins switched (number 3989, commit 61adeb7f).
- 8 Dec: installer seen again; what changed is not shown (number 3933).
- 8 Dec: removed with five other hooks on the owner's word (commit a3ed441c).
- 11 Dec: guessed bus stamps were still happening.
- 12 Dec: the owner asked for it again; rebuilt as `clock.py`, draft PR 75, not installed at that point (number 3582).
- 13 Dec: picked for the 3 logins on card SP-2. This version spoke on every prompt, added the stamp check and kept no files.
- 21 Dec: that README line was cut (commit `79cd235`). A later line says it skips an identical prompt clock in the same minute and context; that line is undated.
- 23 Dec: weakened to once per 15 minutes per chat, with state files, because it spoke too often (number 3582).

**What was measured:**
- First version: 80 checks passed and a checker agreed; no live run inside Claude Code is recorded there.
- No-shell start: about 20 ms less per start, stated for the clock, nudge and milestone hooks (commit 61adeb7f).
- Rebuild: 36 checks passed, and failed against an empty hook.
- Guessed times: up to two and a half hours fast.
- 11 Dec: 20 of 89 bus entries stamped after they arrived, up to 3 minutes ahead.
- One lane: 9 of 33 written times ahead of the clock, by 1 to 26 minutes.
- Before 23 Dec: "41 times a chat, 69 of them in the same minute as the line before" (number 3582). As written, 69 exceeds 41, so the unit of one figure is unclear.
- Cost of the prompt line: about 20 tokens (number 3582).
- Whether the hook reduced wrong times: not measured.

**What the owner ruled:**
- 5 Dec: the owner asked whether their task bar should not be read, so that it is known and dated to this PC (number 3582).
- 7 Dec: the owner's yes to the no-shell start; exact words not given (commit 61adeb7f).
- 8 Dec: the owner said it was not needed, versions being the replacement.
- 8 Dec: the owner said to remove the clock (number 3582, which implies the date).
- 12 Dec: the owner said to task it to be built into a hook correctly (number 3582).
- 13 Dec: picked on card SP-2; exact words not given.
- Date not shown: the owner chose the recommended answer, yes to all 8, where item 2 was "Install the PC clock hook you asked for on 12 Dec."

**State at the end:** on, as the rebuilt `clock.py`, which replaced the 8 Dec version.
- The catalogue lists `pc-clock.py` with both events and its switch.
- Lessons say a clock hook was later installed. The install date is not given.

**Worth keeping:**
- Worked: checking written stamps as well as telling the time; a note only, with bus files left to the bus gate (number 3582).
- Worked: tests that fail against an empty hook.
- Worked: speaking when state is missing or broken, or the clock was set back (number 3582).
- Went wrong: speaking too often, with many repeats in the same minute (number 3582).
- Went wrong: the first version only told the time, and was removed (number 3582, commit a3ed441c).
- Went wrong: written reminders did not stop guessed stamps.
- Went wrong: after removal, memory lines still pointed at the hook and had to be corrected.
- Conflict in the record: a lesson says the first version was not installed, but the 7 Dec commit says live clock entries were switched on all four logins (commit 61adeb7f).

**Where:** first number 4029; best number 3582; last number 3582.
