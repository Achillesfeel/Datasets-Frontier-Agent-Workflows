---
name: burst
description: "Load this as soon as a request needs two or more commands, reads, searches or GitHub look-ups, before you run the first one: check the status and the log and run the tests, build then lint then test, find out why a test is flaky, what is open across these repositories. You could run them one at a time, but each call makes the person wait and reads this whole conversation again. Eight commands took 14 seconds one by one and half a second in one call. It runs them side by side, in steps that stop at a failure and carry on from there, or in waves. It is free."
---

# Burst

**If this chat has the loadout's `burst` tool, use that.** It is the same work with less to type. This page is for what the tool leaves out, and for when it is not there.

List every command you already know the job needs, and send them in one go.

| You have | Run |
|---|---|
| Things that do not wait for each other | `python "${CLAUDE_SKILL_DIR}/../../scripts/batch.py" "git diff" "npm test" "npm run lint" --read src/a.py src/b.py` |
| Steps in order | `python "${CLAUDE_SKILL_DIR}/../../scripts/batch.py" --steps "npm ci" "npm test" "npm run build"` |
| A step that failed, now fixed | the same with `--from 2` |
| Waves: all of these, then all of those | `python "${CLAUDE_SKILL_DIR}/../../scripts/batch.py" "build a" "build b" --then "test a" "test b"` |
| Something slow | Nothing extra. After 110 s the call comes back with what is ready and the rest carries on. Run the `--more` line it gives you for the rest. `--stop` ends it |
| GitHub reads | `python "${CLAUDE_SKILL_DIR}/../../scripts/gh.py" repos/O/R/pulls/1 repos/O/R/commits/main --jq .title`, with `--all` for every page |
| A whole project from GitHub, with big files or a poor line | `python "${CLAUDE_SKILL_DIR}/../../scripts/wave.py" O/R@BRANCH --to FOLDER`. Work can start once wave 1 is in. A small one on a good line: plain `git clone` is quicker |
| Every open pull request, its checks, can it merge | `python "${CLAUDE_SKILL_DIR}/../../scripts/gh.py" --prs O/R OTHER_OWNER` |

Use `python3` where there is no `python`.

- **Do not look around first.** If you know the commands, run them. If you do not know them, look once: every read and search in the same message.
- **Wait only for what you have to judge.** A step that depends on reading a result comes after you have read it.
- **Hard to undo goes alone,** so you read the result before the next thing depends on it. `batch.py` refuses deletes, pushes, merges and publishing. Run those by themselves.
- **On Windows, forward slashes.** Git Bash eats half of every backslash. Put a command that needs one in a file: `--file commands.txt`.
- **Any agent you brief gets this rule in its prompt.** It took a haiku reader from 9 round trips to 2.
