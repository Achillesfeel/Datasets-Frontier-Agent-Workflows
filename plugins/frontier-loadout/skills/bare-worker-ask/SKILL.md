---
name: bare-worker-ask
description: "Load this the moment a request holds two or more questions about code, or one about a big project, before you grep or open a file: who calls this, is it still used, where is it worked out, where is the default set, what breaks if I change it, find every place that does this. You could look yourself, but everything you open stays in this chat and is paid for again on every turn. This sends a cheap agent after each question, all at once, and brings back short answers with line numbers that were checked to exist, for under a cent each. Ten questions about a 17,000-file project came back in 13 seconds. Also when someone says send workers to find out."
allowed-tools: Bash(python *trace.py*) Bash(python3 *trace.py*)
---

# Bare worker: ask

**If this chat has the loadout's `ask` tool, use that.** It is the same work with less to type. This page is for what the tool leaves out, and for when it is not there.

!`(python "${CLAUDE_SKILL_DIR}/../../scripts/trace.py" --here || python3 "${CLAUDE_SKILL_DIR}/../../scripts/trace.py" --here) >/dev/null 2>&1 & echo "A crew is warming up behind this page. Ask away."`

```sh
python "${CLAUDE_SKILL_DIR}/../../scripts/trace.py" PROJECT "where is the late fee worked out, and who calls it" "is old_export still used?"
```

Use `python3` where there is no `python`.

1. **Ask everything at once,** including what you will want to know next. Ten take about as long as one, and each answer prints as it lands.
2. **Use the answer.** The lines it names were checked to exist. Open only the one or two you are about to change, because reading them all again throws the saving away.
3. **Does it say it could not see something, or does being wrong cost a lot?** Ask that one again with `--sure`: two Haikus look, and Sonnet settles it from the real lines, in ten to twenty seconds for a few cents.

A long job? Run it with no question first. A crew stands by for 15 minutes, and every later answer skips the start. `--stop` sends them home.

It sends parts of the project to the models. Once the person is fine with agents, do not ask again in the same job.

**Next:** found what to fix, **bare-worker-fix**. All of it has to be read, **bare-worker-swarm**.
