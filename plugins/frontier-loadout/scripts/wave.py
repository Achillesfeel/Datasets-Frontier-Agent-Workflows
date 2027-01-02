#!/usr/bin/env python3
"""A project from GitHub in waves: the small files at once, then the big ones, aimed by size. It ends as an ordinary git copy.

  wave.py OWNER/REPO --to FOLDER                 the default branch, with its history
  wave.py OWNER/REPO@BRANCH --to FOLDER          another branch. --depth 1 leaves the history behind
  the same again                                 goes on with a copy that was not finished

Wave 1 is one git call that brings every file under --small KB, so work can start. The reader weighs the big ones, and wave 2 fires by itself, biggest
first. First-attempt download times are kept by size band. Wave 2 adds 15% to the estimate by default, with a one-second minimum. A late file
gives up its slot and can resume from the bytes it kept, with a further 10% multiplier for each retry. Each big file's size and fingerprint are held against
GitHub's own. Exit code: 0 when every file is here and right, 1 when not.
"""
import argparse
import hashlib
import http.client
import json
import os
import shutil
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from pathlib import Path

HIDE = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}
RAW = os.environ.get("FRONTIER_RAW") or "https://raw.githubusercontent.com"
KEPT = Path.home() / ".frontier" / "line.json"          # what each size took on this computer, from one run to the next
LEAST = 1.0                     # seconds. Under this a late file is only noise


class Clock:
    """How long each size takes, measured: the slow end of what files near that size took lately, with the line as busy as it is."""

    def __init__(self, size, took):
        self.lock, self.each, self.now = threading.Lock(), took / max(1, size / 1024), {}
        try:
            self.old = {int(k): v for k, v in json.loads(KEPT.read_text()).items()}
        except (OSError, ValueError):
            self.old = {}

    def add(self, size, took):
        with self.lock:
            self.now.setdefault(size.bit_length(), []).append([size, took])

    def time_for(self, size):
        """Use this size-bit band and its neighbours: current samples, then saved ones, then a per-KiB estimate."""
        with self.lock:
            for rows in (self.now, self.old):
                near = sorted(t * max(0.5, size / s) if s < size else t for k in (-1, 0, 1) for s, t in rows.get(size.bit_length() + k, [])[-30:])
                if len(near) >= 4:
                    return near[int(0.9 * (len(near) - 1))]
            return 1 + self.each * size / 1024

    def keep(self):
        KEPT.parent.mkdir(exist_ok=True)
        KEPT.write_text(json.dumps({k: (self.old.get(k, []) + self.now.get(k, []))[-60:] for k in {*self.old, *self.now}}))


def right(at, x):
    try:
        data = at.read_bytes()
    except OSError:
        return "missing"
    if len(data) != x["size"]:
        return f"short, {len(data):,} of {x['size']:,} bytes"
    return "" if hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() == x["sha"] else "not the same"


def fetch(url, x, to, most, key):
    """Fetch one file within its read allowance, keeping partial bytes for the next attempt."""
    at = to / x["path"]
    half, t = at.with_name(at.name + ".part"), time.monotonic()
    at.parent.mkdir(parents=True, exist_ok=True)
    have = was = half.stat().st_size if half.exists() else 0
    ask = urllib.request.Request(url, headers={"Accept-Encoding": "identity", **({"Range": f"bytes={have}-"} if have else {}), **({"Authorization": f"token {key}"} if key else {})})
    try:
        with urllib.request.urlopen(ask, timeout=most) as r, open(half, "ab" if r.status == 206 else "wb") as f:
            have = have if r.status == 206 else 0
            connection = r.fp.raw._sock  # urllib's buffered HTTP(S) response shares this socket.
            while have < x["size"] and (remaining := most - (time.monotonic() - t)) > 0:
                connection.settimeout(remaining)
                if not (data := r.read1(1 << 18)):
                    break
                f.write(data)
                have += len(data)
    except (OSError, http.client.HTTPException):
        pass
    took = time.monotonic() - t
    if have < x["size"]:
        return False, have - was, took
    if right(half, x):
        half.unlink()                                   # all here and not the same: it starts again from nothing
        return False, 0, took
    os.chmod(half, 0o755 if x["mode"] == "100755" else 0o644)
    os.replace(half, at)
    return True, have - was, took


def got_out(url):
    """Is this address closed to somebody without a login?"""
    try:
        urllib.request.urlopen(urllib.request.Request(url, headers={"Range": "bytes=0-0"}), timeout=20).close()
    except urllib.error.HTTPError as e:
        return e.code in (401, 403, 404)
    except OSError:
        pass
    return False


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo", metavar="OWNER/REPO[@BRANCH]")
    ap.add_argument("--to", required=True, metavar="FOLDER")
    ap.add_argument("--small", type=int, default=64, metavar="KB", help="files under this size go in the first wave (default 64)")
    ap.add_argument("--depth", type=int, help="only this many commits")
    ap.add_argument("--at-once", type=int, default=16)
    ap.add_argument("--buffer", type=float, default=15, metavar="%%", help="room on top of the measured time before a file is let go for now (default 15)")
    a = ap.parse_args()
    repo, _, ref = a.repo.partition("@")
    t0, to = time.time(), Path(a.to).resolve()
    env = {**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_TERMINAL_PROMPT": "0"}          # git brings nothing behind our back
    sh = lambda *x, **k: subprocess.run(x, capture_output=True, env=env, **HIDE, **k)  # noqa: E731
    git = lambda *x, **k: sh("git", "-C", str(to), *x, **k)  # noqa: E731
    say = lambda x: print(f"{time.time() - t0:5.1f}s  {x}", flush=True)  # noqa: E731

    resuming = (to / ".git" / "wave").exists()
    if to.exists() and any(to.iterdir()) and not resuming:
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
    small = [x for x in files if x["size"] < a.small * 1024]
    size = sum(x["size"] for x in small)
    paths = [x["path"] for x in small]
    if resuming:
        # Existing files can have local edits. Git reports those in the final status.
        paths = [name for name in paths if not ((to / name).is_file() or (to / name).is_symlink())]
    if paths:
        r = git("checkout-index", "-z", "--stdin", input="\0".join(paths).encode())
        if r.returncode:
            say("wave 1: could not check out the small files")
            print(r.stderr.decode("utf-8", "replace").strip(), file=sys.stderr)
            return 1
    say(f"wave 1: {len(small)} small files are here, {size / 1e6:.2f} MB. Work can start")
    todo, here = [], []
    for entry in big:
        path = to / entry["path"]
        if not os.path.lexists(path):
            todo.append(entry)
        elif not right(path, entry):
            here.append(entry["path"])
        # Git reports any existing worktree file that differs from the downloaded revision.
    clock = Clock(size, took)
    if todo:
        say(f"reader: {len(todo)} big ones, {sum(x['size'] for x in todo) / 1e6:.2f} MB: " + ", ".join(f"{x['path']} {x['size'] / 1024:,.0f} KB, about {clock.time_for(x['size']):.1f}s" for x in todo[:4]) + (" ..." if len(todo) > 4 else ""))

    go, lost, key = Counter(), Counter(), ""
    if todo and got_out(f"{RAW}/{repo}/{commit}/{urllib.parse.quote(todo[-1]['path'])}"):      # a private project wants the login
        key = sh(shutil.which("gh") or "gh", "auth", "token").stdout.decode().strip()

    def one(x):
        if lost[x["path"]]:                            # not a byte came last time, so the line gets a moment
            time.sleep(2 ** lost[x["path"]])
        most = max(LEAST, clock.time_for(x["size"]) * (1 + a.buffer / 100) * 1.1 ** go[x["path"]])      # 10% more each time it goes again
        ok, new, took = fetch(f"{RAW}/{repo}/{commit}/{urllib.parse.quote(x['path'])}", x, to, most, key)
        if ok and not go[x["path"]] and new == x["size"]:
            clock.add(x["size"], took)
        return x, ok, new

    left = []
    with ThreadPoolExecutor(a.at_once) as pool:
        out = {pool.submit(one, x) for x in todo}
        while out:
            done, out = wait(out, return_when=FIRST_COMPLETED)
            for f in done:
                x, ok, new = f.result()
                if ok:
                    continue
                n = x["path"]
                go[n], lost[n] = go[n] + 1, 0 if new else lost[n] + 1
                if lost[n] < 5:                         # its place has gone to the next one, and it waits its turn again
                    out.add(pool.submit(one, x))
                else:
                    left.append(x)
    if todo:
        clock.keep()
        say(f"wave 2: {len(todo) - len(left)} of {len(todo)} big ones are here. {len(go)} ran late, were let go and went on from where they were" + (f", {sum(go.values())} times in all" if go else ""))
    here.extend(x["path"] for x in todo if x not in left)
    git("-c", "core.looseCompression=0", "hash-object", "-w", "--no-filters", "--stdin-paths", input="\n".join(str(to / n) for n in here).encode())       # git holds them too, so it is an ordinary copy
    git("update-index", "-q", "--refresh")
    off = [x for x in git("status", "--porcelain", "-z", "--untracked-files=no").stdout.decode("utf-8", "replace").split("\0") if x]
    say(f"{len(files) - len(off)} of {len(files)} files are here, and the same as GitHub's at {commit[:7]}" + "".join(f"\n        NOT RIGHT {x[3:]}" for x in off[:20]))
    return 1 if off or left else 0


if __name__ == "__main__":
    sys.exit(main())
