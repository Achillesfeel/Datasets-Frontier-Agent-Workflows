# `windows-slips`

**It catches common Windows command mistakes as an AI agent works.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 7 Dec 2026 | 97 lines at first, 241 at most | 10 | On. Not recorded whether the newest copy is the one installed |

## How it works

```text
Agent is about to run a command
 │
 ├─► Python typed inside it, unquoted, with a \  ─► BLOCK
 ├─► starts with / or !/, may be rewritten       ─► note
 └─► one of 4 known slips                        ─► note
 │
 ▼
Command runs
 │
 └─► python command changed only line endings    ─► note
Hook itself errors, or nothing found             ─► silent
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Risky Python blocks (8 Dec, and one job) | Memory note loaded, yet the slip was still attempted | Hook stopped heredocs twice in one chat (8 Dec, note loaded) and 3 times in one job. No rate recorded |
| False line-ending alarm after a background commit (30 trials) | 14 of 30 | 0 of 30 |
| Checking the right settings files (test) | 5 of 7 passed | 7 of 7 passed |
| Slash-path note (test) | 7 failed | 48 of 48 passed; 7 failed again when checked in reverse |
| Same note given twice | Seen 2 of 2 times | Not recorded |
| Extra starts from new triggers | Not started for these | 0.4% more Bash calls (61 more in 13,813 commands) |
| Start time on the owner's PC | 44 ms through Git Bash | 23 ms direct |
| One quiet run (nothing to report) | Not recorded | About 70 ms |

## How it was tested

**1. Stopping real slips, 8 Dec and later**
- **Tested on:** live agent work
- **Against:** a memory note telling the agent not to do it
- **Run by:** agent, model not recorded
- **Judged by:** whether the slip was stopped
- **Result:** the note was loaded and the slip still happened. The hook stopped a slip the note had missed three times, within an hour
- **Falls short:** small count. Not shown that each blocked command would have broken
- **Verdict:** thin
- **Source:** "What was measured" and "Worth keeping"; no commit recorded

**2. False alarm fix, 14 Dec**
- **Tested on:** commits running in the background
- **Against:** the hook before the fix
- **Run by:** not recorded
- **Judged by:** false alarms per 30 trials
- **Result:** 14 before, 0 after
- **Falls short:** covers this one fault only. PC load not recorded
- **Verdict:** proven, for these trials
- **Source:** commit f44a9ed6

**3. Right settings files, 11 Dec**
- **Tested on:** finding the settings files for the current user
- **Against:** the hook before the fix
- **Run by:** not recorded
- **Judged by:** tests passed
- **Result:** 5 of 7 before, 7 of 7 after
- **Falls short:** not a measure of slips prevented
- **Verdict:** proven, for this fault
- **Source:** commit 595e69f2

**4. Cost of running it, dates partly recorded**
- **Tested on:** start time on the owner's PC, and 13,813 commands
- **Against:** starting through Git Bash, and the older triggers
- **Run by:** not recorded
- **Judged by:** milliseconds and extra starts
- **Result:** as in the table above
- **Falls short:** shows cost, not help. PC load not recorded
- **Verdict:** thin
- **Source:** commits af1ab6de and f44a9ed6; start times have no source recorded

**5. Build tests, 7 Dec and later**
- **Tested on:** the first build and the slash-path build
- **Against:** broken copies, to see the tests fail
- **Run by:** not recorded
- **Judged by:** pass or fail
- **Result:** 18 tests at first, with 3 checks seen failing on a broken copy. Seen working live on one login. Slash path: 48 of 48, and a check of 36 of 36
- **Falls short:** does not show how often its notes are right in daily use
- **Verdict:** only shows that it runs
- **Source:** commit af1ab6de; slash-path counts have no commit recorded

## Where it broke

- 11 Dec: checked an old login's files, not the live ones. Fixed.
- 13 Dec: installer wrote to the wrong place, so installs changed nothing. Fixed.
- 14 Dec: a background commit set off a false line-ending alarm. Fixed.
- 14 Dec: gave the same note twice. Fixed, but one later-numbered copy lacks the fix.
- 20–22 Dec: one warning could drop the slash-path warning. Fixed by joining the notes.
- Unsettled: are quoted heredocs (quoted text blocks inside a command) safe?
  - Memory notes say Git Bash halves the backslashes in heredocs.
  - The last version says quoting keeps them (private record 4592).
  - 22 Dec: the refusal of quoted heredocs came back. No reason given (private record 3625).
- Open risk: if the hook file goes missing, a bare `python <file>` entry blocks calls.
  - 8 `windows-slips` entries had no check for this.
- Open gaps, not covered by the last code:
  - PowerShell `-F -` commits.
  - Unquoted commit ids.
  - UTF-8 versus cp1252 (two ways of storing text).

## Worth keeping

- A hook that acts at the moment of the command caught what a memory note did not.
- Block only the risky case. When unsure, give a note that names the fix.
- Start it only for matching commands, so it stays light and quiet.

---

## The full record

**What it was for:** The owner said it helps prevent backslash slips and other odd Windows slips that happen often in programming.
It catches Windows shell slips as they happen. The owner asked for the hook to be light (number 4003).

**Fires on:**
PreToolUse on Bash, and PostToolUse on Bash and PowerShell (number 4003).
At first it started only for commands mentioning python (commit af1ab6de).
Later also before Bash commands holding `!/`, `gh api ... /` (commit f44a9ed6), `~`, `read -rs`, `read -sr`, `tar ` or the system `time` program called by its full path (commit 10c340fc).

**Does:**
Asks: never.
Blocks (deny): a Python heredoc holding a backslash. First version: any delimiter. Last version: unquoted delimiter only (number 4003, 4592).
Note before: an argument starting `/` or `!/` that Git Bash would rewrite for a Windows program (number 3681, 4592).
Note before: 4 tested shell slips; the call goes ahead (number 3643, 4592).
Note after: files changed only in line endings, for python commands only. Checks each login's `settings.json` for CRLF, and up to 4 repo folders (number 4592).
Silent otherwise.

**The words it says:**

Refusal, first (number 4003):
`Git Bash halves the backslashes in a heredoc, so this Python would run with different text. Save the script with the Write tool, then run it with python.`

Refusal, last (number 4592):
`An unquoted heredoc can lose backslashes in Bash. Quote the delimiter (<<'PY') or save the script with the Write tool and run it with Python.`

Line endings, first and last the same (number 4003, 4592):
`Line endings: lines in these files changed only in their line endings (Python on Windows writes \r\n unless told newline='\n'): <files>. Rewrite each with newline='\n' (or put it back from git or its backup) before going on.`

Slash path, last (number 4592):
`Git Bash turns an argument that starts with / or !/ into a Windows path before a Windows program gets it (/repos/x arrives as [folder]/repos/x): <program arg; up to 3>. If that is not a file path, put MSYS_NO_PATHCONV=1 in front of the command, or leave out the leading slash.`

Tested slips, last (number 4592):
`A quoted ~ is not expanded by bash or PowerShell: use $HOME instead.`
``Run `read -rs` on its own, never inside a block: it can take the next line as the secret.``
`tar fails on C: paths ("Cannot connect to C:"): cd into the folder and use relative names.`
`Git Bash has no [folder]/time: time the command from Python.`

**Its settings and switch:**
Off: `"windows-slips": "off"` in `switches.json` beside the script (number 4592).
`"if"` filters, exec form (no shell).
`LOGINS_HOME` sets the home folder for the test (number 4592).
`WINDOWS_SLIPS_STORE` moves the once-a-call markers (default a `windows-slips` folder in TEMP, swept after a day) (number 4592).
`MSYS_NO_PATHCONV` or `MSYS2_ARG_CONV_EXCL` in a command silences the slash note (number 4592).
Any error in the hook is swallowed and it exits 0 (number 4592).
Installer: `install_windows_slips.py` (numbers 4001, 3746, 3687, 3623; contents not shown).

**How it went:**
7 Dec: built with the refusal and the line-ending note, on the owner's yes (number 4003, commit af1ab6de).
8 Dec: login folder names changed, for the account-folder rename (number 3957, commit 2f04af51).
11 Dec: logins found at run time from this user's home; it had been checking the old login's files (number 3915, commit 595e69f2).
13 Dec: installer fixed to write into this user's home, and got a test (commit b8b51534).
14 Dec: grew a slash-path note; fixed a false alarm from a background commit (commit f44a9ed6).
14 Dec: slash note given once a call; it had come twice (commit c0ddcb30).
14 Dec: the numbered copies disagree with commit order: number 3681 has the once-a-call fix, number 3689 lacks it.
20 Dec: grew 4 tested-slip notes, notes only (number 3643, commit 10c340fc).
22 Dec: weakened, quoted heredocs now pass; new refusal words; all "before" notes joined into one (number 3622).
22 Dec: quoted-heredoc refusal and old words back; reason not given (number 3625).
24 Dec: weakened again as on 3622; no repo named when ignoring CR changes nothing (number 3589).
24 Dec: docstring only, dropped the mention of the owner's card (number 4592).

**What was measured:**
Quiet run: about 70 ms (commit af1ab6de).
Start time on this PC: 23 ms direct, 44 ms through Git Bash (the no-shell hooks).
First build: 18 tests; each of 3 checks seen failing on a broken copy; seen working live on one login (commit af1ab6de).
Settings-home fix: test 5/7 before, 7/7 after (commit 595e69f2).
New filters: 0.4% more Bash calls start the hook (commit f44a9ed6); 61 more starts in 13,813 commands.
Background-commit false alarm: 14 of 30 trials before, 0 of 30 after (commit f44a9ed6).
Slash-path build: red 7, green 48 of 48, red 7 again; check 36/36.
Double note: seen 2 of 2 (commit c0ddcb30).
Stopped heredocs: twice in one chat on 8 Dec that had the memory line loaded; 3 times in one job.
How often the notes are right or wrong in live use: not measured.

**What they ruled:**
7 Dec: the owner asked for the hook to be light (commit af1ab6de). Also recorded as the owner wanting both, but with the hook light.
Date not on the line, 03:15Z: the owner said to keep windows-slips, as it helps prevent backslash slips and other odd Windows slips that happen often in programming.
Date not shown: the owner asked to be told of any more Windows slips, so they could be added to the hook script.
Card at 11:12, about the 11 Dec fixes: "Install all 8 (Recommended)" (a tapped pick).
20 Dec: the owner chose notes only (commit 10c340fc).

**State at the end:**
On. Listed as Live.
Not retired or replaced.
Whether number 4592 is the copy installed on the PC is not shown.

**Worth keeping:**
Worked: a hook stopped what a loaded memory line did not.
Worked: it stopped within an hour a slip a memory line missed three times.
Worked: `"if"` filters and no shell keep it cheap and silent (commit af1ab6de).
Worked: each note names the fix, and uncertain cases get a note, not a block (number 4592, commit 10c340fc).
Worked: a third git read stops naming files that change mid-check (commit f44a9ed6).
Worked: an exclusive marker file gives one note across parallel starts (commit c0ddcb30).
Wrong: a hard-coded home meant it checked 4 files that were not live (number 3915). The installer had the same fault, so installs changed nothing (commit b8b51534).
Wrong: a background `git commit -am` caused a false line-ending alarm (commit f44a9ed6).
Wrong: several matching filters gave the same note 2 times (commit c0ddcb30).
Wrong: in number 3643 a tested-slip note returned early and dropped the slash-path note (numbers 3643, 3622).
Unsettled: whether quoted heredocs are safe. Memory notes say Git Bash halves backslashes in heredocs; the last version says quoting preserves them (number 4592).
Risk: a bare `python <file>` entry blocks calls if the file goes missing; 8 windows-slips entries had no check.
Gap: the line-ending check runs only for commands mentioning python (number 4592).
Gaps not in the last code: PowerShell `-F -` commits, unquoted commit ids, and UTF-8 versus cp1252.

**Where:** first number 4003; best number 4592 (my judgement: same code as number 3589); last number 4592.
