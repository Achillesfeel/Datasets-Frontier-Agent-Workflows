#!/usr/bin/env python3
"""Many commands in one go, instead of one model turn for each.

  batch.py "git status -sb" "git log -5 --oneline" "python -m pytest -q"     all at once
  batch.py --steps "npm ci" "npm test" "npm run build"                       one after another, stops at the first failure
  batch.py --steps --from 3 "npm ci" "npm test" "npm run build"              go on from step 3
  batch.py "npm run build" "pip check" --then "npm test" "npm run lint" --then "npm run e2e"      waves: each starts when the last one is through
  batch.py --read src/a.py src/b.py --file list.txt --out packet.md          files too, commands from a list, saved for a bare agent

Each result comes out the moment it is ready, marked with its number, exit code and time, so nothing is lost if the call is cut short. One
clock covers the whole list: 110 seconds, just inside the two minutes a tool call gets. Give --deadline more when it runs in the background.
A step that passed shows its last 10 lines. Start a step with "3: " when exit code 3 is the right one. Commands run in bash, or in PowerShell on Windows; --shell picks
another. A command that deletes, publishes, merges or throws work away is refused: run that one by itself, after you have read this.
Exit code: 0 when all passed, 1 when any failed, 2 when it refused.
"""
import argparse
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

ALONE = re.compile(r"(?i)\brm\s+-\w*[rf]|(?:^|[;&|(]\s*)(remove-item|del|rmdir|rd|format|shutdown|mkfs)\b|\bgit\s+(push|merge|rebase|clean|reset\s+--hard|branch\s+-D|checkout\s+--|restore)\b"
                   r"|\bgh\s+(pr\s+merge|release|repo\s+(delete|create|edit)|secret)\b|\bgh\s+api\b.*(-X|--method)\s*(DELETE|PUT|PATCH|POST)|\b(npm|cargo|twine)\s+(publish|upload)\b")


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("commands", nargs="*")
    ap.add_argument("--file", help="more commands, one a line")
    ap.add_argument("--read", nargs="+", action="extend", default=[], metavar="PATH", help="files to show with line numbers")
    ap.add_argument("--steps", action="store_true", help="in order, stop at the first failure")
    ap.add_argument("--cwd", default=".")
    ap.add_argument("--then", nargs="+", action="append", default=[], metavar="COMMAND", help="another wave, once the one before has passed")
    ap.add_argument("--at-once", type=int, default=16, help="how many run together (default 16). Fewer for heavy builds, so they do not fight each other")
    ap.add_argument("--from", dest="first", type=int, default=1, metavar="N", help="start at this one")
    ap.add_argument("--deadline", type=float, default=110, help="seconds for the whole list (default 110)")
    ap.add_argument("--timeout", type=float, default=1e9, help="most seconds for one command")
    ap.add_argument("--lines", type=int, default=200, help="most lines shown of each result, the end kept (default 200)")
    ap.add_argument("--shell", help="bash, pwsh, powershell or cmd")
    ap.add_argument("--out", help="write it here instead, for a bare agent's packet")
    a = ap.parse_args()
    todo = a.commands + ([x.strip() for x in open(a.file, encoding="utf-8-sig") if x.strip() and not x.startswith("#")] if a.file else [])
    waves = [len(todo), *map(len, a.then)]
    todo += [c for w in a.then for c in w]
    if not todo and not a.read:
        ap.error("give at least one command or --read a file")
    if bad := [c for c in todo if ALONE.search(c)]:
        print("batch: not in a batch, run it by itself: " + " | ".join(bad), file=sys.stderr)
        return 2
    sh = a.shell or next((s for s in (("pwsh", "powershell") if os.name == "nt" else ("bash", "sh")) if shutil.which(s)), "sh")
    how = {"cmd": ["cmd", "/d", "/c"], "pwsh": ["pwsh", "-NoProfile", "-Command"], "powershell": ["powershell", "-NoProfile", "-Command"]}.get(sh, [sh, "-c"])

    start, blocks, done = time.time(), {}, {}

    def run(c):
        want = re.match(r"(\d+): ", c)
        c, t, left = c[want.end():] if want else c, time.time(), a.deadline - (time.time() - start)
        if left <= 0:
            return None, "not started, the time was up", 0
        own = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {"start_new_session": True}
        with tempfile.TemporaryFile() as told:       # a file, not a pipe: what a command leaves running cannot hold the batch up
            p = subprocess.Popen([*how, c], cwd=a.cwd, stdin=subprocess.DEVNULL, stdout=told, stderr=subprocess.STDOUT, **own)
            try:
                code, late = p.wait(min(a.timeout, left)), b""
            except subprocess.TimeoutExpired:       # it goes, and everything it started
                subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW) if os.name == "nt" else os.killpg(p.pid, signal.SIGKILL)
                code, late = 124, f"\nstopped after {time.time() - t:.0f} s".encode()
                p.wait()
            told.seek(0)
            text = told.read() + late
        return 0 if want and code == int(want[1]) else code or (1 if want else 0), text.decode("utf-8", "replace"), time.time() - t

    def put(i, text):
        if not a.out and sum(map(len, blocks.values())) + len(text) > 26_000:            # more than one tool call shows, and it shows almost nothing
            head, *rows = text.split("\n")
            text = "\n".join([head, "(cut to fit one call: its last lines. --out FILE keeps it all)", *rows[-6:]])[:2_000]
        blocks[i] = text
        if a.out:
            with open(a.out, "w", encoding="utf-8", newline="\n") as f:
                f.write("\n\n".join(blocks[k] for k in sorted(blocks)) + "\n")
        else:
            print(text + "\n", flush=True)

    def show(i, c, got):
        code, text, took = done[i] = got
        rows = text.rstrip().split("\n")
        most = min(a.lines, 10) if a.steps and code == 0 else a.lines       # a step that passed needs few words
        cut = [f"... {len(rows) - most} earlier lines left out"] if len(rows) > most else []
        put(i, "\n".join([f"== {i}/{len(todo)} {'ok' if code == 0 else 'NOT RUN' if code is None else f'FAILED, exit {code}'} {took:.1f}s  {c}", *cut, *(x if len(x) < 1200 else x[:1200] + " ..." for x in rows[-most:])]))
    for k, p in enumerate(a.read, len(todo) + 1):
        try:
            with open(os.path.join(a.cwd, p), encoding="utf-8", errors="replace") as f:
                put(k, f"== {p}\n" + "".join(f"{i}  {row}" for i, row in enumerate(f, 1)).rstrip())
        except OSError as e:
            put(k, f"== {p}\nNOT READ: {e.strerror}")
    jobs = list(enumerate(todo, 1))[a.first - 1:]
    if a.steps:
        for i, c in jobs:
            show(i, c, run(c))
            if done[i][0] != 0:
                break
    else:
        first = 0
        for size in waves:
            wave = [(i, c) for i, c in jobs if first < i <= first + size]
            first += size
            with ThreadPoolExecutor(max(1, min(a.at_once, len(wave)))) as pool:
                out = {pool.submit(run, c): (i, c) for i, c in wave}
                for f in as_completed(out):
                    show(*out[f], f.result())
            if any(d[0] != 0 for d in done.values()):
                break
    failed, skipped = [str(i) for i, d in sorted(done.items()) if d[0]], len(jobs) - len(done) + sum(d[0] is None for d in done.values())
    ran = sum(d[0] is not None for d in done.values())
    end = f"== {ran - len(failed)} passed" + (f", failed: {', '.join(failed)}" if failed else "") + (f", {skipped} not run" if skipped else "") + f", {time.time() - start:.1f}s"
    print(end + (f"  {a.out}" if a.out else ""))
    if a.steps and failed:
        print(f"next: fix it, then run the same again with --from {failed[0]}")
    return 1 if failed or skipped else 0


if __name__ == "__main__":
    sys.exit(main())
