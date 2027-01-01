#!/usr/bin/env python3
"""What is in a folder: how much, where, and which files are the same.

  files.py FOLDER                    size by folder and by kind, and identical files
  files.py FOLDER --against OTHER    which files of FOLDER are also in OTHER, whatever they are called, and which exist only here
"""
import argparse
import collections
import hashlib
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def walk(root):
    for at, folders, names in os.walk(root):
        folders[:] = [f for f in folders if f != ".git"]
        for n in names:
            p = os.path.join(at, n)
            if not os.path.islink(p):
                yield p, os.path.getsize(p)


def digest(p):
    h = hashlib.sha256()
    try:
        with open(p, "rb") as f:
            while b := f.read(1 << 20):
                h.update(b)
        return h.hexdigest()
    except OSError:
        return None


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    ap.add_argument("--against", metavar="OTHER")
    a = ap.parse_args()
    for directory in (a.folder, a.against):
        if directory is not None and not os.path.isdir(directory):
            ap.error(f"not a directory: {directory}")
    mine, other = list(walk(a.folder)), list(walk(a.against)) if a.against else []
    sizes = collections.Counter(s for _, s in mine)
    theirs = {s for _, s in other}
    need = [p for p, s in mine if s and (s in theirs if a.against else sizes[s] > 1)] + [p for p, s in other if s and s in sizes]
    with ThreadPoolExecutor(8) as pool:
        sums = dict(zip(need, pool.map(digest, need)))
    rel = lambda p: os.path.relpath(p, a.folder)  # noqa: E731
    if a.against:
        there = {sums[p] for p, _ in other if sums.get(p)}
        other_has_empty = 0 in theirs
        only = [p for p, s in mine if (s or not other_has_empty) and sums.get(p) not in there]
        print(f"{len(mine) - len(only)} of {len(mine)} files are also in {a.against}\n{len(only)} are only here:")
        print("\n".join(rel(p) for p in only[:200]))
        return
    print(f"{len(mine):,} files, {sum(s for _, s in mine) / 1e6:,.1f} MB\n")

    def top_folder(p):
        first, separator, _ = rel(p).partition(os.sep)
        return first if separator else "."

    for title, key in (("folder", top_folder), ("kind", lambda p: Path(p).suffix.lower() or "none")):
        n, size = collections.Counter(), collections.Counter()
        for p, s in mine:
            group = key(p)
            n[group] += 1
            size[group] += s
        print(f"by {title}\n" + "\n".join(f"{s / 1e6:>10,.1f} MB {n[k]:>8,}  {k}" for k, s in size.most_common(15)) + "\n")
    groups = collections.defaultdict(list)
    for p, s in mine:
        if sums.get(p):
            groups[sums[p]].append((s, p))
    twice = sorted((g for g in groups.values() if len(g) > 1), key=lambda g: -g[0][0] * (len(g) - 1))
    print(f"identical files: {sum(g[0][0] * (len(g) - 1) for g in twice) / 1e6:,.1f} MB could go")
    print("\n".join(f"{g[0][0] / 1e6:>10,.2f} MB x{len(g)}  {'  =  '.join(rel(p) for _, p in g[:4])}" for g in twice[:20]))


if __name__ == "__main__":
    main()
