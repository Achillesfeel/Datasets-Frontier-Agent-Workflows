#!/usr/bin/env python3
"""A project from GitHub in waves: the small files at once, then the big ones, aimed by size. It ends as an ordinary git copy.

  wave.py OWNER/REPO --to FOLDER                 the default branch, with its history
  wave.py OWNER/REPO@BRANCH --to FOLDER          another branch. --depth 1 leaves the history behind
  the same again                                 goes on with a copy that was not finished

Wave 1 is one git call that brings every file under --small KB, so work can start. It also shows how quick the line is, for each KB. The reader works
out from that how long each big file should take, and wave 2 fires by itself, the biggest first. Running over that time is no fail. A file that is still
growing goes on, and one that has stood still for 10 seconds is fetched again. Each big file's size and fingerprint are held against GitHub's
own, and what is short or wrong is fetched again by itself. Exit code: 0 when every file is here and right, 1 when not.
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HIDE = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}
LOOK = 10                       # seconds between looks at a big file. Still growing, it goes on. Not a byte since the last look, it is fetched again


class Reader:
    """Seconds for each KB, from wave 1, and then from each big file as it lands."""

    def __init__(self, size, took):
        self.each, self.lock = took / max(1, size / 1024), threading.Lock()

    def add(self, size, took):
        with self.lock:
            self.each = (self.each + took / (size / 1024)) / 2

    def time_for(self, size):
        with self.lock:
            return self.each * size / 1024


def right(at, x):
    try:
        data = at.read_bytes()
    except OSError:
        return "missing"
    if len(data) != x["size"]:
        return f"short, {len(data):,} of {x['size']:,} bytes"
    return "" if hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() == x["sha"] else "not the same"


def fetch(repo, x, to, log):
    """One file, beside its place and then moved in."""
    at = to / x["path"]
    half, t = at.with_name(at.name + ".part"), time.time()
    at.parent.mkdir(parents=True, exist_ok=True)
    with open(half, "wb") as f:
        p = subprocess.Popen([shutil.which("gh") or "gh", "api", "-H", "Accept: application/vnd.github.raw", f"repos/{repo}/git/blobs/{x['sha']}"], stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.DEVNULL, **HIDE)
        was = 0
        while True:
            try:
                p.wait(LOOK)
                break
            except subprocess.TimeoutExpired:
                now = half.stat().st_size
                if now <= was:
                    log.append(f"{x['path']}: stood still at {now:,} of {x['size']:,} bytes, fetched again")
                    subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True, **HIDE) if os.name == "nt" else p.kill()
                    p.wait()
                    break
                was = now
    took, wrong = time.time() - t, right(half, x)
    if not wrong:
        os.chmod(half, 0o755 if x["mode"] == "100755" else 0o644)
        os.replace(half, at)
    else:
        half.unlink(missing_ok=True)
    return wrong, took


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo", metavar="OWNER/REPO[@BRANCH]")
    ap.add_argument("--to", required=True, metavar="FOLDER")
    ap.add_argument("--small", type=int, default=64, metavar="KB", help="files under this size go in the first wave (default 64)")
    ap.add_argument("--depth", type=int, help="only this many commits")
    ap.add_argument("--at-once", type=int, default=16)
    a = ap.parse_args()
    repo, _, ref = a.repo.partition("@")
    t0, to, log = time.time(), Path(a.to).resolve(), []
    env = {**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_TERMINAL_PROMPT": "0"}          # git brings nothing behind our back
    sh = lambda *x, **k: subprocess.run(x, capture_output=True, env=env, **HIDE, **k)  # noqa: E731
    git = lambda *x, **k: sh("git", "-C", str(to), *x, **k)  # noqa: E731
    say = lambda x: print(f"{time.time() - t0:5.1f}s  {x}", flush=True)  # noqa: E731

    if to.exists() and any(to.iterdir()) and not (to / ".git" / "wave").exists():
        raise SystemExit(f"wave: {to} has something in it already, and was not made by this. For a project that is here, use git pull")
    began = time.time()
    if not (to / ".git").exists():
        for go in (1, 2, 3):                # a line that says nothing for 10 seconds is let go, and tried again
            began = time.time()
            r = sh("git", "-c", "http.lowSpeedLimit=1", "-c", "http.lowSpeedTime=10", "clone", "-q", "--no-checkout", f"--filter=blob:limit={a.small}k", *(["-b", ref] if ref else []),
                   *(["--depth", str(a.depth)] if a.depth else []), f"https://github.com/{repo}.git", str(to))
            if r.returncode == 0:
                break
            why = r.stderr.decode("utf-8", "replace").strip()[-300:]
            if go == 3 or "not found" in why.lower() or "authentication" in why.lower() or "could not read" in why.lower():
                raise SystemExit(f"wave: {why}")
            say("wave 1: the line dropped or stood still, so it goes again")
        (to / ".git" / "wave").touch()
        git("read-tree", "HEAD")
    took = time.time() - began
    commit = git("rev-parse", "HEAD").stdout.decode().strip()
    r = sh(shutil.which("gh") or "gh", "api", f"repos/{repo}/git/trees/{commit}?recursive=1")
    if r.returncode or (got := json.loads(r.stdout)).get("truncated"):
        raise SystemExit("wave: " + (r.stderr.decode("utf-8", "replace").strip()[:300] if r.returncode else "GitHub cannot list this project in one go. Use git clone"))
    files = [x for x in got["tree"] if x["type"] == "blob"]
    big = sorted((x for x in files if x["size"] >= a.small * 1024), key=lambda x: -x["size"])
    if bad := [x["path"] for x in big if to not in (to / x["path"]).resolve().parents]:
        raise SystemExit(f"wave: outside the folder: {bad[0]}")
    names, size = {x["path"] for x in big}, sum(x["size"] for x in files if x["size"] < a.small * 1024)
    r = git("checkout-index", "-q", "-z", "--stdin", input="\0".join(x["path"] for x in files if x["path"] not in names).encode())
    say(f"wave 1: {len(files) - len(big)} small files are here, {size / 1e6:.2f} MB. Work can start")
    todo, reader = [x for x in big if right(to / x["path"], x)], Reader(size, took)
    if todo:
        say(f"reader: {len(todo)} big ones, {sum(x['size'] for x in todo) / 1e6:.2f} MB: " + ", ".join(f"{x['path']} {x['size'] / 1024:,.0f} KB, about {reader.time_for(x['size']):.1f}s" for x in todo[:4]) + (" ..." if len(todo) > 4 else ""))

    def one(x):
        wrong, spent = fetch(repo, x, to, log)
        if not wrong:
            reader.add(x["size"], spent)
            say(f"wave 2: {x['path']} is here")
        return x, wrong

    with ThreadPoolExecutor(a.at_once) as pool:
        for _ in range(3):
            if not todo:
                break
            missed = [(x, w) for x, w in pool.map(one, todo) if w]
            if missed:
                say(f"read-back: {len(missed)} did not come right, and go again: " + ", ".join(f"{x['path']} ({w})" for x, w in missed[:6]))
            todo = [x for x, _ in missed]
    for x in log:
        print("        " + x)
    here = [x["path"] for x in big if x not in todo]
    git("hash-object", "-w", "--no-filters", "--stdin-paths", input="\n".join(str(to / n) for n in here).encode())       # git holds them too, so it is an ordinary copy
    git("update-index", "-q", "--refresh")
    off = [x for x in git("status", "--porcelain", "-z", "--untracked-files=no").stdout.decode("utf-8", "replace").split("\0") if x]
    say(f"{len(files) - len(off)} of {len(files)} files are here, and the same as GitHub's at {commit[:7]}" + "".join(f"\n        NOT RIGHT {x[3:]}" for x in off[:20]))
    return 1 if off or todo else 0


if __name__ == "__main__":
    sys.exit(main())
