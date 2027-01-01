# Extras

Things it works without. Nobody builds one until a real job needs it. Each is anchored to the file, then the function or setting by name.

## `crew.py` › `Crew.work`

- **Would add:** the cost of the turn in which a bare worker ran out of time. That turn is not counted today.
- **We'd see:** the bill is higher than the run said.

## `crew.py` › `Lane.refresh`

- **Would add:** a check that can run in a copy without files Git ignores, such as `node_modules`.
- **We'd see:** `bare-worker-fix` fails on every model, and the check fails in the copy but passes in the project.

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

## `lane.py open` › `--wait`

- Would add: use the same wait deadline for holder startup and readiness checks so a caller can pick up later when the time runs out.
- You would see: a request to wait 0.1 seconds can return after 0.55 seconds when a fixture publishes the holder at 0.5 seconds. The current wait starts after the launch loop.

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
