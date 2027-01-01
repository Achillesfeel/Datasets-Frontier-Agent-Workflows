---
name: payload
description: "Pack this for the next chat, a worker, or someone who cannot open the project. Put named source, exact lines, related code, callers and tests in a packet that can travel with the original request. Use the scope the recipient needs."
---

# Payload

## In Codex

For exact tracked files, run `python -B tools/codex_local.py payload PROJECT FILE ...` from the Loadout checkout. The packet includes the revision and dirty state. For a range from a larger file, or a handoff that needs related code, use `python -B plugins/frontier-loadout/scripts/pack.py PROJECT src/billing.py:120-180 --out job.md`. The exact path works without a warm lane. Check the packet for the requested source before sharing it.

| You want | Run |
|---|---|
| Everything about a place | `python "${CLAUDE_SKILL_DIR}/../../scripts/pack.py" PROJECT src/billing.py:120 late_fee --out job.md` |
| One packet for each of several | `python "${CLAUDE_SKILL_DIR}/../../scripts/pack.py" PROJECT --each late_fee split_bill refund --out FOLDER` |
| By what it does, in words | Once a lane is open, run `python "${CLAUDE_SKILL_DIR}/../../scripts/pack.py" PROJECT "the last page is missing" --out job.md` |
| Exactly these lines | `python "${CLAUDE_SKILL_DIR}/../../scripts/pack.py" PROJECT src/billing.py:120-180 --out job.md` |
| Whole files, for many readers | `python "${CLAUDE_SKILL_DIR}/../../scripts/pack.py" PROJECT --fill 60000 "*.md" --out FOLDER` |
| Every line, in pieces | `python "${CLAUDE_SKILL_DIR}/../../scripts/pack.py" PROJECT "*.py" --cut 80 --out FOLDER` |

Use `python3` where there is no `python`.

1. **Check the packet.** Include the evidence the job depends on and check what will be shared.
2. **Keep the original request and scope with the packet.** Include what should come back and the relevant working-tree changes when they affect the result.
3. **Pass along the request and packet.** If a necessary file is missing, add it or make the gap visible.

The packet can be the finished handoff. If the job also calls for an answer or draft, send the checked packet with **bare-worker**.
