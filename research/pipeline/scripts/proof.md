# `proof.py`

**It records a fingerprint of your files before a helper runs, then names what changed.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 31 December 2026 | 380 lines at first, 380 at most | 1 | nothing |

## How it works

```text
take: files and folders you name (git state if asked)
  │
  ▼
fingerprint each file ─► secret-type names listed, not opened
  │
  ▼
save a new list (never writes over an old one)
  │
  ▼  the helper does its work
check: list again, or check a copy with --at
  │
  ├─ changed, gone or new ─► named (--allow marks "allowed")
  └─ result: 0 same │ 1 changed │ 2 refused or can't tell
```

## The numbers

No measurement on record.

## How it was tested

Nobody tested it, as far as the records show.

## Where it broke

No failure on record.

## Worth keeping

- Take a list before a helper runs and check it after, to see whether it left other files alone.
- List the repository folder as well as using `--git`, so commits and repeat edits are caught.
- It does not see inside secret-type files, changed file permissions, or some empty folder changes.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-31 | born | 380 | Only version: take and check hash lists, with git state, allowed places, copies |

### Every version on record: 1

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 2320 | 2026-12-31 | 380 | `git show 291d4f97bf:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/proof.py` |

### What the old guides said about it: 5 lines

Commands here are the old ones, kept to read.

- **procedure:** `python -I -B "${CLAUDE_SKILL_DIR}/scripts/proof.py" take "PROJECT" --out "WORK/before.tsv"` before the worker, `check "WORK/before.tsv" --allow "PROJECT/src/gate.py"` after; WORK unwritable by worker; `--allow` repeatable, shown as `allowed`; reports changed, gone, new; reads only, no model (proof.md, number 2312)
- **procedure:** `take … --git "PROJECT"` records status lines and pack count; also list the folder as a path (status misses commits and second edits); a path including `.git` also flags ordinary Git commands (proof.md, number 2312)
- **procedure:** `check LIST --at FOLDER` compares a list of one folder with another (backup, or outputs before/after a rewrite) (proof.md, number 2312)
- **rule:** Exits: 0 unchanged outside allowed; 1 changed/gone/new; 2 refused or cannot decide (proof.md, number 2312)
- **rule:** Limits: secret-named files (`.env`) not hashed, only listed and counted; links not followed (folder with one, e.g. node_modules/venv, exits 2; list folders beside it); misses modes, dates, empty folders; no attribution or outside places; list unprotected; restores nothing (use apply step to place reviewed files) (proof.md, number 2312)
