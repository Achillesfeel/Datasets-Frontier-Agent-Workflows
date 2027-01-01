#!/usr/bin/env python3
"""Many GitHub reads in one go, through your own gh login. It only reads.

  gh.py repos/OWNER/REPO/pulls/1 "repos/OWNER/REPO/issues?state=open" --out reads.json
  gh.py "repos/OWNER/REPO/commits?per_page=100" --all --jq ".[].commit.message"
  gh.py --prs OWNER/REPO OTHER_OWNER            every open pull request, its checks and whether it can merge, in one table. An owner alone: all their repositories
"""
import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor


def get(path, *more):
    r = subprocess.run(["gh", "api", "--method", "GET", path, *more], capture_output=True, text=True, encoding="utf-8", errors="replace",
                       **({"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}))
    if "--jq" in more and r.returncode == 0:
        return r.stdout.strip()
    try:
        return json.loads(r.stdout) if r.returncode == 0 else {"error": r.stderr.strip()[:300]}
    except ValueError:
        pages, at, text = [], 0, r.stdout.strip()          # one list for each page, back to back
        decoder = json.JSONDecoder()
        try:
            while at < len(text):
                page, at = decoder.raw_decode(text, at)
                pages.extend(page if isinstance(page, list) else [page])
                while at < len(text) and text[at].isspace():
                    at += 1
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
            bad = False

            def failed(label, answer):
                nonlocal bad
                if isinstance(answer, dict) and "error" in answer:
                    print(f"{label}: {answer['error']}", file=sys.stderr)
                    bad = True
                    return True
                return False

            def repositories(name):
                if "/" in name:
                    return [name]
                answer = get(f"users/{name}/repos?per_page=100", "--paginate", "--jq", ".[].full_name")
                return answer.split() if isinstance(answer, str) else answer

            repos = []
            for name, answer in zip(a.prs, pool.map(repositories, a.prs)):
                if not failed(name, answer):
                    repos.extend(answer)
            pulls = []
            for repo, answer in zip(repos, pool.map(get, [f"repos/{repo}/pulls?per_page=100" for repo in repos])):
                if not failed(repo, answer) and isinstance(answer, list):
                    pulls.extend((repo, pull) for pull in answer)
            whole = pool.map(get, [f"repos/{r}/pulls/{p['number']}" for r, p in pulls])
            checks = pool.map(get, [f"repos/{r}/commits/{p['head']['sha']}/check-runs?per_page=100" for r, p in pulls])
            for (r, p), c, w in zip(pulls, checks, whole):
                label = f"{r}#{p['number']}"
                if failed(f"{label} checks", c):
                    word = "?"
                else:
                    ends = [x["conclusion"] or x["status"] for x in c.get("check_runs", [])]
                    word = "none" if not ends else "red" if "failure" in ends else "green" if set(ends) <= {"success", "skipped", "neutral"} else "running"
                failed(label, w)
                print(f"{label}\t{'draft' if p['draft'] else 'ready'}\tchecks {word}\t{w.get('mergeable_state') or '?'}\t{p['title']}")
            return int(bad)
        rows = dict(zip(a.paths, pool.map(lambda p: get(p, *more), a.paths)))
    text = json.dumps(rows, indent=1, ensure_ascii=False)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(text)
    bad = [k for k, v in rows.items() if isinstance(v, dict) and "error" in v]
    print(f"{len(rows) - len(bad)} of {len(rows)} read into {a.out}" + "".join(f"\n{k}: {rows[k]['error']}" for k in bad) if a.out else text)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
