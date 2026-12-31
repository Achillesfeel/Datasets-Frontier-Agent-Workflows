# Compare two indexes

Use `index_compare.py` before you clear out, merge or archive a folder. It answers three questions about folder A:

- Which files have an identical copy in folder B (`--b`)?
- Which files are already in a local Git clone (`--git`)?
- Which files are nearly the same as another file (`--near`)?

It only reads. It uses no model and no network, it fetches nothing, and it never changes or deletes a compared file. It writes only the new files you name with `--out` and `--near-out`, and temporary files that it removes. Deleting anything afterwards needs its own approval.

It works from the indexes that `count.py build` writes. Keep each index outside the folder it lists. The output files may not be inside a compared folder, an index or a clone.

Commands give each script as `"${CLAUDE_SKILL_DIR}/scripts/NAME.py"`, so they run from any folder. Claude Code fills that name in on the skill page only. When you run one by hand, substitute the skill folder's full path. Use `python3` instead of `python` on Linux and macOS.

## Example

```bash
python -I -B "${CLAUDE_SKILL_DIR}/scripts/count.py" build old-copy WORK/index-a
python -I -B "${CLAUDE_SKILL_DIR}/scripts/count.py" build archive WORK/index-b
python -I -B "${CLAUDE_SKILL_DIR}/scripts/index_compare.py" --a old-copy WORK/index-a --b archive WORK/index-b --near --out WORK/rows.tsv
```

The first line of the report is the answer.

| Exit | First line | Meaning |
|---|---|---|
| 0 | `ALL THERE` | Every file of A has an identical file there |
| 1 | `NOT ALL THERE` | At least one file of A has none |
| 2 | `CANNOT DECIDE`, or an error | Some files could not be checked, or the run was refused |

Each file of A gets one verdict: `same`, `crlf`, `differs`, `only`, `repeat`, `named`, `closed`, `undecided` or `unlisted`. The report and `--help` say what each means. `--rows only,repeat` keeps just those rows in the `--out` file. A path holding a tab, a line break, another control character or bytes that are not UTF-8 is written as `./` and a JSON string.

## Against a folder

- Bytes are compared, not names. A copy under another name counts.
- Repeat `--b ROOT INDEX` for more folders. A may lie inside B: a file of A is never its own copy.
- `--skip FOLDER` leaves out a folder inside B that is about to go.
- Secret-looking files are never opened, so they stay `closed` and the answer is not `ALL THERE`. `--names` matches them by name and size, which is a hint and not proof.
- A is listed again after the comparison. A file made since the count is `unlisted`. Count A again, then compare again.
- To ask the other way round, swap A and B.

## Against a Git clone

```bash
python -I -B "${CLAUDE_SKILL_DIR}/scripts/index_compare.py" --a old-copy WORK/index-a --git path/to/clone --heads
```

- Without `--heads` it looks through the whole history of the clone's remote-tracking refs, as of the last fetch. A commit that was never pushed does not count.
- With `--heads` it looks at the files on every branch head, local branches included. It names the branch and path of each match, a default branch first. `differs` means the same path there holds other content.
- `--refs pushed`, `--refs branches` or `--refs all` sets which refs count. Only `pushed` says anything about a remote, and only as of the last fetch.
- A file whose line ends became CRLF on checkout gets `crlf` and counts as missing. `--crlf-ok` counts it as there.
- Repeat `--git CLONE` for more clones. A bare or mirror clone works with `--refs branches` or `--refs all`.
- Each match is read back from the clone. If the clone can no longer read it whole, the file is `undecided`. If the blob is gone altogether, the history cannot be listed and the run is refused with exit code 2.
- A link stored in Git is not a copy of a file.
- A partial clone is refused, because reading it could fetch. A shallow clone is read, and the report says that a file held only by its missing older commits looks missing.

## Near-copies

With `--b`, `--near` sets each file of A that has no copy beside the files of B. On its own it compares the files of A with each other:

```bash
python -I -B "${CLAUDE_SKILL_DIR}/scripts/index_compare.py" --a notes WORK/index-notes --near --near-out WORK/pairs.tsv
```

- Each pair says what differs. Pairs that differ only by true/false, on/off, yes/no or 0/1 come first, because such a flip matters.
- `format` pairs hold the same words in other case, punctuation or spacing.
- `--threshold` is 0.1 to 0.9, and 0.5 by default. Planted copies are checked at that setting first. If one is missed, nothing is scanned and the exit code is 2.
- A line that may hold a password or token is not printed. The check goes by common words and key forms, and it can miss one. Other changed lines are printed, so treat the report as project text.
- Exact copies are listed once. For copies inside one folder use `count.py report`.
- A near-copy is not a copy. It does not change the verdicts or the exit code of `--b`.

## What it does not do

- It does not fetch, ask GitHub, delete, move or merge anything.
- It does not see files made in B since B was counted. That can only make a file look missing, not present.
- It does not compare empty folders, permissions or dates. Links in A are counted and not followed.
- It does not match a Git LFS file to its pointer, or a file changed by another Git filter.
- A similarity is an estimate from 64 values, so a pair near the threshold can be missed. Files under 25 words are paired only as `format` or true/false pairs.
- Near-copies cover text files up to 32 MB. UTF-16 files, package folders and cache folders are left out. A tree of tens of thousands of text files can take several minutes.
