# Check the rows agents hand back

`rows_check.py` checks a batch of answers by script before you build anything on them. It has two modes: rows checked against the list of documents the agents were given, and quoted items checked against the cited file and line. It starts no agent and uses no network.

Give it answer files, or a folder. A folder stands for the `*.answer.md` files in it, which is how `run_oneshot.py` names its answers.

## Rows against an id list

Ask each agent for lines like these, one `DOC` row for every document and a `FIND` row for each quote:

```text
DOC | D01 | keep | a note about the gate
FIND | D01 | "The gate opens at nine." | the opening time
```

Then run this. Replace `WORK` with the full path of your work folder. If `python` is not found, use `python3`.

```sh
python -I -B "${CLAUDE_SKILL_DIR}/scripts/rows_check.py" "WORK/answers" --ids "WORK/ids.tsv" --once DOC --quote FIND:3 --allow DOC:3=keep,park,drop --out "WORK/good.tsv" --retry "WORK/retry.tsv"
```

Prefetch's [`doc_packets.py`](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/plugins/prefetch/skills/datasets-frontier-prefetch/references/doc-packets.md) writes the packets and an `ids.tsv` in this form. You can also write the list yourself. `ids.tsv` is tab-separated. Its header needs `id` and `path`, and should have `sha256`, the SHA-256 of each document when its packet was built. Other columns are ignored. A path is taken from the folder that holds the list.

| Rule | What must hold |
| --- | --- |
| `--once TAG` | Every id has exactly one `TAG` row across all the answers. |
| `--quote TAG:CELL` | That cell is in the id's document, word for word. Case, quote marks, Markdown marks and spacing are ignored. A quote cut inside a word or a number fails, except in scripts written without spaces, such as Chinese. |
| `--allow TAG:CELL=a,b,c` | That cell is one of the values. |
| `--timed TAG:CELL` | That cell holds a clock time or a date such as `2026-12-11`. |

- A bullet, a list number, a `>`, a table row, code marks and a bold tag are read as rows. Any other line is prose and is not checked, so compare the row count it prints with what you expect.
- Cells count from 1, so the first cell after the id is 3. Write a bar inside a cell as `\|`.
- A row with an id that is not in the list is always a problem.
- `--near` accepts a quote when at least 80% of its five-word runs are in the document. Without it such a quote is reported as `QUOTE ONLY NEAR`.
- `--out` writes the rows that hold. A row with a problem is left out, never repaired.
- `--retry` writes a new id list with only the ids that failed. It keeps their digests.
- When the list has `sha256`, `--quote` stops with exit 2 if a document changed after its packet was built. Rebuild the packet and ask again.

## Items against a file and line

Ask for lines in this form. The last three cells are optional.

```text
ITEM | src/gate.py:12 | exact words | state | output | summary
```

```sh
python -I -B "${CLAUDE_SKILL_DIR}/scripts/rows_check.py" "WORK/answers" --items --root "PROJECT" --out "WORK/items.tsv" --rejects "WORK/rejects.tsv"
```

`PROJECT` is the folder the paths are in. An item is confirmed when its words are on the cited line or within two lines of it. Each rejected line is printed with a reason:

| Reason | Meaning |
| --- | --- |
| `fields` | There is no path or no quote, or a bar has no space around it. |
| `loc` | The second cell does not end in `:` and a line number from 1 up. |
| `no file` | The file cannot be read. |
| `outside root` | The path leads out of `--root`. It was not opened. |
| `secret` | The name looks like a secret. It was not opened. |
| `quote` | The words are not near that line. |

## Exit codes

| Exit | Meaning |
| --- | --- |
| 0 | Everything holds. |
| 1 | At least one problem was found and printed. |
| 2 | Nothing could be decided. An input could not be read, a document changed, a rule was wrong, no row was found, or an output file already exists. |

## What it does not do

- It does not judge meaning. A true quote can sit beside a wrong summary, so read the claims you will act on.
- It does not check that a time mark is the right one, only that there is one.
- It checks digests only for documents that a `--quote` row names, and only when the list has `sha256`.
- It does not build packets or `ids.tsv`, rerun agents or change an answer.
- It writes only the files you name, and never over an existing file. Secret values it recognises are shown as `<h:` and a short digest. Keep the outputs private all the same.
