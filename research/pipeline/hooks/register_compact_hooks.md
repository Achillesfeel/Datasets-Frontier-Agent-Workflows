# register_compact_hooks
**register-compact-hooks.py is not a hook but a helper** that registers the compaction hook `compact-reorient.ps1` (SessionStart, matcher "compact", 30 s timeout) in `settings.json` files, backing each one up first; `--check` writes nothing (number 4098).
It was added on 3 Dec 2026 (commit 6f441e87), and its registration tests passed 13 of 13; it is the first, best and last version (number 4098).
It was removed as dead on the owner's word to remove the dead list too (8 Dec 2026), with the compaction hook, which was installed on no login; it remains in git history (commit 68b3d0c2, 11 Dec).
