# `job_owner`

**It told a chat when another chat held the job folder it was working in.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 5 Dec 2026 | 71 lines at first, 148 at most | 4 | Retired 8 Dec 2026. The owner judged it unnecessary with a proper setup. No replacement named |

## How it works

This is the short version, the one that ran. The longer one was never installed.

The longer one could also block a chat from stopping (see "Worth keeping").

```text
Chat writes or edits a file
  │
  ▼
Find the nearest folder above it with PICKUP.md
  │
  ▼
Read the "Held by:" line near the top
  │
  ├─ no line, or it is this chat ──► say nothing
  │
  └─ someone else ──► note, once per chat and folder
                      (never blocks)
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Job folders checked that had a holder line, so it could speak (date not recorded) | not recorded | 1 of 5. Silent in the other 4 |
| Checks passed by the longer version (not tried live) | not recorded | 60 |

Whether it cut down doubled or redone work was not measured.

## How it was tested

**1. Which job folders it could speak in, date not recorded**
- **Tested on:** the owner's job folders
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** whether the folder had a "Held by" line
- **Result:** one had the line. Four did not, so it said nothing there
- **Falls short:** does not show if the note changed what any chat did
- **Verdict:** thin
- **Source:** packet, "What was measured" (no number given)

**2. Live tries of the first design, date not recorded**
- **Tested on:** live writes. The job is not recorded
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** when the note showed
- **Result:** it showed on the first write only. No count given
- **Falls short:** does not show it stopped any doubled work
- **Verdict:** only shows that it runs
- **Source:** packet, "What was measured" (no number given)

**3. Checks on the longer version, date not recorded**
- **Tested on:** not recorded
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** checks passed
- **Result:** 60 checks passed
- **Falls short:** never installed or tried live
- **Verdict:** only shows that it runs
- **Source:** number 3949

## Where it broke

- Date not recorded: silent in four job folders with no holder line. No fix on record.
- Date not recorded: the one "Held by" line kept no history, and others only found out on writing. Fixed in the longer version, which never ran.
- After removal on 8 Dec: deleting the source did not stop installed copies still switched on. By 31 Dec no account ran any hook.

## Worth keeping

- A one-off note that never blocks, based on a line in `PICKUP.md`.
- For a holder history, try the add-only list that speaks on open and first read (not proven live).
- Take care with the longer version's Stop block. It blocks once for each chat and folder if a job folder the chat wrote or edited in lacks `CANDIDATES.md` or `COMPLETED.md`, whether the folder is held or not.
- Installing it before file placement was planned would send every chat in a job folder back once for missing files.
- Decide how every job folder gets its holder line before using it again.

---

## The full record

**What it was for:**
- Telling a chat that another chat holds the job folder it is working in (number 4049).
- On 5 December 2026 the owner said that the appropriate separation was there, about one working place for every login (number 4049).
- The problem: "Three chats did the same job: check who has it, then split by folder."

**Fires on:** / **Does:**
- First version: PostToolUse on Write and Edit (number 4049).
  - Note only, never blocks.
  - A job folder is the nearest folder above the file that holds `PICKUP.md`.
  - It speaks when a `Held by:` line in the first 15 lines names another chat, or another login with no chat id.
  - Once for each chat and folder.
- Last version: SessionStart, PostToolUse on Write, Edit and Read, and Stop (number 3949).
  - Note when the last line of the `## Holders` list names another holder. With no list, it reads the old `Held by:` line.
  - SessionStart looks from the chat's cwd.
  - Once for each chat and folder, whichever event comes first.
  - On Stop it blocks once for each chat and folder, if a held-or-not job folder the chat wrote or edited in lacks `CANDIDATES.md` or `COMPLETED.md`.
  - It never blocks when `stop_hook_active` is set.

**The words it says:**

First version (number 4049):
```
Job owner: `{folder}` is held by another chat: {holder}. You are {me}.
Work in a subfolder of your own with its own PICKUP.md, or, if this job is now yours, change the `Held by:` line in `{folder}\PICKUP.md`.
This is a note, not a block: your write went through.
```

Last version, note (number 3949):
```
Job owner: `{folder}` is held by another chat: {holder}, {since}. You are {me}.
Work in a subfolder of your own with its own PICKUP.md, or, if this job is now yours, add a line for yourself at the end of the `## Holders` list in `{folder}\PICKUP.md`.
Where outputs go: `PICKUP.md` (state and holders), `CANDIDATES.md` (wins, losses, conventions, preferences, skill ideas; add at the end, never rewrite), `COMPLETED.md` (finished work).
This is a note, not a block{went}.
```
- `{holder}`: `{login}, chat {chat}` or `the {login} login`.
- `{since}`: `since {date}` or `since a date the note does not give`.
- `{went}`: `: your write went through`, `: your edit went through`, or empty.

Last version, Stop (number 3949):
```
Job owner: before you stop, each job folder you wrote in needs its fixed files.
{items}
Make each missing file with these headings, then stop.
```
Each item:
```
In `{folder}`:
- `{name}` is missing. Its headings:
{headings}
```
Headings for `CANDIDATES.md`:
```
# Candidates

### Wins

### Losses

### Conventions

### Preferences

### Skill ideas
(add at the end, never rewrite)
```
Headings for `COMPLETED.md`:
```
# Completed

### YYYY-MM-DD: what was finished
(one heading for each piece of finished work, newest at the end)
```

**Its settings and switch:**
- Switch: `"job-owner": "off"` in `switches.json` beside the script (number 4049, number 3949).
- Store: a temp folder `claude-job-owner`, or `JOB_OWNER_STORE` (number 4049).
- Every failure exits 0 and says nothing (number 4049).
- Login names come from the account folder in the transcript path (number 4049).
- Installer has `--check` and `--remove`, and runs only on the owner's yes.

**How it went:**
- 5 Dec: 71-line note-only hook (number 4049). Installed on all four logins with tests passing.
- 5 Dec: grew to 148 lines (number 4054).
  - Added a holders list, SessionStart, Read, the Stop block and output file rules.
  - Why: the owner asked how other chats learn who holds a job, and where outputs go.
  - Built, not installed.
- 5 Dec: hook sources, tests and installers put into the private setup repository (commit 37ac7c82, PR #25).
- 8 Dec: two account folder names changed in the short version (number 3945; commit 2f04af51, PR #43).
- 8 Dec: the same rename in the long version (number 3949).
- 8 Dec: removed from the hooks folder on the owner's word, with five others (commit a3ed441c, PR #46).
- 11 Dec: freeze and owner-next sources removed (commit 68b3d0c2, PR #48).

**What was measured:**
- New version: passed 60 checks; not tried live.
- Live tests of the first design: the note showed on the first write only. No count given.
- Coverage on the owner's job folders: only this job's `PICKUP.md` had a `Held by` line. Four other job folders had none, so the hook said nothing there.
- Effect on duplicated or redone work: not measured.

**What they ruled:**
- 8 December 2026: the owner said a job owner hook is not necessary if things are set up properly.
- On how folders without a holder line get one (date not given): the owner said this needed more research and scrutiny. They asked how the file is written into, whether it is additive or changes, and whether it is tied to an initial handshake so another chat is aware. Without that handshake, they asked whether another chat could simply know through a line in global.md saying that, when reading certain files, it should look for an accounts line added to them and take it into account, or something of that nature. They also asked whether there are dedicated files that outputs go to, perhaps just for history and pick-ups, because without a rule to always write to a given file, lost lanes build up and work is redone for no reason.
- On getting the live hooks into the private setup repository (date not given), the owner tapped the chat's pick: all at once, after the builds, which was marked as recommended.
- The owner then said to install the first version. Their exact words are not in the packet.

**State at the end:**
- Retired on 8 December on the owner's word. They judged it unnecessary with a proper setup (commit a3ed441c).
- No replacement hook is named.
- The long version was never installed.
- Deleting the source did not stop installed copies. A login that still registered it kept running it.
- On 10 Dec the new login did not run it. On 31 Dec no login ran any hook.

**Worth keeping:**
- Worked: a one-time note that never blocks, keyed on a line in `PICKUP.md`. Live tests showed it on the first write only.
- Worked: after a folder move, resuming by chat id kept the chat's memory, while "continue" started a new chat.
- Went wrong: silent where no holder line existed, which was four job folders.
- Went wrong: the single edited `Held by` line kept no history, and others learned of it only when they wrote there.
- Design answer, unproven live: an append-only holders list, spoken on open and first read (number 3949; 60 checks).
- Risk: installing the long version before file placement was planned would send every chat in a job folder back once for missing files.
- Risk: the live short version read only `Held by:`, so that line had to be kept alongside the new list until the switch.

**Where:**
- First: number 4049.
- Best: number 3949, my judgement as the fullest design with current folder names. It never ran live. The short design that did run is number 4049.
- Last: number 3949.
