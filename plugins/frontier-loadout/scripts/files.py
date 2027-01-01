#!/usr/bin/env python3
"""What is in a folder: how much, where, and which files are the same.

  files.py FOLDER                    size by folder and by kind, and identical files
  files.py FOLDER --page             one page on what is in it: the folders, the kinds, and the top of each file
  files.py FOLDER --against OTHER    which files of FOLDER are also in OTHER, whatever they are called, and which exist only here
"""
import argparse
import collections
import hashlib
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import lane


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


def page(root):
    """What someone who has never seen it needs, in at most 20,000 characters. The top of a file is shown for those nearest the front."""
    rows = sorted((os.path.relpath(p, root).replace(os.sep, "/"), s) for p, s in walk(root) if not lane.SKIP.search(os.path.relpath(p, root).replace(os.sep, "/")))
    kinds, folders = collections.Counter(Path(n).suffix.lower() or "none" for n, _ in rows), collections.Counter("/".join(n.split("/")[:-1][:2]) or "." for n, _ in rows)
    print(f"# {Path(root).resolve().name}: {len(rows):,} files, {sum(s for _, s in rows) / 1e6:,.1f} MB\nkinds    " + ", ".join(f"{k} {n}" for k, n in kinds.most_common(12)))
    print("folders  " + ", ".join(f"{k} {n}" for k, n in folders.most_common(40)) + "\n")
    left = 16_000
    for n, size in sorted(rows, key=lambda r: (not r[0].lower().startswith("readme"), r[0].count("/"), bool(lane.BESIDE.search(r[0])), r[0])):
        try:
            with open(Path(root) / n, "rb") as f:
                top = f.read(1500)
        except OSError:
            continue
        said = [] if b"\0" in top else [x.strip()[:160] for x in top.decode("utf-8", "replace").split("\n") if re.search(r"\w{3}", x) and not re.match(r"\s*(import|from|use|#!|//\s*@|<!)", x)][:3]
        piece = f"{n}  {size:,}\n" + "".join(f"    {x}\n" for x in said)
        if len(piece) > left:
            return print("(there is more: read on with files.py on one of its folders)")
        left -= len(piece)
        print(piece, end="")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    ap.add_argument("--against", metavar="OTHER")
    ap.add_argument("--page", action="store_true")
    a = ap.parse_args()
    if a.page:
        return page(Path(a.folder))
    mine, other = list(walk(a.folder)), list(walk(a.against)) if a.against else []
    sizes = collections.Counter(s for _, s in mine)
    theirs = {s for _, s in other}
    need = [p for p, s in mine if s and (s in theirs if a.against else sizes[s] > 1)] + [p for p, s in other if s in sizes]
    with ThreadPoolExecutor(8) as pool:
        sums = dict(zip(need, pool.map(digest, need)))
    rel = lambda p: os.path.relpath(p, a.folder)  # noqa: E731
    if a.against:
        there = {sums.get(p): p for p, _ in other if sums.get(p)}
        same = [(p, there[sums[p]]) for p, _ in mine if sums.get(p) in there]
        only = [p for p, _ in mine if sums.get(p) not in there]
        print(f"{len(same)} of {len(mine)} files are also in {a.against}\n{len(only)} are only here:")
        print("\n".join(rel(p) for p in only[:200]))
        return
    print(f"{len(mine):,} files, {sum(s for _, s in mine) / 1e6:,.1f} MB\n")
    for title, key in (("folder", lambda p: rel(p).split(os.sep)[0] if os.sep in rel(p) else "."), ("kind", lambda p: Path(p).suffix.lower() or "none")):
        n, size = collections.Counter(), collections.Counter()
        for p, s in mine:
            n[key(p)] += 1
            size[key(p)] += s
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
