# stop_check
**What it was for:** Run a repo's quick test when Claude says it is finished, and send it back if the test fails (number 1607 header). No owner quote on its purpose.

**Fires on:** Stop. No tool matcher is shown.
**Does:** Blocks the stop when the repo under the user profile's `code` folder has a command in `quick-tests.json` and that command fails (number 1607). Later versions also block on a timeout (number 1427).
**Does nothing when:** the session is remote, `stop_hook_active` is set, the input or map cannot be read, or the repo has no entry (number 1427). The first version also let a run over 120 s pass (number 1607).

**The words it says:**
- First (number 1607), on stderr with exit 2, followed by the last 30 lines of output:
  - `Quick tests failed for $name ($cmd). Fix them before finishing:`
- Last (number 1427), the same line, plus:
  - `Quick tests timed out for $name ($cmd) after $limit seconds, so they were not verified. Make them pass faster or check them by hand before finishing.`
- Number 4121 sent the failure text as `{"decision":"block","reason":...}` on stdout with exit 0.

**Its settings and switch:**
- `quick-tests.json` beside the hook maps repo name to command (number 1607).
- `"stop-check": "off"` in `switches.json` exits 0 quietly and logs it (number 4121, ADR-0018).
- The switch reader is loaded from `guard-lib.ps1` (numbers 4121, 1449) or `switch.ps1` (numbers 1437, 1422 to 1427).
- `STOP_CHECK_TIMEOUT` sets the limit in seconds, default 120 (number 1427; commit 686df881).

**How it went:**
- 11-29: added with the rebuilt hooks, not yet installed on the PC (number 1607; commit 8025dcc7).
- 12-02: gained the on/off switch and skips names starting `_` (number 4121; commits e05fc7de, c9464109).
- 12-02: changed to a JSON block, because test output holding "No such file" or "can't open" on exit 2 was read as a missing hook script and let Claude stop (number 4121).
- 12-04: back to exit 2, and the `_` skip is gone. Reason not given (number 1437, from the `hooks` folder).
- 12-04: switch reader moved to `switch.ps1` (commit d3d4bb50; number 1437). Number 1449 loads `guard-lib.ps1`.
- 12-05: a timeout now sends Claude back, since a stopped run had passed unverified (commit 686df881, case X45).
- 12-05: matches folders written with forward slashes (commit eba55d27, case X46).
- 12-05: never runs the `_note` key as a command (commit 211833ee, case X47).
- 12-08: removed from the hooks source folder on the owner's word (commit a3ed441c, pull request 46).
- Version order warning: by the commits, number 1422 holds all three 12-05 fixes. Number 1427, labelled last, holds only the timeout fix (version diffs).

**What was measured:**
- Whole hook suite case count went 914 → 915 → 916 → 917 over the three fixes (commits 686df881, eba55d27, 211833ee). These are counts, not results for this hook.
- Ten switch-reader cases moved from stop-check to session-start. Four planted faults in `guard-lib.ps1` each turned a case red (LESSONS.md:42).
- A retest with payload files `p-run.json` and `p-active.json` was reported as passing (Lessons, "Bad JSON looked like a pass").
- How often it fired or caught a failure: not measured.

**What they ruled:**
- Date not shown, H0532 11:53: the owner asked about keeping stop-check or switching it off, adding words in brackets that appear to leave the choice to Claude.
- H1003 03:15Z, recorded under 8 December 2026 (DECISIONS.md:43): the owner said to remove stop-check, as bloat from process.

**State at the end:** Removed on 12-08 as bloat (commit a3ed441c).
- `quick-tests.json` stays, because the `send` skill's `gitsteps.py` reads it (DECISIONS.md:45).
- A login that still registers the hook keeps running its installed copy (Lessons, "Removed hooks still run").
- On 10 Dec the new login lacked it. On 31 Dec no login ran any hook (Lessons).

**Worth keeping:**
- Honour `stop_hook_active`, so Claude is sent back only once (number 1427). A Stop-hook loop on 13 Sept burned about 1.2 billion tokens; the packet does not say it was this hook (Lessons).
- Treat a timeout as not verified, not as passed (commit 686df881).
- Send the reason as a JSON block. Later versions in the `hooks` folder went back to exit 2, which number 4121 says can let Claude stop (numbers 4121, 1427).
- Check that it really has something to run. It had only a note in `quick-tests.json`, so it checked nothing (Lessons, "Start-up checks that checked nothing").
- Bad JSON input exits 0 and looks like a pass. Mangled backslashes did this in testing (Lessons).
- CI never ran the hook suite; it ran only by hand on the PC (Lessons).

**Where:** first number 1607; best number 1422 (my judgement: all three 12-05 fixes, though it lacks 4121's JSON block); last number 1427 as the packet labels it.
