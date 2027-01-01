# `repo_watch`

**After a shell command, it tells Claude if protected files changed without the owner being asked.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 4 Dec 2026 | 318 lines at first, 337 at most | 3 in the history (the version list names only 2) | Not shown as on. Adopting it was left to the owner |

## How it works

```text
Shell command about to run
 │
 ▼
Note path, size, time: guard files + repos the command uses
 │
 ▼
Command runs
 │
 ▼
Compare
 ├─ no change, or a guard's yes covers it ─► quiet
 └─ other change ─► tells Claude to stop and tell the owner
At session stop: a sweep checks for changes (intended)
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Writing commands, 75 in each figure (same set not recorded) | Existing guards let 50 pass unasked (2 Dec 2026) | repo_watch reported 71 (date not recorded) |
| False alarms on 40 harmless commands | not recorded | 0 |
| Start-up time, this PC under load (2 Dec 2026) | `pwsh` 1,420 ms | Python 100 ms. This compares languages, not the whole script |
| Path cost in the script, `os.path.relpath` (code comment, number 1439) | not recorded | About 16 µs an entry, 1 s at the cap |

## How it was tested

**1. Writes and harmless commands, date not recorded**
- **Tested on:** 75 writes and 40 harmless commands
- **Against:** nothing stated for this run
- **Run by:** not recorded
- **Judged by:** writes reported, and false alarms
- **Result:** 71 of 75 reported, 0 false alarms. PC load not recorded
- **Falls short:** not shown in live use. It reports after the change and prevents nothing
- **Verdict:** thin
- **Source:** number 1439

**2. The gap in the existing guards, 2 Dec 2026**
- **Tested on:** 75 everyday writing commands, and 18 ways to write the switch file
- **Against:** nothing; this tested the existing guards
- **Run by:** an outside test for the 75; model not recorded
- **Judged by:** what passed without asking
- **Result:** 50 of 75 passed unasked. 7 of 18 passed both guards
- **Falls short:** shows the need, not that repo_watch fills it. No repo_watch result for the 18
- **Verdict:** can't tell (as to whether repo_watch helps)
- **Source:** number 1439

**3. Code tests and deliberate breaks, date not recorded**
- **Tested on:** the script itself
- **Against:** 8 deliberately broken copies or changes
- **Run by:** not recorded
- **Judged by:** whether the tests caught each break
- **Result:** 19 tests at the end; all 8 breaks caught. The record also says "15 still pass after the 3 Dec fixes"; its meaning is not clear
- **Falls short:** does not show it helps in real work
- **Verdict:** only shows that it runs, and that the tests notice those breaks
- **Source:** number 1439

## Where it broke

- 4 Dec 2026: an old state file that could not be removed left a call unwatched. Fixed (commit 19344ab6).
- 4 Dec 2026: a yes to the git guard also approved a guard-file change. Fixed (commit 6bc120ca).
- Date not recorded: 4 of 75 writes were not reported. A fix is not recorded.

## Worth keeping

- Judge what a command changed, not its wording. Use this where text-based guards miss writes.
- Record which guard asked, so one yes cannot cover another change.
- Know its blind spots: changes undone in the same command, skipped folders, staging only, very large repos. Also a repo the command does not name or run inside. That is not checked at that call; it is left to the sweep.

---

## The full record

**What it was for:** to judge a shell command by what it did to protected repos, not by its text (number 1439). As quoted there, the owner's point was that guards should judge what a command does and where its path really points.

**Fires on:** PreToolUse and PostToolUse for `Bash|PowerShell|.*start_process|.*interact_with_process`. It also has `--sweep baseline | check`, meant for SessionStart and Stop (number 1439). This is the intended registration; it was not installed live in the stretch the lesson covers.
**Does:** a note to Claude after the run (exit 2). It never blocks or asks (number 1439).
- Before the call, it fingerprints path, size and time for the guard files and the repos "in play".
- A repo is in play if the command runs inside it or names its folder as a whole word.
- Guard files are always in play: the hooks folder (not its state folder or logs) and `settings*.json` above it.
- Protected repos: a private repository, the private setup repository, and any folder in the code folder whose `.git` config has a remote or an include. Linked worktrees and submodules count too. `_scratch` does not.
- After the call, it reports any change that no guard asked about.
- The sweep reports once at stop, then takes the new state as the baseline.

**The words it says:** the same in all three versions, as far as the diffs show.

After a call, first line(s), as applicable:
- `repo-watch: a guard file changed, and [the owner] was not asked first: {up to 5 files}. A guard may now be off, empty or registered differently.`
- `repo-watch: this command changed files inside a protected repo, and [the owner] was not asked first.`

Then the list:
- `  {repo or "guard files"}: N changed, N new, N removed`
- `    {changed|new|removed} {file}` (up to 15)
- `    ... and N more`

Then:
- `Stop here. Tell [the owner] now, in one line: the command and the files. Leave them as they are until they say what to do.`
- `(An approved change is a guard's question answered yes; this change did not go through one.)` (number 1446)

At the sweep:
- `repo-watch: files inside a protected repo changed during this session and [the owner] was not asked.`
- the list
- `Tell [the owner] now, in one line: which repo and which files. Leave the repo as it is until they say what to do.`

**Its settings and switch:**
- `"repo-watch": "off"` in `switches.json` beside the file (ADR-0018). Only that exact string, on a key given once, turns it off. A missing, broken or over-65536-byte file leaves it on. An off call is logged to `hooks.log` (number 1439).
- It also exits if `CLAUDE_CODE_REMOTE` is `true` or `USERPROFILE` is unset.
- `ENTRY_CAP` is 60000; larger repos are logged and not judged.
- `SKIP_DIRS`: `__pycache__`, `node_modules`, `.pytest_cache`, `.ruff_cache`, `.mypy_cache`, `.venv`, `.tox`.
- In `.git`, only `HEAD`, `packed-refs`, `config` and `refs` are watched.
- State older than 12 hours is cleared. Its log is `repo-watch.log`.

**How it went:** the version numbers appear to run backwards. This is inferred by matching the diffs to the commit messages.
- 2026-12-04, number 1446: the base, 318 lines (commit 2a79a02c). Any guard's yes approved every change in that call.
- 2026-12-04, number 1440: grew to 325 lines. A stale state file that can't be removed no longer leaves the call unwatched (hunt 1.6, commit 19344ab6).
- 2026-12-04, number 1439: grew to 337 lines. A git-guard yes no longer approves a guard-file change (hunt 1.3, part of debt P1-2, commit 6bc120ca).

**What was measured:**
- Existing guards: 50 of 75 everyday writing commands passed unasked (outside test, 2 Dec 2026) (number 1439).
- Existing guards: 7 of 18 ordinary ways to write `switches.json` passed both (2 Dec 2026) (number 1439).
- repo-watch: 71 of 75 writes reported, 0 false alarms on 40 harmless commands.
- Tests: 19 at the end; all 8 deliberate breaks were caught.
- Startup under load on this PC: `pwsh` 1,420 ms, `python -I` 100 ms (2 Dec 2026) (number 1439).
- `os.path.relpath`: about 16 µs an entry, 1 s at the cap (code comment, number 1439).
- "15 still pass after the 3 Dec fixes".

**What they ruled:**
- 23 Nov: the owner's agreed fix, as quoted in number 1439, was that guards judge what a command does and where its path really points.
- None found on whether to adopt repo-watch.

**State at the end:** not shown as on.
- It was not installed live in the stretch the lesson covers.
- Adoption was left open: "Adopt it or not: your call."
- The commits sit under "other archived repos". The packet does not say it was replaced.

**Worth keeping:**
- Judging by effect worked in testing: 71 of 75 reported, 0 of 40 false alarms.
- Watching the guard files themselves answers the 7-of-18 gap (number 1439). No separate result for this is given.
- Python kept the startup cost low, since it runs twice per shell call (number 1439).
- A failed cleanup of old state could leave a call unwatched. Keep the per-file `try` (commit 19344ab6, number 1440).
- A yes to one guard's question could approve an unrelated guard-file change. Record which guard asked (commit 6bc120ca, number 1439).
- It prevents nothing; it only reports after the run (number 1439).
- It does not see (number 1439):
  - a change made and undone by the same command
  - changes in skipped folders
  - staging only
  - repos over the cap
- A command that never names the repo is left to the sweep (number 1439).

**Where:** first number 1446, best number 1439, last number 1439. The packet labels 1439 "first" and 1446 "last", but the commit fixes show the reverse order.
