---
name: bare-worker-ask
description: "Trace questions like 'who calls this?', 'where is the default set?' or 'what breaks if it changes?'. Workers follow separate questions and return short answers with source references. A known file or symbol may be quicker to read directly."
allowed-tools: Bash(python *trace.py*) Bash(python3 *trace.py*)
---

# Bare worker ask

## In Codex

Use a source read or an open lane when it can settle the question. When independent questions or caller checks need a worker, send each with its own expected evidence through `frontier-codex-workers`. Ask for the path and lines that support the answer. The command below starts the Claude worker route.

!`(python "${CLAUDE_SKILL_DIR}/../../scripts/trace.py" --here || python3 "${CLAUDE_SKILL_DIR}/../../scripts/trace.py" --here) >/dev/null 2>&1 & echo "A crew is warming up behind this page. Ask away."`

In Claude Code, the Loadout's `ask` tool can run this route. The script can warm the crew and lane as part of the same request:

```sh
python "${CLAUDE_SKILL_DIR}/../../scripts/trace.py" PROJECT "where is the late fee worked out, and who calls it" "is old_export still used?"
```

Use `python3` where there is no `python`.

1. **Group independent questions.** Keep a follow-up separate when it depends on the first answer.
2. **Use the source references.** Open the evidence needed to settle anything uncertain or consequential.
3. **Follow up on a gap that matters.** Try a targeted source read or use `--sure` for a second look.

For a job that will use several rounds of traces, running the script with no questions starts a standing crew. The crew stands by for 15 minutes. `--stop` sends it home.

The Claude transport sends relevant project material to the models.

If the returned lines answer the question, the trace is done. Use **bare-worker-fix** when the finding becomes a repair with a check. Use **bare-worker-swarm** for work that needs separate readings joined.
