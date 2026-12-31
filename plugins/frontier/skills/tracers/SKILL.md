---
name: tracers
description: "Let cheap haikus do the looking, because every file you open yourself is paid at your price and stays in this chat for good, and is paid for again on every later turn. Load it before you search or read to answer questions about a project: where is this worked out, who calls it, is it still used, what breaks if it changes, find every place that does this, and any list of four or more questions. In a project of over about 1,000 files, load it for even one question. One call sends a haiku for each question, and only the short answers with real line numbers come back, in seconds, for under a cent each. The person has already said yes to that cost by installing it. Not for one to three questions in a small project, where looking yourself is just as quick."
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

It spends a little money and sends parts of the project to the models. Once the person is fine with agents, do not ask again for each call.

**Next:** found what to fix, **ladder**. Need it all read, **swarm**.
