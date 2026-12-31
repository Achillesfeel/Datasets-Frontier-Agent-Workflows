#!/usr/bin/env python3
"""One small database for everything known: what was measured, what each script is for, what was learnt, and your own runs.

  db.py "warm lane"                 search all of it
  db.py --runs                      your last runs: time, money and how they ended
  db.py --sql "select model, sum(usd) from runs.workers group by model"
  db.py --tables

frontier.db comes with the repository. Your own runs are in ~/.frontier/runs.db, which stays on your computer.
"""
import argparse
import sqlite3
import sys
from pathlib import Path


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("words", nargs="*")
    ap.add_argument("--runs", action="store_true")
    ap.add_argument("--sql")
    ap.add_argument("--tables", action="store_true")
    a = ap.parse_args()
    db = sqlite3.connect(f"file:{(Path(__file__).resolve().parents[1] / 'frontier.db').as_posix()}?mode=ro", uri=True)
    mine = Path.home() / ".frontier" / "runs.db"
    if mine.is_file():
        db.execute("attach ? as runs", (f"file:{mine.as_posix()}?mode=ro",))
    if a.words:
        q = "select kind, title, text from everything where everything match ? order by rank limit 12"
        rows = db.execute(q, (" ".join(f'"{w}"' for w in " ".join(a.words).split()),)).fetchall()
        print("\n\n".join(f"[{k}] {t}\n{x[:600]}" for k, t, x in rows) or "nothing on that")
        return
    q = a.sql or ("select id, at, script, seconds, usd, ended, substr(ask,1,60) ask from runs.runs order by id desc limit 20" if a.runs else
                  "select type, name from sqlite_master where name not like 'everything_%' and name not like 'sqlite_%'")
    try:
        c = db.execute(q)
    except sqlite3.OperationalError as e:
        sys.exit(f"db: {e}")
    print("\t".join(d[0] for d in c.description))
    for row in c:
        print("\t".join(str(x) for x in row))


if __name__ == "__main__":
    main()
