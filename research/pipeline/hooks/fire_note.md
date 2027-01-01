# fire_note
**fire_note is not a hook but an installer** (`install_fire_note.py`) that copies `bare_agents_note.py` to `bare-agents-note.py` and registers it on four logins, PostToolUse `Skill` and PreToolUse `Bash|PowerShell`, only on the owner's typed yes (number 4041); the hook's code, words and note/ask/block behaviour are not in the packet.
It has `--check`, `--remove` and an off switch, `"bare-agents-note": "off"` in `switches.json` (number 4041); first is number 4041 (2026-12-05), last is number 3939 (2026-12-08), which changed only the login list, and no best is named.
Removed 2026-12-08 on the owner's word, who said to remove fire note (commit a3ed441c); deleting the source does not stop an installed copy, so each login's `settings.json` entry must also be taken out.
