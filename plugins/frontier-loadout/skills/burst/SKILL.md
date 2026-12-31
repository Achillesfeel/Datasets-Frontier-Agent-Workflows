---
name: burst
description: "Do it in one call. This works in every job, loaded or not: when you already know two or more commands, reads, searches or look-ups, send them all together in one call. Eight commands in one call took half a second, and one by one they took fourteen. Load it for the script behind it when you have jobs in waves, long lists of steps that stop at a failure and go on from there, slow jobs side by side, or GitHub reads across several repositories or pull requests."
---

# Burst

Nearly all the time goes in the wait between calls, and each call reads the whole conversation again. So put everything you already know into one.

| You have | Run |
|---|---|
| Things that do not wait for each other | `python "${CLAUDE_SKILL_DIR}/../../scripts/batch.py" "git diff" "npm test" "npm run lint" --read src/a.py src/b.py` |
| Steps in order | `python "${CLAUDE_SKILL_DIR}/../../scripts/batch.py" --steps "npm ci" "npm test" "npm run build"` |
| A step that failed, now fixed | the same with `--from 2` |
| Waves: all of these, then all of those | `python "${CLAUDE_SKILL_DIR}/../../scripts/batch.py" "build a" "build b" --then "test a" "test b"` |
| Something slow | `--deadline 1800`, in the background. The normal clock is 110 s, just inside a tool call |
| GitHub reads | `python "${CLAUDE_SKILL_DIR}/../../scripts/gh.py" repos/O/R/pulls/1 repos/O/R/commits/main --jq .title`, with `--all` for every page |
| Every open pull request, its checks, can it merge | `python "${CLAUDE_SKILL_DIR}/../../scripts/gh.py" --prs O/R OTHER_OWNER` |

Use `python3` where there is no `python`.

- **Do not look around first.** If you know the commands, run them. If you do not know them, look once: every read and search in the same message.
- **Wait only for what you have to judge.** A step that depends on reading a result comes after you have read it.
- **Hard to undo goes alone,** so you read the result before the next thing depends on it. `batch.py` refuses deletes, pushes, merges and publishing. Run those by themselves.
- **On Windows, forward slashes.** Git Bash eats half of every backslash. Put a command that needs one in a file: `--file commands.txt`.
- **Any agent you brief gets this rule in its prompt.** It took a haiku reader from 9 round trips to 2.
