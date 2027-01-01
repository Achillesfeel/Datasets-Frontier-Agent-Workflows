#!/usr/bin/env python3
"""Everything one job needs, in one file a bare agent can read: the code, who uses it, its tests, its docs and its last changes.

  pack.py PROJECT src/a.py:120 other_function --out job.md     places and names you know
  pack.py PROJECT src/a.py:120-180 --out job.md                exactly those lines
  pack.py PROJECT --each name_a name_b name_c --out FOLDER     one full packet for each, NAME.md
  pack.py PROJECT "the last page is missing" --out job.md      or say it in words. An open lane finds the places
  pack.py PROJECT --whole src/a.py src/b.py --out job.md       whole files
  pack.py PROJECT --fill 60000 "*.md" --out FOLDER             whole files, packed into big packets
  pack.py PROJECT --cut 80 "*.py" --out FOLDER                 every line of every match, cut into one packet each
"""
import argparse
import fnmatch
from functools import lru_cache
import re
import subprocess
import sys
from pathlib import Path

import lane

NAME = re.compile(r"^\s*(?:async\s+)?(?:def|class|function|func|fn|interface|struct)\s+([A-Za-z_]\w*)|^\s*(?:export\s+)?(?:const|let|var)\s+([A-Za-z_]\w*)\s*=")
TEST = re.compile(r"(^|/)(tests?|spec)/|(^|/)test_|[._](test|spec)\.")


def render_lines(name, rows, first, last, columns=None):
    return f"## {name}:{first}-{last}\n" + "\n".join(
        f"{number}  {line[:columns]}" for number, line in enumerate(rows[first - 1:last], first)
    )


def decode_lines(data):
    # Match read_text's universal newlines while reusing bytes read for the binary check.
    return data.decode("utf-8", errors="replace").replace("\r\n", "\n").replace("\r", "\n").split("\n")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("about", nargs="*")
    ap.add_argument("--each", action="store_true")
    ap.add_argument("--whole", nargs="+", action="extend", default=[])
    ap.add_argument("--cut", type=int, metavar="LINES")
    ap.add_argument("--fill", type=int, metavar="CHARACTERS")
    ap.add_argument("--out", required=True)
    ap.add_argument("--max", type=int, default=60_000, help="most characters (default 60000)")
    a = ap.parse_intermixed_args()
    root = Path(a.project).resolve()
    names = [n for n in lane.listing(a.project) if (root / n).is_file()]
    if a.fill:
        out, packs, seen = Path(a.out), [[]], set()
        out.mkdir(parents=True)
        for n in names:
            data = (root / n).read_bytes() if any(fnmatch.fnmatch(n, g) for g in a.about or ["*"]) else b"\0"
            if b"\0" in data[:4000] or data in seen:           # not text, or the same file again
                continue
            seen.add(data)
            if packs[-1] and sum(map(len, packs[-1])) + len(data) > a.fill:
                packs.append([])
            rows = decode_lines(data)
            packs[-1].append(render_lines(n, rows, 1, len(rows)))
        for k, p in enumerate(packs, 1):
            (out / f"{k:05d}.md").write_text("\n\n".join(p), encoding="utf-8")
        return print(f"{len(seen)} files in {len(packs)} packets in {out}")
    if a.cut:
        out, k = Path(a.out), 0
        out.mkdir(parents=True)
        for n in names:
            if any(fnmatch.fnmatch(n, g) for g in a.about or ["*"]):
                data = (root / n).read_bytes()
                if b"\0" in data[:4000]:
                    continue
                rows = decode_lines(data)
                for i in range(1, len(rows) + 1, a.cut):
                    k += 1
                    (out / f"{k:05d}.md").write_text(
                        render_lines(n, rows, i, min(len(rows), i + a.cut - 1)), encoding="utf-8"
                    )
        return print(f"{k} packets in {out}")
    if a.each:
        Path(a.out).mkdir(parents=True, exist_ok=True)
        packets = [(x, re.sub(r"[^\w.-]+", "-", x).strip("-")[:60]) for x in a.about]
        reserved = {stem.casefold() for _, stem in packets}
        taken = set()
        for x, stem in packets:
            name, number = stem, 2
            if name.casefold() in taken:
                while name.casefold() in reserved:
                    suffix = f"-{number}"
                    name = stem[:60 - len(suffix)] + suffix
                    number += 1
            taken.add(name.casefold())
            reserved.add(name.casefold())
            build(a, [x], Path(a.out) / (name + ".md"), root, names)
    else:
        build(a, a.about, a.out, root, names)


def build(a, about, out, root, names):
    # Keep the most recent file for validation and rendering without caching a checkout.
    @lru_cache(maxsize=1)
    def text(n):
        return (root / n).read_text(encoding="utf-8", errors="replace").split("\n")

    def show(n, i, j, columns=2000):
        return render_lines(n, text(n), i, j, columns)

    git = lambda *x: subprocess.run(["git", "-C", str(root), *x], capture_output=True, text=True, encoding="utf-8", errors="replace", **lane.HIDE).stdout  # noqa: E731
    places, words, exact = [], [], {}
    for x in about:
        selector = re.fullmatch(r"(.+?):(-?\d[\d-]*)", x)
        target = selector[1] if selector else x
        path = Path(target)
        within = path.is_absolute() and path.is_relative_to(root)
        name = (path.relative_to(root) if within else path).as_posix()
        hit = [name] if name in names else []
        if not hit and not path.is_absolute() and "/" not in target and "\\" not in target:
            hit = [n for n in names if n.endswith("/" + name)]
        bounds = selector[2] if selector else ""
        explicit_span = "-" in bounds
        network_address = "://" in target or (
            not explicit_span and re.fullmatch(r"(?:[0-9]{1,3}\.){3}[0-9]{1,3}", target)
        )
        # A matching filename wins. Unmatched network addresses and prose can still go to search.
        path_like = (
            path.is_absolute() or target.startswith(("./", ".\\"))
            or "/" in name and (path.suffix or explicit_span)
            or path.suffix and explicit_span
            or not any(c.isspace() for c in target) and (path.suffix or "/" in name or explicit_span)
        )
        if selector and (hit or path_like and not network_address):
            span = re.fullmatch(r"(-?\d+)(?:-(-?\d+))?", bounds)
            if not span:
                sys.exit(f"pack: invalid line range {x}. Use PATH:LINE or PATH:FIRST-LAST.")
            start, end = int(span[1]), int(span[2] or span[1])
            if start < 1 or end < start:
                sys.exit(f"pack: invalid line range {x}. Use positive, ascending line numbers.")
            if not hit:
                sys.exit(f"pack: no project file named {target} for {x}")
            if len(hit) > 1:
                choices = ", ".join(hit[:8])
                sys.exit(f"pack: {target} is ambiguous. Use a project-relative path, such as {choices}.")
            rows = text(hit[0])
            lines = len(rows) - (rows[-1] == "")
            if end > lines:
                sys.exit(f"pack: {hit[0]} has {lines} lines, so there is no {end} in the requested {x}")
            place = (hit[0], start)
            places.append(place)
            if span[2] is not None:
                exact[place] = max(end, exact.get(place, end))
        elif hit:
            places.append((hit[0], 1))
        elif re.fullmatch(r"\w+", x) and (named := [(n, i) for n in names if n.endswith((".py", ".js", ".ts", ".ps1", ".go", ".rs", ".java", ".cs")) for i, t in enumerate(text(n), 1) if (g := NAME.match(t)) and x in g.groups()]):
            places += named
        else:
            words.append(x)
    if words:
        found = lane.post(root, words=" ".join(words), n=12)
        if not isinstance(found, list):
            found = None
        if found is None:
            sys.exit("pack: to find a place from words, open a lane first: lane.py open PROJECT")
        said = {w for w in re.findall(r"[a-z]{3,}", " ".join(words).lower().replace("_", " "))} - set("the and for what where when how does with from that this are not has get which".split())
        hits = lambda t: sum(w[:6] in t.lower() for w in said)  # noqa: E731
        for n, f, t in sorted(found, key=lambda x: bool(TEST.search(x[0]) or x[0].endswith((".md", ".rst", ".txt")))):      # code first
            rows = t.split("\n")
            places.append((n, f + max(range(len(rows)), key=lambda i: hits(" ".join(rows[max(0, i - 2):i + 3])))))     # the lines that match, not the top of the piece
    parts = ["# Whole files\n" + "\n\n".join(show(n, 1, len(text(n))) for n in a.whole)] if a.whole else []

    def block(n, i):
        """The whole function or class that line i of n is in: (first, last, its name)."""
        rows = text(n)
        first = next((k for k in range(min(i, len(rows)), 0, -1) if NAME.match(rows[k - 1])), max(1, i - 20))
        deep = lambda k: len(rows[k - 1]) - len(rows[k - 1].lstrip())  # noqa: E731
        last = next((k for k in range(first + 1, len(rows) + 1) if rows[k - 1].strip() and deep(k) <= deep(first) and rows[k - 1].strip()[0] not in ")]}"), len(rows) + 1) - 1
        g = NAME.match(rows[first - 1]) if rows else None
        if i - first > 200:                 # deep inside something huge: the part around the line
            first = i - 60
        while last > first and not rows[last - 1].strip():
            last -= 1
        while first > 1 and rows[first - 2].strip()[:1] in ("@", ")") and deep(first - 1) == deep(first):     # its decorators
            first = next((k for k in range(first - 1, 0, -1) if rows[k - 1].strip()[:1] == "@"), first)
        return first, min(last, max(first + (90 if words else 250), min(i + 30, last))), g and (g[1] or g[2])
    code, seen = {}, set()
    for n, i in sorted(dict.fromkeys(places), key=lambda place: place not in exact):
        b = (i, exact[n, i], block(n, i)[2]) if (n, i) in exact else block(n, i)
        if any(m == n and x <= b[0] and b[1] <= y for (m, _), (x, y, _) in code.items()):
            continue
        code[n, i] = b
        seen.add((n, code[n, i][0]))
    if code:
        parts.append("# The code\n" + "\n\n".join(
            show(n, f, t, columns=a.max if (n, i) in exact else 2000)
            for (n, i), (f, t, _) in code.items()
        ))
    # what it relies on: names in it that are defined in one place in the project
    body = "\n".join("\n".join(text(n)[f - 1:t]) for (n, _), (f, t, _) in code.items())
    where = {}
    for row in git("grep", "-nIE", r"^\s*(async +)?(def|class|function|func|fn|interface|struct) +\w+").splitlines():
        n, i, t = row.split(":", 2)
        if (g := NAME.match(t)) and not TEST.search(n) and not n.endswith(".pyi"):
            where.setdefault(g[1] or g[2], []).append((n, int(i)))
    needs, look = {}, body
    for _ in range(1 if words else 2):      # what it uses, and what that uses
        new = [where[w][0] for w in dict.fromkeys(re.findall(r"(?<![.\w])[A-Za-z_]\w{2,}(?=\()|\b[A-Z]\w{2,}\b", look)) if len(where.get(w, [])) == 1]
        new = [(n, *block(n, i)[:2]) for n, i in new if (n, block(n, i)[0]) not in seen and (n, i) not in needs and not (words and TEST.search(n))][:4 if words else 8]
        for n, f, t in new:
            if not any(m == n and x <= f and t <= y for (m, x), y in [*needs.items(), *(((m, x), y) for (m, _), (x, y, _) in code.items())]):
                needs[n, f] = t
        look = "\n".join("\n".join(text(n)[f - 1:t]) for n, f, t in new)
    if needs:
        parts.append("# What it relies on\n" + "\n\n".join(show(n, f, min(t, f + (40 if words else 120))) for (n, f), t in needs.items()))
    tops = []       # the imports and constants those lines use
    for n in dict.fromkeys(n for n, _ in [*code, *needs]):
        used, rows, k = set(re.findall(r"\w+", "\n".join("\n".join(text(n)[f - 1:t]) for (m, _), (f, t, _) in code.items() if m == n) + "\n".join("\n".join(text(n)[f - 1:t]) for (m, f), t in needs.items() if m == n))), text(n), 0
        while k < len(rows):
            g = re.match(r"(?:from\s+\S+\s+)?import\s+(.+)|([A-Za-z_]\w*)\s*(?::[^=]+)?=[^=]", rows[k])
            e = k
            while g and "".join(rows[k:e + 1]).count("(") + "".join(rows[k:e + 1]).count("[") + "".join(rows[k:e + 1]).count("{") > sum("".join(rows[k:e + 1]).count(c) for c in ")]}") and e < min(k + 40, len(rows) - 1):
                e += 1
            if g and (g[2] in used if g[2] else set(re.findall(r"\w+", g[1] + " ".join(rows[k + 1:e + 1]))) & used):
                tops.append(f"{n}:{k + 1}  " + "\n".join(rows[k:e + 1]))
            k = e + 1
    if tops:
        parts.append("# Imports and constants it uses\n" + "\n".join(tops))
    called = dict.fromkeys(name for _, _, name in code.values() if name)
    uses, tests = {"Who uses it": [], "Docs that mention it": []}, {}
    for c in called:
        for row in git("grep", "-nIw", "-e", c).splitlines()[:80]:
            n, i, _ = row.split(":", 2)
            if TEST.search(n):
                f, t, name = block(n, int(i))
                if name and NAME.match(text(n)[int(i) - 1]) is None or name and "test" in name.lower():
                    if len(tests) >= (4 if words else 8):
                        continue
                    tests[n, f] = t
            elif (n, int(i)) not in seen:
                uses["Docs that mention it" if n.endswith((".md", ".txt", ".rst")) else "Who uses it"].append(row[:240])
    if tests:
        parts.append("# Its tests\n" + "\n\n".join(show(n, f, min(t, f + 60)) for (n, f), t in tests.items()))
    parts += [f"# {k}\n" + "\n".join(v[:30]) for k, v in uses.items() if v]
    changed = git("log", "-8", "--date=short", "--format=%h %ad %s", "--", *dict.fromkeys(n for n, _ in places), *a.whole) if places or a.whole else ""
    if changed:
        parts.append("# Its last changes\n" + changed.strip())
    if not parts:
        sys.exit("pack: nothing in the project matches that")
    late = ("# What it relies on", "# Imports and", "# Docs that")            # if it has to be cut, these go first
    whole, left, size = [], [], 0
    for part in sorted(parts, key=lambda p: p.startswith(late)):        # whole pieces only, the most useful first
        title, *pieces = re.split(r"(?m)^(?=## )", part)
        keep = [title]
        for x in pieces:
            if size + len(x) > a.max and whole + keep[1:]:
                left.append(x.split("\n")[0][3:])
                continue
            if len(x) > a.max:
                x = x[:a.max] + f"\n(cut here: exceeded --max {a.max} characters. Ask for a smaller range or raise --max.)\n\n"
            keep.append(x)
            size += len(keep[-1])
        size += len(title)
        if len(keep) > 1 or not pieces:
            whole.append("".join(keep))
    packet = "\n\n".join(whole) + ("\n\n# Left out, there was no room\n" + "\n".join(left) if left else "")
    Path(out).write_text(packet + "\n", encoding="utf-8")
    print(f"{out}: {len(packet):,} characters, from {', '.join(dict.fromkeys(n for n, _ in places)) or ', '.join(a.whole)}")


if __name__ == "__main__":
    main()
