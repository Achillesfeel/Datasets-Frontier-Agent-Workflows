# `speed_setup`

**An installer (`speed-setup.sh`), not a hook: it added OCR/PDF tools and GNU parallel in cloud sessions.**

| Born | Size | Versions | Now |
|---|---|---|---|
| not recorded | first size not recorded; one later description says a 7-line wrapper | not recorded | retired: removed 2026-11-27; replacement not recorded |

## How it works

```text
cloud session starts
        │
        ▼
session-start.sh ─► runs speed-setup.sh in the background
                            │
                            ▼
              installs OCR/PDF tools + GNU parallel
```

This drawing shows one stage (number 1943, commit 60ccdc07). Other accounts say:
- it was run by hand, not at startup (number 1941)
- it was a 7-line wrapper for `setup_env.sh` (number 1939)

The commits suggest the numbers run in the opposite order to the history. This is an inference, not a recorded fact (commits 60ccdc07, 9d39ecc0, 0edf9e41).

## The numbers

No measurement on record.

## How it was tested

Nobody tested it, as far as the records show.

The aim was "to run at full parallel speed". Nobody measured whether it did, as far as the records show.

## Where it broke

No failure on record.

It was removed with the `.claude` folder, "ahead of the rebuild" (commit f808e599). No ruling from the owner on this script is recorded.

## Worth keeping

Not proven either way. The idea to check at rebuild: install the OCR/PDF tools and GNU parallel in the background, for cloud jobs that need them.

---

## The full record

**speed_setup is not a hook but an installer** (`speed-setup.sh`): in cloud sessions it installed OCR/PDF tools and GNU parallel "to run at full parallel speed", run in the background by `session-start.sh` (number 1943) (commit 60ccdc07).
It was later described as a manual installer no longer run at startup (number 1941), or a 7-line wrapper for `setup_env.sh` (number 1939); the commits suggest the numbers run opposite to the history (my inference) (commits 60ccdc07, 9d39ecc0, 0edf9e41).
It was removed on 2026-11-27 with the `.claude` folder, "ahead of the rebuild" (commit f808e599); the packet gives no measurements for this script and no ruling from the owner.
