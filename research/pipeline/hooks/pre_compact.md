# `pre_compact`

**It saved a copy of the chat record before the chat was squashed into a summary.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 29 Nov 2026 | not recorded | count not recorded | Retired 8 Dec 2026. The milestone hook replaced it |

## How it works

This is the last version on record.

```text
Chat is about to be squashed
        │
        ▼
Switched off? ── yes ─► log it and stop
        │ no
        ▼
Remote, bad input, no record or no home? ── yes ─► stop
        │ no
        ▼
Copy the chat record to a backup folder
        ├─► keep all copies (or newest N, if set)
        └─► add one line to SCRATCH.md
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Switch cases X10, X16, X29, X33, for a change covering both the session-start hook and this hook's note | Failed on the old hook, and failed again when the change was undone | 50 of 50 passed on the new hook |

Whether it helped keep context was not measured.

## How it was tested

**1. Switch cases, about 3 Dec 2026**
- **Tested on:** cases X10, X16, X29 and X33
- **Against:** the old hook, and the new change undone
- **Run by:** not recorded
- **Judged by:** pass or fail
- **Result:** old failed, new passed 50 of 50, undone failed
- **Falls short:** covers two hooks together. It does not show that saved copies helped anyone
- **Verdict:** only shows that it runs as changed
- **Source:** commit 08cee699

## Where it broke

- Date not recorded: it only ran on automatic squashes, so typed `/compact` was skipped. Fix not recorded.
- Date not recorded: a test run without a pretend home folder let it write to the real code folder. Fix not recorded.
- 29 Nov: copies keep the chat record's own time, which is wrong for picking the oldest. Fixed by sorting on file name.
- Date not recorded: deleting the source did not remove installed copies (noted on pull request 46). A 16 Dec search of the owner's setups found none.
- 3 Dec: the SCRATCH.md line was removed, but later copies have it again. Why is not recorded.
- Early report, date not recorded: 37 confirmed failures across this and scratch-guard together. The share for this hook is not recorded.

## Worth keeping

- Put the time in each file name and sort by name, so the right old copies are trimmed.
- Give each hook its own off switch.
- To catch every squash, register both automatic and typed `/compact`.

---

## The full record

**What it was for:** To copy the transcript before a compact, "so the pick-up point survives the summary" (file header, not the owner's words) (number 1604).
Related owner want, not said to be about this script: to design a proper smart approach to context-saving hooks that save all the text data to a file before a compaction.

**Fires on:** PreCompact. No tools. A lesson says the matcher was `auto`, so a typed `/compact` was skipped.
**Does:** It gives no note, ask or block. It always exits 0 (number 1407).
It copies the transcript to the `_compact-backups` folder (number 1604).
It skips remote sessions, unreadable input and a missing transcript (number 1604). From 1610 it also skips when there is no home folder (number 1610).

**The words it says:** Nothing to the chat.
It appends one line to `SCRATCH.md`, the same in first (number 1604) and last (number 1407):
`- Compacted $(Get-Date -Format 'yyyy-MM-dd HH:mm') ($($j.trigger)); transcript copy: $dest`
Number 4088 wrote no line.

**Its settings and switch:**
`"pre-compact": "off"` in `switches.json` beside the file exits quietly and logs it (number 1444, ADR-0018).
`PRE_COMPACT_KEEP`: a whole number above 0 keeps that many newest copies. Anything else keeps all (number 1407).

**How it went:**
29 Nov: first version, newest 3 copies kept, not yet installed (number 1604) (commit 8025dcc7).
29 Nov: added the home-folder check and milliseconds in file names. Trimming now sorts by name, because a copy keeps the transcript's modified time (number 1610).
2 Dec: made switchable, one switch per hook (number 1444) (commit e05fc7de).
3 Dec: stopped writing into SCRATCH.md, "the backup folder itself is the record" (number 4088). This went with ADR-0028, which stopped session-start printing the assistant's notes back after compaction (commit 08cee699).
4 Dec: switch reader moved to `switch.ps1` (commit d3d4bb50). This copy has the SCRATCH.md line again; the packet does not say why (number 1435).
4 Dec: a setup table in a private repository marks session start, pre-compact and stop "yes" on four columns.
5 Dec: weakened trimming: every copy kept unless `PRE_COMPACT_KEEP` is set, ask A0041 (number 1407) (commit 220d725d).
8 Dec: removed from the hooks setup folder with five others (commit a3ed441c), pull request 46 (commit b9646b15).
10 Dec: the new login did not run it.

**What was measured:**
The hook's effect on keeping context: not measured.
Switch cases X10, X16, X29, X33: red on the old hook, 50/50 on the new, red on revert. This was the ADR-0028 change, covering session-start and the pre-compact note (commit 08cee699).
An early report counted 37 confirmed failures across scratch-guard and pre-compact together; no split given.

**What the owner ruled:**
8 Dec 2026: the owner said to remove pre-compact, an old skill script replaced by milestone.
Undated, on the parked context save: the owner said they did not really care about that skill that was built; it could be completed and dropped in place, to be reviewed alongside the ceremonial items.

**State at the end:** Retired on 8 Dec, replaced by the milestone hook on the owner's word (commit a3ed441c).
A login that still registers it keeps running its installed copy.
A 16 Dec search found none on the owner's 3 logins. On 31 Dec no login ran any hooks.

**Worth keeping:**
Worked: sorting by timestamped name, since modified time comes from the transcript (number 1610).
Worked: a per-hook off switch (number 1444).
Went wrong: a matcher of `auto` missed typed `/compact`. Register both.
Went wrong: a test run without its throwaway home let pre-compact write to the real code folder.
Went wrong: deleting the source did not remove installed copies (on #46).
Watch: the SCRATCH.md line was removed on 3 Dec (number 4088), but is present in the later copies (number 1435, number 1407).

**Where:** first number 1604; best number 1407 (my judgement: keeps every copy and has the switch, but still writes the SCRATCH.md line); last number 1407.
