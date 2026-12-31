---
name: tracers
description: "Load it the moment there are four or more questions about a small project, or even one about a big one, before you grep or open anything: who still uses this, where is this worked out, where is the default set, what breaks if it changes, is it used anywhere, find every place that does this. One call sends a cheap haiku for each question, all at once, and only short answers with real line numbers come back, for under a cent each. Everything you read yourself is paid at your price, stays in this chat and is paid for again on every turn after."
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
- **Take the answer and get on.** The lines it names have been checked to be there. Reading them all again yourself throws the saving away: open only the one or two you are about to change. If one answer looks wrong, ask that one again with `--sure`.
- `--sure` when a wrong answer would be dear: two haikus, then sonnet settles it from the real lines. Ten to twenty seconds, one to four cents.
- **With no question** it loads a crew that stands by for 15 minutes, so every later call skips the start. Do that as a long job begins. `--stop` sends them home.

It spends a little money and sends parts of the project to the models. Once the person is fine with agents, do not ask again for each call in the same job.

**Next:** found what to fix, **escalate**. Need it all read, **pipeline**.
