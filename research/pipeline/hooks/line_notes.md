# `line_notes.py`

**It showed the AI one of the owner's own rules just as it was about to do the thing that rule covers.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 12 Dec 2026 | 258 lines at first and at most | 4 | Retired. Removed 24 Dec 2026. No replacement script recorded |

## How it works

```text
AI uses a tool (command, write, edit, read, connector)
or a shell command fails
   │
   ▼
Switch off? ───────────► write to log, say nothing
   │
   ▼
Does the act match a rule? ── no ──► say nothing
   │ yes                    (an error also says nothing)
   ▼
Some broad rules: already said this chat? ── yes ──► skip
   │
   ▼
Add the rule's line as a note. Never blocks, never asks.
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Time taken, per matching call (builder's own figure) | not recorded | median 190 ms |
| Planted faults caught (reviewer's last pass) | 82 passing tests had hidden 3 gaps | 24 of 27 caught |
| Hook and installer tests (uncommitted build) | not recorded | 82 and 9 passed |
| Hook tests (14 Dec) | not recorded | 80 passed, 0 failed |
| Telling a chat something it could not know (five hooks counted together, not this one alone) | not recorded | 1 in 1,290 outputs |

Whether the notes helped in live use was never measured.

## How it was tested

**1. Audit of five advice hooks, 23 Dec 2026**
- **Tested on:** outputs from five hooks, this one among them
- **Against:** not recorded
- **Run by:** not recorded
- **Judged by:** how often a chat was told something it could not know
- **Result:** 1 in 1,290 outputs, for all five together
- **Falls short:** no figure for this hook alone, and no measure of help
- **Verdict:** can't tell
- **Source:** 23 Dec hook audit

**2. Planted faults, date not recorded**
- **Tested on:** the hook's tests, with faults put in on purpose
- **Against:** 82 tests that had all passed
- **Run by:** a reviewer, model not recorded
- **Judged by:** faults caught
- **Result:** 24 of 27 caught on the last pass, and 3 test gaps found
- **Falls short:** tests the tests, not whether the notes help. Records disagree on whether an independent review happened
- **Verdict:** only shows that it runs
- **Source:** not recorded

**3. Code tests, first build and 14 Dec 2026**
- **Tested on:** the hook and its installer
- **Against:** nothing
- **Run by:** model or agent not recorded
- **Judged by:** pass or fail
- **Result:** 82 hook and 9 installer tests passed on the uncommitted build. On 14 Dec, 80 passed and 0 failed
- **Falls short:** no live run
- **Verdict:** only shows that it runs
- **Source:** commit e1958e2e (14 Dec). First build: not recorded

**4. Speed, date not recorded**
- **Tested on:** matching tool calls
- **Against:** nothing
- **Run by:** the builder, model not recorded
- **Judged by:** median time
- **Result:** 190 ms
- **Falls short:** machine and how busy it was are not recorded
- **Verdict:** thin
- **Source:** not recorded

## Where it broke

- 14 Dec 2026: one note named the wrong check and another named a script only in an archived copy. Fixed: one corrected, one dropped.
- Date not recorded: passing tests hid 3 test gaps. Fix not recorded.

Known limits: it only read what a call said, so it could miss some browser clicks, what was inside script files, and errors hidden by a pipe. Some rules overlapped and fired together; one duplicate was dropped on 22 Dec.

Some rules depend on repo folder names. These were never checked against the real report tool and library repos. So those rules are unproven to fire there.

It was built with no recorded yes to install it. Whether it was ever installed is unclear.

## Worth keeping

- A short note at the moment of the act, with no blocking. Use it for a rule that is easy to forget. This is the design, not proven live.
- Match a command only where it starts, so searching for "git push" does not count as pushing.
- Plant faults to check the tests. Also check fixed wording often, because it goes stale.

---

## The full record

**What it was for:**
"says [the owner]'s own line at the moment the act it is about is called." (number 3848, the script's docstring; no direct quote from the owner on its purpose)
The lines came from the owner's old memory, sorted 10 Dec 2026 to "hook", with "his wording is kept". (number 3848)

**Fires on:**
PreToolUse: Bash, PowerShell, Write, Edit, Read, `mcp__.*`. PostToolUseFailure: Bash, PowerShell.
**Does:** note only. It prints `additionalContext` and the call goes ahead. It never asks or blocks. (number 3848)

Conditions, by note id (number 3848, number 4643):
- M0877: a shell call failed and the error matches not-found or bad-argument text (`No such file or directory`, `Cannot find path`, `is not recognized as`, `too many arguments`, etc.).
- M0890: Write/Edit of `settings.json` or `settings.local.json` whose content has a credential keyword (the names of the job system and three other services, api key, secret, password, _token).
- M1095-3 + M1474-5: command or written content names a key, token or password for the job system, reads its environment variable, or runs `connect.py add` for it.
- M1082 (once a chat): `git push`; `gh` gist create, issue/PR/release create, comment, edit or upload; making a repo public; a connector tool named upload, send, publish or share.
- M1474 + M1474-1: job system write (shell HTTP write, `--data` or `--go` with the system's name in the command, or its connector write tool).
- M1105: such a write that also mentions note or remark.
- M1481: such a write that mentions dispatch or complete, or a browser tool call that says "dispatch".
- M1474-3: `--go` or `--word` in a private repository (the report tool), or in a command naming the job system or the report work.
- M1476: commit, push or `gh pr create` in the report tool repository.
- M1104: Write/Edit in the report tool repository under its language or presets folder, or a path with "wording".
- M1477 (first version only): running `capture.py` with python.
- M1478: changing protected paths in the rebuild of the report tool.
- M1155: `git push` without `push_safe` in a repo that has `push_safe.sh`.
- M1206 + M1545 + M1530: a protected document id, or a `.pdf` inside a document library repo.
- M1547: `git add` of the reference page copies.
- M1531: changing `catalog.json`, `gaps.json`, the records folder, the PDF folder or a PDF in a repo with `dependants.py`.
- M1532: changing `catalog.json` or `gaps.json` in a repo with `build_index.py`.
- M0941 (once a chat): Write/Edit in a private repository for skill work (last version also a second private repository).
- M0282 (first version also M1504-2): Write/Edit or `gh pr create` in a repo whose `check.py` contains `CHECK PASS`. Once a chat on edits, every time on a PR.

**The words it says:**
Frame, same in first and last (number 3848, number 4643): `[the owner]'s lines for this act:` then one line per note, `- [id] text`.

First version (number 3848), 24 notes:
- [M0877] An erroring check (an unquoted path with a space) was read as a result and four decisions were wrongly closed; quote paths and treat an erroring check as unknown.
- [M0890] 37 deny patterns failed to stop 13 of 14 ways of listing the job system login from the environment; keep credentials in a store read only by the one tool that needs it.
- [M1082] Keep client details on this PC, out of GitHub and every online service.
- [M1474] Write to the job system only on [the owner]'s word naming the job and the status, because a wrong write lands in a client record.
- [M1474-1] Write to the job system only on the report task and the right measure, never on another assessor's job.
- [M1474-3] The report tool's loader shows the plan until `--go` and takes `--word`.
- [M1474-5] Never type or save [the owner]'s job system key.
- [M1095-3] Never type, print or save the job system key.
- [M1476] Run both the golden net and the mutation run (`python [folder]/mutations.py`) before calling a report tool code change done.
- [M1477] When a change moves a golden, recapture with `python [folder]/capture.py`, review the diff and name it in `[folder]/rebuilds.json`.
- [M1478] Keep `GOAL.md`, `NEXT.md`, `[folder]`, `[folder]`, `[folder]` and `[folder]` byte for byte unless he asks.
- [M1481] Never dispatch or complete a job system task, by button (Dispatch or Prepare dispatch) or API, because dispatching generates reports, then completes and archives the task.
- [M1104] The language circle slipped in five wording changes he had not approved (2 Dec 2026): leave approved report wording as it is and keep new wording as a switched-off proposal until he decides.
- [M1105] A correction round cut a paragraph [the owner] had typed himself (13 Nov 2026): check each note's creator and change his own notes only on his tick, in every round of the same fixes.
- [M1155] A push went out after push-preflight failed because a `grep` hid its exit code (7 Dec): push with `bash [folder]/push_safe.sh origin <branch>`, which pushes only when push-preflight exits 0; the push hook runs a 6.5 s quick test.
- [M1206] Never open, render, hash or copy the protected documents DOC0001 to DOC0017 and DOC0596; for other library PDFs use names, sizes and counts only, unless your brief names the documents you may open.
- [M1545] Ask the protected-document check before opening any PDF, and keep protected documents unopened.
- [M1530] 9 protected documents were found committed (14 Nov 2026): keep every PDF in git-ignored `[folder]` and open one only through `[folder]/protected.py`, the one rule every PDF-opening project agrees with. Never open, hash, copy or quote a protected document's bytes.
- [M1547] Copyright page texts once reached the repo and had to be pulled: keep the 40 reference texts and labels local in git-ignored `[folder]`.
- [M0941] a private repository moves fast, so before building run `git fetch`, `git status -sb` and `git log --oneline origin/main -5` in your copy.
- [M0282] In each rebuilt repo, run `python check.py` after each change; it ends `CHECK PASS n/n` or `CHECK FAIL`, and CI runs the same check.
- [M1504-2] Run `python check.py` after each change until it ends `CHECK PASS 4/4` (`CHECK PASS n/n`) before a pull request.
- [M1531] Change `catalog.json`, `gaps.json` or `[folder]`, or delete or rename a document, only on [the owner]'s typed yes, running `[folder]/dependants.py` first.
- [M1532] After a change to `catalog.json` or `gaps.json`, run `python [folder]/build_index.py`.

Last version (number 4643), 22 notes. Same as above except:
- [M1476] Run `python [folder]/check.py` before calling a report tool code change done.
- [M0282] Run `python check.py` after the change. Report the actual result and total before a pull request.
- M1477 and M1504-2 are gone.

**Its settings and switch:**
Switch: `"line-notes": "off"` in `switches.json` beside the script. When off, it logs `line-notes off` with a timestamp to `hooks.log`. (number 4643)
Once-a-chat memory: `<session>.json` in a state folder beside the script. (number 4643)
Every failure exits 0 and says nothing. (number 4643)
Installer: `--check` before install, `--remove` to undo. It edits every login's `settings.json`. Its code is not in the packet.

**How it went:**
- 12 Dec 2026: built (number 3848, installer number 3847), from the owner's sorted lines (commit df466ad9), merged as PR #66 (commit d6415c9a).
- 13 Dec: installer revised (number 3731). The login list moved to `EXPECTED.json`, read by the hook installers (commit 61e6cd32).
- 14 Dec: weakened and corrected (number 3685). M1476 now names `check.py` in the tools folder. M1477 was dropped because its script existed only in the archived rebuild (commit e1958e2e).
- 21 Dec: installer revised (number 3634). The packet does not show what changed.
- 22 Dec: trimmed (number 3612). M1504-2 was dropped and M0282 reworded. A same-day commit reads "Keep startup and hook advice scoped to the active request" (commit 75fb7131).
- 22 Dec: widened (number 4643) to a second private repository. A same-day commit lists "the new repo names" (commit 4498bb53).
- 23 Dec: hook audit; listed with four other advice hooks as retired.
- 24 Dec: removed from the repo along with its installer entry (commit f9371123).

**What was measured:**
- 82 hook tests and 9 installer tests passed, on the uncommitted build in a working clone.
- Median 190 ms per matching call, by the builder.
- Planted faults: the reviewer's last pass caught 24 of 27 and exposed 3 test gaps that 82 green tests had hidden.
- 80 passed, 0 failed in `test_line_notes.py` on 14 Dec (commit e1958e2e).
- "told a chat something it could not know about 1 time in 1,290 outputs": the audit's figure for five hooks together (advisory, act-notes, habit-notes, house-lines, line-notes), not this one alone.
- Live effect: not measured. No live run had been done when the lesson was written.

**What they ruled:**
- 14 Dec 2026, 8:42 am, card: "Fix the first, drop the second (Recommended)" (M1476 fixed, M1477 dropped) (commit e1958e2e).
- 22 Dec 2026, 20:04: the owner said, in strong language, to fix all of their hooks (commit 4498bb53).
- A yes to install it: none found. A ruling to retire it: none found.

**State at the end:**
Retired and removed on 24 Dec 2026. It was "not registered on a login" at that time (commit f9371123).
Why: the 23 Dec audit (figure above). Of the five hooks' lines, 18 that were still true and said nowhere else went to the conventions and failures pages, which are now retired too.
Whether it was ever installed is unclear. Lessons say built but not installed. The undated catalogue row gives a `switches.json` path and ends "yes | yes", with no column headings.

**Worth keeping:**
- Worked: a note at the moment of the act, with no ask or block, and fail-open. Proof: the design in number 4643. No live proof.
- Worked: matching commands only at the start of a statement, so `grep 'git push'` is not a push. Proof: code comment, number 4643.
- Worked: once-a-chat for broad notes (M1082, M0941, check.py on edits). Proof: code, number 4643. Its effect was not measured.
- Worked: planting faults to test the tests. Proof: 24 of 27 caught and 3 gaps found.
- Went wrong: fixed lines went stale. M1476 and M1477 named checks from the wrong or archived repo (commit e1958e2e).
- Went wrong: overlapping lines fired together (M1474-5 with M1095-3; M1206, M1545 and M1530; M0282 with M1504-2). Proof: code, number 3848.
- Went wrong: blind spots. It reads what the call says, so it misses browser clicks by element id, script file contents and errors hidden by a pipe (number 4643).
- Went wrong: repo folder names were never checked against the real report tool and library repos.
- Went wrong: built without the owner's yes to install, and no live trial recorded.
- Records disagree on review: one lesson says "an independent review passed it"; another says no independent review was recorded for it.

**Where:**
First: number 3848 (installer number 3847).
Best: number 4643. This is my judgement: it has the corrected check names, the trimmed duplicate and the new repo name.
Last: number 4643 (last installer: number 3634).
