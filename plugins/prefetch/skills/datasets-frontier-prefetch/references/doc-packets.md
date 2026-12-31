# Whole-document packets

Use `doc_packets.py` when every document of a folder or repository must reach a reader that has no tools, and each answer must be traceable to its file. Each different text goes in once, whole, under an id such as `D07`.

- Use `chunk_packets.py` instead when files are longer than one packet, or a reader needs line numbers. See [chunk packets](chunk-packets.md).
- Use `folder_packet.py` for an overview. It shows only the start of each file. See [packets in detail](packets.md).

## Build the packets

```bash
python -I -B "${CLAUDE_SKILL_DIR}/scripts/doc_packets.py" project --tracked --out WORK/doc-packets
```

Claude Code fills in `${CLAUDE_SKILL_DIR}` on the skill page only. By hand, give the skill folder's full path. Use `python3` on Linux and macOS.

- `--out` must be a new folder outside the one being read.
- `--tracked` takes only the files Git tracks. Without it the whole folder is walked. `--index INDEX` reads the file list from a `count.py` index instead.
- `--include GLOB` limits the files, as in `*.md` or `docs/**`. Repeat it for more.
- `--plan` shows the packets and their sizes and writes nothing. Run it first, and agree the budget before you send packets to agents.
- `--max-bytes` is the text in each packet, 170,000 by default. The table of files is extra. `--max-packets N` refuses a run that would need more.
- `--json` prints one JSON object in place of the text report.

## What you get

- `NAME--p1.md`, `NAME--p2.md` and so on. Each has a table of the files, then its documents between `===== D07 | path | bytes | WHOLE TEXT =====` and `===== END D07 =====`.
- `ids.tsv`, with the columns `id`, `path`, `bytes`, `sha256`, `packet` and `shown`. Ask each reader for rows such as `DOC | D07 | keep | reason`, and check them against this file.
- `not-shown.tsv`, only when the table is over 20,000 bytes. Each packet then lists its own files only.

Files under one top folder stay in one packet when they fit. `--area-depth 2` keeps second-level folders together, which suits a repository with one large top folder.

## What is not shown whole

- **The same text again** is named beside the id that shows it. Line endings are ignored.
- **An older near-copy** of 5,000 bytes or more, with 85% or more of its lines in a newer file, is shown as only the lines the newer file lacks, up to 140 of them. With `--tracked`, "older" goes by the last commit, because a clone gives every file the same time.
- **A document over `--max-bytes`** is cut at a line end. The packet, `ids.tsv` and the report all say so. No reader sees the rest, so raise the limit or use `chunk_packets.py` for that file.
- **Secret values** are masked as `<h:HASH len=N>`. The mask goes by shape, so it also hides commit ids, file hashes and some code, such as `token = get_token()`. Use `--no-mask` only when you know no file holds a secret.
- **Bytes that are not UTF-8 or UTF-16** are shown as `�`, and the document's first line says so. `sha256` is of the file as it is on disk.
- **Named, not shown:** empty files, lock and minified files, files that are not text, links, submodules (with `--tracked`), and names that look like a secret, which are never opened. Package and cache folders are skipped and not named.

## What it does not do

- It starts no agents, calls no model and makes no network request. It writes only the new `--out` folder and never deletes.
- It does not check the answers. Bare Agents' [`rows_check.py`](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/plugins/bare-agents/skills/datasets-frontier-bare-agents/references/rows-check.md) checks them against `ids.tsv`.
- It does not prove that a packet holds no secret. The mask knows common shapes only, so look before you share packets.

Exit 0 means the packets were written. Exit 1 means they were written but a file or folder could not be read, and the table names it. Exit 2 means the run was refused and gives the reason.
