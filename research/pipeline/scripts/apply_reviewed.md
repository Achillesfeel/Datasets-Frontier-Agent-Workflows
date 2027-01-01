# `apply_reviewed.py`

**Copies reviewed files over the live ones, only if their fingerprints (hashes) match.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-12-31 | 641 lines at first, 643 at most | 2 | nothing (no home today) |

## How it works

```text
reviewed files + live folders
+ optional manifest of expected hashes
  (without one, plan pins the hashes
   of what is on disk at planning time)
  │
  ▼
plan ──► writes the plan file, then checks it
  │
  ▼
check every file: safe name, right hash, git state if asked
  ├─ any check fails ──► stop, no live file written
  ▼
apply (reads only, unless you add --write)
  │
  ▼
back up ─► write beside ─► check hash ─► swap in ─► read back
  │
  ▼
receipt (a record of the result)
```

## The numbers

No measurement on record.

## How it was tested

Nobody tested it, as far as the records show.

## Where it broke

No failure on record.

## Worth keeping

Reach for it when live files must match exactly what was reviewed.
The key parts by design are the hash check and the backup before writing. Their benefit has not been measured on record.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-31 | born | 641 | plan, check and apply: reviewed files into one or more live folders. |
| 2026-12-31 | bloat | 643 | Also refuses links leading to never-open files. No speed or output gain. |

### Every version on record: 2

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 2257 | 2026-12-31 | 643 | `git show ba8a3dd2bc:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/apply_reviewed.py` |
| 2318 | 2026-12-31 | 641 | `git show 291d4f97bf:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/apply_reviewed.py` |

### What the old guides said about it: 6 lines

Commands here are the old ones, kept to read.

- **procedure:** Candidates in own folder with same relative paths; `apply_reviewed.py plan --candidate WORK/candidate --target LIVE --head COMMIT --out WORK/PLAN.json` (python -I -B), review pinned files, `check PLAN.json`, `apply PLAN.json` (dry run), `apply PLAN.json --write --by "NAME" --model sonnet`; omit --head outside Git; --file picks files; repeat --target; don't remake plan after review (apply-reviewed.md, number 2311)
- **procedure:** `plan MANIFEST.md --candidate ...` using reviewer's table `\| file \| candidate sha256 \| live sha256 \|` (live "absent" for new); bad hash, two hashes in a cell or missing candidate stays in plan and stops it (apply-reviewed.md, number 2311)
- **rule:** Replaces only when every sha256 matches, no write without --write; calls no model; keep plan and receipt outside live folder and get write approval; --by and --model required to write (--model none for person-made; APPLY_OPERATOR, APPLY_MODEL can hold them) (apply-reviewed.md, number 2311)
- **rule:** One failed check stops all: wrong hash; path escaping folder, via outward link or in .git; secret-like name (.env, id_rsa); with --head moved head, anything staged, listed file untracked, deleted uncommitted or otherwise modified; leftover receipt, backup folder or .apply-tmp (apply-reviewed.md, number 2311)
- **rule:** Each live file backed up, replaced in one step, read back; receipt records who, model, before/after hashes; exit 0 clean/nothing/all verified, 1 stopped with nothing written, 2 bad usage or no plan, 3 write began but a file failed or receipt unsaved (apply-reviewed.md, number 2311)
- **rule:** Does not judge files, delete, commit, push, undo or roll back after exit 3 (restore from backup folder beside receipt); hard links keep old content; with --head runs git status, which runs repo clean filters (e.g. LFS); keeps mode, owner only if settable, loses xattrs and ACLs; without --head ignores Git state; use proof.md hash list to show a worker touched nothing else (apply-reviewed.md, number 2311)
