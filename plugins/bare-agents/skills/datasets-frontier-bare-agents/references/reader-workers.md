# Run reader workers

`run_worker.py` is the original reader launcher. It sends one task and one packet to each bare reader, checks every answer against the reader contract and writes one JSON line per packet. It was removed on 4 December 2026, when readers were folded into `run_oneshot.py --contract`, and is back with the same flags and exit codes.

A paid run needs the user's approval for the model, the worker count and the total. See [what needs authority](commands.md#know-what-needs-authority).

## Choose between the two reader launchers

Both start the same bare process: no tools, no skills, no MCP servers, no settings, one turn. They differ in what goes in, what comes out and how spending is limited.

| You need | Use |
| --- | --- |
| A free estimate before anything is sent (`--plan`) | `run_oneshot.py` |
| A cap on the whole batch (`--cap-usd`) or a required budget per reader | `run_oneshot.py` |
| Each answer kept as its own file, for a person or for Prefetch's `packet.py --missing-from` | `run_oneshot.py` |
| A resume that reruns a packet when the packet, the prompt or the system prompt changed | `run_oneshot.py` |
| Your own system prompt, or answers that are not the contract object | `run_oneshot.py` |
| JSON slice packets, with every cited line range checked against the slices | `run_worker.py` |
| All results as one stream of JSON lines, on standard output or in one file | `run_worker.py` |
| The task given on the command line, with no prompt file | `run_worker.py` |
| An existing command or script that already calls `run_worker.py` | `run_worker.py` |

When in doubt use [`run_oneshot.py`](commands.md#run-one-shot-agents). It has the plan, the batch cap and the stricter contract check. `run_worker.py` has no plan and no total cap, so work out the total yourself before you start: the worker count times `--max-budget-usd`, plus up to $0.05 for the load check.

## Run it

Open a terminal in the skill folder ([where that is](commands.md)). Replace `WORK` with the full path of a work folder outside the project, the skill folder and any Git checkout. If `python` is not found, use `python3`.

One packet, with the result printed:

```sh
python -I -B scripts/run_worker.py --task "Explain what parse_header does" --packet "WORK/packets/header.md" --model haiku --max-budget-usd 0.50
```

A folder of packets, with results kept in a file:

```sh
python -I -B scripts/run_worker.py --task "List the bugs in this code" --packets-dir "WORK/packets" --model sonnet --jobs 4 --max-budget-usd 0.50 --out "WORK/results.jsonl"
```

- `--task` and `--model` are required. The model is `haiku`, `sonnet`, `opus`, `fable` or a full `claude-*` ID. There is no default.
- Choose `--packet FILE` or `--packets-dir FOLDER`. The folder form sends every `*.json` and `*.md` file in it as one paid reader each, so the folder holds only the packets to send.
- `--jobs` takes 1 to 16 and is required with `--packets-dir`.
- `--effort` is optional: `low`, `medium`, `high`, `xhigh` or `max`.
- `--max-budget-usd` is the most one worker may spend. It is optional, and without it a worker has no cap of its own. Set it for every paid run. The plan line shows the most the whole run can spend, or says `NO spending cap per worker`.
- With more than 10 packets, add `--confirm-count N`, where N is the exact number of packets to run. With `--resume` that is the number still to run, not the number in the folder.
- `--timeout` defaults to 300 seconds per worker. A worker that runs over is stopped with every process it started.
- `--out FILE` appends each result as it finishes. Without it results go to standard output and progress goes to standard error.
- `--resume`, with `--out`, skips packets that already have a result in the file for the same task and model.
- `--max-overhead-tokens N` sets the load check limit. The default is 3,000.
- `--max-input-tokens N` sets the size above which a result gets a warning. The default is 2,500 plus twice the packet's estimated size.
- `--pass-env NAME` passes one more environment variable to the workers. Repeat it as needed. Other variables are not passed, and the session's own never are.

The script prints its plan line, runs the load check, then starts the workers.

## Packets

A `.json` file must be a slice packet: an object with a `slices` list, where each slice has `file`, `start_line` and `end_line`. A citation in the answer is checked against those line ranges.

Any other file is a text packet, which is what Prefetch writes today as `.md`. It is sent as it is. A citation is checked only for whether the packet names the cited file.

In both cases a citation that fails the check is a warning on that result and the answer stays valid. Read the warnings before you rely on the answer.

To ask one packet its own question, put a file with the same name and the suffix `.task` beside it: `a.task` beside `a.md`. Its text is added to that packet's task under `PACKET TASK`. If `a.json` and `a.md` sit in the same folder, both get `a.task`.

## The load check

Before any worker, one probe starts exactly as the workers do, with no packet. It may spend up to $0.05, or `--max-budget-usd` when that is lower. If the probe loaded more than `--max-overhead-tokens`, something besides the stripped prompt is reaching the workers, and none starts. None starts either when another model than the one you asked for answers the probe.

## Results

Each line is one JSON object:

- `task`, `packet` and `model`: what was asked.
- `worker`: the answer as an object, or `null` when the reply was not one JSON object. Its fields are `status`, `answer`, `evidence`, `proposed_edits`, `missing_context` and `uncertainties`.
- `validation`: `ok`, `errors` and `warnings`. An answer wrapped in one code fence is accepted with a warning. Prose around the object is an error. So is an `answer` that is not a string, or one of the four other content fields that is not a list.
- `usage`: `input_tokens`, `output_tokens` and `cost_usd`.
- The receipt `run_oneshot.py` also writes: `model_ids`, `cost_usd`, `cost_known`, `permission_denials`, `seconds`, `turns`, `stop`, `prompt_bytes` and `prompt_sha256`.
- `model_swap` when the CLI swapped the model after a safeguards stop, or another model than the one asked for replied. A family name such as `haiku` accepts any model of that family, and the model that your `ANTHROPIC_DEFAULT_HAIKU_MODEL` setting names. A full ID is compared without its provider prefix, version and date. The answer is kept, the result is not valid, and the error names both models.
- `limit_hit` when a usage or rate limit stopped the worker, `interrupted` when the run was stopped while the worker was at work, and `input_error` when the packet or its `.task` file could not be read.

The closing line adds up the reported cost. A worker that timed out reports none, so the line also says how many workers have an unknown cost.

A `complete` answer can still list `missing_context`. Read it before you rely on the answer.

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Every result is valid |
| 2 | Usage error |
| 4 | A packet is unreadable, blank or not a slice packet, its `.task` file is unreadable, or the folder has no packets |
| 5 | `claude` is not on PATH, `--out` holds results and `--resume` was not given, `--out` cannot be written, another run is writing to it, or the count is not confirmed |
| 10 | At least one result is not valid |
| 11 | A usage limit stopped the run. Finished results are kept |
| 12 | The load check failed, or another model answered it, and no worker started |

## Resume a run

After exit 11 or an interrupted run, repeat the command with the same `--out` and add `--resume`. If you gave `--confirm-count`, change it to the number of packets still to run. The script prints that number when more than 10 are left and the count is wrong. A packet is skipped when the file already has a result for it with the same task, `.task` text and model. A result that a usage limit or an interrupt stopped is run again. A result that is not valid for any other reason is not run again: delete its line, or use a new `--out`, to ask again.

With another `--task`, `.task` file or `--model`, the packet runs again and the script says how many do. The new result is added below the old one, so check `task` and `model` when you read the file. The packet path is matched as you typed it, so give the folder the same way both times. A packet whose content changed is still skipped. When that matters, use `run_oneshot.py --resume`, which compares the packet, the prompt and the system prompt.

If every packet already has a result, the script says so and exits 0 without a load check.

Only one run at a time can write to a results file. A second one with the same `--out` exits 5 and starts nothing.
