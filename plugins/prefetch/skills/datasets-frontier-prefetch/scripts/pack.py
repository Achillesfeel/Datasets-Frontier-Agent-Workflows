#!/usr/bin/env python3
"""Everything one job needs, in one file a worker can read: the code, who uses it, its tests, its docs and its last changes.

  pack.py PROJECT src/a.py:120 other_function --out job.md     places and names you know
  pack.py PROJECT "the last page is missing" --out job.md      or say it in words. An open lane finds the places
  pack.py PROJECT --whole src/a.py src/b.py --out job.md       whole files
  pack.py PROJECT --cut 80 "*.py" --out FOLDER                 every line of every match, cut into one packet each
"""
import argparse
import fnmatch
import re
import subprocess
import sys
from pathlib import Path

import lane

NAME = re.compile(r"^\s*(?:async\s+)?(?:def|class|function|func|fn|interface|struct)\s+([A-Za-z_]\w*)|^\s*(?:export\s+)?(?:const|let|var)\s+([A-Za-z_]\w*)\s*=")
TEST = re.compile(r"(^|/)(tests?|spec)/|(^|/)test_|[._](test|spec)\.")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("about", nargs="*")
    ap.add_argument("--whole", nargs="+", default=[])
    ap.add_argument("--cut", type=int, metavar="LINES")
    ap.add_argument("--out", required=True)
    ap.add_argument("--max", type=int, default=60_000, help="most characters (default 60000)")
    a = ap.parse_args()
    root, names = Path(a.project).resolve(), lane.listing(a.project)
    text = lambda n: (root / n).read_text(encoding="utf-8", errors="replace").split("\n")  # noqa: E731
    show = lambda n, i, j: f"## {n}:{i}-{j}\n" + "\n".join(f"{k}  {t}" for k, t in enumerate(text(n)[i - 1:j], i))  # noqa: E731
    git = lambda *x: subprocess.run(["git", "-C", str(root), *x], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout  # noqa: E731
    if a.cut:
        out, k = Path(a.out), 0
        out.mkdir(parents=True)
        for n in names:
            if any(fnmatch.fnmatch(n, g) for g in a.about or ["*"]):
                rows = text(n)
                for i in range(1, len(rows) + 1, a.cut):
                    k += 1
                    (out / f"{k:05d}.md").write_text(show(n, i, min(len(rows), i + a.cut - 1)), encoding="utf-8")
        return print(f"{k} packets in {out}")
    places, words = [], []
    for x in a.about:
        m = re.match(r"(.+?):(\d+)$", x)
        hit = [n for n in names if n == (m[1] if m else x) or n.endswith("/" + (m[1] if m else x))]
        if hit:
            places.append((hit[0], int(m[2]) if m else 1))
        elif re.fullmatch(r"\w+", x):
            places += [(n, i) for n in names if n.endswith((".py", ".js", ".ts", ".ps1", ".go", ".rs", ".java", ".cs")) for i, t in enumerate(text(n), 1) if (g := NAME.match(t)) and x in g.groups()]
        else:
            words.append(x)
    if words:
        found = lane.post(root, words=" ".join(words), n=5)
        if found is None:
            sys.exit("pack: to find a place from words, open a lane first: lane.py open PROJECT")
        places += [(p, f) for p, f, _ in found]
    parts, called = [f"# Whole files\n" + "\n\n".join(show(n, 1, len(text(n))) for n in a.whole)] if a.whole else [], []
    code = []
    for n, i in dict.fromkeys(places):
        rows = text(n)
        first = next((k for k in range(min(i, len(rows)), 0, -1) if NAME.match(rows[k - 1])), max(1, i - 20))
        deep = len(rows[first - 1]) - len(rows[first - 1].lstrip())
        last = next((k for k in range(first + 1, len(rows) + 1) if rows[k - 1].strip() and len(rows[k - 1]) - len(rows[k - 1].lstrip()) <= deep and rows[k - 1].strip()[0] not in ")]}"), len(rows) + 1) - 1
        code.append(show(n, first, max(min(last, first + 250), min(len(rows), i + 20))))
        if g := NAME.match(rows[first - 1]):
            called.append(g[1] or g[2])
    if code:
        parts.append("# The code\n" + "\n\n".join(dict.fromkeys(code)))
    uses = {"Who uses it": [], "Its tests": [], "Docs that mention it": []}
    for c in dict.fromkeys(called):
        for row in git("grep", "-nIw", "-e", c).splitlines()[:60]:
            n = row.split(":", 1)[0]
            uses["Its tests" if TEST.search(n) else "Docs that mention it" if n.endswith((".md", ".txt", ".rst")) else "Who uses it"].append(row[:240])
    parts += [f"# {k}\n" + "\n".join(v[:30]) for k, v in uses.items() if v]
    changed = git("log", "-8", "--date=short", "--format=%h %ad %s", "--", *dict.fromkeys(n for n, _ in places), *a.whole) if places or a.whole else ""
    if changed:
        parts.append("# Its last changes\n" + changed.strip())
    if not parts:
        sys.exit("pack: nothing in the project matches that")
    packet = "\n\n".join(parts)
    Path(a.out).write_text(packet[:a.max] + ("\n\n(cut here: it was longer)" if len(packet) > a.max else "") + "\n", encoding="utf-8")
    print(f"{a.out}: {min(len(packet), a.max):,} characters, from {', '.join(dict.fromkeys(n for n, _ in places)) or ', '.join(a.whole)}")


if __name__ == "__main__":
    main()
