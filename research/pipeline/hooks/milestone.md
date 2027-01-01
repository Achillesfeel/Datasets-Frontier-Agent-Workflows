# milestone

**What it was for:**
- The owner asked (7 Dec) that at every 250k of context used, a hook fire and force a quick review and update: quickly review the statistics, run self-eval, update the Lessons.md file with the 4 categories, and continue working (number 3997).
- It replaced the compact buffer. The owner's reason was that they could not control the flow: if a long run was achieving good work, a compaction could unravel it, but a forced update would sharpen the potential outcome (number 3997).

**Fires on:** PostToolUse and UserPromptSubmit. No tool filter is shown. (number 3997)
**Does:** note only, as `additionalContext`. It never blocks or asks. (number 3851)
- It fires once for each 250,000 tokens of context (250k, 500k, 750k and so on). (number 3851)
- It reads the size from the end of the chat's transcript, with no model call. (number 3851)
- If a compact takes the chat below a noted milestone, it re-arms. (number 3851)
- Helper agents (`agent_id`) get nothing. Any failure exits 0 silently. (number 3851)

**The words it says (last version, number 3851):**
```
Milestone: this chat has used {size:,} tokens of context (a review comes every {every:,}). Take a few minutes for a quick review now, then carry on with the task. Don't stop or wait for [the owner].
1. Your statistics since the last milestone (or since the start): what got done, tool calls that failed or had to be repeated, [the owner]'s corrections, and any agent runs and what they cost.
2. Run the datasets-frontier:self-eval skill on that work: an honest grade for ambition and for execution.
3. Add what's new to the project's LESSONS.md, one line per lesson, with this command (it adds to the end of the file; don't read or rewrite the file):
   python "{lessons}" add --dir "{cwd}" --type <win|loss|convention|preference> --line "<the lesson>" --source "<this chat, or the file it came from>"
   - win: what worked, and why.
   - loss: what it cost, then what to do now.
   - convention: how things are done in this project.
   - preference: what [the owner] wants.
   Only lessons that are new and true. A few good lines beat many.
4. Assume the chat can be cut off: write progress (done, next, the exact re-check command, the time) at every stopping point, so wrap-up is the last update, not the only one.
5. Then pick up exactly where you left off.
```
**First version (number 3997), where it differs:**
- Line 2 read: `Run the df:self-eval skill on that work: an honest grade for ambition and for execution.`
- There was no "Assume the chat can be cut off" line.
- The last line read: `4. Then pick up exactly where you left off.`

**Its settings and switch:**
- `milestone.json` beside the script: `{"every": 250000}`. A bad or non-positive value falls back to 250,000. (number 3851)
- Off switch: `"milestone": "off"` in `switches.json` beside it. (number 3851)
- State: one file per session in the `claude-milestone` folder in temp. `MILESTONE_STORE` overrides the folder. (number 3851)
- The lesson writer is `lessons.py` beside the script. (number 3851)

**How it went:**
- 7 Dec: built, replacing the compact buffer on all four logins, on the owner's word. (commit ae4af61a)
- 7 Dec: started with no shell (exec form) to start faster. The installer was fixed to find its own entries. (commit 61adeb7f)
- 7 Dec: merged as pull request 30. (commit 06925136)
- 8 Dec: the skill name changed from `df:` to `datasets-frontier:`. (number 3959)
- 8 Dec: switched off "for now", script kept.
- 12 Dec: grew a step to write progress at every stopping point. (number 3851) (commit df466ad9)
- 13 Dec: the installer was fixed to use the current user's home and got its first test. (commit b8b51534) (number 3735)
- 13 Dec: taken out of the settings, on card SP-1.
- 24 Dec: 13 installers became one `install.py`. Milestone was retired but stayed installable. (commit f9371123)
- 31 Dec: listed as "retired, still installable through a PARKED entry", and proposed for removal.

**What was measured:**
- 22 tests at build, two seen failing. (commit ae4af61a)
- Start time on the owner's PC: 23 ms direct against 44 ms through Git Bash, about 20 ms saved per start.
- "11 minutes of PC time a day" wasted while off. The method is not given.
- It fired in a real chat. No count is given.
- Effect on work quality, lessons or cost: not measured.

**What the owner ruled:**
- 7 Dec: the two statements under "What it was for". (number 3997)
- 8 Dec: the owner said to remove pre-compact, an old skill script replaced by milestone.
- 8 Dec list (H1003, 03:15Z): the owner said milestone is kept, as it is the better, improved version of compacting.
- 8 Dec: the owner said to turn it off for now but keep the script.
  - A fuller account adds that they said it needed to be set up properly first, and that this was a temporary switch-off.
- Date not given: the owner said to leave it off. The same record says who first turned it off is not shown.
- Card, 17:05, date not shown: the owner chose the recommended answer, yes to all 8. Item 1 was "Take out the milestone hook. It's off, but still wastes 11 minutes of PC time a day."
  - It appears to be the 13 Dec card SP-1, but the packet does not link the two numbers.
- A ruling on the 31 Dec proposal to delete the code: none found.

**State at the end:**
- Retired and off. It is out of the login settings since 13 Dec.
- The code was still in the repo and installable on 31 Dec.
- Why: switched off on 8 Dec to set up properly first, then removed because it cost PC time while off.
- No replacement hook is named. A 500k refresh rule had nothing carrying it while the hook was off.
- The 31 Dec plan also says its `LESSONS.md` output is something `PROJECT.md` rules out.

**Worth keeping:**
- Worked: a note-only review that tells the chat to carry on. The owner called it the better, improved version of compacting.
- Worked: sizing from the transcript with no model call, once per step, re-arming after a compact. This is the design (number 3851). Its separate effect was not measured.
- Worked: exec-form start, 23 ms against 44 ms.
- Went wrong: the old installer could not see exec-form entries, so a reinstall would have doubled them. (commit 61adeb7f)
- Went wrong: the installer wrote into the old Windows user's home, so installs changed nothing, and it had no test. (commit b8b51534)
- Went wrong: switched off but still registered, it kept costing PC time.
- Watch: with auto-compact also off, a full chat stops with a context-limit error until /compact or a new chat.

**Where:**
- First: number 3997 (installer: number 3994).
- Best: number 3851. This is my pick as the fullest text; the packet does not rank versions.
- Last: number 3851 (installer: number 3735).
