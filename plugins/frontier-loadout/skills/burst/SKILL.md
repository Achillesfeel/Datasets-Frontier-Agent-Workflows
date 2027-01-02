---
name: burst
description: "Run a batch of known commands, file reads or GitHub lookups and get the results together. Fits 'run these checks together', 'status and last commits' or 'show the open PRs'. Use steps when one result determines the next command."
---

# Burst

## In Codex

Run independent local reads and checks together using the available Codex tools. From the Loadout checkout, `python -B plugins/frontier-loadout/scripts/batch.py "git status -sb" "git log -5 --oneline" --cwd PROJECT` gives a single combined return. A step that needs a previous result waits for that result. Use the available GitHub connector or `gh.py` for a batch of GitHub reads.

In Claude Code, the Loadout's `burst` tool can run a batch directly. The script has options for waiting, output files and sequential steps.

Group the commands and reads you already know belong together. If the next step depends on a result, leave it until that result is in.

| You have | Run |
|---|---|
| Things that do not wait for each other | `python "${CLAUDE_SKILL_DIR}/../../scripts/batch.py" "git diff" "npm test" "npm run lint" --read src/a.py src/b.py` |
| Steps in order | `python "${CLAUDE_SKILL_DIR}/../../scripts/batch.py" --steps "npm ci" "npm test" "npm run build"` |
| A step that failed, now fixed | the same with `--from 2` |
| Waves: all of these, then all of those | `python "${CLAUDE_SKILL_DIR}/../../scripts/batch.py" "build a" "build b" --then "test a" "test b"` |
| Something slow | Nothing extra. After 110 s the call comes back with what is ready and the rest carries on. Run the `--more` line it gives you for the rest. `--stop` ends it |
| GitHub reads | `python "${CLAUDE_SKILL_DIR}/../../scripts/gh.py" repos/O/R/pulls/1 repos/O/R/commits/main --jq .title`, with `--all` for every page |
| A whole project from GitHub, with big files or a poor line | `python "${CLAUDE_SKILL_DIR}/../../scripts/wave.py" O/R@BRANCH --to FOLDER`. Work can start once wave 1 is in. For a checkout you only need once it is complete, plain `git clone` is simpler |
| Every open pull request, its checks, can it merge | `python "${CLAUDE_SKILL_DIR}/../../scripts/gh.py" --prs O/R OTHER_OWNER` |

Use `python3` where there is no `python`.

- **Known commands can go straight in.** A short lookup can settle which commands or files are relevant.
- **Read the result that affects the next step.** Independent work can run together.
- **Keep each result visible.** Use the output and exit code for each command to distinguish passed, failed and unrun work.
- **Hard to undo goes alone,** so you read the result before the next thing depends on it. `batch.py` refuses deletes, pushes, merges and publishing. Run those by themselves.
- **On Windows, forward slashes.** Git Bash eats half of every backslash. Put a command that needs one in a file: `--file commands.txt`.
- Suggest batching to a worker when it already knows several independent reads it needs.
