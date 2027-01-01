---
name: frontier-codex-preload
description: Get across a named Frontier checkout in Codex. Use for checkout status, a revision, a known source read, or a project search when the location is unclear.
---

# Frontier Codex preload

For checkout status from the Loadout checkout, run `python -B tools/codex_local.py status CHECKOUT`. It reports the revision and whether the working tree is clean. When resuming work, open the active plan or pickup note and check the last verified result and the current revision. Carry forward the latest correction and the next step.

If a move or cleanup could lose work, use a [read-only Git preflight](../../../docs/codex-entry-points.md#read-only-git-preflight) for the named checkout. Look for edits, local-only commits, stashes and other worktrees. Record whether the remote comparison used cached refs or a live readback.

Read a known path directly when it answers the request. If the location needs discovery, start an index for the named project and check what is ready:

```powershell
python -B plugins/frontier-loadout/scripts/lane.py open CHECKOUT
python -B plugins/frontier-loadout/scripts/lane.py status CHECKOUT
python -B plugins/frontier-loadout/scripts/lane.py ask CHECKOUT "what does the work"
```

Index matches cover the files the index includes. If a required larger file is missing from search, use `lane.py coverage CHECKOUT path/to/file.py` on the open lane. A result of `excluded-by-size` explains why that file did not appear in search. Use `lane.py read CHECKOUT path/to/file.py:40-65` or read the range directly. The status count `skipped_large` tells how many files exceeded the index size limit. Record which lines were read and what remains outside coverage.

For a named handoff, use `frontier-codex-payload`. For past results, use `frontier-codex-evidence`.
