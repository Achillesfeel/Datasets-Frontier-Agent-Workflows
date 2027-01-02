# Runbook

What to check when a command stops or returns less than you need. `S` in the table stands for `plugins/frontier-loadout/scripts` in the Loadout checkout. [Wiring drawings](WIRING.md) · [Script architecture](ARCHITECTURE.md)

| You see | Do |
|---|---|
| A worker round is quiet | Check for new output or a saved result in the folder reported by the command |
| `the cap of US$... is reached` | What was made so far is in the folder printed at the end. Go on with `loop.py --again FOLDER "what is still not right"`, or `build.py --go-on FOLDER --cap-usd MORE` |
| `Can't tell`, exit 5 | No clear verdict came out of it, after asking again. Read `RESULT.md` and the files. Put them in if they are right, or go on with `loop.py --again FOLDER "what is still not right"` |
| `not passed by its own judge` in `JOB.md` | Open the `RESULT.md` it names. The build is not finished until that piece is right, even if the command passes |
| `The project changed after this was made` in `JOB.md` | Look at the files it names, and run the project's own check with the build in place |
| A message brings no code | The match was weak, or this chat has had that place. Ask with `find` |
| Exit 11, a usage limit | Nothing new was started. Run the same command later: `send.py` with the same `--out` asks only for what is missing, and `build.py --go-on FOLDER` keeps what is done |
| `NAME.unread.txt` in the answers | A bare worker answered in a form that could not be matched to a file. Its words are in there |
| `receipt failed` after an answer or result path | Keep the printed answer or open the saved result. Check the local receipt destination before repeating the job |
| `LEFT ... was changed since this run began` | The destination differs from the run's saved baseline. Read the current file before re-running or applying. |
| `LEFT ... points outside the project` | Apply and undo skipped a path that resolves outside the checkout. Check the destination and any folder links before using the result. |
| A skilled worker could not start | Check the assignment folder named in the failure. Available sibling reports are still in their own folders. |
| `GPU NOT IN USE` | `python S/lane.py setup .` installs the dependencies and model for meaning search |
| Old answers about a project | `python S/lane.py close PROJECT`, then open it again |
| A lane is still opening | `python S/lane.py status PROJECT` shows progress. Exit 3 from `lane.py open` means it is still starting or loading |
| Search missed a file the task needs | [Check search coverage](#check-search-coverage), then read or pack the named range |
| Wave reports that it could not check out the small files | Read the Git error. Retry the same command after fixing the cause. [Staged checkout proof](../research/EVIDENCE.md#staged-checkout-and-transfer-timing) |
| A batch or Prefetch says `STILL GOING`, `REFUSED` or `FAILED` | [Recover the requested results](#recover-a-partial-batch-or-prefetch) |
| A packet is cut short or a handoff needs proof | [Check the saved packet](#check-a-packet-before-handoff) against the requested lines |
| A script name or a current or earlier skill alias in the catalogue | `python S/db.py --script NAME` gives the current script, command and linked evidence. Full-text search can find earlier script names |
| Pick up a stopped Codex job | Open its active plan or pickup note and read the current checkout with preload. [Work at risk and resuming](codex-entry-points.md#work-at-risk-and-resuming) |
| Check what a move or cleanup might lose | Inspect the named checkout, upstream evidence, stashes and other worktrees. [Read-only Git preflight](codex-entry-points.md#read-only-git-preflight) |
| A Codex hook is missing or still asks for review | Read the handler, source and trust state in `/hooks` or desktop **Settings → Hooks**. [Host setup](codex-entry-points.md#host-setup-and-hooks) |
| A crew still standing by | `python S/trace.py --stop`. It goes home by itself after 15 minutes |
| A push was followed by the wrong tests, or none | `python S/pushed.py PROJECT` says what it would run. `--use "COMMAND"` changes it, `--use ""` stops it for that project |
| What did it all cost? | `python S/db.py --runs` |
| Keep a verification run's receipt in a separate local file | Set `FRONTIER_RUNS_DB` to its writable local path for the worker command and `db.py --runs` |

## Check search coverage

With the lane open, check the named path. If an older lane reports that coverage is unavailable, use `lane.py close PROJECT` and `lane.py open PROJECT` to reopen it. If coverage says `excluded-by-size`, read or pack the exact range from the local checkout. Replace the sample range and set `PACKET.md` to the intended output location.

```powershell
python -B plugins/frontier-loadout/scripts/lane.py coverage PROJECT src/fees.py
python -B plugins/frontier-loadout/scripts/lane.py read PROJECT src/fees.py:20-40
python -B plugins/frontier-loadout/scripts/pack.py PROJECT src/fees.py:20-40 --out PACKET.md
```

Prefetch's size count comes from the last index scan. `NO MATCH` reports the outcome of the search. Check the named file or source directly when the job depends on a particular line. [Large-file check](../research/EVIDENCE.md#checking-a-large-file)

## Recover a partial batch or Prefetch

| Result | What to read or run |
|---|---|
| Exit 3 or `STILL GOING` | Copy the printed `batch.py --more FOLDER` command to collect the next results from the running batch. Prefetch also prints that command when it saves to `--out`. If the batch finishes while handing off, the completed output and its exit code come back directly. |
| Exit 2 or `REFUSED` | Read which command the batch refused. Any separately requested packet that succeeded is available in the output. |
| Exit 1 or `FAILED` | Find the failed command, file read or exact range in the output. With Prefetch `--out`, open the saved file to see the details alongside available results. Fix the reported input and retry the affected step. |

Use `python -B plugins/frontier-loadout/scripts/batch.py --require-reads --read PATH --cwd PROJECT` when a missing requested read should fail a standalone batch. Prefetch applies that check to its requested reads. [Partial-result proof](../research/EVIDENCE.md#prefetch-reports-partial-outcomes)

## Check a packet before handoff

Open the file reported by `--out` and find the requested path, line range and text. If the short reply says `there is more`, open the path printed there for the full packet. If an exact packet itself says `cut here`, select a smaller range or raise `pack.py --max` to fit the needed text. For independent requests, give each one its own `--out` path. [Packet isolation](../research/EVIDENCE.md#keeping-each-prefetch-packet-with-its-request) · [Exact range checks](../research/EVIDENCE.md#exact-ranges-with-wide-lines)

## Before a release

1. `python -m pytest -q tests`, and one real job with the script that changed.
2. Raise the version in `plugins/frontier-loadout/.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`, and say what changed in `CHANGELOG.md`.
3. GitHub runs the tests on Linux and Windows, with Python 3.10 and 3.13.
4. After the merge: `claude plugin marketplace update frontier-loadout`, then `claude plugin update frontier-loadout@frontier-loadout`, and start a new chat.

## Get an old page back

Everything from before the rebuild is at `0fc4143`: `git show 0fc4143:PATH`.

## Refresh the shipped script catalogue

Run `python -B tools/update_script_catalogue.py` from the Loadout checkout after changing catalogue entries. Use `db.py --script NAME` to read back the result and an older alias. The updater works on the shipped database. Local run receipts live separately. [Evidence lookup](../research/EVIDENCE.md#look-up-the-evidence-for-a-part)
