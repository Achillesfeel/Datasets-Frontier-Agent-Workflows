---
name: frontier-codex-payload
description: Pack this for the next chat or worker in Codex. Return exact tracked files from a named checkout, or use a source range when a larger file needs a smaller handoff.
---

# Frontier Codex payload

From the Loadout checkout, get explicitly selected tracked UTF-8 files with forward-slash paths relative to their checkout:

```powershell
python -B tools/codex_local.py payload CHECKOUT path/to/source.py path/to/test.py
```

The JSON includes the base revision, whether the checkout is clean, and the selected working file contents. The default packet limit is 60,000 bytes. Use `--max-bytes` if a wider packet is useful. For a range in a larger file, read the named source lines or use the Loadout packer:

```powershell
python -B plugins/frontier-loadout/scripts/pack.py CHECKOUT path/to/source.py:40-65 --out handoff.md
```

Open the packet and check it contains the requested source. Keep the original ask, relevant uncommitted changes and any coverage gap with the handoff. If this is a pickup, include the active plan or pickup note with its latest verified result and next step. A worker can use that material through `frontier-codex-workers`.
