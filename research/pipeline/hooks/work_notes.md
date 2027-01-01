# `work_notes`

**Four hooks that leave warning notes or save a chat copy. They never block.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 16 Dec 2026 | 422 lines first, 490 at most | 10 | On. The 28 Dec fix was installed on all 4 logins. Not recorded if the 1 Jan 2027 copies are installed |

## How it works

```text
What the agent is doing
 │
 ├─ risky git or delete command ─► repo: is work at risk?
 ├─ writing a file ─────────────► place: live or scratch?
 ├─ chat starts or resumes ─────► parity: settings match?
 └─ chat about to be squashed ──► backup: copy the chat
                                   │
                                   ▼
                     A note, if needed. Never a block.
                     If the hook fails, work carries on.
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Tests, 28 Dec (settings list fix) | Old hook: 98 pass, 15 fail | 113 pass |
| Template test, 17 Dec | 2 fail | Fixed; pass count not recorded |
| Work-notes tests, 16 Dec | Not recorded | 69 of 69 pass |
| Installer tests, 16 Dec | Not recorded | 30 of 30 pass |
| Hook start time, the owner's PC, shared by several hooks | 44 ms through Git Bash | 23 ms direct |
| Quiet run time, conditions not recorded | Not recorded | About 100 ms |
| Repo part reading git, conditions not recorded | Not recorded | About 320 ms |

## How it was tested

No record shows whether the notes ever saved work. How often they fired was not measured.

**1. Second reader review, 16 Dec**
- **Tested on:** the new code
- **Against:** nothing
- **Run by:** a second reader; model not recorded
- **Judged by:** real cases found
- **Result:** 18 cases found, some for other parts
- **Falls short:** does not show the notes help in daily work
- **Verdict:** thin
- **Source:** commit 7d07871b, number 3663

**2. Settings list tests, 28 Dec**
- **Tested on:** the parity part (do settings match?)
- **Against:** the old hook
- **Run by:** a script, no model
- **Judged by:** tests passed and failed
- **Result:** old 98 pass and 15 fail; with the fix 113 pass
- **Falls short:** does not catch every login sharing the same wrong value
- **Verdict:** proven for the tested cases only
- **Source:** commit a55b1bdd, number 3590

**3. Template matches installer, 17 Dec**
- **Tested on:** the list of PowerShell command filters
- **Against:** the installer's list
- **Run by:** a script, no model
- **Judged by:** pass or fail
- **Result:** 2 tests failed before the fix
- **Falls short:** does not show a note helps anyone
- **Verdict:** proven for that mismatch only
- **Source:** commit 92a800d5, number 3660

**4. First tests, 16 Dec**
- **Tested on:** work-notes and installer, before install
- **Against:** nothing
- **Run by:** a script, no model
- **Judged by:** tests passed
- **Result:** 69 of 69, and 30 of 30
- **Falls short:** a second reader's cases show gaps remained around this time
- **Verdict:** only shows that it runs as tested
- **Source:** commit 7d07871b

**5. Speed timing, date not recorded**
- **Tested on:** hook start on the owner's PC, including other hooks
- **Against:** starting through Git Bash
- **Run by:** not recorded
- **Judged by:** milliseconds
- **Result:** 23 ms direct, 44 ms through Git Bash
- **Falls short:** speed only, not help
- **Verdict:** thin
- **Source:** the packet's measurement notes; no commit given

**6. Live check, 22 Dec**
- **Tested on:** 3 logins
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** whether it was live
- **Result:** live on all 3
- **Later:** the 28 Dec fix was installed on all 4 logins
- **Falls short:** says nothing about whether it helps
- **Verdict:** only shows that it runs
- **Source:** the packet's end state

## Where it broke

- 16 Dec: review found missed cases, such as `cd`, drive paths and lists. Fixed (7d07871b).
- 17 Dec: 5 filters instead of 8, so `ri -Recurse` on a repo got no note. Fixed (92a800d5).
- 22 Dec: trouble with wildcard deletes, slow or missing git and broken settings. Fixed (4498bb53).
- 26 Dec: already merged work still drew notes. Fixed (9533d429).
- 28 Dec: settings list was out of date, and `0` matched `false`. Fixed (a55b1bdd).
- Date not recorded: app chats can be labelled as the wrong login. No fix shown.

## Worth keeping

- Reach for the repo note before a command that could lose local work.
- Keep the tests that hold the template and settings lists equal to their sources.
- Do not rely on it for a clean repo that holds the only copy: it stays quiet.

---

## The full record

**What it was for:** 4 note-only hooks from card C10. The owner's instruction was to build them as note-only and switch them on (16 Dec 2026) (number 3663) (commit e0628183).
Repo: guard local work. Place: keep work and test files out of live checkouts. Parity: keep logins alike. Backup: save the chat before compaction (number 4534).

**Fires on:**
- repo: PreToolUse, Bash and PowerShell. Bash only for commands holding `git` or `rm `. PowerShell for `git`, `Remove-Item` and its 6 short names.
- place: PreToolUse, Write, Edit, MultiEdit, NotebookEdit.
- parity: SessionStart (startup, resume).
- backup: PreCompact.

**Does:** notes only. It never blocks or asks, and every failure exits 0 (number 4534).
- repo: notes before a command that can lose local work, when something is at risk. Also notes a force push or a branch delete on GitHub (number 4534).
- place: notes a write inside a live checkout in the code folder, once a chat per checkout. Also notes a new scratch-like file inside any repo, once a chat per repo (number 3663).
- parity: warns when settings or memory differ from those of one particular login (number 4534).
- backup: copies the chat to the `compact-backups` folder, under a subfolder for the login, and says where. Stops past 5 GB and says so (number 4534).

**The words it says:**
Repo, GitHub case (number 3663):
- "{what}: this rewrites or deletes on GitHub. [the owner]'s memory: a forced push is an always-ask item, and GitHub holds the one true copy."

Repo, local case, first (number 3663):
- "Local repo note ([the owner]'s ask, 28 Nov 2026: protect GitHub and local repos). {what}: {top} holds {N} uncommitted file(s), {N} unpushed commit(s), {N} stash(es) that this can lose. Commit, push or stash first, or go ahead if losing it is meant. This note blocks nothing."

Repo, added lines:
- "{top} has no uncommitted work, but -x also deletes every ignored file, that this can lose." (number 3663)
- "{what}: {folder} matches {N} folders; only the first 20 were checked." (number 4586)
- "There were too many folders to check them all in time." (number 4567)
- Last closing sentence: not shown in the packet. The commit says "no 'stash first'" (commit 9533d429).

Place, live checkout, first (number 3663):
- "Placement note: this writes inside the live checkout {top}. [the owner]'s rule (28 Nov 2026): the private setup repository, or any GitHub-named folder matching a repo project, cannot be worked inside of. Clone the repo into your own working folder under [folder] and keep test files in scratch. This note blocks nothing; it is said once a chat for each checkout."

Place, live checkout, from number 4593:
- The quoted rule from the owner became "Work in a copy, not the live one." (number 4593). The last version's text is cut off in the packet.

Place, scratch (number 3663):
- "Placement note: {name} looks like scratch, inside the repo {tree}. [the owner]'s words (30 Nov 2026): test files and chaos are to be kept isolated to the scratch folder; GitHub holds repo files only. Put it in your scratch folder outside the repo. This note blocks nothing."

Parity and backup:
- Full text is not in the packet.
- Parity fragments: "{login} ({folder}): settings.json is missing or cannot be read." and "Check: python [folder]/logins.py" (number 4586).

**Its settings and switch:**
- `switches.json` beside the script: `repo-notes`, `place-notes`, `parity-notes`, `compact-backup`. Only the exact text "off" turns one off (number 4534).
- `WORK_NOTES_HOME` points it at another home folder, for tests (number 4534).
- Backup cap 5 GB. Wildcard cap 20 folders. Git call timeout 4 s (number 4534).
- Stops checking folders after 6 of its 10 seconds (number 4567).
- Once-a-chat markers are kept in `work-notes-state` (number 4534).

**How it went:**
- The packet lists 3663 as first. Its diffs and commit 7d07871b suggest 3670 is the earlier code and 3663 holds the review fixes. This is an inference.
- 16 Dec: built from card C10, not yet installed (commit e0628183) (number 3670).
- 16 Dec: grew. A second reader found 18 cases, some for other parts: `cd`, drive paths, PowerShell lists, `dir/*`, all branches, `restore -S -W`, worktree paths, `clean -x`, installer filters, parity deny/ask rules (commit 7d07871b) (number 3663).
- 17 Dec: template and README raised from 5 to 8 PowerShell filters, and the 13 Dec quote corrected (commit 92a800d5) (number 3660). Merged as PR 110 (commit 8cacacf9).
- 22 Dec: wildcard deletes, bare `*`, slow or missing git, broken login settings and the new repo name fixed (commit 4498bb53) (number 4586).
- 24 Dec: place note lost the owner's quoted rule, because old choices were no longer treated as fixed rulings (commit 42afa4d1) (number 4593).
- 24 Dec: its own installer gave way to the shared `install.py` (commit f9371123).
- 25 Dec: "Put 5 hook scripts back to their own words". The packet does not say if this was one of them (commit 1678693c).
- 26 Dec: weakened to cut noise. Merged work stays quiet, every folder is looked at, no "stash first" (commit 9533d429) (number 4567).
- 26 Dec: another login added (commit 284c1122). Number 4572 lacks it and number 3590 has it.
- 28 Dec: parity grew to 9 settings, compared with their type, because `cleanupPeriodDays` was missing and false equalled 0 (commit a55b1bdd) (number 3590).
- 1 Jan 2027: the fallback to the private setup repository was removed (number 4533). `disableAllHooks` appears in number 4533 and is gone in number 4534. No reason is given.

**What was measured:**
- Quiet runs: about 100 ms. Repo part's git reads: about 320 ms.
- Hook start on this PC: 23 ms direct, 44 ms through Git Bash. Covers nudge, windows-slips, key-lanes and work-notes entries.
- 16 Dec tests: work-notes 69/69, installer 30/30 (commit 7d07871b).
- 17 Dec template test: 2 failed before the fix (commit 92a800d5).
- 28 Dec: 113 passed with the fix. On the old hook, 98 passed and 15 failed (commit a55b1bdd).
- How often it fired, or whether it ever saved work: not measured.

**What they ruled:**
- 28 Nov 2026: the owner said that the private setup repository, or any GitHub-named folder matching a repo project, cannot be worked inside of (number 3663).
- 30 Nov 2026: the owner said to keep test files and chaos isolated to the scratch folder (number 3663).
- 13 Dec 2026: the owner agreed, to be done after the wipe, on the card "Point the pre-compact hook at a new backup folder after the wipe" (number 3660).
- 16 Dec 2026: the owner said to build it as note-only and switch it on (commit e0628183).
- 22 Dec 2026, 20:04: the owner angrily told the agent to fix all of their hooks (commit 4498bb53).

**State at the end:** on.
- Live on 3 logins, checked 22 Dec.
- The 28 Dec fix was installed on all 4 logins.
- Whether the 1 Jan versions are installed is not said.

**Worth keeping:**
- Worked: a second reader found 18 real cases (commit 7d07871b).
- Worked: a test holding the template and README equal to the installer (commit 92a800d5).
- Worked: a test holding the settings list equal to `EXPECTED.json` (commit a55b1bdd).
- Worked: starting Python directly saved about 20 ms a run.
- Went wrong: 5 filters against 8 meant `ri -Recurse` of a repo got no note.
- Went wrong: the parity list drifted and `0` matched `false` (commit a55b1bdd).
- Went wrong: merged work drew notes until 26 Dec (commit 9533d429).
- Went wrong: the login is named from the Claude settings folder, so app chats billed to one login are labelled as another. No fix is shown.
- Gap: parity stays quiet if all 4 logins share the same wrong value. An approved-value check was undecided.
- Gap: silent on a clean repo, so it did not protect an only-copy folder.

**Where:** first number 3663 as listed (number 3670 appears earlier by content); best number 4534; last number 4534.
