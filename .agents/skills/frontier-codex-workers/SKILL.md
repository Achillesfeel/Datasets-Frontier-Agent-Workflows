---
name: frontier-codex-workers
description: Give a Codex worker one job with its original request, relevant material and a named return. Reconcile separate work and check the returned result against the assigned checkout.
---

# Frontier Codex workers

Send the original request, relevant packet, assigned checkout or files, and what to bring back. Use the Codex subagent or local CLI for a Codex job. The Loadout scripts `send.py`, `trace.py`, `loop.py`, `build.py` and `doers.py` use Claude Code.

Give independent writers separate files or checkouts. For a dependent step, pass along the result it actually needs. On return, review the files or source lines, including new files, and rerun the relevant check against the assigned checkout. Record a blocked or partial result with the material it covered so another worker can pick it up.

For a resumed job, name the active plan or pickup note, the expected revision and the last verified result in the brief. Use `frontier-codex-preload` to check the assigned checkout and `frontier-codex-evidence` to verify a claim before carrying it forward.

For a read-only job assigned to the local CLI, put the request and evidence in `$brief`, set `$checkout` to the assigned root and choose a fresh writable `$receipt` path:

```powershell
if (Test-Path -LiteralPath $receipt) { throw 'Choose an unused receipt path.' }
Get-Content -LiteralPath $brief -Raw |
    codex exec --ephemeral --cd $checkout --sandbox read-only --json - |
    Out-File -LiteralPath $receipt -Encoding utf8 -NoClobber
if ($LASTEXITCODE -ne 0) { throw "Codex worker exited with code $LASTEXITCODE. Read the partial receipt." }
```

Confirm the command completed and the receipt contains the requested return. A completed turn can still leave a missing citation, failed check or unfinished deliverable.
