# `prefetch_nudge.py`

**A hook that suggests fetching files in one batch after a chat reads three by hand.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 5 Dec 2026 | 102 lines at first, at most 377 | 9 | Batch-fetch note switched off 23 Dec 2026. The skill check half is now `skill_nudge.py`. |

## How it works

As it stood before the switch-off:

```text
 new message          file read, search or command
      │                          │
      ▼                          ▼
 starts a new turn      skip instruction files, helpers
                                 │
                 ├─ 3rd working read or search
                 │     └─► find Prefetch ─► suggest batch
                 │
                 └─ script from a skill not loaded
                       └─► one short hint

 It only adds notes. It never blocks. Writes stay quiet.
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Prefetch note followed, in the owner's chats | not recorded | 0 times in 29 |
| Time per call when the skill check was added (12 Dec; PC load not recorded) | 372 ms | 321 ms |
| First skill check, replayed on 1,195 real commands from 12 Dec | not recorded | fired on 51, all skill scripts |

No measurement of money or tokens saved is on record.

## How it was tested

**1. Was the note followed? Recorded by 23 Dec 2026**
- **Tested on:** the owner's chats
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** how often the note was followed
- **Result:** 0 times in 29
- **Falls short:** dates, models, tasks and counting method are not recorded. It does not measure what following it would save.
- **Verdict:** thin
- **Source:** hooks README, line 39

**2. Replay of real commands, 12 Dec 2026**
- **Tested on:** 1,195 real commands, first version of the skill check
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** which commands set it off
- **Result:** fired on 51, all of them skill scripts
- **Falls short:** does not show missed cases, or that the hint helped
- **Verdict:** thin
- **Source:** pull request #64

**3. Speed check, 12 Dec 2026**
- **Tested on:** calls to the hook
- **Against:** the old hook
- **Run by:** not recorded
- **Judged by:** time per call
- **Result:** 372 ms before, 321 ms after, so no added cost was seen
- **Falls short:** number of runs and PC load are not recorded
- **Verdict:** thin
- **Source:** pull request #64

**4. Code tests, 11 to 12 Dec 2026**
- **Tested on:** the hook's own test files
- **Against:** the old hook, for new features
- **Run by:** test scripts. A Sonnet review of the first skill check led to 9 of the tests.
- **Judged by:** pass or fail
- **Result:** 52 of 52, then 65 of 65 (9 new tests failed on the old hook). Later, skill check 26 of 26, nudge 67 of 67 and folder finding 7 of 7.
- **Falls short:** does not show the notes save anything
- **Verdict:** only shows that it runs
- **Source:** pull requests #49, #53, #58 and #64

## Where it broke

- By 11 Dec 2026: a fixed folder path could go stale. Fixed that day by finding the installed folder.
- The installer's default home pointed at the old login. It now uses `Path.home()`.
- 11 Dec 2026: the test read the PC's real plugin list, and 3 of 51 checks failed. Fixed.
- 12 Dec 2026: review of the first skill check led to 9 tests that failed. Fixed.
- By 23 Dec 2026: the Prefetch note was followed 0 times in 29. It was switched off.
- After switch-off: the hook still started on every read, search, command and message. A fix for this file is not recorded.

## Worth keeping

- The three-read trigger: one short note, no blocking. The owner called it "the single most cost saving tool I have made" (8 Dec 2026). That is an opinion, with no figure recorded.
- The skill hint: use it when a skill's script runs without the skill loaded.
- Before bringing back the batch note, measure whether chats follow it and what it saves.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-05 | born | 102 | One note per turn at third read, giving packet commands; skips helper agents. |
| 2026-12-11 | better | 159 | Finds installed scripts folder, replacing a hardcoded path that could go stale. |
| 2026-12-11 | bloat | 186 | Adds the script list reminder on new scripts, an unrelated job in the same hook. |
| 2026-12-12 | bloat | 377 | Adds skill-load policing, command parsing, log reading and locks; longer the script list text. |
| 2026-12-20 | better | 352 | Ignores onboarding files, drops turn-level skill nag, softens and narrows notes. |
| 2026-12-21 | better | 351 | Shorter prefetch and the script list notes, so less context added. |
| 2026-12-22 | better | 332 | Removes the script list reminder; skill check and its machinery remain. |
| 2026-12-22 | same | 338 | Follows plugin rename; a broken registry no longer falls back to leftover cache. |

### The page the records made

> **Before you use this page.** Prefetch is retired, so the commands in the messages below do not run any more. Its work is done by `pack.py`, `batch.py` and `lane.py` in Frontier Loadout.
>
> The hook grew to carry four notes. The one that matters here is the first: fetch the rest in one go. [Its first version](../originals/2026-12-05-prefetch_nudge.py) has only that.
>
> **What it counted:** each different file opened with Read, and each Grep or Glob. Files read through Bash or PowerShell were not counted. A Bash command that named one of the Prefetch scripts stopped the note for that turn.
>
> **The 0 of 29** has no record of which wording it was measured on. The words were softened on 20 and 21 December and the figure was written down on 28 December. "Best number 3596" further down is the page writer's view. That version says "keep one-offs direct".
**What it was for:** The owner wanted Prefetch made a task that is picked automatically and very easily, and is always known to the accounts (number 4057). A chat pays for its whole conversation again on every tool call (number 4057).

**Fires on:** PostToolUse for Read, Grep, Glob, Bash and PowerShell, plus Write while the script list part existed. UserPromptSubmit resets the turn (number 4057) (number 3896).
**Does:** note only, never asks or blocks. Helper agents are skipped (number 4057).
- Prefetch: once a turn, at 3 files or searches, if no prefetch script has run (number 4057). Later versions skip CLAUDE.md, AGENTS.md and SKILL.md (number 3641).
- the script list: a Write makes a new .py, .ps1, .js, .cjs, .mjs or .sh file; once a turn (number 3896).
- Skill: a command runs a skill's script without the skill loaded; once per skill per chat (number 3853).
- Turn: the last turn made 5+ tool calls and loaded no skill (number 3853). Gone by (number 3641).

**The words it says:**

Prefetch, first (number 4057):
```
Prefetch: that is {n} files read by hand this turn. Each further call carries the whole chat again.
Fetch the rest in one go, by script:
- Named files: python "{s}/packet.py" --root <project> --brief <a file that names the files as path or path:line>
- A folder you will read yourself: python "{s}/folder_packet.py" --out-dir <folder> --max-bytes 60000 <folder>
For more than one packet's worth, plan a bare-agents run, one brief for each agent.
```
Prefetch, last (number 3596) (number 3616):
```
Prefetch: {n} files or searches. Keep one-offs direct.
For repeated reads:
python "{s}/packet.py" --root <project> --brief <file>
python "{s}/folder_packet.py" --out-dir <folder> --max-bytes 60000 <folder>
Check paths and freshness. Read clipped or missing lines directly.
```
Scripts not found, first (number 3896):
```
Prefetch: that is {n} files read by hand this turn. Each further call carries the whole chat again.
The prefetch plugin's scripts were not found for this login (looked in {f}/plugins). Load the prefetch skill and
use the scripts folder it names, and tell [the owner] that prefetch is not installed for this login.
```
Scripts not found, last (number 3616):
```
Prefetch: {n} files or searches this turn. The scripts were not found in {f}/plugins.
Keep direct reads for known files. Check the install only if a shared packet would help.
```
the script list, short first form (number 3896):
```
the script list first: {name} is a new script. Before writing another, run:  python -m [the script list] find <words>
If a the script list tool does the job, use it, or version that tool, and retire this script. the script list is [the owner]'s one home for
repeated jobs: python -m [the script list] list
```
the script list, last (number 3637):
```
the script list first: {name}. Search by purpose and by the data it reads:
python -m [the script list] find <words> or python -m [the script list] list
Reuse or version the match, else extend the closest tool or list. Extend the existing script, file or tool at its cause.
Fold derivative copies and renamed variants back into one. Then retire this script.
```
Skill, first (number 3853):
```
Skill not loaded: this command ran a script from the {name} skill, which this chat has not loaded.
Load it now with the Skill tool ({name}) and follow its steps: running its scripts alone skips its checks.
[the owner]'s memory: load every skill that fits the job, at the start of each step and again before calling it done.
```
Skill, last (number 3616):
```
A script from {name} ran without a matching skill load. Check its relevant steps with the Skill tool if needed.
```
Turn (number 3853):
```
Skills: the last turn made {n} tool calls and loaded no skill. Before the next step, load each skill that
fits it with the Skill tool and name it. [the owner]'s memory: load every skill that fits the job, at the start of each
step and again before calling it done.
```

**Its settings and switch:**
- `prefetch-nudge.json`: `reads` (default 3) and `scripts` (the folder; only a fallback from number 3896 on).
- `switches.json`: `"prefetch-nudge"`, `"script-list-nudge"`, `"skill-nudge"`, each `"off"` to stop it (number 3853).
- Environment: `PREFETCH_NUDGE_STORE`, `SKILL_LOG_FILE`. `skill-log.json` gives `log` (number 3853).
- Every failure exits 0 silently (number 4057).

**How it went:**
Version numbers do not give the order within a day. The order below on 11, 12 and 22 Dec is inferred from the code and commits.
- 5 Dec: first version, prefetch note only (number 4057) (commit 37ac7c82).
- 11 Dec: script folder found at run time, because the written path was stale (number 3910) (commit 595e69f2).
- 11 Dec: grew a the script list note; a new file was detected by searching the response for "create" (number 3898) (commit f12d9f45).
- 11 Dec: fixed to read the response's `type`, because rewrites got the note (number 3896) (commit 4c4da04b).
- 12 Dec: grew the skill and turn notes (number 3858) (commit 5001c298).
- 12 Dec: the script list text lengthened (number 3853) (commit df466ad9).
- 20 Dec: weakened to optional advice; turn note removed; instruction files skipped; state lock already present (number 3641) (commit def4329d).
- 21 Dec: texts shortened (number 3637) (commit 79cd2354).
- 22 Dec: the script list note removed; Writes stay quiet (number 3616) (commit 75fb7131).
- 22 Dec: also finds the renamed plugin `datasets-frontier-prefetch`; a registry is no longer overridden by a leftover cache (number 3596) (commit 5181e582).
- 23 Dec: Prefetch half switched off.
- 24 Dec: split; Prefetch reminder cut, skill note moved to `skill_nudge.py` (commit 5201529a).
- 25 Dec: `skill_nudge.py` live on 3 logins in its place.

**What was measured:**
- Prefetch reminder followed 0 times in 29, in the owner's chats.
- Skill note first version fired on 51 of 1,195 real commands, all skill scripts.
- Time per call: 372 ms before the skill nudge, 321 ms after.
- Stale path: pointed at 1.4.3 while 1.7.1 was installed; 8 of 11 scripts differed and `lane.py` was missing.
- Folder-fix test: 2/7 on old source, 7/7 on new (commit 595e69f2).
- the script list: 20 setup scripts written in one day, 8 after the memory line, 4 doing one job (number 3896).
- Tests: 51 passed (early hook); 65 of 65 (commit f12d9f45); 67 of 67 (commit 4c4da04b); skill nudge 26 of 26 (commit 5001c298).
- Whether the script list or skill notes were followed: not measured.

**What the owner ruled:**
- 8 Dec 2026: the owner said the prefetch nudge was the most cost-saving tool they had made.
- 11 Dec 2026: the owner asked for the script list nudge to be added (number 3896).
- 12 Dec 2026: the owner said yes, build it, after saying that the chats never used any skills (number 3853).
- Undated: the owner wanted Prefetch made a task that is picked automatically and very easily, and is always known to the accounts (number 4057).
- On switching it off: no exact words found. A lesson says it was switched off on the owner's word.

**State at the end:** Prefetch note off since 23 Dec and retired on 24 Dec: followed 0 times in 29, and its hook still started on every read, search, command and message. The skill note was replaced by `skill_nudge.py`, which starts only for commands naming a scripts folder (commit 5201529a).

**Worth keeping:**
- Worked: finding the plugin folder at run time from `installed_plugins.json`. Test went 2/7 to 7/7 (commit 595e69f2).
- Worked: narrow skill detection. All 51 firings were skill scripts.
- Worked: lock and temp-file swap for hooks running side by side (number 3616). Its own effect was not measured.
- Wrong: a hard-coded versioned path sent 3 logins to an old copy.
- Wrong: searching for "create" fired on rewrites; use `tool_response.type` (commit 4c4da04b).
- Wrong: the Prefetch advice was not followed (0 of 29), despite the owner's high rating of it.
- Wrong: a switched-off feature still cost a process start on each matched event. Use `"if"` filters.
- Wrong: fixes sat in source without being installed; check the live copy.

**Where:** first number 4057; best number 3596 (my judgement: the fullest plugin lookup with the shortened texts); last number 3596 by content (the packet lists number 3616 last, but its code appears earlier).
