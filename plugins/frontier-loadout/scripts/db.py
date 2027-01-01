#!/usr/bin/env python3
"""One small database for everything known: what was measured, what each script is for, what was learnt, and your own runs.

  db.py "warm lane"                 search all of it
  db.py --script bare-worker-ask    find the current script, example and evidence
  db.py --runs                      your last runs: time, money and how they ended
  db.py --sql "select model, sum(usd) from runs.workers group by model"
  db.py --tables

frontier.db comes with the repository. Your own runs are in ~/.frontier/runs.db, which stays on your computer.
Set FRONTIER_RUNS_DB to a local path to read a separate set of run receipts.
"""
import argparse
import os
import sqlite3
import sys
from contextlib import closing
from pathlib import Path


def runs_db_path():
    override = os.environ.get("FRONTIER_RUNS_DB")
    if not override:
        return Path.home() / ".frontier" / "runs.db"
    if "://" not in override and not override.startswith(("//", "\\\\")):
        path = Path(override).expanduser().resolve()
        if not path.as_posix().startswith("//"):
            return path
    raise ValueError("FRONTIER_RUNS_DB needs a local file path")


def show_script(db, name):
    key = name.strip().lower().removeprefix("frontier-loadout:")
    rows = db.execute(
        """select name, does, use, replaces from scripts
           where plugin = 'frontier-loadout' and (
               name = ? or name = ? || '.py' or name in (
                   select script from script_links
                   where kind in ('skill', 'earlier skill') and value = ?
               )
           ) order by name""",
        (key, key, key),
    ).fetchall()
    if not rows:
        sys.exit(f"db: no current script or skill named {name!r}. Try a full-text search.")
    for i, (script, role, example, predecessors) in enumerate(rows):
        if i:
            print()
        print(f"[script] {script}\n{role}")
        for kind, label in (("skill", "Current skills"), ("earlier skill", "Earlier skill names")):
            aliases = [row[0] for row in db.execute(
                "select value from script_links where script = ? and kind = ? order by value",
                (script, kind),
            )]
            if aliases:
                print(f"{label}: {', '.join(aliases)}")
        if example:
            print(f"Example: {example}")
        if predecessors:
            print(f"Earlier scripts: {predecessors}")
        print(f"Source: plugins/frontier-loadout/scripts/{script}\nMap: docs/ARCHITECTURE.md")
        evidence = db.execute(
            """select finding, before, after, how, measured, limits, strength, seen_in
               from script_links join findings on finding = value
               where script = ? and kind = 'finding' order by findings.rowid""",
            (script,),
        ).fetchall()
        if not evidence:
            print("Evidence: no finding linked to this script yet.")
        for finding, before, after, how, measured, limits, strength, source in evidence:
            if source == "the evidence page":
                source = "research/EVIDENCE.md"
            print(f"Evidence ({strength}): {finding}")
            print(f"  Before: {before}\n  Result: {after}")
            print(f"  Conditions: {how}\n  Measured: {measured}")
            print(f"  Limits: {limits}\n  Record: {source}")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("words", nargs="*")
    ap.add_argument("--runs", action="store_true")
    ap.add_argument("--sql")
    ap.add_argument("--tables", action="store_true")
    ap.add_argument("--script", metavar="NAME", help="look up a script by its name or a current or earlier skill name")
    a = ap.parse_args()
    if a.script is not None and (a.words or a.runs or a.sql is not None or a.tables):
        ap.error("--script takes a name and runs on its own")
    shipped = Path(__file__).resolve().parents[1] / "frontier.db"
    with closing(sqlite3.connect(shipped.as_uri() + "?mode=ro", uri=True)) as db:
        if a.script is not None:
            show_script(db, a.script)
            return
        if a.words:
            q = "select kind, title, text from everything where everything match ? order by rank limit 12"
            rows = db.execute(q, (" ".join(f'"{w}"' for w in " ".join(a.words).split()),)).fetchall()
            print("\n\n".join(f"[{k}] {t}\n{x[:600]}" for k, t, x in rows) or "nothing on that")
            return
        try:
            mine = runs_db_path()
            if mine.is_file():
                db.execute("attach ? as runs", (mine.as_uri() + "?mode=ro",))
        except ValueError as e:
            sys.exit(f"db: {e}")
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
