# See whether a long job is still running

`alive.py` asks the operating system about one process and prints the answer on one line. Use it before you call a quiet job dead, or to be told when a job ends.

```sh
python -I -B "${CLAUDE_SKILL_DIR}/scripts/alive.py" 12345 --output "WORK/run.log" --wait
```

Replace `12345` with the job's process id, and the path with the file the job writes to. Leave out `--wait` to ask once.

| Option | What it does |
|---|---|
| `--output FILE` | Shows the last line of the job's output that is not blank. |
| `--wait` | Returns only when the process has ended. Start it as a background task when the job starts. |
| `--every SECONDS` | With `--wait`, how often to ask, up to 86400. The default is 5. |

| Exit | Meaning |
|---|---|
| 0 | The process is running. With `--wait`, it was running and has now ended. |
| 1 | No such process, or it had already ended. |
| 2 | It cannot decide. The process id is not a whole number above 0, the system would not say, the output file has no line to show, or an argument is wrong. |

- **A log line is not proof.** With `--output`, a live process that has written nothing gives exit 2. A line in the file never makes an ended process count as running.
- **After `--wait`, exit 0 says the job ended, not that it worked.** Read its last line and its results.
- **Before you stop a quiet job,** read its output.

## What it does not do

- It never stops, signals or restarts anything.
- It does not know which job a process id belongs to. The system can give an old number to a new process, so use the number you noted when the job started.
- It has no time limit. `--wait` lasts as long as the job does.
- Where there is no `/proc`, such as on macOS, an ended process whose parent has not collected it still counts as running.
- It hides values that look like passwords, keys and tokens in the last line, by their common shapes. It can miss one, so read the line before you share it.
