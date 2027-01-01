---
name: payload
description: "Load this whenever work or knowledge has to leave this chat: brief another agent, hand over to whoever is next, send a mate or a reviewer something they cannot open the project for, write a prompt for a new chat, or gather a function with its callers and tests. Do it before you start copying code by hand, because by hand the callers, the tests and the last changes get left out. One free command puts the whole function, what it relies on, who uses it, its tests, docs and history into one file. It packs whole folders for many readers too."
---

# Payload

| You want | Run |
|---|---|
| Everything about a place | `python "${CLAUDE_SKILL_DIR}/../../scripts/pack.py" PROJECT src/billing.py:120 late_fee --out job.md` |
| One packet for each of several | `python "${CLAUDE_SKILL_DIR}/../../scripts/pack.py" PROJECT --each late_fee split_bill refund --out FOLDER` |
| By what it does, in words | `python "${CLAUDE_SKILL_DIR}/../../scripts/pack.py" PROJECT "the last page is missing" --out job.md`, after **preload** |
| Exactly these lines | `python "${CLAUDE_SKILL_DIR}/../../scripts/pack.py" PROJECT src/billing.py:120-180 --out job.md` |
| Whole files, for many readers | `python "${CLAUDE_SKILL_DIR}/../../scripts/pack.py" PROJECT --fill 60000 "*.md" --out FOLDER` |
| Every line, in pieces | `python "${CLAUDE_SKILL_DIR}/../../scripts/pack.py" PROJECT "*.py" --cut 80 --out FOLDER` |

Use `python3` where there is no `python`.

1. **Pack it, then read it once.** Is the thing the job is about in there? Is anything private?
2. **Write the top yourself,** in a few lines: what the job is, what done looks like, what to leave alone. The packet has the code. Only you know the aim.
3. **Hand it over as it is.** Whoever gets it starts work and does not go looking.

**Next:** something written from it, **bare-worker**. One question to many packets, **bare-worker-swarm**.
