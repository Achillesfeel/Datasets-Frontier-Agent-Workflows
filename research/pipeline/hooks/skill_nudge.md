# skill_nudge
**What it was for:** A note when a chat runs a skill's script without having loaded the skill, because the owner said that no skills were ever being used; on 12 Dec 2026 the owner said yes, to build it. Claude had run Prefetch and Bare Agents scripts by path, skipping the steps on their pages (number 4609).
**Fires on:** PostToolUse, Bash and PowerShell, only for commands naming `scripts` (an `"if"` filter) (number 4613). **Does:** note only, never blocks. It fires when a command runs a script in a skill's `scripts` folder and this chat's skill log shows no load; once per skill per chat; none for helper agents (number 4613). It says nothing if the log cannot be read (number 4613).
**The words it says:** "A script from {name} ran without a matching skill load. Check its relevant steps with the Skill tool if needed." (same in numbers 3587 and 4613)
**Its settings and switch:**
- Off: `"skill-nudge": "off"` in `switches.json` beside the script. A missing or unreadable file means on (number 4613).
- Skill log: `SKILL_LOG_FILE`, else `"log"` in `skill-log.json`, else `skill-loads.tsv` under the user's home (number 4613).
- Store: 1 empty file per chat and skill; `SKILL_NUDGE_STORE` overrides the place (number 4613).

**How it went:**
- Date not given: first built as a skill nudge inside `prefetch_nudge.py`. It also noted a turn of 5 or more tool calls that loaded no skill.
- 23 Dec 2026: the Prefetch half was switched off, but the hook still started on every read, search, command and message.
- 24 Dec 2026: split into its own file, starting only on commands naming a scripts folder; `install.py` removes the old entries (commit 5201529a). The number 4613 header dates the split the same day.
- 24 Dec 2026: header gained the owner's quote (number 4609).
- 24 Dec 2026: header dropped the line about a chat open across the install hearing a second note (number 4613). The code is unchanged in the diff.
- 24 Dec 2026: later commits note when the old switch key can go (3430a11f) and reword old choices treated as fixed rulings (42afa4d1). The packet does not say either changed this hook.
- 25 Dec 2026: live on the 3 logins in place of `prefetch-nudge`.

**What was measured:**
- Tests: 26 of 26 passed, and the old nudge tests still passed (first version, inside `prefetch_nudge.py`).
- 51 of 1,195 real commands fired the first version, all of them skill scripts.
- Time per call: 372 ms before, 321 ms after (first version).
- Hook starts: 2,178 cut to about 235 a day (the narrowed replacement).
- A Sonnet review led to 9 more tests that were red before their fixes.
- Prefetch half, not this note: followed 0 times in 29 of the owner's chats (number 4613).
- Whether chats follow the skill note: not measured.

**What they ruled:**
- 12 Dec 2026: the owner said yes, to build it (number 4609).
- 8 Dec 2026, about the prefetch nudge, not this note: the owner said it was the most cost-saving tool they had made.

**State at the end:** On. Live on the 3 logins since 25 Dec 2026. An undated "open" lesson says "Not installed", from the pull request text about the earlier `prefetch_nudge.py` form. Whether it overlaps the plugin's lanes and route hooks was left unchecked.

**Worth keeping:**
- Worked: a narrow `"if"` filter, cutting starts from 2,178 to about 235 a day.
- Worked: every fire in the first version's sample was a real skill script, 51 of 1,195 commands.
- Worked: a fresh Sonnet review found gaps, giving 9 red-first tests.
- Worked, by design: once per chat and skill through exclusive file creation, and fail-open with exit 0 (number 4613).
- Went wrong: sharing a file with the Prefetch reminder meant a switched-off feature still started on every read, search, command and message (commit 5201529a).
- Not shown: that the note changes what a chat does. No follow rate is in the packet.

**Where:** first number 3587; best number 4613 (my pick: last version, same code, fullest accurate header); last number 4613.
