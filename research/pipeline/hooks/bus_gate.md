# bus_gate

**What it was for:**
- Handing a chat what is new on a shared bus file at the end of its round, with no model call in between (number 3578).
- The owner's reason: keep the bus gate, because it stops excessive cached reads.

**Fires on:** (number 3578)
- PreToolUse, Write or Edit on a bus file. **Blocks** a new entry header stamped ahead of the clock, or more than 10 minutes behind it.
- PreToolUse, Bash or PowerShell. Blocks nothing. Saves the stamps held by each named bus file.
- PostToolUse and PostToolUseFailure, Bash or PowerShell. **Notes** a bad new stamp so it gets corrected.
- PostToolUse, Write or Edit. Arms the gate for that chat. The file it wrote is its own. Other bus files in that folder are the other side's.
- Stop. If the other side wrote something new, sends the chat back to work with the new text only. Otherwise silent.
- UserPromptSubmit. The same check, handed over as context.
- Heartbeat, at Stop: nothing new and no wait running sends the chat back once to start `wait` in the background.
- A bus file is any .md named "bus" or ending "-bus", "_bus" or ".bus" (number 3578).

**The words it says:** (number 3578 is both the first and last gate.py shown, with the same text)
- Ahead: `Bus stamp "{s}" is {off} minute(s) ahead of the clock: it is {HH:MM:SS} now. Write the entry again with "## {YYYY-MM-DD HH:MM}", read from the clock, not worked out.`
- Behind: `Bus stamp "{s}" is {n} minutes behind the clock: it is {HH:MM:SS} now. Write the entry again with "## {YYYY-MM-DD HH:MM}": the stamp says when the entry was written.`
- After a shell command, added to the above: `The entry is already in {path}: correct its stamp now.`
- Quiet side: `Heartbeat: {file} has been quiet for {n} minutes: no entry, no round end and no message.` then one of:
  - `Its gate shows a wait running, so it may be waiting on you.`
  - `It may be waiting on a question only [the owner] can answer, or it may have stopped.`
  - and always: `Look at its window, or tell [the owner].`
- The hand-over, cap and start-a-wait wording are not in the packet (the source is cut off at `load`).

**Its settings and switch:**
- `"bus-gate": "off"` in switches.json beside the script turns it all off. It covers every login on the PC.
- `"bus-heartbeat": "off"` turns off the heartbeat only (number 3578).
- A file named PAUSED in the bus folder or its parent keeps it quiet (number 3578).
- CAP 4 hand-overs per bus folder (read-back plus 3 rounds). MOST 4000 characters per hand-over (number 3578).
- LATE 10 min. QUIET 30 min. FRESH 15 s. TRIES 20 (number 3578).
- `python gate.py more <bus folder>` gives another set of rounds, on the user's word (number 3578).
- `python gate.py wait <chat id> [seconds]`: no seconds means no limit. Timeout exits 3, a fault exits 5 (number 3578).
- Every hook failure exits 0 and says nothing (number 3578).
- Installer: `install_bus_gate.py`, with `--check` for a dry run. It keeps a dated copy of the old script.
- The gate writes no line to hooks.log.

**How it went:**
- 5 Dec: source, tests and installer put into the repository's hooks folder (commit 37ac7c82). The lessons say it was live on four logins, and then armed on Write or Edit only.
- 8 Dec: kept while other hooks were removed as bloat. The 8 Dec commits are account-folder work (commit 2f04af51).
- 11 Dec: grew. Refuses wrong stamps on Write or Edit, because chats worked the time out instead of reading it (commit e885e4f0).
- 12 Dec: grew. Checks shell writes, because `>>`, `tee` and others were never checked. Input is read as UTF-8, so a character cp1252 lacks no longer switches the check off (commit ae21ac09).
- 12 Dec: the command-text parser was replaced by a stamp snapshot before the call and a compare after it (commit 7b0ef232).
- 12 Dec: shell hooks set to start only for commands holding a bus file name (commit eaa422e4).
- 12 Dec: installer keeps dated copies, no doubled entry, keeps a BOM (commits 8eaca7ec, 2a5c2190, 26c27b68).
- 12 Dec: the separate watch_gate.py was retired, since `gate.py wait` does its job (commit cb8103fe).
- 12 Dec: heartbeat built on the owner's word.
- 13 Dec: the `if` filters were removed, because a live `echo >> T-BUS.md` never started the gate (commit e854736f).
- 13 Dec: filters narrowed again on the owner's card, because of the 240 ms cost (pull request 82).
- 13 Dec: installed on 3 logins on the owner's card "Install all 4".
- 13–14 Dec: resting, closing and closed sides are no longer named as quiet, after false wakes (number 3578 comments).
- 15 Dec: `wait` lost its time limit (item 104). Installed 2:13 pm.
- 22 Dec: relative bus names are also looked for in folders reached by `cd` in the same command, because the stamp check was blind after `cd` (number 3578).

**What was measured:**
- 20 of 89 handed-over entries on 11 Dec were stamped after they arrived, up to 3 minutes ahead (commit e885e4f0).
- Windows clock: 1.4 s off internet time (commit e885e4f0).
- Live: a 23:05 stamp was refused at 23:00:03.
- Share of 12,745 Bash commands (5 days, 3 logins) that start the gate:
  - 13.1% with the earlier filters.
  - 100% with no filters, at about 240 ms each.
  - 18.5% with the new filters, at about 120 ms before and after.
- Early tests: all 32 checks passed. Live on one login only.
- Filter removal: 27 installer checks failed on the old installer, 76 passed after. test_gate.py 79 passed (commit e854736f).
- Heartbeat build: $1.71, 1 Opus doer. 7 new checks failed on the old gate.py.
- Review of item 104: about $5.60, 114 passes. No check saw the 3 s sleep being removed.
- Token or cached-read savings: not measured.

**What they ruled:**
- H1003, 03:15Z (date not given): the owner said to keep the bus gate, as it stops excessive cached reads.
- 12 Dec: the owner asked for a mechanical heartbeat built into bus.py by default, and for Opus to be told to do it right away.
- 13 Dec: card answer: not at 240 ms, narrow it with an `if` rule first.
- CARD195 (date not given): the owner said Bare Agents skip it, but if Fable is used, budgets need to be priced for $10 runs with bus.md off; no bus.md is required for Opus, Sonnet or Haiku workflows. They asked for this to be worded a bit better for them.
- CARD246 (date not given): picked "Fable chat installs, 1 at a time (Recommended)".
- CARD335 (date not given), on the round cap: picked "Yes, run more (Recommended)".
- Date not given: picked "Yes, this run only (Recommended)", letting the gate chat run `more` itself.
- Date not given: the owner ruled that the lead reopens freely.
- Beside the first build's lesson, unattributed and undated: a request to make it hook in automatically every time a bus.md is fired.

**State at the end:**
- On. Kept, not retired or replaced.
- The last install recorded is 15 Dec. The packet does not say the 22 Dec `cd` fix was installed.
- The README row still says the heartbeat is not installed. Later installs of the merged gate.py are recorded.
- The memory line routing work through the bus gate was cut on 20 Dec. That was the memory text, not the hook.

**Worth keeping:**
- Worked: handing over only new text. Three chats worked this way and entries were delivered.
- Worked: refusing a wrong stamp and giving the right one. Seen live.
- Worked: checking the file after a shell command instead of parsing the command. A stale `>>` stamp was reported live on one login (commit 7b0ef232).
- Wrong: `if` filters do not see a Bash redirect target, so `>>` went unchecked (commit e854736f).
- Still unchecked: `cat FILE >> X-BUS.md`, and in Bash a file spelt another way such as `Bus.md`.
- Wrong: `cd X && cat >> NAME-BUS.md` checked the old folder and passed. Addressed in number 3578.
- Reported lead, not a run: 2 hooks per matcher can race on the snapshot file.
- Wrong: the cap stopped multi-pull-request work and needed `more`.
- Wrong: heartbeat woke chats over finished sides, costing a full read. Addressed by the resting states (number 3578).
- Wrong: 2 idle chats with waits woke each other every 31 minutes, for ever. The packet does not show this fixed.
- Reported by a review: switching the gate off mid-wait was not seen. A patch was offered. The packet does not say it was applied.
- Wrong: a missing hook file registered as bare `python <file>` blocks calls. The bus gate's other 4 events had to be guarded.
- Watch: open chats keep old hook entries after an install.

**Where:**
- First: gate.py number 3578 (installer first: number 4022).
- Best: number 3578, the only gate.py version in the packet.
- Last: gate.py number 3578 (installer last seen 13 Dec, up to number 3770 in the list).
