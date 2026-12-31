# Chunk packets

Use `chunk_packets.py` when every line of a tree must reach some reader, or when a packet must hold an exact line range. It cuts files by line count and writes Markdown packets of numbered lines, in the same form as [code packets](packets.md).

- Use it for a mass read of an extracted archive or a whole project, where each reader gets one part.
- Use `folder_packet.py` instead for an overview. It shows only the start of each file. See [packets in detail](packets.md).
- Use [`doc_packets.py`](doc-packets.md) instead when each document should arrive whole, under an id you can check answers against.
- Use [whole-file packets](job-packets.md) when listed files must arrive complete for a checked job.

Bare Agents has a different script with the same name, `chunk_packets.py`. The options differ, so check which one a command means by its folder.

- Use this one for a whole-tree read. It counts coverage and links each part to the next, but it clips any line over 240 characters.
- Use the Bare Agents one for many packets from a `--spec` file, for JSON packets, or when long lines must stay whole. See [slice packets](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/plugins/bare-agents/skills/datasets-frontier-bare-agents/references/slice-packet.md).

Each command gives its script as `"${CLAUDE_SKILL_DIR}/scripts/NAME.py"`, so it runs from any folder. Claude Code fills that name in on the skill page only. When you run it by hand, substitute the skill folder's full path, or set a shell variable of that name first. In a clone the skill folder is `plugins/prefetch/skills/datasets-frontier-prefetch`. Use `python3` instead of `python` on Linux and macOS.

## Cost and authority

- **Free steps** are building and inspecting packets. The script runs locally with no model calls and no network requests. It starts no agents.
- **Have the user's approval** to read the project and to write the output folder. The output must be outside the project.
- **Get authority** before you send packets to agents or a service. A whole tree makes many packets: read `packets` and `bytes` in the summary row and agree the budget first.

## Cut a whole tree

```bash
python -I -B "${CLAUDE_SKILL_DIR}/scripts/chunk_packets.py" --root project --chunk-lines 300 --include "*.py" --include "docs/**" --out-dir WORK/packets
```

- `--chunk-lines N` cuts every matching text file under `--root` into packets of at most N lines.
- `--include GLOB` limits the files. A pattern with no slash is matched against the file name, as in `*.py`. A pattern with a slash is matched against the path under the root, where `**` spans folders, as in `docs/**`. Repeat it for more. Without it every text file is cut.
- `--out-dir` must be a new or empty folder outside `--root`. The script creates it.
- Each packet is named for its file and line range: `src/a.py` lines 301-600 becomes `src_a.py_L301-600.md`. Line numbers are padded so the parts of one file sort in order. A name taken from a path of over 100 characters keeps the end of the path behind a short hash, so a deep tree cannot pass the file-name limit. The `file` field of the row and the packet's second line give the whole path.
- Each packet says `part i of n` on its second line and names the packets that hold the previous and next parts on its third.
- The cut is by line count, not by meaning. A function may start in one part and end in the next, so tell a reader to say when its part ends mid-way.

Repeat shared lines at the top of every packet with `--context`. Give a path under the root, with or without a range.

```bash
python -I -B "${CLAUDE_SKILL_DIR}/scripts/chunk_packets.py" --root project --chunk-lines 300 --include "*.py" --context docs/glossary.md --context src/types.py:1-40 --out-dir WORK/packets
```

The context counts towards each packet's size.

## One exact range

```bash
python -I -B "${CLAUDE_SKILL_DIR}/scripts/chunk_packets.py" --root project --slice src/a.py:1-120 --context tests/test_a.py --out WORK/a.md
```

- `--slice FILE:START-END` shows exactly those lines, with nothing added either side. A path alone means the whole file. Repeat it for more ranges in the one packet.
- `--context` adds labelled supporting lines below them, such as the tests of that code.
- `--out` must be outside `--root`. Its folder is created. An existing file is replaced only when it is a chunk packet.

## What it prints

The script prints one JSON row for each packet. Add `--jsonl` to get each row as a line when its packet is written.

- A packet row has `file`, `start`, `end`, `part`, `parts`, `out`, `bytes` and `clipped_lines`.
- Tree mode ends with a row where `summary` is true. It holds `files`, `packets`, `lines`, `bytes` and `largest_bytes`, and counts what was left out: `secrets_skipped`, `links_skipped`, `special_skipped`, `binary_skipped`, `empty_skipped` and `unreadable_skipped`. `links_skipped` counts linked files and linked folders, so one of them can stand for a whole subtree. `special_skipped` counts named pipes, sockets and devices. `unreadable` names up to 20 of the files that could not be read. `invalid_utf8` counts files shown with replacement characters.
- Check coverage with `lines`: it is the total number of lines in the files that were cut, and every one of them is in exactly one packet. It counts lines, not characters. `clipped_lines` counts the lines that are not shown whole, and `clipped_files` names up to 20 of their files. When it is not 0, readers have not seen all of the text.
- Lines end at a line feed. A file with only carriage returns between its lines, or a minified file, is one line.
- A `--slice` row has `slices`, `context`, `lines` and `clipped_lines`.
- Exit 0 means every packet was written. Exit 2 means the input was refused, and the reason is on standard error.

## Limits and refusals

- `--max-bytes` is the size limit of each packet, context included. The default is 72,000. A packet over it stops the run before anything is written. Lower `--chunk-lines`, shorten the context or raise the limit.
- A file that changes while the packets are being written stops the run part-way. The message names the file and says how many packets are already in `--out-dir`. Run again with a new `--out-dir`.
- A line over 240 characters is clipped. The heading says so, and `clipped_lines` counts such lines. Open the file for the rest of such a line.
- A file or folder whose name looks like a secret is never opened, and package and cache folders are skipped. `--chunk-lines` skips every link, to a file or to a folder, and anything that is not a regular file. `--slice` and `--context` follow a link only to a file inside the root whose real name does not look like a secret, and show it under that real name. These are the name rules of `packet.py`: names are screened and contents are not, so check a tree for secrets in ordinary files before you share its packets.
- A range outside the file, a path outside the root, a missing file and a binary file are each refused for `--slice` and `--context`.
- The packets are copies. The files themselves are the truth, so recheck a finding against the file on disk before you act on it.
