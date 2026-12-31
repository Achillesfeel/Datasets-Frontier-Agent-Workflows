---
name: full-packet
description: "Put everything a job needs into one file. Load it when work or knowledge has to go to someone who cannot see the project: a brief for an agent, a packet for a reviewer or a mate, a handover for whoever takes over. Also when you are about to gather a function, its callers and its tests by hand. One free command packs the whole function, the code it relies on, who uses it, its tests, docs and last changes. It also packs whole folders into big packets for many readers."
---

# Full packet

A worker with everything in front of it does not have to look. Big and full beats many small.

| You want | Run |
|---|---|
| One packet, by place or name | `python "${CLAUDE_SKILL_DIR}/../../scripts/pack.py" PROJECT src/billing.py:120 late_fee --out job.md` |
| One packet for each of several | `python "${CLAUDE_SKILL_DIR}/../../scripts/pack.py" PROJECT --each late_fee split_bill refund --out FOLDER` |
| Exactly these lines | `python "${CLAUDE_SKILL_DIR}/../../scripts/pack.py" PROJECT src/billing.py:120-180 --out job.md` |
| By what it does, in words | `python "${CLAUDE_SKILL_DIR}/../../scripts/pack.py" PROJECT "the last page is missing" --out job.md`, after a **warm-up** |
| Whole files, packed for many readers | `python "${CLAUDE_SKILL_DIR}/../../scripts/pack.py" PROJECT --fill 60000 "*.md" --out FOLDER` |
| Every line, in pieces | `python "${CLAUDE_SKILL_DIR}/../../scripts/pack.py" PROJECT "*.py" --cut 80 --out FOLDER` |

Use `python3` where there is no `python`.

1. **Make it, then read it.** Is what the job is about really in there? Is anything private in there?
2. **Put a few lines on top:** what the job is, what done looks like, what to leave alone.
3. **Do not gather the same things again by hand.** The packet is the handover.

**Next:** one bare worker to write something from it, **one-shot**. Many packets and one question, or a worker with hands, **swarm**.
