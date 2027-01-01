# `clock.py`

**It gives the chat the PC's date and time, and notes wrong time stamps.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 12 Dec 2026 | 107 lines at first, 161 at most | 5 | On, as far as the records show |

## How it works

```text
You send a prompt                Claude writes or edits a file
       │                                      │
       ▼                                      ▼
First prompt, or 15 min          New stamp, today or later?
since the last line?                          │
       │ yes                                  ▼
       ▼                         Ahead of clock, or more than
"PC clock: day date time"        10 min behind?
                                              │ yes
                                              ▼
                                 A note with the right time
Notes only. It never blocks. Any failure: stays silent.
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Prompt line, times per chat (audit, by 23 Dec) | about 41, when it spoke often | not measured after the 15 min rule |
| Size of one line (12 Dec) | not recorded | about 20 tokens |

No one has measured how many wrong stamps it catches in live use.

## How it was tested

None of these tests shows whether it helps.

**1. Audit of how often it spoke, by 23 Dec**
- **Tested on:** the prompt line in chats
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** how many times it spoke
- **Result:** about 41 times a chat. The record also says "69 of them in the same minute as the line before".
- **Falls short:** 69 cannot be part of 41, and its basis is not given. It does not measure any benefit.
- **Verdict:** thin
- **Source:** commit e0d92880

**2. Review before merging, 13 Dec**
- **Tested on:** the first build
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** the reviewer's findings
- **Result:** "do not merge as it is". Deadlines, earlier events and UTC stamps were told to "fix the line". It was merged the same day.
- **Falls short:** does not show whether it helps
- **Verdict:** proven for the UTC fault, which was later fixed. It does not rate the benefit.
- **Source:** number 3697, pull request 75

**3. First build checks, 12 Dec**
- **Tested on:** the hook's behaviour, 36 checks
- **Against:** an empty hook, which failed them
- **Run by:** not recorded
- **Judged by:** pass or fail
- **Result:** 36 passed
- **Falls short:** not a test of real chats
- **Verdict:** only shows that it runs
- **Source:** commit 880fc7c4

**4. Quiet time checks, 23 Dec**
- **Tested on:** the change to speak less often, 20 new checks
- **Against:** not recorded
- **Run by:** not recorded
- **Judged by:** pass or fail
- **Result:** 7 failed first and the run stopped. The final result is not recorded.
- **Falls short:** does not show it helps
- **Verdict:** only shows that it runs
- **Source:** commit e0d92880

**5. Seen live after install, date not recorded**
- **Tested on:** the installed hook
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** seen working
- **Result:** installed 9:37 pm and seen live on all 3 logins
- **Falls short:** no count of stamps caught
- **Verdict:** only shows that it runs
- **Source:** packet, "State at the end"

## Where it broke

- 8 Dec: an earlier clock hook was removed by the owner as bloat. This one was built new on 12 Dec.
- 13 Dec: a typo or `--help` in the installer could install it everywhere, with no copy kept. Fixed.
- 13 Dec: deadlines, later dates and earlier events today can get a note. Still open.
- 13 Dec: UTC stamps were told to change. Fixed 22 Dec.
- By 23 Dec: the prompt line came too often. Fixed with a 15 minute quiet time.
- Limit: it does not check chat replies or files written by shell commands.

## Worth keeping

- A short note with the right time, not a block.
- Only check newly added stamps, so old ones stay quiet.
- Use it when a chat writes dates or times into files.

---

## The full record

**What it was for:**
A chat takes date and time from the PC's clock, not a guess (number 3697).
The owner's words: they asked for it to be set as a task and built into a hook correctly (commit 880fc7c4).

**Fires on:**
UserPromptSubmit, and PreToolUse on Write, Edit, MultiEdit (number 3697).
**Does:** notes only. It never asks or blocks (number 3697).
- Prompt, first version: one clock line every turn (number 3697).
- Prompt, last version: at a chat's first prompt, then only after 15 minutes or more. A helper agent counts as its own chat (number 4589).
- Write or edit: notes a newly added `YYYY-MM-DD HH:MM` stamp (space or T), dated today or later, that is ahead of the clock or more than 10 minutes behind (number 4589).
- Silent on: earlier days, stamps already in the file or replaced text, bus files, and (from 22 Dec) UTC stamps (number 4589).

**The words it says:** (same in first and last versions, numbers 3697 and 4589)
- Prompt: `PC clock: {Day} {YYYY-MM-DD} {HH:MM}. Copy any date or time you write from here.`
- Write: `PC clock: {list} of the clock. If it means now, use {YYYY-MM-DD HH:MM} (the clock), and fix the line.`
- List items, joined by "; ": `{stamp} is {N} minute(s) ahead` or `{stamp} is {N} minutes behind`.

**Its settings and switch:**
- Off: `"pc-clock": "off"` in `switches.json` beside the script (number 4589).
- `CLOCK_NOW` stands in for the clock in tests (number 4589).
- Late limit 10 minutes, as the bus gate allows (number 3697).
- Quiet time 15 minutes. State is one file per chat in `pc-clock-state`, cleared after a day when a new chat first speaks (number 4589).
- Every failure exits 0, silent. An unreadable state file means it speaks (number 4589).

**How it went:**
- Before: an 8 Dec hook spoke at session start, every prompt and every 5 minutes of tool calls. It kept a file per chat and only told the time. The owner removed it (number 3697).
- 12 Dec: built anew as number 3697, to replace a memory line, with 36 checks (commit 880fc7c4).
- 13 Dec: review said "do not merge as it is": deadlines, earlier events and UTC stamps got "fix the line".
- 13 Dec: merged as pull request 75 (commit 137abf04).
- 13 Dec: installer only. It stopped writing `switches.json` (commit 44721142), rejected unknown words with exit 2 (commit ecaa2ac6), and read a byte order mark; the settings template gained the entries (commit 95619eea).
- 21 Dec: weakened. An identical prompt line in the same minute and context is skipped, using `notice_state.py` (number 3632) (commit 79cd2354).
- 22 Dec: UTC stamps left out, as the clock is local time (number 4637) (commit 4498bb53).
- 23 Dec: weakened again to once per 15 minutes a chat, after an audit found it too frequent. Own state files replaced `notice_state.py` (number 3582) (commit e0d92880).
- 24 Dec: docstring wording only; the quote of the owner asking to remove the clock became "That hook is gone" (number 4589).
- 24 Dec: one shared `install.py` replaced the near-copy hook installers (commit f9371123).

**What was measured:**
- Prompt line "about 41 times a chat, 69 of them in the same minute as the line before", from an audit (commit e0d92880). The two numbers do not fit each other as written; the basis for 69 is not given.
- About 20 tokens per line (commit 880fc7c4).
- 36 checks passed on the first build (commit 880fc7c4). They failed against an empty hook.
- 23 Dec: 20 new checks; 7 failed first and the run stopped (commit e0d92880).
- Wrong stamps caught in live use: not measured.

**What they ruled:**
- 5 Dec: the owner asked whether their task bar should not be read, so that the time is known and dated to this PC (number 3697).
- 8 Dec, on the earlier hook: the owner said to remove the clock as bloat that probably came from an old memory line, and that if the document was found, to say it was not needed because versions are the replacement.
- 12 Dec: the owner asked for it to be set as a task and built into a hook correctly (commit 880fc7c4).
- Card, 17:05, date not given: "Install the PC clock hook you asked for on 12 Dec." Answer: "Yes to all 8 (Recommended)" (CARD292).
- 22 Dec 20:04, about all hooks: the owner told Claude, with a swear word, to fix all of their hooks (commit 4498bb53).

**State at the end:**
On, as far as the packet shows. "Installed 9:37 pm, seen live on all 3" logins.
No later removal or replacement of the hook is recorded. The current switch value is not shown.

**Worth keeping:**
- Worked: a note, not a block, with the right time in it (number 4589). Warn-only rests on the brief's wording, not a quote from the owner.
- Worked: leaving bus files to the bus gate avoids doubled checks; the bus gate's tests still passed.
- Worked: counting only newly added stamps, so old ones stay quiet (number 3697).
- Went wrong: the line on every prompt was too much (commit e0d92880). Fixed with the 15-minute quiet time (number 3582).
- Went wrong: UTC stamps were told to change. Fixed (number 4637).
- Still open in the code: a deadline, a later date, or an earlier event today still gets a note (number 4589). The note does say "If it means now".
- Limit: it cannot check times in chat replies, only in files being written.
- Limit: shell writes are not checked, as it fires only on Write, Edit and MultiEdit (number 4589).
- Went wrong in the installer: `--help` or a typo would install into every login with no copy kept. Fixed (commit ecaa2ac6).

**Where:**
- First: number 3697.
- Best: number 4589 (my judgement: it has the UTC fix and the quiet time; its code matches number 3582).
- Last: number 4589.
