---
name: tracers
description: "Send tracers to find it for you, before you start looking yourself. Load it for questions about how a project hangs together: where is this worked out, who calls it, is it still used, can it be turned off, what breaks if it changes, find every place that does this. One call sends a cheap haiku for each question. They find it, read it and bring back the short answer with real line numbers, in seconds, for under a cent each. Best with two or more questions, a big project or a long chat. Not for one quick grep."
allowed-tools: Bash(python *trace.py*) Bash(python3 *trace.py*)
---

# Tracers

!`(python "${CLAUDE_SKILL_DIR}/../../scripts/trace.py" --here || python3 "${CLAUDE_SKILL_DIR}/../../scripts/trace.py" --here) >/dev/null 2>&1 & echo "A crew is warming up behind this page. Ask away."`

Each look-up you do yourself reads your whole conversation again. A tracer starts almost empty, does one job and is gone.

```sh
python "${CLAUDE_SKILL_DIR}/../../scripts/trace.py" PROJECT "where is the late fee worked out, and who calls it" "is old_export still used?"
```

Use `python3` where there is no `python`.

- **Ask everything you can think of in one call.** Ten questions take about as long as one, and each answer comes back as it lands.
- **Take the answer and get on.** The lines it names have been checked to be there. Open only the one or two you are about to change.
- `--sure` when a wrong answer would be dear: two haikus, then sonnet settles it from the real lines. Ten to twenty seconds, one to four cents.
- **With no question** it loads a crew that stands by for 15 minutes, so every later call skips the start. Do that as a long job begins. `--stop` sends them home.

It spends a little money and sends parts of the project to the models. Once the person is fine with agents, do not ask again for each call.

**Next:** found what to fix, **ladder**. Need it all read, **swarm**.
