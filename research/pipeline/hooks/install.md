# `install`

**Puts a named hook on every login, or takes it off.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-11-20 | 67 lines at first, 156 at most | 11 | `install.py` does this job |

## How it works

```text
Owner types yes
      │
      ▼
install.py NAME [--check | --remove]
      │
      ├─ NAME only ──► put the hook on every login
      ├─ --check ────► check it
      └─ --remove ───► take it off
      │
Before changing a settings file:
keep one copy as <file>.last
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Installer code (size only, not a test of how well it works) | 13 near-copies, 1,273 lines in total | 1 shared installer, 147 lines in the latest version |

## How it was tested

Nobody tested it, as far as the records show.

## Where it broke

No failure on record.

## Worth keeping

One shared installer in place of many near-copies. Reach for it to add, check or remove a named hook.

---

## The full record

**install: not a hook but an installer**; it began by adding the another plugin hook and plugin entries to three accounts (number 1909), and became the one installer that puts any named hook on every login or takes it off (number 4578).
It replaced 13 near-copies totalling 1,273 lines (commit f9371123); run `install.py NAME [--check | --remove]` on the owner's typed yes, and it keeps one `<file>.last` copy before changing a settings file (number 4527).
First is number 1909, last is number 4527 (its another plugin form left the repo tree with studio 1.0.0, commit 8800aae7; the shared form is a later file, install.py).
