# Prove a worker left the rest unchanged

`proof.py` writes a hash list of files and folders before a run and checks it afterwards. It names every file that changed, is gone or is new. It reads only, apart from the list it writes, and calls no model.

Replace `PROJECT` with the project folder and `WORK` with a folder the worker cannot write to.

```sh
python -I -B "${CLAUDE_SKILL_DIR}/scripts/proof.py" take "PROJECT" --out "WORK/before.tsv"
python -I -B "${CLAUDE_SKILL_DIR}/scripts/proof.py" check "WORK/before.tsv" --allow "PROJECT/src/gate.py"
```

Run `take` before the worker and `check` after it. `--allow` names a file or folder the worker may change. Repeat it for more. Those changes are shown as `allowed`, and any other change gives exit 1.

- **Git:** `take ... --git "PROJECT"` also records the repository's status lines and pack count. List the folder as a path too, because a status line alone does not show a commit or a second edit to a changed file. A path that includes `.git` also flags ordinary Git commands.
- **A copy:** `check LIST --at FOLDER` holds a list of one folder against another folder. Use it for a backup, or for a program's outputs before and after a rewrite.

| Exit | Meaning |
|---|---|
| 0 | Everything outside the allowed places is unchanged. |
| 1 | Something changed, is gone or is new. |
| 2 | Refused or cannot decide. The message says why. |

## What it does not do

- It does not open names that usually hold secrets, such as `.env`. It lists them and says how many it did not hash, so an edit inside one is not seen.
- It does not follow links. A folder that holds one, as `node_modules` and virtual environments often do, gives exit 2. List the folders beside it instead.
- It does not see changed file modes or dates, or an empty folder that came or went.
- It does not say who made a change, or what the worker did outside the listed places.
- It does not protect the list. A worker that can edit the list can hide a change.
- It does not restore anything.

To put reviewed files in place, use [the apply step](apply-reviewed.md).
