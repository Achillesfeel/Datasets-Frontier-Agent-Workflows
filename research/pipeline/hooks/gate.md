# `gate`

**It hands a chat only what is new on a shared notes file (the "bus"), with no model call in between.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 5 Dec 2026 | 172 lines at first, 531 at most | 18 | On and kept. Which version runs is not recorded |

## How it works

```text
Chat writes its own bus file with Write or Edit
 │
 ▼
Gate arms ─► stamp check: wrong time is refused or reported
 │
 ├─► heartbeat: sends an idle chat back once to start a wait;
 │   other side quiet 30 minutes ─► say so
 ▼
Other side writes something new
 │
 ▼
Round ends, you type, or a wait is running
 │
 ├─► new text only (4,000 characters at a time)
 └─► 4 hand-overs used ─► go to the owner
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Entry times ahead of the clock, 11 Dec | 20 of 89 handed over, up to 3 minutes ahead | Not measured |
| PC clock against internet time | 1.4 seconds off | Not a before and after test |
| Hook cost (what it was timed on is not recorded) | Not recorded | 240 ms |
| Bash commands that start the gate, over 5 days | Not recorded | 7% of 10,703, with the filter |
| Bus writes the old filter missed | 6, all a bare `cat` | Not recorded |
| Sides named as quiet when they were not a worry | 24 files quiet for 37 minutes; 20 to 24 named at 10:08 pm, all ended on purpose | Not measured |
| Installer tests | 27 failed | 76 passed |
| Gate tests | Not recorded | 79 passed |
| New stamp check tests | 9 failed | Built to pass them; pass count not recorded |
| Heartbeat tests | Not recorded | 20 new, with 41 earlier ones passing |
| Early gate checks | Not recorded | 32 passed; worked live in one set-up only |
| Tokens or cached reads saved | Not measured | Not measured |

## How it was tested

**1. Live use, date not recorded**
- **Tested on:** real jobs in three chats
- **Against:** nothing
- **Run by:** chats, model not recorded
- **Judged by:** did entries arrive, and did the cap stop jobs
- **Result:** entries were delivered. The cap stopped jobs and sent them to the owner
- **Falls short:** does not show any saving in tokens or cached reads
- **Verdict:** thin
- **Source:** not recorded

**2. Shell filter check, 13 Dec**
- **Tested on:** 10,703 Bash commands over 5 days, and a live `echo >>`
- **Against:** the old filter
- **Run by:** not recorded
- **Judged by:** how often the gate starts, and which bus writes it misses
- **Result:** 7% start the gate. The `if` filter never started on the live `echo >>`
- **Falls short:** does not show that the gate saves anything
- **Verdict:** thin
- **Source:** commits 13cd6b78, e854736f

**3. Stamp check tests, 11 Dec**
- **Tested on:** wrong entry times
- **Against:** the code without the check
- **Run by:** tests; who ran them is not recorded
- **Judged by:** pass or fail
- **Result:** 9 new tests failed before the change
- **Falls short:** no count of wrong stamps after it went in
- **Verdict:** only shows that it runs
- **Source:** commit e885e4f0

**4. Heartbeat tests, 12 Dec**
- **Tested on:** the new heartbeat
- **Against:** 41 earlier tests, to see they still pass
- **Run by:** tests; who ran them is not recorded
- **Judged by:** pass or fail
- **Result:** 20 new tests, with the 41 earlier ones passing
- **Falls short:** did not prevent false "quiet" notes in use
- **Verdict:** only shows that it runs
- **Source:** commit 363fe7f2

**5. Gate and installer tests, 13 Dec**
- **Tested on:** the gate and its installer
- **Against:** the old installer
- **Run by:** tests; who ran them is not recorded
- **Judged by:** pass or fail
- **Result:** installer: 27 failed on old, 76 passed after. Gate: 79 passed
- **Falls short:** does not show it helps a job
- **Verdict:** only shows that it runs
- **Source:** commit e854736f

**6. Early gate checks, date not recorded**
- **Tested on:** an early version of the gate
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** pass or fail, and a live try
- **Result:** 32 checks passed. It worked live in one set-up only
- **Falls short:** not shown to work elsewhere
- **Verdict:** only shows that it runs
- **Source:** not recorded

## Where it broke

- 11 Dec: chats stamped entries ahead of the clock. Stamp check added.
- By 12 Dec: the stamp check missed shell appends. Fixed 12 Dec.
- 12 Dec: an old stamp could be used again. Stamps are now counted.
- 13 Dec: the `if` filter missed `>>`. Filter removed, then narrowed again for speed; a live re-test is not recorded.
- Date not recorded: heartbeat named sides that had stopped on purpose. Resting sides were later treated as not quiet; no after figure.
- Date not recorded: two idle waiting chats woke each other every 31 minutes. No fix confirmed.
- 14 Dec: a wait ended on a side that was closing. Fixed.
- 15 Dec: the wait could time out and exit silently. Fixed: it has no time limit and says its faults.
- 22 Dec: a file named after `cd` was not checked. Fixed.
- Date not recorded: installed copies and source drifted, and a fresh install put back old hooks. A confirmed fix is not recorded.
- Limit: a bus first written by shell does not arm the gate. No fix recorded.

## Worth keeping

- Hand over only new text: use it when chats share a file and should not re-read it all.
- Check the file before and after, not the command text.
- Keep the hand-over cap: it did stop jobs and send them to the owner.

---

## The full record

**What it was for:** the owner said to keep bus-gate because it stops excessive cached reads. It hands a chat only what is new on a shared bus file, with no model call in between (number 4021).

**Fires on:**
- First version: PostToolUse (Write, Edit), Stop, UserPromptSubmit (number 4021).
- Last version: also PreToolUse (Write, Edit, Bash, PowerShell), and PostToolUse and PostToolUseFailure after Bash or PowerShell (number 4587).
- A bus file is any .md named "bus" or ending in -bus, _bus or .bus (number 4021).

**Does:**
- Arms on a chat's Write or Edit of a bus file. That file is its own; the other bus files in the folder are the other side's (number 4021).
- Notes: says it is armed. On a typed message, adds the new text as context (number 4021).
- Blocks at Stop when the other side wrote something new (number 4021).
- Caps at 4 hand-overs per folder, 4,000 characters at a time, then sends the chat to the owner (number 4021).
- Denies a Write or Edit whose new entry stamp is ahead of the clock, or more than 10 minutes behind (number 4587).
- After a shell write, reports a wrong stamp to be corrected. It refuses nothing there (number 4587).
- Heartbeat: sends an idle chat back once to start a wait, and names a side quiet for 30 minutes (number 4587).
- Fails open. A wait's own fault is said, with exit 5 (number 4587).

**The words it says:**

First version (number 4021):
- Arm: "Bus gate armed on [folder]. From now on, what the other side writes there reaches you at the end of a round, new text only. Leave the bus files unread in between and get on with your own work. If you will sit idle while you wait, start this in the background: python "[folder]" wait {session}"
- Hand-over: "Bus gate.\n\nNew on {p.name}, hand-over {n} of 4:\n{text}" then "Review it against the brief. Accept it, or answer once in your own bus file with a replanned task. A question the other chat cannot answer goes to [the owner]."
- Overflow: "[{n} more characters are in [folder]]"
- Cap: "The bus in [folder] has something new, and this job has had its 3 rounds. Leave it unread, tell [the owner] where the job stands, and wait for their word."

Last version (number 4587). Its text is cut off in the packet, so its arm, hand-over, cap and start-a-wait wording are not shown.
- Ahead: "Bus stamp "{s}" is {off} minute(s) ahead of the clock: it is {HH:MM:SS} now. Write the entry again with "## {YYYY-MM-DD HH:MM}", read from the clock, not worked out."
- Behind: "Bus stamp "{s}" is {n} minutes behind the clock: it is {HH:MM:SS} now. Write the entry again with "## {YYYY-MM-DD HH:MM}": the stamp says when the entry was written."
- After a shell write, added to either: "The entry is already in [folder]: correct its stamp now."
- Quiet: "Heartbeat: {p.name} has been quiet for {n} minutes: no entry, no round end and no message.{also} Look at its window, or tell [the owner]."
  - {also}, wait running: " Its gate shows a wait running, so it may be waiting on you."
  - {also}, otherwise: " It may be waiting on a question only [the owner] can answer, or it may have stopped."
- Wait faults (number 3675):
  - "Bus gate.\n\nThe wait stopped: it could not read the bus 20 times in a row ({why}). Nothing was handed over. Start it again, and tell [the owner] if it stops the same way."
  - "Bus gate.\n\nThe wait ended on a fault and handed nothing over ({type}: {e}). Start it again, and tell [the owner] if it ends the same way."

**Its settings and switch:**
- "bus-gate": "off" in switches.json beside the script turns it all off (number 4021).
- "bus-heartbeat": "off" turns off the heartbeat only (number 4587).
- A PAUSED file in the bus folder or its parent keeps it quiet (number 4021).
- CAP 4, MOST 4000, LATE 10, QUIET 30, FRESH 15, TRIES 20 (number 4587).
- BUS_GATE_STORE sets the state folder. BUS_GATE_NOW sets the clock for tests (number 4587).
- `more <folder>` gives more rounds. `wait <chat id> [seconds]` waits, with no limit by default (number 4587).

**How it went:**

The version list does not follow build order on 12 and 13 Dec. Where I reorder below, I matched diffs to commit messages.
- 5 Dec, number 4021: first in the repo, 172 lines [37ac7c82].
- 11 Dec, number 3888: grew. Stamp check on Write and Edit, because chats stamped entries ahead of the clock [e885e4f0]. Also UTF-8 output, and print before marking as handed over.
- 11 Dec, number 3901: no stamp check. A commit that day took installed copies as sources [595e69f2]. The packet does not tie it to this number.
- 12 Dec, number 3829: grew. Stamp check on shell writes by parsing the command; input read as UTF-8 [ae21ac09].
- 12 Dec, number 3822: parser replaced by a before and after snapshot of the file [7b0ef232].
- 12 Dec, number 3815: stamps counted, so a re-used old stamp is caught [3ec4c30d].
- 12 Dec, number 3776: snapshots older than a day deleted [ce243f9f].
- 12 Dec, number 3837: heartbeat added, on by default, on the owner's word [363fe7f2].
- 13 Dec, number 3769: shell hook runs unfiltered, because the `if` filter missed `>>` [e854736f].
- 13 Dec, number 3718: narrowed again with `if` rules, on the owner's card, for speed [13cd6b78]. This copy has no heartbeat.
- 13 Dec, numbers 3690, 3692, 3702: heartbeat and shell check together. 3690 and 3692 treat resting sides as not quiet; 3702 does not. No wait nudge in headless runs (number 3690).
- 14 Dec, number 3682: closing and closed count as resting, after a wait ended on a closing side.
- 15 Dec, numbers 3675 and 3677: wait has no time limit and says its faults, on the owner's word. 3677 lacks 3675's switch-off and wrong-chat-id checks.
- 22 Dec, number 3578: shell check follows `cd`, after finding bus-gate-stamp-check-blind-after-cd.
- 24 Dec, number 4587: the owner's quote removed from a comment. No code change shown.

**What was measured:**
- Stamps: 20 of 89 entries handed over on 11 Dec were ahead, by up to 3 minutes [e885e4f0].
- PC clock: Windows 1.4 s off internet time [e885e4f0].
- Hook cost: "240 ms" on the owner's card for PR #82; what it was timed on is not said [13cd6b78].
- Filter: 7% of 10,703 Bash commands over 5 days start the gate. All 6 bus writes the old filter missed were a bare `cat` [13cd6b78].
- False quiet: 24 bus files quiet for 37 minutes (number 4587 comment). Number 3692 says 20 to 24 named at 10:08 pm, all ended on purpose.
- Installer tests: 27 failed on the old one, 76 passed after. test_gate.py: 79 passed [e854736f].
- Stamp check: 9 new tests, red before [e885e4f0].
- Heartbeat: 20 new tests, 41 earlier ones passing [363fe7f2].
- Early gate: 32 checks passed, worked live on one login only.
- Tokens or cached reads saved: not measured.

**What they ruled:**
- 12 Dec 2026: the owner said to build a heartbeat into bus.py by default and make it mechanical [363fe7f2].
- 15 Dec 2026: the owner asked for just a continuous heartbeat, one that does not time out and does not make the exit fail silently (number 3675).
- 13 Dec commit, card on #82: not at 240 ms; narrow it with an `if` rule first [13cd6b78].
- Date not given: the owner said to keep bus-gate because it stops excessive cached reads.
- Date not given: the owner asked for it to hook automatically every time a bus.md is fired.
- Date not given: the owner agreed to give the bus more rounds and gate block 13.
- Date not given: the owner picked the recommended option, 3 more rounds.
- Date not given: the owner picked the recommended option, to run more.
- Date not given: the owner said Bare Agents skip it, but if Fable is used, budgets need to be priced for $10 runs, with bus.md off; no bus.md is required for Opus, Sonnet or Haiku workflows. They asked for this to be worded as they put it, but a bit better.
- Date not given: the owner picked the recommended option for 4 hooks, including a bus gate fix: a Fable chat installs them, 1 at a time.
- Date not given: the owner picked the recommended option to remove the memory line on own bus files, leaving that to the gate and the brief.

**State at the end:**
- On and kept, not replaced.
- Which version the logins run at the end is not said.
- The shell check and heartbeat were noted as not installed when built [ae21ac09].

**Worth keeping:**
- Handing over only new text worked: three chats used it, and entries were delivered.
- The read-back first caught two wordings of one line and a missing size cap.
- The cap did stop jobs and send them to the owner.
- Checking the file, not the command text, replaced the parser [7b0ef232].
- Arming is by Write or Edit only, so a bus first written by shell does not arm it.
- The stamp check missed shell appends [ae21ac09].
- The `if` filter never started on a live `echo >>` [e854736f].
- A relative name after `cd` was not checked (number 3578).
- The heartbeat named sides that had stopped on purpose (numbers 3692, 3682).
- PR 71's heartbeat had 2 idle waiting chats waking each other every 31 minutes; no fix is confirmed.
- Installed copies and repo source drifted, and a fresh install put back old hooks [595e69f2].

**Where:**
- First: number 4021.
- Best (my judgement): number 3578, with the `cd` fix and both wait guards. Number 4587 differs only in a comment.
- Last: number 4587.
