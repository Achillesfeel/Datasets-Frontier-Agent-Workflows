# Extras

Things it works without. Nobody builds one until a real job needs it. Each is anchored to the file, then the function or setting by name.

## `crew.py` › `Crew.work`

- **Would add:** the cost of the turn in which a bare worker ran out of time. That turn is not counted today.
- **We'd see:** the bill is higher than the run said.

## `crew.py` › `Crew.turn`

- **Would add:** recognise that a worker has exited even when a helper still holds its output pipe open.
- **We'd see:** a failed turn can wait for the silence timeout before it reports no answer. The timing fixture reproduced it with an inherited pipe.

## `crew.py` › `Lane.refresh`

- **Would add:** a way for a check in a project copy to use dependencies that Git ignores, such as an existing `node_modules` folder.
- **We'd see:** `bare-worker-fix` fails on every model, and the check fails in the copy but passes in the project.

## `loop.py` › `apply_files`

- **Would add:** recovery for a run interrupted after a file replacement and before its SQLite receipt is recorded.
- **We'd see:** the project has the applied bytes, Undo reports no record, and an earlier version of an existing file is still in the run's `applied-before` folder.

## `loop.py` › `--cap-usd`

- **Would add:** a cap that counts answers still on their way. It stops new starts, so a run can end a little over.
- **We'd see:** US$5.69 spent on a cap of US$5.

## `doers.py` › `--skill`

- **Would add:** hiding Claude Code's own bundled skills. They stay listed beside the one you gave.
- **We'd see:** a bare worker uses one nobody asked for.

## `trace.py` › `answer`

- **Would add:** a mark for how sure an answer is.
- **We'd see:** an answer that says it did not see the lines gets used as if it had.

## `batch.py` › `watch`

- Would add: clearing out the folder of a list nobody came back for.
- You would see: `batch-` folders left in the computer's temporary folder.

## `lane.py` › `close`

- **Would add:** a completion signal after the holder releases its file handles.
- **We'd see:** Windows can briefly keep the holder log open after `close` reports success. Eight local runs released the log within 5.7–11.0 ms of the first rename attempt.

## `wave.py` › `Clock.time_for`

- Would add: a good first guess on a new computer. Until a few files of a size have landed it goes by the KB, which reads too long.
- You would see: "about 5s" on a file that lands in one.

## `wave.py` › `fetch`

- Would add: waiting as long as GitHub asks, if it ever says too many requests.
- You would see: big files end as NOT RIGHT after five goes with nothing new.

## `pushed.py` › `after`

- Would add: knowing that the tests already failed before this push, and testing another branch than the one that is checked out.
- You would see: the same failure told after every push, or a commit named that was not the one you pushed.

## `pushed.py` › `command`

- Would add: more kinds of project, such as .NET, Java, PHP or a Makefile.
- You would see: `pushed.py PROJECT` say that no test command was found.

## `hook.py` › Prompt context

- **Would add:** use the bounded same-prompt retry when the first reply already reports a loading holder.
- **We'd see:** a prompt can return without source while the holder is loading. A local fixture returned source on the next request.

## `hook.py` › Strength of a match

- **Would add:** matching by meaning as well as words, and a way to tell everyday talk from a question when both use common words.
- **We'd see:** a question of one or two uncommon words bring nothing unless it starts with where or which, or an everyday message bring code in a very large project.

## `hook.py` › `told`

- **Would add:** giving a place again after a chat has been summarised.
- **We'd see:** a long chat ask about code it was given before the summary, and get nothing from the hook.

## `hook.py` › `hold`

- **Would add:** the search model somebody chose with `lane.py open --model DIR`, kept for when the project comes back by itself. It comes back with the usual one today.
- **We'd see:** search finds different places after a quiet spell, for somebody who uses `--model`.

## `tools/update_script_catalogue.py` › `refresh`

- **Would add:** reconciliation for edits to existing local findings and removed script-to-finding links, with earlier useful links carried forward in the source map.
- **We'd see:** editing an existing finding's date or removing a link in the generator leaves the previous entry in the shipped database after refresh.
