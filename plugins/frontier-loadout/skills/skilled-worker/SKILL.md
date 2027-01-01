---
name: skilled-worker
description: "Give a worker tools and a folder for 'try this three ways', 'run it and see' or 'use this method on the job'. Supply a skill when the work benefits from it. A packet-based bare worker suits a standalone answer or draft."
---

# Skilled worker

Give the worker one job and a folder it can work in. Use the agreed checkout or a separate copy. Choose the tools the job needs. Give it a skill with `--skill FOLDER` when the work depends on that method. Tools are part of this route even when no skill is supplied.

## In Codex

Use `frontier-codex-workers` when the job calls for Codex. Send the original request, named folder, expected return and the skill when it matters. Check that the worker can use the tools the job requires. The Loadout command below starts a Claude Code worker.

## Using Loadout

```sh
python "${CLAUDE_SKILL_DIR}/../../scripts/doers.py" @task.md --folders WORK_FOLDER
```

Add `--packet PACKET.md` when you already have the relevant files and evidence. Use `--copies PROJECT 2 --out WORK` when the job needs two separate copies. Open each returned `REPORT.md` and the actual changed files, then run the relevant check in that folder.

The earlier Loadout trial found no benefit from adding a skill to plain repairs. Supply one when the job needs its method, such as a structured investigation.
