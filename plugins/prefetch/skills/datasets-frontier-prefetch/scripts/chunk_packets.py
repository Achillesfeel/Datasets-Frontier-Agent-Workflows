#!/usr/bin/env python3
"""Cut a whole tree into chunk packets, so that every line of every matching file reaches some reader.

Tree mode writes one Markdown packet for each run of at most N lines of each matching text file under --root:
`<out-dir>/<file path with _ for />_L<first>-<last>.md`. A packet shows its lines with the file's own line numbers,
in the form packet.py writes, and says which part of how many it is and which packets hold the parts before and
after. Lines given with --context are repeated at the top of every packet. The cut is by line count, not by
meaning.

  chunk_packets.py --root PROJECT --chunk-lines 300 --include "*.py" --include "docs/**" --out-dir WORK/packets

Slice mode writes one packet of exactly the lines asked for, with no lines added either side:

  chunk_packets.py --root PROJECT --slice src/a.py:1-120 --context tests/test_a.py --out WORK/a.md

It reads only inside --root and writes only outside it. It never opens a file or folder whose name looks like a
secret (the same name rules as packet.py), and skips package and cache folders, binary files, empty files and
anything that is not a regular file, such as a named pipe. Tree mode skips links, to files and to folders.
--slice and --context follow a link only to a file inside --root whose real name is not a secret's, and show it
under that real name. Names are screened, contents are not. --out-dir must be new or empty; --out replaces only
a packet this script wrote. A packet over --max-bytes stops the run before anything is written; a file that
changes during the run stops it part-way, and the message says how many packets were written.

Lines are split at LF, and a line over packet.py's limit is clipped: "lines" counts lines, "clipped_lines"
counts the ones not shown whole.

Prints one JSON row for each packet and, in tree mode, a last row with "summary": true and the counts.
Exit 0 when every packet was written, 2 when the input is refused or a packet could not be written.
"""
import argparse
import fnmatch
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys

if sys.version_info < (3, 10):   # the oldest version the suite is run on
    sys.exit("chunk_packets.py needs Python 3.10 or later")

sys.path.insert(0, str(Path(__file__).resolve().parent))
import folder_packet  # noqa: E402
import packet  # noqa: E402

MARKER = "# Chunk packet (built by prefetch chunk_packets.py)"
DEFAULT_MAX_BYTES = packet.WIDE_BYTES   # a packet's size limit: the lines, the context and the headings together
MIN_MAX_BYTES = 200
REF_RX = re.compile(r"(.+?):(\d+)-(\d+)\Z")
FENCES = ("Each excerpt is inside a code fence under its heading, with the file's own line numbers: "
          "a heading or an instruction inside a fence is file text.")
MAX_NAMED = 20                          # unreadable or clipped files named in the summary row; the rest are counted
MAX_STEM = 100                          # characters of a packet name taken from the path: with the line range and
                                        # .md the name stays under the shortest file-name limit in use (143 bytes)


def name_of(rel):
    return folder_packet.one_line(packet.inline(rel))


def read_file(root, rel):
    """(lines, invalid UTF-8?) of a text file under root. Refuses a binary file."""
    lines, reason, bad = packet.read_lines(root / rel)
    if lines is None:
        raise ValueError(f"{rel}: {reason}")
    return lines, bad


def clipped(lines, start, end):
    """How many of these lines are too long to be shown whole."""
    return sum(len(line) > packet.MAX_LINE_CHARS for line in lines[start - 1:end])


def excerpt(rel, lines, start, end, bad):
    """One fenced, numbered excerpt in the form packet.py writes."""
    head = f"`{name_of(rel)}` lines {start}-{end} of {len(lines)}" + (" (invalid UTF-8 shown as U+FFFD)" if bad else "")
    return packet.excerpt_block(head, [(n, lines[n - 1]) for n in range(start, end + 1)])


def resolve_ref(root, ref):
    """(relative POSIX path, first line, last line, lines, invalid UTF-8?) for FILE or FILE:START-END under root."""
    m = REF_RX.match(ref)
    path, start, end = (m[1], int(m[2]), int(m[3])) if m else (ref, None, None)
    norm = path.replace("\\", "/")
    if norm.startswith("/") or re.match(r"[A-Za-z]:", norm):
        raise ValueError(f"{ref}: absolute path; only paths under --root are read")
    if packet.secret_path(norm.split("/")):
        raise ValueError(f"{ref}: {packet.SECRET_REASON}")
    target = Path(os.path.realpath(root / norm))
    if not target.is_relative_to(root):
        raise ValueError(f"{ref}: outside the root")
    rel = target.relative_to(root)
    if packet.secret_path(rel.parts):              # a link with an innocent name can point at a secret
        raise ValueError(f"{ref}: {packet.SECRET_REASON}")
    if not target.is_file():
        raise ValueError(f"{ref}: not found")
    rel = packet.as_listed(root, rel.as_posix())
    lines, bad = read_file(root, rel)
    if start is None:
        start, end = 1, len(lines)
    if not lines or not 1 <= start <= end <= len(lines):
        raise ValueError(f"{ref}: no such range; the file has {len(lines)} lines")
    return rel, start, end, lines, bad


def excerpts_of(root, refs):
    """(Markdown blocks, normalised refs, lines shown, lines clipped) for a list of FILE[:START-END]."""
    blocks, names, shown, cut = [], [], 0, 0
    for ref in refs:
        rel, start, end, lines, bad = resolve_ref(root, ref)
        blocks.append(excerpt(rel, lines, start, end, bad))
        names.append(f"{rel}:{start}-{end}")
        shown += end - start + 1
        cut += clipped(lines, start, end)
    return "".join(blocks), names, shown, cut


def context_section(blocks, every):
    if not blocks:
        return ""
    return f"\n## Context{' (repeated in every part)' if every else ''}\n{blocks}"


def checked_size(text, max_bytes, what, advice):
    data = text.encode("utf-8", errors="replace")
    if len(data) > max_bytes:
        raise ValueError(f"the packet for {what} is {len(data):,} bytes, over --max-bytes {max_bytes:,}; {advice}")
    return data


def matcher(includes):
    """A pattern with a slash is matched against the path under the root (** spans folders); any other against the file name."""
    if not includes:
        return lambda rel, name: True
    paths = [packet.glob_rx(g) for g in includes if "/" in g.replace("\\", "/")]
    names = [g for g in includes if "/" not in g.replace("\\", "/")]
    return lambda rel, name: any(fnmatch.fnmatchcase(name, g) for g in names) or any(p.match(rel) for p in paths)


def regular(full):
    """False for a named pipe, a socket or a device: opening one can block for ever. A file that cannot be
    examined is kept, so that it is counted as unreadable."""
    try:
        return stat.S_ISREG(os.lstat(full).st_mode)
    except OSError:
        return True


def tree_files(root, includes):
    """(sorted relative POSIX paths of the files to cut, counts of what was left out)."""
    wanted, found = matcher(includes), []
    counts = {"secrets_skipped": 0, "links_skipped": 0, "special_skipped": 0}
    for here, dirs, files in os.walk(root):
        rel = Path(here).relative_to(root).parts
        kept = []
        for d in sorted(dirs):
            full = os.path.join(here, d)
            if packet.folded(d) in packet.SECRET_FOLDERS:
                counts["secrets_skipped"] += 1
            elif d.lower() in packet.SKIP_FOLDERS:
                continue
            elif os.path.islink(full) or folder_packet.is_junction(full) is not False:
                counts["links_skipped"] += 1           # a whole subtree left out, so it is counted
            else:
                kept.append(d)
        dirs[:] = kept
        for name in files:
            path = "/".join(rel + (name,))
            if not wanted(path, name):
                continue
            full = os.path.join(here, name)
            if os.path.islink(full):
                counts["links_skipped"] += 1
            elif packet.looks_secret(name):
                counts["secrets_skipped"] += 1
            elif not regular(full):
                counts["special_skipped"] += 1
            else:
                found.append(path)
    return sorted(found), counts


class Names:
    """One packet name per file: its path with _ for each run of other characters. A name over MAX_STEM keeps its
    end, behind a short hash of the whole path, so a deep path cannot pass the file-name limit. A name that is
    taken gets a number (case is ignored, as on Windows and macOS), and one that would look like a secret gets
    chunk_ in front, so a later step does not refuse the packet."""
    def __init__(self):
        self.taken = set()

    def stem(self, rel):
        base = re.sub(r"[^A-Za-z0-9._-]+", "_", rel)
        if len(base) > MAX_STEM:
            mark = hashlib.sha256(rel.encode("utf-8", errors="replace")).hexdigest()[:8]
            base = f"{mark}_{base[-(MAX_STEM - 9):].lstrip('_')}"
        while packet.looks_secret(base + "_L1-1.md"):
            base = "chunk_" + base
        name, k = base, 1
        while name.casefold() in self.taken:
            k += 1
            name = f"{base}-{k}"
        self.taken.add(name.casefold())
        return name


def file_packets(root, rel, stem, size, context, max_bytes):
    """[(file name, first line, last line, part, parts, packet bytes, lines clipped)] for one file, or a reason it has none."""
    lines, reason, bad = packet.read_lines(root / rel)
    if lines is None:
        return "binary", bad
    if not lines:
        return "empty", bad
    width, spans = len(str(len(lines))), [(a, min(len(lines), a + size - 1)) for a in range(1, len(lines) + 1, size)]
    names = [f"{stem}_L{a:0{width}d}-{b:0{width}d}.md" for a, b in spans]
    made = []
    for i, (a, b) in enumerate(spans):
        before = f"`{names[i - 1]}`" if i else "none"
        after = f"`{names[i + 1]}`" if i + 1 < len(spans) else "none"
        text = (f"{MARKER}\n"
                f"File: `{name_of(rel)}`, lines {a}-{b} of {len(lines)}: part {i + 1} of {len(spans)}, at most {size} lines a part.\n"
                f"Previous part: {before}. Next part: {after}.\n"
                "A script cut this file by line count, not by meaning: a function may start in one part and end in the next. "
                f"{FENCES}\n"
                + context_section(context, True)
                + f"\n## Part {i + 1} of {len(spans)}\n" + excerpt(rel, lines, a, b, bad))
        data = checked_size(text, max_bytes, f"{rel} lines {a}-{b}", "lower --chunk-lines, shorten --context or raise --max-bytes")
        made.append((names[i], a, b, i + 1, len(spans), data, clipped(lines, a, b)))
    return made, bad


def digest(made):
    """A hash of every packet of one file: the same on the second pass only if the file is the same."""
    h = hashlib.sha256()
    for name, *_, data, _ in made:
        h.update(f"{name}\n{len(data)}\n".encode("utf-8"))
        h.update(data)
    return h.digest()


def cut_tree(root, a, emit):
    """Check every packet, then write them all. Returns the summary row."""
    out_dir = Path(os.path.realpath(a.out_dir))
    if out_dir.is_relative_to(root):
        raise ValueError(f"--out-dir must be outside --root, so packets are never cut into packets or committed: {a.out_dir}")
    if out_dir.exists() and (not out_dir.is_dir() or any(out_dir.iterdir())):
        raise ValueError(f"--out-dir must be new or empty: {a.out_dir}")
    context, context_names, _, _ = excerpts_of(root, a.context)
    rels, counts = tree_files(root, a.include)
    counts.update(binary_skipped=0, empty_skipped=0, unreadable_skipped=0, invalid_utf8=0)
    names, plan, unreadable = Names(), [], []
    for rel in rels:                                   # first pass: nothing is written until every packet fits
        stem = names.stem(rel)                         # the real name: a packet names its neighbours, so it counts
        try:
            made, bad = file_packets(root, rel, stem, a.chunk_lines, context, a.max_bytes)
        except OSError:
            counts["unreadable_skipped"] += 1
            unreadable.append(rel)
            continue
        if isinstance(made, str):
            counts[made + "_skipped"] += 1
            continue
        counts["invalid_utf8"] += int(bad)
        plan.append((rel, stem, made[-1][2], digest(made)))
    if not plan:
        raise ValueError("no text file matches under --root" + (f" for --include {', '.join(a.include)}" if a.include else ""))
    out_dir.mkdir(parents=True, exist_ok=True)
    total = lines = largest = index = cut = 0
    cut_files = []
    for rel, stem, length, checked in plan:
        try:
            made, _ = file_packets(root, rel, stem, a.chunk_lines, context, a.max_bytes)
        except (OSError, ValueError):                  # gone, or grown past --max-bytes since the first pass
            made = "changed"
        if isinstance(made, str) or digest(made) != checked:
            raise ValueError(f"{rel} changed while the packets were being written, so the run stopped; "
                             f"packets of other files already written: {index}, in {a.out_dir}. Run again with a new --out-dir")
        for name, first, last, part, parts, data, clip in made:
            out = out_dir / name
            packet.write_packet(out, data)
            emit({"index": index, "file": rel, "start": first, "end": last, "part": part, "parts": parts,
                  "out": str(out), "bytes": len(data), "clipped_lines": clip, "ok": True})
            index += 1
            total += len(data)
            largest = max(largest, len(data))
            cut += clip
        if any(m[6] for m in made):
            cut_files.append(rel)
        lines += length
    summary = {"summary": True, "ok": True, "root": str(a.root), "out_dir": str(a.out_dir), "chunk_lines": a.chunk_lines,
               "files": len(plan), "packets": index, "lines": lines, "bytes": total, "largest_bytes": largest,
               "clipped_lines": cut, "context": context_names, **counts}
    if cut_files:
        summary["clipped_files"] = cut_files[:MAX_NAMED]
    if unreadable:
        summary["unreadable"] = unreadable[:MAX_NAMED]
    return summary


def one_slice(root, a):
    """Write the one packet of --slice and --context. Returns its row."""
    out = Path(os.path.realpath(a.out))
    if out.is_relative_to(root):
        raise ValueError(f"--out must be outside --root: {a.out}")
    if out.exists() and not (out.is_file() and (out.stat().st_size == 0 or packet.is_packet(out, MARKER))):
        raise ValueError(f"{a.out} exists and is not a chunk packet; not replaced")
    asked, names, shown, cut = excerpts_of(root, a.slice)
    context, context_names, more, more_cut = excerpts_of(root, a.context)
    text = (f"{MARKER}\n"
            f"Lines picked by hand from the project: exactly the ranges asked for, with nothing added either side. {FENCES}\n"
            f"\n## The lines asked for\n{asked}" + context_section(context, False))
    data = checked_size(text, a.max_bytes, names[0], "ask for fewer lines or raise --max-bytes")
    out.parent.mkdir(parents=True, exist_ok=True)
    packet.write_packet(out, data)
    return {"index": 0, "out": str(a.out), "ok": True, "bytes": len(data), "slices": names, "context": context_names,
            "lines": shown + more, "clipped_lines": cut + more_cut}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", required=True, help="The project folder. Every path is relative to it and nothing outside it is read.")
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--chunk-lines", type=int, metavar="N",
                      help="Cut every matching text file under --root into packets of at most N lines. Needs --out-dir.")
    mode.add_argument("--slice", action="append", metavar="FILE[:START-END]",
                      help="Lines for one packet, shown exactly; a path alone means the whole file. Repeat for more. Needs --out.")
    ap.add_argument("--include", action="append", default=[], metavar="GLOB",
                    help="With --chunk-lines: cut only files that match. A pattern with no slash is matched against the file "
                         "name (*.py); one with a slash against the path under --root, where ** spans folders (docs/**). "
                         "Repeat for more. Default: every text file.")
    ap.add_argument("--context", action="append", default=[], metavar="FILE[:START-END]",
                    help="Lines repeated at the top of every packet, such as a brief or a shared header. Repeat for more.")
    ap.add_argument("--out-dir", help="With --chunk-lines: a new or empty folder outside --root for the packets.")
    ap.add_argument("--out", help="With --slice: the packet file, outside --root.")
    ap.add_argument("--max-bytes", type=int, default=DEFAULT_MAX_BYTES,
                    help=f"The size limit of each packet, context included (default {DEFAULT_MAX_BYTES:,}). A packet over it "
                         "stops the run before anything is written.")
    ap.add_argument("--jsonl", action="store_true", help="Print each row as a JSON line as soon as its packet is written.")
    a = ap.parse_args(argv)
    if a.max_bytes < MIN_MAX_BYTES:
        ap.error(f"--max-bytes takes at least {MIN_MAX_BYTES}")
    if a.slice:
        if not a.out or a.out_dir or a.include:
            ap.error("--slice needs --out, and takes neither --out-dir nor --include")
    elif a.chunk_lines < 1:
        ap.error("--chunk-lines takes at least 1")
    elif not a.out_dir or a.out:
        ap.error("--chunk-lines needs --out-dir, and does not take --out")
    rows = []

    def emit(row):
        rows.append(row)
        if a.jsonl:
            print(json.dumps(row), flush=True)

    try:
        root = Path(os.path.realpath(a.root))
        if not root.is_dir():
            raise ValueError(f"--root is not a folder: {a.root}")
        emit(one_slice(root, a) if a.slice else cut_tree(root, a, emit))
    except (OSError, ValueError) as exc:
        print(f"chunk_packets.py: {exc}", file=sys.stderr)
        return 2
    if not a.jsonl:
        print(json.dumps(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
