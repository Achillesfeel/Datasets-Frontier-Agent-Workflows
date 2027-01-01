#!/usr/bin/env python3
"""One small database for everything known: what was measured, what each script is for, what was learnt, and your own runs.

  db.py "warm lane"                 search all of it
  db.py --runs                      your last runs: time, money and how they ended
  db.py --sql "select model, sum(usd) from runs.workers group by model"
  db.py --tables
  db.py --use 14                    how often chats on this computer used the loadout, day by day, for the last 14 days

frontier.db comes with the repository. Your own runs are in ~/.frontier/runs.db, which stays on your computer.
"""
import argparse
import collections
import json
import os
import re
import sqlite3
import sys
import time
from pathlib import Path


LOOKS = re.compile(r"(?:^|[;&|(]\s*)(?:git\s+(?:-C\s+\S+\s+)?(?:status|log|diff|show|grep|blame|ls-files|branch)|gh\s+(?:api|pr|run|issue)|rg|grep|cat|head|tail|ls|find|sed\s+-n|tree|wc|Get-Content|Get-ChildItem|Select-String)\b")


def use(days):
    """Counted from Claude Code's own chat records, which stay on this computer. Only dates and counts are printed.

    A job is one message from a person and the work up to the next. It counts when it was in a Git project and took two or more look-ups, or used the loadout."""
    since, rows, seen = time.time() - days * 86400, collections.defaultdict(lambda: [0, 0, 0]), set()
    for home in {Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude"), *Path.home().glob(".claude"), *Path.home().glob(".claude-*")}:
        for f in (home / "projects").glob("*/*.jsonl"):
            if f.stat().st_mtime < since:
                continue
            job = None                          # day, look-ups, used

            def count():
                if job and (job[1] >= 2 or job[2]):
                    rows[job[0]][0] += 1
                    rows[job[0]][1] += bool(job[2])
                    rows[job[0]][2] += job[1]
            with open(f, encoding="utf-8", errors="replace") as lines:
                for line in lines:
                    if '"type":"user"' not in line and '"tool_use"' not in line:
                        continue
                    try:
                        r = json.loads(line)
                    except ValueError:
                        continue
                    said = (r.get("message") or {}).get("content")
                    if r.get("uuid") in seen or r.get("isSidechain") or r.get("isMeta") or not isinstance(said, (str, list)):
                        continue
                    seen.add(r.get("uuid"))     # a resumed chat holds the earlier lines again
                    if r.get("type") == "user":
                        text = said if isinstance(said, str) else " ".join(b.get("text", "") for b in said if b.get("type") == "text")
                        if text.strip() and not text.lstrip().startswith("<") and not (isinstance(said, list) and any(b.get("type") == "tool_result" for b in said)):
                            count()
                            job = [str(r.get("timestamp"))[:10], 0, 0] if r.get("gitBranch") else None
                    elif job:
                        for b in said if isinstance(said, list) else []:
                            if b.get("type") != "tool_use":
                                continue
                            name, given = b.get("name", ""), b.get("input") or {}
                            cmd = str(given.get("command", "")) if name in ("Bash", "PowerShell") else ""
                            job[2] += "frontier-loadout" in name or "frontier-loadout" in str(given.get("skill", "")) or "frontier-loadout" in cmd and "scripts" in cmd
                            job[1] += name in ("Read", "Grep", "Glob") or bool(LOOKS.search(cmd))
            count()
    first = time.strftime("%Y-%m-%d", time.gmtime(since))
    days = sorted((d, v) for d, v in rows.items() if d >= first)
    print("day\tproject jobs\tused the loadout\tshare\tlook-ups done one by one")
    for d, (n, used, looks) in [*days, ("all", [sum(v[k] for _, v in days) for k in range(3)])]:
        print(f"{d}\t{n}\t{used}\t{100 * used // n if n else 0}%\t{looks}")
    mine = Path.home() / ".frontier" / "runs.db"
    if mine.is_file():
        with sqlite3.connect(f"file:{mine.as_posix()}?mode=ro", uri=True) as db:
            print("agents: {} runs, US${:.2f}".format(*db.execute("select count(*), coalesce(sum(usd), 0) from runs where at >= ?", (first,)).fetchone()))


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("words", nargs="*")
    ap.add_argument("--runs", action="store_true")
    ap.add_argument("--sql")
    ap.add_argument("--tables", action="store_true")
    ap.add_argument("--use", type=int, metavar="DAYS")
    a = ap.parse_args()
    if a.use:
        return use(a.use)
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
