# `alive.py`

**Says whether a long job is still running, and can wait for it to end.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-12-31 | 199 lines at first and at most | 1 | nothing |

## How it works

```text
process number + (output file) + (wait)
  │
  ▼
ask the operating system: is this process live?
  ├─ wait asked ─► keep asking until it ends (every 5 s)
  │
  ▼
output file given? ─► read last line ─► hide likely secrets
  │
  ▼
one-line answer + exit code
  ├─ 0  running (with wait: was running, now ended)
  ├─ 1  not found, or ended
  └─ 2  cannot decide
```

## The numbers

No measurement on record.

## How it was tested

Nobody tested it, as far as the records show.

## Where it broke

No failure on record.

## Worth keeping

Ask the process itself; a log, lock file or pid file is not proof.
Use it for long jobs, and start the wait when the job starts.
Limits: a reused number can fool it, and secret hiding is partial.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-31 | born | 199 | One command: process check, optional wait, last output line with secrets masked. |

### Every version on record: 1

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 2317 | 2026-12-31 | 199 | `git show 291d4f97bf:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/alive.py` |

### What the old guides said about it: 3 lines

Commands here are the old ones, kept to read.

- **procedure:** `python -I -B "${CLAUDE_SKILL_DIR}/scripts/alive.py" PID --output FILE [--wait] [--every SECONDS]`: --output shows last non-blank line; --wait returns when process ends (start as background task with the job); --every default 5, max 86400; use before calling a quiet job dead (alive.md, number 2310)
- **rule:** Exit 0 running (with --wait: has now ended, not that it worked); 1 no such process or ended; 2 cannot decide (bad PID, system would not say, no output line, bad argument); a log line is not proof; read output before stopping a quiet job (alive.md, number 2310)
- **rule:** Never stops, signals or restarts; does not know which job a PID belongs to (numbers are reused, note it at start); no time limit; without /proc (macOS) an uncollected ended process counts as running; hides password/key/token shapes in the last line but can miss some (alive.md, number 2310)
