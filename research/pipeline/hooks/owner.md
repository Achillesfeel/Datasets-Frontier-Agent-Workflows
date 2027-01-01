# owner
**owner: not a hook but an installer** (`install_owner.py`) for the `job-owner.py` hook: it wired `PostToolUse` Write|Edit (number 4048), then `SessionStart`, `PostToolUse` Write|Edit|Read and `Stop` (number 4053), with `--check`, `--remove` and a `"job-owner": "off"` switch; the hook's own source and words are not in this packet.
**Fate:** live on all four logins, then removed on 8 Dec (commit a3ed441c, pull request 46) on the owner's word that job owner was not necessary if things were set up properly; the `owner-next` and `freeze` sources were removed on 11 Dec (commit 68b3d0c2).
**Where:** first number 4048; best and last number 3948 (number 4053's three-event form with the renamed login folders).
