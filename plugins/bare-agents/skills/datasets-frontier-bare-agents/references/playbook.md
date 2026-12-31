# Keep a Playbook of runs that worked

A Playbook is one file with one dated line for each run that proved useful: what was sliced, which model, the prompt shape, what it cost and what it missed. Read it when you plan the next wave, and quote an expected cost from it. `playbook.py` adds a line from a run's receipts, lists the lines and works out the quote. It calls no model and starts no agent.

Run commands from the Bare Agents skill folder, in a clone or an installed copy ([where that is](commands.md)). Use `python3` on Linux and macOS. Replace `PLAYBOOK.md` with the full path of your own file. Keep the quotes, so a path with a space stays one argument.

## Where the file lives

The Playbook holds your own run history, so keep it outside the plugin and outside any Git checkout, for example in your home folder. `add` refuses a path inside either and exits 2. Add `--allow-inside` only when you mean to keep the file there. The folder must already exist. The file is made on the first `add`.

## Before a wave: read it and quote a cost

```
python -I -B scripts/playbook.py list --file "PLAYBOOK.md" --model haiku --last 5
python -I -B scripts/playbook.py estimate --file "PLAYBOOK.md" --model haiku --agents 40
```

- `list` prints the entries, oldest first. `--model M` keeps entries whose model holds that text, so `haiku` matches a full model ID. `--kind K` keeps one kind, `oneshot` or `doer`. `--last N` keeps the last N. `--json` prints a JSON list.
- `estimate` takes each matching entry's reported cost, divides it by the agents that reported one, and multiplies the lowest, the middle and the highest by `--agents`. It prints the range and how many entries it came from. `--kind` and `--json` work as for `list`.
- It then says how many past agents are behind the quote, how many of them reported a cost and how many failed. When some reported none, it warns that the quote may be too low: an agent that timed out has an unknown cost and may have been a dear one.
- An entry that cost 0 is left out and counted, because a run refused by a usage limit or a login says nothing about a real one. An entry that mixes models is used, and named in a warning.
- With no entry to go on, `estimate` says so and exits 1. Run a small sample first, add it, and ask again.
- The quote is a starting guess, not a cap. It leaves out each launch's load check and any `--skill` discovery call. A bigger packet or a longer task costs more than the runs it is drawn from. Show it with the plan and still set `--budget-usd` and, for one-shots, `--cap-usd`.
- A reader with no tools and a doer with tools cost very different amounts. When both kinds match, the output says so: add `--kind`.

With no Playbook of your own yet, the [seed](playbook-seed.md) holds the runs the skill's page once carried, as reported.

## After a run: add a line

Add a line when the user confirms the output was useful, or when a run taught something worth keeping, such as a miss. Tell the user what you added.

```
python -I -B scripts/playbook.py add --file "PLAYBOOK.md" --from-results "WORK/answers/results.jsonl" --note "40 functions, one per packet; asked for the fault and its lines; missed faults that span two files"
```

- `--from-results` reads the receipts `run_oneshot.py` writes to `results.jsonl` in its output folder. It also reads the file `run_worker.py` or `run_tool_worker.py` writes with `--out`.
- `--note` is yours to write: what was sliced, the prompt shape, what missed. It is kept on one line.
- `results.jsonl` is only ever added to, so it can hold several runs. `add` takes the latest. `--run-id ID` names another, and `--all-runs` takes every row as one entry.
- A run already in the Playbook is refused with exit 2, also when `--all-runs` would take it in with others. Change that line by hand instead.
- Files written by an earlier `run_worker.py` or `run_tool_worker.py` hold no run ID. When such rows repeat a folder or packet, `add` exits 2: split the file by hand, or use `--all-runs`. Otherwise it counts them as one run. It warns when an entry with no run ID has the same agents and cost, and still adds the line. If it is the same run, delete one of the two.
- The Playbook must be UTF-8. A file saved as UTF-16 or in another encoding is refused with exit 2 and left as it was: save it as UTF-8 and run the command again.
- `--model NAME` records a name when the receipts hold none, or the short name in place of the full ID. `--kind` sets the kind when the receipts do not show it. `--date YYYY-MM-DD` records another date than today.

## What a line holds

```
- 2026-12-31 | kind=oneshot | model=claude-haiku-4-5 | agents=40 | answered=39 | failed=1 | cost_usd=0.412300 | costed=40 | seconds=512.6 | median_in=1550 | median_out=320 | run=20261231T010203Z-1a2b3c4d | note: 40 functions, one per packet
```

| Field | Meaning |
| --- | --- |
| `kind` | `oneshot` for rows about a packet, `doer` for rows about a folder |
| `model` | Every model ID the receipts report, joined with `+`. More than one means a swap: read the run before trusting its cost |
| `agents` | Rows that reached a model |
| `answered`, `failed` | Rows marked ok, and the rest of the agents |
| `not_sent` | Rows that reached no model, such as a packet over the input cap, one that could not be read, a worker that could not start or one not started after a usage limit. Shown only when there are any |
| `cost_usd`, `costed` | The cost the agents reported, and how many reported one. Left out when none did |
| `seconds` | Each agent's own time added up. It is not the time on the clock |
| `median_in`, `median_out` | The median input and output tokens of one agent |
| `run` | The launcher's run ID |

A field is left out when the receipts do not hold it. A doer's summary file has no times, token counts or run ID. Any other line in the file is left alone, so headings and your own notes can sit between entries. Keep each entry on one line. An indented entry, or one with a `*` or `+` bullet, still reads. A dated line that cannot be read, or one with `costed` above `agents`, is named on stderr and left out.

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Done |
| 1 | `estimate` found no entry with a reported cost above 0 |
| 2 | A wrong argument, an unreadable file, a Playbook that is not UTF-8, a refused path, a run already in the Playbook or runs that cannot be told apart |
