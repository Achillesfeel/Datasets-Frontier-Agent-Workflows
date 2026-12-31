#!/usr/bin/env python3
"""Many commands in one go, instead of one model turn for each.

  batch.py "git status -sb" "git log -5 --oneline" "python -m pytest -q"     all at once, results in order
  batch.py --steps "npm ci" "npm test" "npm run build"                       one after another, stops at the first failure
  batch.py --read src/a.py src/b.py --file list.txt --out packet.md          files too, commands from a list, saved for a worker

Each result is marked with its number, its exit code and its time. Commands run in bash, or in PowerShell on Windows; --shell picks
another. A command that deletes, publishes, merges or throws work away is refused: run that one by itself, after you have read this.
Exit code: 0 when all passed, 1 when any failed, 2 when it refused.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

ALONE = re.compile(r"(?i)\brm\s+-\w*[rf]|\b(remove-item|del|rmdir|rd|format|shutdown|mkfs)\b|\bgit\s+(push|merge|rebase|clean|reset\s+--hard|branch\s+-D|checkout\s+--|restore)\b"
                   r"|\bgh\s+(pr\s+merge|release|repo\s+(delete|create|edit)|secret)\b|\bgh\s+api\b.*(-X|--method)\s*(DELETE|PUT|PATCH|POST)|\b(npm|cargo|twine)\s+(publish|upload)\b")


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("commands", nargs="*")
    ap.add_argument("--file", help="more commands, one a line")
    ap.add_argument("--read", nargs="+", default=[], metavar="PATH", help="files to show with line numbers")
    ap.add_argument("--steps", action="store_true", help="in order, stop at the first failure")
    ap.add_argument("--cwd", default=".")
    ap.add_argument("--timeout", type=float, default=300, help="seconds for each command (default 300)")
    ap.add_argument("--lines", type=int, default=200, help="most lines shown of each result, the end kept (default 200)")
    ap.add_argument("--shell", help="bash, pwsh, powershell or cmd")
    ap.add_argument("--out", help="write it here instead, for a worker's packet")
    a = ap.parse_args()
    todo = a.commands + ([x.strip() for x in open(a.file, encoding="utf-8-sig") if x.strip() and not x.startswith("#")] if a.file else [])
    if not todo and not a.read:
        ap.error("give at least one command or --read a file")
    if bad := [c for c in todo if ALONE.search(c)]:
        print("batch: not in a batch, run it by itself: " + " | ".join(bad), file=sys.stderr)
        return 2
    sh = a.shell or next((s for s in (("pwsh", "powershell") if os.name == "nt" else ("bash", "sh")) if shutil.which(s)), "sh")
    how = {"cmd": ["cmd", "/d", "/c"], "pwsh": ["pwsh", "-NoProfile", "-Command"], "powershell": ["powershell", "-NoProfile", "-Command"]}.get(sh, [sh, "-c"])

    def run(c):
        t = time.time()
        try:
            r = subprocess.run([*how, c], cwd=a.cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=a.timeout)
            return r.returncode, r.stdout.decode("utf-8", "replace"), time.time() - t
        except subprocess.TimeoutExpired as e:
            return 124, (e.stdout or b"").decode("utf-8", "replace") + f"\nstopped after {a.timeout:g} s", time.time() - t

    start, done = time.time(), []
    if a.steps:
        for c in todo:
            done.append(run(c))
            if done[-1][0]:
                break
    else:
        with ThreadPoolExecutor(min(16, len(todo) or 1)) as pool:
            done = list(pool.map(run, todo))
    out = []
    for i, (c, (code, text, took)) in enumerate(zip(todo, done), 1):
        rows = text.rstrip().split("\n")
        cut = [f"... {len(rows) - a.lines} earlier lines left out"] if len(rows) > a.lines else []
        out.append("\n".join([f"== {i}/{len(todo)} {'ok' if code == 0 else f'FAILED, exit {code}'} {took:.1f}s  {c}", *cut, *rows[-a.lines:]]))
    for p in a.read:
        with open(os.path.join(a.cwd, p), encoding="utf-8", errors="replace") as f:
            out.append(f"== {p}\n" + "".join(f"{i}  {row}" for i, row in enumerate(f, 1)).rstrip())
    failed, skipped = [str(i) for i, d in enumerate(done, 1) if d[0]], len(todo) - len(done)
    out.append(f"== {len(done) - len(failed)} passed" + (f", failed: {', '.join(failed)}" if failed else "") + (f", {skipped} not run" if skipped else "") + f", {time.time() - start:.1f}s")
    if a.out:
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n\n".join(out) + "\n")
        print(out[-1] + f"  {a.out}")
    else:
        print("\n\n".join(out))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
