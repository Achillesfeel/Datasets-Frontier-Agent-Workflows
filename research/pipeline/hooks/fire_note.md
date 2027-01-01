# `fire_note`

**An installer (not a hook) that copied in `bare-agents-note.py` and switched it on.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-12-05 | not recorded | not recorded (first: number 4041, last: number 3939) | retired, removed 2026-12-08 (commit a3ed441c) |

## How it works

```text
install_fire_note.py
        │
        ▼
owner types yes ─► copies bare_agents_note.py
        │          to bare-agents-note.py
        ▼
registers it on four accounts
        ├─ PostToolUse: Skill
        └─ PreToolUse: Bash or PowerShell

extras: --check, --remove, off switch in switches.json
```

What the copied hook does when it runs is not recorded here.

## The numbers

No measurement on record.

## How it was tested

Nobody tested it, as far as the records show.

## Where it broke

No failure on record.

## Worth keeping

To remove it fully, also take its entry out of each account's `settings.json`.
Deleting the source does not stop an installed copy. Whether this was done is not recorded.

---

## The full record

**fire_note is not a hook but an installer** (`install_fire_note.py`) that copies `bare_agents_note.py` to `bare-agents-note.py` and registers it on four logins, PostToolUse `Skill` and PreToolUse `Bash|PowerShell`, only on the owner's typed yes (number 4041); the hook's code, words and note/ask/block behaviour are not in the packet.
It has `--check`, `--remove` and an off switch, `"bare-agents-note": "off"` in `switches.json` (number 4041); first is number 4041 (2026-12-05), last is number 3939 (2026-12-08), which changed only the login list, and no best is named.
Removed 2026-12-08 on the owner's word, who said to remove fire note (commit a3ed441c); deleting the source does not stop an installed copy, so each login's `settings.json` entry must also be taken out.
