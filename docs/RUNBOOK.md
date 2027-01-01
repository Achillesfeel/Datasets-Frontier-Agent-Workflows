# Runbook

What to do when it breaks, or to keep it running. `S` is `plugins/frontier-loadout/scripts`.

| You see | Do |
|---|---|
| Nothing for a while | A round takes 2 to 5 minutes and prints as it goes. Leave it: a second one costs twice |
| `the cap of US$... is reached` | What was made so far is in the folder printed at the end. Go on with `loop.py --again FOLDER "what is still not right"`, or `build.py --go-on FOLDER --cap-usd MORE` |
| Exit 11, a usage limit | Nothing new was started. Run the same command later: `send.py` with the same `--out` asks only for what is missing, and `build.py --go-on FOLDER` keeps what is done |
| `NAME.unread.txt` in the answers | A bare worker answered in a form that could not be matched to a file. Its words are in there |
| `LEFT ... was changed since this run began` | Someone changed that file after the run started. Run it again on the project as it is now |
| `GPU NOT IN USE` | `python S/lane.py setup .`, once for each computer: one package and a 130 MB model |
| Old answers about a project | `python S/lane.py close PROJECT`, then open it again |
| A crew still standing by | `python S/trace.py --stop`. It goes home by itself after 15 minutes |
| What did it all cost? | `python S/db.py --runs` |

## Before a release

1. `python -m pytest -q tests`, and one real job with the script that changed.
2. Raise the version in `plugins/frontier-loadout/.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`, and say what changed in `CHANGELOG.md`.
3. GitHub runs the tests on Linux and Windows, with Python 3.10 and 3.13.
4. After the merge: `claude plugin marketplace update frontier-loadout`, then `claude plugin update frontier-loadout@frontier-loadout`, and start a new chat.

## Get an old page back

Everything from before the rebuild is at `0fc4143`: `git show 0fc4143:PATH`.
