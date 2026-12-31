# Count what runs spent

`spend.py` answers three questions after a run: what it cost, which skill files the workers really used, and how much of a limit is left. It reads Claude Code transcripts and launcher receipts on this machine and prints counts only, never message text. It calls no model and starts no agent.

Use `python3` on Linux and macOS. Keep the quotes, so a path with a space stays one argument.

```
python -I -B "${CLAUDE_SKILL_DIR}/scripts/spend.py" tokens --project "WORK/folder-1" "WORK/folder-2" --since 2026-12-31T00:00:00Z
```

## Tokens and cost

- Name transcript files, or use `--project FOLDER` for every chat started in a folder, or `--all` for one config folder. That folder is `CLAUDE_CONFIG_DIR`, else `~/.claude`, or the one `--config-dir` names.
- A forked chat's file holds a copy of every call of the chat it came from. Each call is counted once, whichever files hold it.
- Claude Code stores `job-1` and `job_1` under one name. `--project` and `skills` tell them apart by the folder written in each transcript.
- A transcript line that cannot be read is passed over, so a damaged file can show too little.
- `--project` and `--all` include subagents. For named files, add `--subagents`. Without it the output says how many were left out.
- `--since` drops earlier calls. A time with no zone is read as UTC.
- `--json` prints the same counts as JSON.

**Check the prices first.** They come from [spend-prices.json](spend-prices.json), a dated table copied by hand. Copy it somewhere of your own, compare each row with the price page it names, change `as_of`, and pass it with `--prices FILE`. An update of the plugin replaces the copy inside the plugin. Every report prints the table's date and a warning.

A model with no row, or a call in fast mode, shows its tokens and "no price in the table", and the total says how many calls it leaves out. A range means some calls did not say whether their cache was kept for 5 minutes or 1 hour.

## Skill files used

```
python -I -B "${CLAUDE_SKILL_DIR}/scripts/spend.py" skills "WORK/folder-1" "WORK/folder-2"
```

For each folder a worker ran in, it lists the files under `.claude/skills` and whether a transcript shows the worker read one, named it in a shell command, or loaded it with the Skill tool. A folder with no transcript is listed apart. That can also happen to a folder with a very long path. Files under `tests` and `evals` are left out.

A command that names a file counts even if it failed. A script reached by a short relative path after `cd` is missed, so read "never used" as "not seen to be used".

## A spend ledger

```
python -I -B "${CLAUDE_SKILL_DIR}/scripts/spend.py" add --ledger "LEDGER.jsonl" --from-results "WORK/answers/results.jsonl" "WORK/answers/probes.jsonl"
python -I -B "${CLAUDE_SKILL_DIR}/scripts/spend.py" total --ledger "LEDGER.jsonl" --since 2026-12-31 --limit 20 --next 3
```

- The ledger is one JSON line per receipt: an ID, the day, the reported cost, the model, and the run ID or label. It holds no packet names, folders or answers. Keep it outside the plugin and any Git checkout.
- `add` writes at once and only ever appends. Add a file again and only its new receipts go in. It also takes the `--out` file of `run_worker.py` or `run_tool_worker.py`.
- Receipts in `probes.jsonl`, and in `--out` files written by an earlier launcher, have no run ID, so two runs can look the same and the second is then skipped. `add` says so. Give each output folder its own `--label`, and use the same one each time you add that folder.
- `total --limit USD` exits 2 when the limit is reached. `--next USD` is the most the next launch could cost, and it exits 2 when that could pass the limit.
- A receipt with no cost, such as a worker that timed out, is recorded as unknown. `total` then exits 2 until you look the figure up and enter it: `settle --ledger "LEDGER.jsonl" --id ID --cost 0.42`.
- A line that cannot be read also stops `total`, because it may be money.

## What it does not do

- It is not a bill. List price takes no account of a plan, a discount, batch prices, other platforms, web search charges or regional prices. Where a run has receipts, their reported cost is the better figure.
- It stops no launch by itself. Run `total --limit` before you launch, and still set the launcher's own budget and cap. It does not reserve money for a run in progress.
- It reads one config folder at a time, and does not search chats or show what was said.

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Done |
| 2 | Refused or cannot decide: a wrong argument, a file that cannot be read, no transcript, a limit reached or an unknown cost |
