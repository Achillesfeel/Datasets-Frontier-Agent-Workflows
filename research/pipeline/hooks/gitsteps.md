# `gitsteps.py`

**The push hook: it stepped in before a push to name skills and run checks.**

| Born | Size | Versions | Now |
|---|---|---|---|
| Not recorded (in use by 3 Dec 2026) | Not recorded | Not recorded | Retired 1 Jan 2027. GitHub now runs the tests |

## How it works

As wired before it was retired. Test runs and the skill list were both taken out of the hook at a date not recorded, leaving the key scan and the ask before a force-push.

```text
Claude sends a git command
  │
  ▼
Is it a real push? ─ no ─► nothing happens
  │ yes
  ▼
Names the push skills, in order (once a chat) (later removed)
  │
  ├─► quick test, 15 second limit (later removed)
  ├─► password and key scan
  └─► asks first if it is a force push
  │
  ▼
Notes: STOP, WARN or NEXT
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Skill loaded, 4 trials, 7 Dec 2026 | 2 of 4 | 4 of 4 |
| Check ran before the push, same trials | 2 of 4 | 3 of 4 |
| Test time, one project, 6 Dec 2026 | About 20 s, over the limit | 6.5 s quick test |
| Test time, a second project | 29 s, full tests | 10.8 s, 184 of 185 passed |
| Test time, a third project, 15 Dec 2026 | Never finished inside 15 s | About 3 s, 117 tests |
| Hook test runs stopped by the 15 s limit | 33 of 48 | Not measured after |
| Pushes with no earlier scan in the chat, 7 Dec 2026 | 30 of 145 | Not measured after |

## How it was tested

**1. Does it get skills loaded, 7 Dec 2026**
- **Tested on:** 4 trials before a git push
- **Against:** 2 of 4 loading without the lift
- **Run by:** not recorded
- **Judged by:** skill loaded, and check run before the push
- **Result:** loading 4 of 4; check before push 3 of 4
- **Falls short:** only 4 trials. The record says "pre-push hook" and does not name the file
- **Verdict:** thin
- **Source:** `skill-lanes.md` line 27

**2. Did the tests fit the time limit, date not recorded**
- **Tested on:** 48 real hook runs
- **Against:** the 15 second limit
- **Run by:** a script, no model
- **Judged by:** whether the test run finished
- **Result:** stopped in 33 of 48
- **Falls short:** does not measure the skill note or the key scan
- **Verdict:** proven that the test step often did not fit
- **Source:** lesson record "Push hook only scans keys"

**3. Quick test timing, date not recorded, and 15 Dec 2026**
- **Tested on:** one project's 6 fast test files
- **Against:** the old run of every test, which could not finish
- **Run by:** a script, no model
- **Judged by:** pass or fail, and seconds
- **Result:** 5 of 5 passed, 3.1 to 3.2 s
- **Falls short:** slower tests are left to GitHub. Does not show it catches faults
- **Verdict:** only shows that it runs, inside the limit
- **Source:** `a private.md` line 6; setup pull request 105

**4. Does it notice a push, 4 Dec 2026**
- **Tested on:** chained and PowerShell forms of git commands
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** whether the hook fired
- **Result:** fired on the forms tried
- **Falls short:** `gh pr create` run directly is not checked, on purpose
- **Verdict:** only shows that it runs
- **Source:** `RESULT-2026-12-04.md` line 69

**5. Code tests, various dates**
- **Tested on:** the script's own test files
- **Against:** nothing
- **Run by:** a script, no model
- **Judged by:** tests passed
- **Result:** 74 of 74; later, on Windows, 59 send tests and 49 guard and check tests passed
- **Falls short:** does not show it helps
- **Verdict:** only shows that it runs
- **Source:** skills pull requests 76, 196 and 198

## Where it broke

- By 3 Dec 2026: `git push 2>&1` misread, force pushes missed, missing scanner reported "no keys". Fixed.
- 6 Dec 2026: full tests ran past 15 s on every push for one project. Fixed with a quick test.
- 8 Dec 2026: two test files with the same name broke its test run. Fixed with a quick test.
- 15 Dec 2026: about 30 pushes on one project never passed. Fixed with a quick test.
- Date not recorded: quick test missed copies in differently named folders. Fixed.
- Date not recorded: its test run started a real chat from live tests. Fix not recorded.
- Date not recorded: used the wrong Python and said tests failed when they passed. Fix not recorded.
- Date not recorded: with no quick test set, it skipped one project's seal check. Fix not recorded.
- 22 Dec 2026: faults in branch scanning, file names and long pastes (shared with the skill router). Fixed.

## Worth keeping

- The key scan, and asking before a force push.
- A short note before a push naming the skills to use, in order.
- Leave long test runs to the send step and GitHub.

---

## The full record

Its code is not in the records.

### Every line about it in the records: 67

- **?** · learned · The push hook runs a repo's quick test under a 15 s cap, else the full suite that never passes.
- **2026-12-08** · learned · The reviewer recommended dropping skill lanes and the word router but keeping the git-steps hooks.
- **2026-12-28** · learned · The push hook falls back to the whole test suite, which takes longer than its time limit.
- **2027-01-01** · dropped · The Datasets Frontier push hook was retired because GitHub now runs the tests.
- **?** · fault · The push hook's 15-second quick test never passed on pushes to a private repository and collected untracked files.
- **?** · learned · A push hook reported as missing was actually live as gitsteps.py in the df plugin.
- **?** · learned · The send push hook runs each repo's quick test under a 15 s cap, and without one the full suite runs and never passes.
- **7 Dec** · built · The push hook for one project runs a short quick test.
- **2026-12-15** · his ask · He asked to speed up the prefetch tests and add their quick-test entry to the push hook.
- **?** · built · The push hook was fixed to find a quick test by the repository's name.
- **2026-12-13** · his ruling · He chose both the prefetch test speed fixes and a quick-test entry in the push hook.
- **?** · his ruling · The card answers record adding one quick-test entry for one project's repositories in the push hook.
- **2026-12-04** · learned · A direct gh pr create was left unchecked by the push hook on purpose.
- **?** · built · The prepush hook runs before every git command and finds real pushes.
- **2026-12-07** · built · route.py runs on each message after the git-steps and lane prompt hooks.
- **?** · built · The git-steps hook names the push skills.
- **?** · built · Each hook has an owner-controlled switch, and pushes are handled by the datasets-frontier push hook.
- **?** · measured · The push hook was recorded firing, though a second reader still doubted the proof.
- **?** · learned · route.py, lanes.py and gitsteps.py read switches from the home folder and must change together.
- **?** · built · The push hook in the df plugin names the right skill chain for a GitHub push.
- **?** · measured · The push hook's 15-second cap stopped its tests in most cases, so the test run, skill list and words hook were removed.
- **?** · built · The push hook keeps only the key scan and force-push ask, with a timer before the limit that would let a push through silently.
- **?** · fault · An agent made the push hook read per-login folders, which review caught and reverted.
- **2026-12-29** · learned · claude-bus-gate, claude-plan-skills and git-steps in Temp look like live hook state and should not be wiped unchecked.
- **?** · fault · The push hook reported TESTS FAIL on loader pushes.
- **?** · fault · PRs 65 and 66 in the private setup repository were merged ungated onto all 4 logins, and the push hook then ran pytest in a repo without tests.
- **?** · fault · The a private project pre-push hook reported failure on all 8 pushes because the main Python lacked a package.
- **?** · measured · The df push hook's 15-second stop hit 33 of 48 hook runs.
- **?** · his ruling · He is quoted approving both items in the push hook lesson.
- **?** · fault · The push hook's key scan timed out on a private repository's PR 33, so the push went out unscanned.
- **?** · fault · `gitsteps.py send` opened PR 62 against the wrong base, fixed in PR 222 with release still his call.
- **?** · fault · On Linux a Windows-only test made the push hook report failures.
- **?** · fault · The pre-push hook used a Python lacking a package and reported failures on all 7 pushes.
- **?** · learned · send and the push hook run only the secrets scan and warn-only tests, not the full preflight.
- **?** · fault · The push hook stops tests at 15 seconds while a private repository's check takes about 21.
- **?** · built · The push hook that acts today is gitsteps.py in the df plugin.
- **?** · learned · The push hook runs no tests by decision.
- **?** · built · Pushes are handled by gitsteps.py, and a later repo guard covers only making, deleting and forking repos.
- **12-17** · learned · On Linux the push hook reports TESTS FAIL because of the Windows-only winreg import.
- **2026-12-03** · fault · The git-steps code had 12 faults fixed, including misread redirects, unseen force pushes and a missing key scanner reported as clean.
- **2026-12-07** · fault · The push hook's own test run fails inside the loader checkout because two skills share a test file name.
- **2026-12-15** · his ruling · The owner picked that the lead on one login fixes the push hook's quick test for a private repository.
- **2026-12-15** · built · One push hook quick-test entry now runs a private repository's six fast test files by name.
- **2026-12-15** · learned · The push hook's quick-test command removes a live product's environment variable names so a test run started by a push cannot see the live sign-in.
- **?** · fault · Clones and worktrees with other folder names had no push hook entry, and this happened on about 30 pushes of a private repository in one run.
- **2026-12-15** · his ask · The owner asked for the note line in the push hook's quick-test list to be fixed.
- **2026-12-17** · learned · The plugin's own hooks answer with JSON on stdout (gitsteps.py asks for permission, lanes.py blocks), so a probe must also read a JSON decision.
- **2026-12-17** · measured · Probed as guards, route.py and gitsteps.py prepush each let the must-trip input through.
- **2026-12-18** · learned · The push hook reported a test failure on Linux only because one test imports a Windows-only module.
- **?** · learned · The push hook and send do not run preflight.sh, only its scan step and the tests, whose failure warns and never stops.
- **?** · found on the second read · The push hook takes a repo's quick test command from the installed `quick-tests.json`.
- **?** · found on the second read · The git-steps hook names the push skills once a chat and runs tests and a password scan before Claude pushes.
- **?** · found on the second read · Git-steps, skill-words and lanes are switched in `~/.claude/hooks/switches.json`.
- **?** · found on the second read · The push hook reads quick-tests.json, where the archived another project assistant's entry does not check the new auditor.
- **?** · found on the second read · The existing GitHub hooks are gitsteps.py prepush, lanes.py and route.py, listed in plugins/df/hooks/hooks.json.
- **?** · found on the second read · merge is left out of routes.txt because only he types it, and send has no line because gitsteps.py starts it.
- **?** · found on the second read · A push hook reported missing was live in the df plugin, so search all repos before saying something is missing.
- **?** · found on the second read · The pre-push hook cut a private project' tests off at 15 seconds.
- **?** · found on the second read · Tests on this PC should use a gh.cmd fake, building on the repaired gitsteps.py.
- **?** · found on the second read · The push hook is said to replace the old guards.
- **?** · found on the second read · The chain in gitsteps.py names push-preflight, pr-writer and send, then gha-log-reader and resolve-review-feedback if needed.
- **2026-12-07** · found on the second read · gitsteps.py keeps its hooks folder at ~/.claude/hooks for every login.
- **2026-12-07** · found on the second read · On timeout gitsteps.py now survives a process group that has already gone.
- **2026-12-15** · found on the second read · The push hook is `gitsteps.py` in the `datasets-frontier` plugin and without an entry it ran `pytest -q -x`, untracked files included.
- **2026-12-19** · found on the second read · The push hook skips the tests when GitHub runs them.
- **2026-12-19** · found on the second read · The push hook skips the clean-tree and fast-forward checks that preflight.sh runs.
- **?** · found on the second read · Push hook gave a false failure by testing with system Python
