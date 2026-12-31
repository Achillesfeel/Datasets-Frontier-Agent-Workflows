# Apply reviewed files to a live folder

`apply_reviewed.py` copies candidate files over their live copies only when every sha256 is the one in the plan. It calls no model. No live file is replaced without `--write`. Keep the plan and receipt outside the live folder. Get approval for the write first.

1. Put the candidate files in their own folder, with the same relative paths as the live files.
2. Make the plan, review the files it pins, then check it again.
3. Apply it. The first `apply` line is a dry run. The second writes.

Replace `WORK` with a folder outside the project, `LIVE` with the live folder and `COMMIT` with the commit you reviewed against. Leave out `--head` for a folder that is not in Git.

```sh
python -I -B "${CLAUDE_SKILL_DIR}/scripts/apply_reviewed.py" plan --candidate "WORK/candidate" --target "LIVE" --head COMMIT --out "WORK/PLAN.json"
python -I -B "${CLAUDE_SKILL_DIR}/scripts/apply_reviewed.py" check "WORK/PLAN.json"
python -I -B "${CLAUDE_SKILL_DIR}/scripts/apply_reviewed.py" apply "WORK/PLAN.json"
python -I -B "${CLAUDE_SKILL_DIR}/scripts/apply_reviewed.py" apply "WORK/PLAN.json" --write --by "YOUR NAME" --model sonnet
```

This plan pins the files as they are now, so review those same files and do not make the plan again afterwards. `--file PATH` picks single files. Repeat `--target` for more live folders.

If the reviewer wrote down the hashes, give their table instead: `plan MANIFEST.md --candidate ...`. A row with a bad hash, two hashes in one cell or no candidate file stays in the plan and stops it.

```text
| file | candidate sha256 | live sha256 |
|---|---|---|
| `src/gate.py` | 64 hex digits | 64 hex digits |
| `src/new.py` | 64 hex digits | absent |
```

## What stops a plan

One failed check stops every file:

- a candidate or live file with another hash
- a path that leaves its folder, passes through a link that leads out, or is inside `.git`
- a name that usually holds a secret, such as `.env` or `id_rsa`
- with `--head`: a moved head, anything staged, or a listed file that is untracked, was deleted without a commit or has other uncommitted changes
- a receipt, backup folder or `.apply-tmp` file left by an earlier run.

Each live file is backed up, replaced in one step and read back. The receipt records who applied it, the model, and the hash before and after. `--by` and `--model` are needed to write. Use `--model none` when a person made the files. `APPLY_OPERATOR` and `APPLY_MODEL` can hold them.

| Exit | Meaning |
|---|---|
| 0 | The check is clean, there is nothing to write, or every file was written and verified. |
| 1 | Stopped. No live file was written. |
| 2 | Bad usage, or no plan could be made. |
| 3 | The write began and a file did not land, or the receipt could not be saved. Read the output and the receipt. |

## What it does not do

- It does not judge the files. The hashes only show that they are the ones reviewed.
- It never deletes, commits or pushes. It does not undo a run. To undo, copy the files back from the backup folder beside the receipt.
- It does not roll back by itself after exit 3. Files written before the failure stay written.
- It does not keep hard links. Another link to a replaced file keeps the old content, and the check says so.
- With `--head` it runs `git status` in the live folder, and Git then runs any clean filter that repository sets up, as Git LFS does.
- A replaced file keeps its mode. It keeps its owner only when you may set it, and loses extended attributes and access lists.
- Without `--head` it does not look at Git's state, only at the hashes.

To show that a worker touched nothing else, use [the hash list](proof.md).
