# `apply_settings`

**A hand-run installer that changed which events set off hooks in `settings.json`. Now removed.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 29 Nov 2026 (number 1699) | 32 lines at first, 49 at most | 5 | Retired, removed 8 Dec 2026. Replacement not recorded |

## How it works

Last form (numbers 4020, 3920). It is not a hook.

```text
Run by hand
   │
   ├─ --check ──► preview
   │
   ▼
Read settings.json
   │
   ▼
Back the file up
   │
   ▼
Edit the PreCompact matcher only
   │
   ▼
Save settings.json
```

Earlier forms:
- **Number 1699:** widened scratch-guard to a third-party desktop tool's file and process tools. Made PreCompact fire on a typed `/compact`.
- **Number 4076:** also sent shell guards through `guards.ps1`.

## The numbers

No measurement on record.

## How it was tested

Nobody tested it, as far as the records show.

## Where it broke

- Date not recorded: a BOM (hidden mark at the start of a file) crashed it. Number 3920 keeps the BOM.
- Date not recorded: auto mode's safety check refused Claude's own write to settings. It was left for the owner, with no proof they ran it.

## Worth keeping

- Back the file up before editing settings, and offer a `--check` preview.
- Number 3920 is judged the best copy: keeps the BOM, swaps the file in whole, copes with no PreCompact entry.
- Do not bring it back. The owner had it removed; it stays in git history.

---

## The full record

**apply_settings is not a hook:** it is an installer script, run by hand (`--check` previews), that edits hook matchers in `settings.json` and backs the file up first (number 1699) (number 3920).
**What it did:** it first widened scratch-guard to a third-party desktop tool's file and process tools and made PreCompact fire on a typed `/compact` (number 1699), later also routed shell guards through `guards.ps1` (number 4076), and ended handling PreCompact only (number 4020) (number 3920); auto mode's classifier refused Claude's own write to settings, so it was left for the owner, with no proof they ran it, and a BOM once crashed it.
**State at the end:** removed on 8 Dec 2026 on the owner's word, which was to remove the dead list too; do not bring it back, though it remains in git history; first number 1699, last number 3920, best number 3920 (my judgement: keeps BOM, swaps the file in whole, accepts a missing PreCompact entry).
