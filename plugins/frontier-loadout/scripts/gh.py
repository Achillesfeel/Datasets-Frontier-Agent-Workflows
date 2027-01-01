#!/usr/bin/env python3
"""Many GitHub reads in one go, through your own gh login. It only reads.

  gh.py repos/OWNER/REPO/pulls/1 "repos/OWNER/REPO/issues?state=open" --out reads.json
  gh.py "repos/OWNER/REPO/commits?per_page=100" --all --jq ".[].commit.message"
  gh.py --prs OWNER/REPO OTHER_OWNER            every open pull request, its checks and whether it can merge, in one table. An owner alone: all their repositories
"""
import argparse
import json
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor


def get(path, *more):
    for wait in (20, 0):
        r = subprocess.run(["gh", "api", "--method", "GET", path, *more], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode == 0 or not wait or not re.search(r"(?i)secondary rate|too many requests|\b(429|502|503|504)\b", r.stderr):
            break
        time.sleep(wait)                # once. An hour's limit is not waited out, and says so
    if "--jq" in more and r.returncode == 0:
        return r.stdout.strip()
    try:
        return json.loads(r.stdout) if r.returncode == 0 else {"error": r.stderr.strip()[:300]}
    except ValueError:
        pages, at, text = [], 0, r.stdout.strip()          # one list for each page, back to back
        try:
            while at < len(text):
                page, at = json.JSONDecoder().raw_decode(text, at)
                pages += page if isinstance(page, list) else [page]
            return pages
        except ValueError:
            return r.stdout


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--prs", nargs="+", default=[], metavar="OWNER/REPO")
    ap.add_argument("--jq", help="only this part of each answer, such as '.title' or '.[].number'")
    ap.add_argument("--all", action="store_true", help="every page of a list, not just the first")
    ap.add_argument("--out")
    a = ap.parse_args()
    more = [*(["--paginate"] if a.all else []), *(["--jq", a.jq] if a.jq else [])]
    with ThreadPoolExecutor(8) as pool:
        if a.prs:
            repos = [n for r in a.prs for n in ([r] if "/" in r else get(f"users/{r}/repos?per_page=100", "--paginate", "--jq", ".[].full_name").split())]
            pulls = [(r, p) for r, ps in zip(repos, pool.map(get, [f"repos/{r}/pulls?per_page=100" for r in repos])) for p in (ps if isinstance(ps, list) else [])]
            whole = pool.map(get, [f"repos/{r}/pulls/{p['number']}" for r, p in pulls])
            checks = pool.map(get, [f"repos/{r}/commits/{p['head']['sha']}/check-runs?per_page=100" for r, p in pulls])
            for (r, p), c, w in zip(pulls, checks, whole):
                ends = [x["conclusion"] or x["status"] for x in c.get("check_runs", [])]
                word = "none" if not ends else "red" if "failure" in ends else "green" if set(ends) <= {"success", "skipped", "neutral"} else "running"
                print(f"{r}#{p['number']}\t{'draft' if p['draft'] else 'ready'}\tchecks {word}\t{w.get('mergeable_state') or '?'}\t{p['title']}")
            return 0
        rows = dict(zip(a.paths, pool.map(lambda p: get(p, *more), a.paths)))
    text = json.dumps(rows, indent=1, ensure_ascii=False)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(text)
    bad = [k for k, v in rows.items() if isinstance(v, dict) and "error" in v]
    print(f"{len(rows) - len(bad)} of {len(rows)} read into {a.out}" + "".join(f"\n{k}: {rows[k]['error']}" for k in bad) if a.out else text)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
