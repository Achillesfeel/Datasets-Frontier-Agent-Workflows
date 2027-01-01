#!/usr/bin/env python3
"""Search everything gathered about Claude Boost, the batchers, Prefetch, Bare Agents and their hooks.

  find.py three files by hand            every line, guide, hook page, finding and script step that holds these words
  find.py --hook prefetch_nudge          one hook's whole page
  find.py --script packet.py             every version of a script, and what it gained and lost
  find.py --number 4057                  what a "number" in these pages is, and where its text can be read
  find.py --sql "select date, what from lines where kind = 'measured' and about like '%prefetch%'"
"""
import argparse
import sqlite3
import sys
from pathlib import Path


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("words", nargs="*")
    ap.add_argument("--most", type=int, default=25)
    ap.add_argument("--hook")
    ap.add_argument("--script")
    ap.add_argument("--number", type=int)
    ap.add_argument("--sql")
    a = ap.parse_args()
    db = sqlite3.connect(f"file:{(Path(__file__).resolve().parent / 'pipeline.db').as_posix()}?mode=ro", uri=True)
    if a.hook:
        return print("\n".join(p for p, in db.execute("select page from hooks where name = ?", (a.hook,))) or "no page. The hooks: " + ", ".join(n for n, in db.execute("select name from hooks")))
    if a.script:
        for r in db.execute("select at, kind, lines, what from scripts where script = ?", (a.script,)):
            print("{} · {} · {} lines\n  {}".format(*r))
        q, given = "select number, first, lines, part, read_it from versions where name = ? order by first, number", (a.script,)
    elif a.number:
        q, given = "select number, name, first, lines, part, read_it from versions where number = ?", (a.number,)
    elif a.sql:
        q, given = a.sql, ()
    elif a.words:
        found = db.execute("select kind, title, text from everything where everything match ? order by rank limit ?", (" ".join(f'"{w}"' for w in a.words), a.most)).fetchall()
        return print("\n\n".join(f"[{k}] {t}\n{x[:700]}" for k, t, x in found) or "nothing on that. Try fewer words")
    else:
        ap.error("say what to find")
    for r in db.execute(q, given):
        print("\t".join(map(str, r)))


if __name__ == "__main__":
    main()
