# Runbook

What to do when it breaks, or to keep it running. `S` is `plugins/frontier-loadout/scripts`.

| You see | Do |
|---|---|
| Nothing for a while | A round takes 2 to 5 minutes and prints as it goes. Leave it: a second one costs twice |
| `the cap of US$... is reached` | What was made so far is in the folder printed at the end. Go on with `loop.py --again FOLDER "what is still not right"`, or `build.py --go-on FOLDER --cap-usd MORE` |
| Exit 11, a usage limit | Nothing new was started. Run the same command later: `send.py` with the same `--out` asks only for what is missing, and `build.py --go-on FOLDER` keeps what is done |
| `NAME.unread.txt` in the answers | A bare worker answered in a form that could not be matched to a file. Its words are in there |
| `receipt failed` after an answer or result path | Keep the printed answer or open the saved result. Check the local receipt destination before repeating the job |
| `LEFT ... was changed since this run began` | Someone changed that file after the run started. Run it again on the project as it is now |
| `GPU NOT IN USE` | `python S/lane.py setup .`, once for each computer: one package and a 130 MB model |
| Old answers about a project | `python S/lane.py close PROJECT`, then open it again |
| The index missed a file the task needs | With the lane open, run `python S/lane.py coverage PROJECT PATH`. Use an exact source read or `python S/pack.py PROJECT PATH:FIRST-LAST --out PACKET` to carry the required lines. An old holder may need reopening for the coverage command |
| A current script name or a current or earlier skill name | `python S/db.py --script NAME` gives the current script, command and linked evidence. Full-text search can find earlier script names |
| Pick up a stopped Codex job | Open its active plan or pickup note and read the current checkout with preload. [Work at risk and resuming](codex-entry-points.md#work-at-risk-and-resuming) |
| Check what a move or cleanup might lose | Inspect the named checkout, upstream evidence, stashes and other worktrees. [Read-only Git preflight](codex-entry-points.md#read-only-git-preflight) |
| A Codex hook is missing or still asks for review | Read the handler, source and trust state in `/hooks` or desktop **Settings → Hooks**. [Host setup](codex-entry-points.md#host-setup-and-hooks) |
| A crew still standing by | `python S/trace.py --stop`. It goes home by itself after 15 minutes |
| A push was followed by the wrong tests, or none | `python S/pushed.py PROJECT` says what it would run. `--use "COMMAND"` changes it, `--use ""` stops it for that project |
| What did it all cost? | `python S/db.py --runs` |
| Keep a verification run's receipt in a separate local file | Set `FRONTIER_RUNS_DB` to its writable local path for the worker command and `db.py --runs` |

## Before a release

1. `python -m pytest -q tests`, and one real job with the script that changed.
2. Raise the version in `plugins/frontier-loadout/.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`, and say what changed in `CHANGELOG.md`.
3. GitHub runs the tests on Linux and Windows, with Python 3.10 and 3.13.
4. After the merge: `claude plugin marketplace update frontier-loadout`, then `claude plugin update frontier-loadout@frontier-loadout`, and start a new chat.

## Get an old page back

Everything from before the rebuild is at `0fc4143`: `git show 0fc4143:PATH`.

## Refresh the shipped script catalogue

Run `python -B tools/update_script_catalogue.py` from the Loadout checkout after changing catalogue entries. Use `db.py --script NAME` to read back the result and an older alias. The updater works on the shipped database. Local run receipts live separately. [Evidence lookup](../research/EVIDENCE.md#look-up-the-evidence-for-a-part)
