# `do.py`

**You give it one question or job, and it gives back a checked answer or a tested code change.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 31 Dec 2026 | 363 lines at first, 368 at most | 4 | `loop.py` does its job (with `--root`, plus `--check` for fixes) |

## How it works

```text
question or job + project
  ▼
search: find and pack the code
  ▼
readers with no tools ◄─┐ 2 rounds by default
  ├─ ask for more code ─┘
  └─ quoted lines checked against real files
  ▼
one strong writer ► ANSWER.md (line numbers checked)
  ▼ only with --fix
agent changes a copy ► runs --check ► strong model judges
  ▼
CHANGE.patch (your project is not touched)
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Money and answer, by reading rounds (conditions not recorded) | 3 rounds | 2 rounds: same answer, about half the money |

## How it was tested

**1. Two reading rounds or three, 31 Dec 2026**
- **Tested on:** not recorded
- **Against:** the same tool with 3 rounds
- **Run by:** not recorded
- **Judged by:** the answer and the money spent. How answers were compared is not recorded
- **Result:** same answer at about half the money. Conditions not recorded
- **Falls short:** no count of runs or dollar amounts. It does not compare the tool with working without it
- **Verdict:** thin
- **Source:** step record "better", 31 Dec 2026; best-result note at 11:32

## Where it broke

- 31 Dec 2026: shortened file paths did not always resolve. Fixed for file names that are unique, and the writer was told to cite file names.
- 31 Dec 2026: trailing newlines counted as an extra line when checking citations. Fixed.

## Worth keeping

Use 2 reading rounds: one record shows the same answer as 3, for about half the money.
For this job today, reach for `loop.py`.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-31 | born | 363 | Search, parallel tool-less readers, one strong writer; optional fix, check and judge. |
| 2026-12-31 | better | 368 | Shortened paths resolve when the file name is unique; writer told to cite filenames. |
| 2026-12-31 | better | 368 | Default reading rounds cut from 3 to 2: same answer, about half the money. |
| 2026-12-31 | same | 368 | Trailing newlines no longer count as an extra line when checking citations. |

### Every version on record: 4

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 2259 | 2026-12-31 | 368 | `git show ba8a3dd2bc:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/do.py` |
| 2279 | 2026-12-31 | 368 | `git show 875a203bf7:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/do.py` |
| 2285 | 2026-12-31 | 368 | `git show 14fd811a79:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/do.py` |
| 2302 | 2026-12-31 | 363 | `git show 039a119126:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/do.py` |
