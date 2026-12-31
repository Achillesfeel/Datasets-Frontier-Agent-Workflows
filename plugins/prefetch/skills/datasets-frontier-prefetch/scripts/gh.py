#!/usr/bin/env python3
"""Many GitHub reads in one go, through your own gh login. It only reads.

  gh.py repos/OWNER/REPO/pulls/1 "repos/OWNER/REPO/issues?state=open" --out reads.json
  gh.py --prs OWNER/REPO OWNER/OTHER            every open pull request, its checks and its state, in one table
"""
import argparse
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor


def get(path):
    r = subprocess.run(["gh", "api", "--method", "GET", path], capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        return json.loads(r.stdout) if r.returncode == 0 else {"error": r.stderr.strip()[:300]}
    except ValueError:
        return r.stdout


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--prs", nargs="+", default=[], metavar="OWNER/REPO")
    ap.add_argument("--out")
    a = ap.parse_args()
    with ThreadPoolExecutor(8) as pool:
        if a.prs:
            pulls = [(r, p) for r, ps in zip(a.prs, pool.map(get, [f"repos/{r}/pulls?per_page=100" for r in a.prs])) for p in (ps if isinstance(ps, list) else [])]
            checks = pool.map(get, [f"repos/{r}/commits/{p['head']['sha']}/check-runs?per_page=100" for r, p in pulls])
            for (r, p), c in zip(pulls, checks):
                ends = [x["conclusion"] or x["status"] for x in c.get("check_runs", [])]
                word = "none" if not ends else "red" if "failure" in ends else "green" if set(ends) <= {"success", "skipped", "neutral"} else "running"
                print(f"{r}#{p['number']}\t{'draft' if p['draft'] else 'ready'}\t{word}\t{p['title']}")
            return 0
        rows = dict(zip(a.paths, pool.map(get, a.paths)))
    text = json.dumps(rows, indent=1, ensure_ascii=False)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(text)
    bad = [k for k, v in rows.items() if isinstance(v, dict) and "error" in v]
    print(f"{len(rows) - len(bad)} of {len(rows)} read into {a.out}" + "".join(f"\n{k}: {rows[k]['error']}" for k in bad) if a.out else text)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
