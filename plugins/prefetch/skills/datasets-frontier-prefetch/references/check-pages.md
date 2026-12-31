# Check a finished page

Use `check_pages.py` before you hand over a guide, a plan or a report. It checks two things:

- every file and folder the page names in code marks exists
- every phrase the page quotes is in the source it names.

It reads only. It makes no model calls, uses no network and writes nothing. It never prints a quote or a line of a source, only line numbers, so its report is safe to share when the sources are private. It does print the names of files and keys.

## Run it

The command gives its script as `"${CLAUDE_SKILL_DIR}/scripts/NAME.py"`, so it runs from any folder. Claude Code fills that name in on the skill page only. When you run it by hand, substitute the skill folder's full path, or set a shell variable of that name first. If the shell cannot find `python`, use `python3`.

```sh
python -I -B "${CLAUDE_SKILL_DIR}/scripts/check_pages.py" "docs/plan.md" --root "." --source NOTES="WORK/notes.md" --trace
```

With this line on the page, the quote has to be on line 12 of `WORK/notes.md`, and `src/app.py` has to exist under the root:

```text
The owner said "ship on Friday" (NOTES:12), so `src/app.py` is frozen.
```

| Exit | Meaning |
| --- | --- |
| 0 | Every tested path and quote was found. |
| 1 | One or more were not. Each is listed with its line on the page. |
| 2 | Cannot decide. A page, folder, index, list or given source cannot be read, or has a secret-looking name. |

## Check the paths

Paths are checked by default. A path counts when it is in code marks and has a slash, a file extension or a leading dot. Fenced blocks are skipped, in lists and block quotes too.

- `--root FOLDER` looks under that folder. Without a place to look, the page's own folder is used.
- `--list FILE` looks in a saved list, one path a line. Make one with `git ls-files` when the repository is not on this computer. Save it as UTF-8. Capital letters do not matter in a list.
- `--index FOLDER INDEX` uses an index made by `count.py build FOLDER INDEX`, so a big folder is not walked again. Build the index again if files have been added.
- `--skip REGEX` leaves out names that are not paths, such as `--skip "^/plugin"` for a slash command or `--skip "^WORK/"` for a placeholder.

The first three can be repeated and mixed, and a path passes when any place has it. A path found only deeper down is a note, not a failure. A line number after a name, as in `src/app.py:80`, is ignored here.

Secret-looking names, patterns such as `tools/*.py` and paths on another computer are counted but not tested.

## Check the quotes

Giving `--source`, `--quotes-from` or `--every-quote` turns this on. `--check quotes` or `--check both` does the same.

A quote names its source in its own paragraph, list item or table row, in one of these ways:

| On the page | Source |
| --- | --- |
| `(KEY:12)`, `(KEY:12-14)`, `(KEY)`, `[KEY]` or `[KEY, OTHER]` | The file given with `--source KEY=FILE` |
| A path in code marks or alone in brackets, with or without `:12` | That file |
| A Markdown link to a file | That file, starting from the page's folder |
| Nothing | Any `--quotes-from FILE` |

The page is never its own source, unless you give it with `--source` or `--quotes-from`. A citation straight after a quote is its only source. Otherwise any source named in the paragraph will do. When a line is cited, the words must be on it. `--near 1` allows one line either side.

The words must match exactly. Spacing, line wraps, curly quote marks, escaped quotes in CSV or JSON, and Markdown bold do not matter. Letter case does, unless you add `--ignore-case`. A quote with `...` in it is checked piece by piece, short pieces included.

A quote that names no source is counted and passes. Add `--every-quote` to make it fail. Quotes under four characters are counted and not tested. `--min-quote N` changes that. `--trace` also prints where each found quote is.

## What it does not do

- It does not say whether a page is right, or whether a quote is fair or given to the right person. It proves only that the words are there.
- It does not check a claim that is not in quote marks, or an indented block quote.
- It does not check links or web addresses, or paths outside code marks.
- It cannot match a quote you changed with `[brackets]`, or one with an opening mark and no closing mark.
- It does not check that the pieces of a quote with `...` are in order.
- It cannot test a Windows path such as `C:\work\a.md` on Linux or macOS, and reports it as not found. Use `--skip`.
- It follows links. A link inside the root that leads outside it counts as found, and can be a quote's source, unless it leads to a secret-looking name.
- It cannot match an accented letter or a curly mark between a UTF-8 file and one saved another way. Save both as UTF-8.
- It does not fix the page.

To check quotes in a reader's answers against a packet, use `questions.py check`. To recheck one line of a live index, use `bridge.py confirm`.
