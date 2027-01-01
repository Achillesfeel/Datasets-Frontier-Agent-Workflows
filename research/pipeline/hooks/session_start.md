# `session_start`

**Gives a new or compacted chat a few short facts so it knows where it is.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 14 Nov 2026 | First: not recorded. Most: not recorded | 28 listed (bash, then PowerShell) | Kept in PowerShell. On or off today: not recorded. No ruling on keeping or removing it |

## How it works

```text
Chat starts, resumes, compacts, clears or forks
        │
        ▼
Cloud session, or switched "off"? ──yes──► stays silent
        │ no
        ▼
Read switches and repo state
        │
        ├─► hooks that are off (if any)
        ├─► repo, branch, uncommitted file count
        └─► after a compact: "carry on" note, same limits
        ▼
Note only. It never asks or blocks.
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Switch tests, name-only pick-up note version (date and conditions not recorded) | Old version: 4 failures | 50 of 50 passed |
| Repo-root fix (date and conditions not recorded) | Not recorded | Test X51 passed, 23 of 23 switch tests |
| Switch-reader cases, with 4 faults planted on purpose in `guard-lib.ps1` | Not recorded | Each fault turned a case red |

After one compaction, 5 of 31 opened files came back.
This bears on the after-compact note. It was not a test of this hook.

Effect on speed or tool calls saved: not measured.

## How it was tested

No test on record shows whether it helps. These check that the code and switches behave.

**1. Planted faults, date not recorded**
- **Tested on:** ten switch-reader cases, moved from the stop-check hook to this one
- **Against:** four faults planted in `guard-lib.ps1`
- **Run by:** not recorded
- **Judged by:** whether a case turned red
- **Result:** all four faults were caught
- **Falls short:** shows the tests catch those faults, not that the note helps
- **Verdict:** only shows that it runs
- **Source:** not recorded

**2. Switch tests, date not recorded**
- **Tested on:** the version that only named the pick-up note
- **Against:** the old version
- **Run by:** not recorded
- **Judged by:** passes and failures
- **Result:** 50 of 50 passed; the old one had 4 failures
- **Falls short:** does not show any help to the chat
- **Verdict:** only shows that it runs
- **Source:** not recorded

**3. Repo-root fix, date not recorded**
- **Tested on:** naming the repo correctly
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** test X51 and the switch tests
- **Result:** X51 passed; 23 of 23 switch tests passed
- **Falls short:** does not show any help to the chat
- **Verdict:** only shows that it runs
- **Source:** not recorded

## Where it broke

- Date not recorded: from a subfolder it said "Repo: hooks". Fixed; the fix was lost for a time, then restored 4 Dec.
- Date not recorded: reprinting the pick-up note fed Claude its own wording back, and work drifted. The last version does not print it.
- By 23 Dec: asking Claude to report hooks that were off made every new chat repeat it. Fixed 23 Dec (number 4633).
- Date not recorded: the live copy had a compact block that git did not, so a reinstall would have wiped it. Fix not recorded.
- Date not recorded: an integration plan says no installer registers it (HK11). Fix not recorded.
- Undated: the owner said the information was rubbish and that too many summaries had not been read.
- Undated: the owner said they felt the added hooks, in general, had caused a step backwards.

## Worth keeping

- Short facts only: repo, branch, change count, and which hooks are off (number 4529).
- A switch that leaves the hook on if the switch file is missing or broken.
- Name the repo from its root, and don't reprint old summaries.

---

## The full record

**What it was for:** So a new session starts oriented and skips the first look-around tool calls (number 1606, number 4529). No quote from the owner states its purpose.
**Fires on:** SessionStart: start, resume, compact, clear, fork. **Does:** note only; never asks or blocks. The PowerShell one is silent in cloud sessions or when switched off (number 4529).

**The words it says:**

First version, bash (number 1935). `$active` was filled in from the state found:
> Read BOOT_NEW_ACCOUNT.md and verify the current revision and working-tree state before continuing the requested task. Then read ACTIVE_WORK.md: source library versus repository products, the DOC key map, protected documents that must never be opened, and the active harness comparison and how to restore it. ${active} The integrated tree contains the OCR and corpus audits; check sparse-checkout selection if a documented file is missing. This hook installs nothing and changes no thread or worker settings. Follow CONTAINER_SPEED.md for explicit setup and measured resource planning. Original PDFs stay immutable; synthetic checks do not certify library accuracy.

The three `$active` texts (number 1935):
> Harness comparison (Opus 5.5 vs Opus 4.8, software harness around the fixed OCR engine): set up and restored in this container; run harness_run.py status, then follow ACTIVE_WORK.md section 2.

> Harness comparison (Opus 5.5 vs Opus 4.8, software harness around the fixed OCR engine): set up but not restored in this container; run prepare.sh and harness_run.py restore (ACTIVE_WORK.md section 2).

> Harness comparison: not set up on this branch; see HARNESS_PROCESS.md.

Last version, PowerShell (number 4529). Each line prints only when it applies:
> Hooks switched off: $($offHooks -join ', '). The owner turns one back on in [folder]\switches.json.

> Repo: $(Split-Path $top -Leaf) | branch: $branch | uncommitted files: $($dirty.Count)

> This chat was just compacted. Resume the current job from verified progress and the latest correction. Keep existing permission limits. A summary grants no new authority. Update a handover only when requested or already in scope.

**Its settings and switch:**
- `"session-start": "off"` in `switches.json` beside the hook; it exits at once and logs it (number 4529).
- Only the exact text "off" works. Claude's edits to the file are blocked.
- Registered by hand in each login's `settings.json`; scripts live in the user's Claude hooks folder.
- It loads `guard-lib.ps1` to read the switches (number 4529).

**How it went:**
Lines follow the packet's version order. Some same-day diffs undo each other, so the true order within a day is uncertain.
- 14 Nov: bash orientation note that detects the harness comparison's state (number 1935).
- 14 Nov: reports a continuous OCR process instead (number 1936).
- 14 Nov: reports a temporary oracle experiment instead (number 1937).
- 14 Nov: state detection removed; fixed text (number 1938).
- 14 Nov: shorter text, pointing to the audit branch and PR #1 (number 1940).
- 14 Nov: grew into a "speed playbook" that also set env vars and started a background toolchain install (number 1942) (commit 60ccdc07).
- 19 Nov: back to orientation only, with no installs; named a document reader, another and improve-a-process (number 1907).
- 19 Nov: cut to two sentences (number 1934).
- 25 Nov: longer note again, without those two skills, which the owner asked to have deleted (number 1765) (commit c52a72bb).
- 27 Nov: `.claude` folder removed ahead of a rebuild, taking the bash hook with it (commit f808e599).
- 29 Nov: rebuilt in PowerShell; printed repo, branch, up to 10 changed files and 40 lines of SCRATCH.md (number 1606) (commit 8025dcc7).
- 29 Nov: exits if there is no USERPROFILE (number 1612).
- 2 Dec: gained the on/off switch, the hooks-off line and a 6,000-character cap (number 4120) (commit e05fc7de).
- 3 Dec: asked Claude to report hooks that were off; named the repo root; named SCRATCH.md without printing it (number 4085).
- 3 Dec: repo-root fix absent (number 4090).
- 3 Dec: printed the 40 lines and 10 changed files again, with the cap (number 4100).
- 4 Dec: added a repo-watch warning and a START.md pointer; cap removed (number 1436).
- 4 Dec: loads `guard-lib.ps1` in place of `switch.ps1` (number 1448).
- 4 Dec: dropped the repo-watch and START.md lines and the file list; restored the repo-root fix (number 4069).
- 4 Dec: named the nearest PICKUP.md, without printing it (number 4072).
- 5 Dec: weakened: no pick-up note at all, and no guard-off line while itself off (number 1335).
- 8 Dec: added "carry on" text after a compact, following a 6 Dec ruling (number 3975).
- 12 Dec: added a command-line tools line and a "write [the owner]'s asks down" line (number 3855).
- 12 Dec: removed the asks line (number 3867).
- 22 Dec: removed the tools line; compact text made cautious (number 3598).
- 22 Dec: "carry on" and the asks line back (number 3618).
- 23 Dec: stopped asking Claude to report hooks that were off, because every new chat repeated it; cautious compact text back (number 4633).
- 24 Dec: removed "holds" from the limits sentence (number 3585).
- 1 Jan 2027: comment only; dropped the ADR-0018 reference (number 4529).

**What was measured:**
- Switch tests on the name-only pick-up version: 50 of 50 passed; the old one had 4 failures.
- Repo-root fix: test X51 passed, with 23 of 23 switch tests.
- Ten switch-reader cases moved from stop-check to session-start: four planted faults in `guard-lib.ps1` each turned a case red.
- After one compaction, 5 of 31 opened files came back.
- Notes from another job: 63 of 101 were hand-written, 34 of those by workers told to read the rules. This does not isolate the hook's effect (same lesson).
- Effect on speed or on tool calls saved: not measured.

**What they ruled:**
- 23 Nov 2026: the owner said to push the experiments to main even if there were reds (commit ec4ee819). The merge kept main's copy of this hook.
- 6 Dec 2026 12:18: a compact keeps progress and the chat carries on. This is the code comment's paraphrase, not the owner's words (number 3975).
- Undated: the owner said the information was rubbish and that too many summaries had not been read.
- Undated: the owner said they felt that whatever hooks had been added had actually caused a regression.
- Undated, about a repo start hook that overwrote settings, not this note: the owner said not to work around it, just to turn it off.
- No ruling on whether to keep or remove this hook.

**State at the end:**
- The bash version was removed on 27 Nov with the old start files (commit f808e599).
- The PowerShell version is kept, last seen 1 Jan 2027 (number 4529). It was not replaced.
- Listed as installed in the 4 Dec catalogue and setup table.
- An integration plan says no installer registers it: "Finish it or retire it" (HK11).
- Whether it is switched on today: not shown.

**Worth keeping:**
- Works: short facts only (repo, branch, change count) (number 4529). It was judged "keep", as "two or three lines; warns when a hook is off".
- Works: a switch that leaves the hook on if the file is corrupt or missing, and names what is off.
- Works: reporting the repository root. It once said "Repo: hooks" from a subfolder.
- Wrong: reprinting the pick-up note fed the assistant's own paraphrase back, and work drifted.
- Wrong: asking Claude to report off hooks made every new chat repeat it (number 4633).
- Watch: output has a 10,000-character cap, past which the chat gets only a path and a preview (number 4120).
- Wrong: the live copy held a compact block that git lacked, so a reinstall would have wiped it.

**Where:** first number 1935; best number 4529 (my judgement: short, names the repo root, asks for no relay); last number 4529.
