#!/usr/bin/env python3
"""Many commands in one go, instead of one model turn for each.

  batch.py "git status -sb" "git log -5 --oneline" "python -m pytest -q"     all at once
  batch.py --steps "npm ci" "npm test" "npm run build"                       one after another, stops at the first failure
  batch.py --steps --from 3 "npm ci" "npm test" "npm run build"              go on from step 3
  batch.py "npm run build" "pip check" --then "npm test" "npm run lint" --then "npm run e2e"      waves: each starts when the last one is through
  batch.py --read src/a.py src/b.py --file list.txt --out packet.md          files too, commands from a list, saved for a bare agent

  batch.py --more FOLDER        what has come in since, from a list that was still going. --stop FOLDER ends it

Each result comes out the moment it is ready, marked with its number, exit code and time. A job is done when it ends by itself, never because a
clock ran out: its place goes to the next one in the list. After 110 seconds, just inside the two minutes a tool call gets, this call goes home
with what is ready, the rest carries on, and --more brings it. --deadline changes how long the call waits. Only --timeout ends a job.
A step that passed shows its last 10 lines. Start a step with "3: " when exit code 3 is the right one. Commands run in bash, or in PowerShell on Windows; --shell picks
another. A command that deletes, publishes, merges or throws work away is refused: run that one by itself, after you have read this.
Exit code: 0 when all passed, 1 when any failed, 2 when it refused, 3 when some are still going.
"""
import argparse
import errno
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

ALONE = re.compile(r"(?i)\brm\s+-\w*[rf]|(?:^|[;&|(]\s*)(remove-item|del|rmdir|rd|format|shutdown|mkfs)\b|\bgit\s+(push|merge|rebase|clean|reset\s+--hard|branch\s+-D|checkout\s+--|restore)\b"
                   r"|\bgh\s+(pr\s+merge|release|repo\s+(delete|create|edit)|secret)\b|\bgh\s+api\b.*(-X|--method)\s*(DELETE|PUT|PATCH|POST)|\b(npm|cargo|twine)\s+(publish|upload)\b")


HIDE = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {"start_new_session": True}


def end(p):
    """A job goes, and everything it started."""
    try:
        subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW) if os.name == "nt" else os.killpg(p.pid, signal.SIGKILL)
    except OSError:                 # it had just gone by itself
        pass


def note(at, text):
    """Written beside and then moved, so nobody reads half of it."""
    with open(at + ".new", "w", encoding="utf-8") as f:
        f.write(text)
    for _ in range(20):
        try:
            return os.replace(at + ".new", at)
        except PermissionError:     # Windows, while somebody reads it
            time.sleep(0.05)


def read(at):
    try:
        with open(at, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def watch(at, wait, runner=None):
    """Shows what comes in until the list is through, or until it is time to go home."""
    until, done = time.time() + wait, False
    said = int(read(f"{at}/shown") or 0)
    with open(f"{at}/said", "rb") as f:
        f.seek(said)
        while True:
            done = os.path.exists(f"{at}/exit") or bool(runner and runner.poll() is not None)        # looked at before the last read, so nothing is missed
            if new := f.read():
                said += len(new)
                sys.stdout.write(new.decode("utf-8", "replace"))
                sys.stdout.flush()
            if done or time.time() > until:
                break
            time.sleep(0.004)
    if done:
        code = int(read(f"{at}/exit") or 1)
        for _ in range(50):                             # Windows keeps hold of it until the runner has quite gone
            shutil.rmtree(at, ignore_errors=True)
            if not os.path.exists(at):
                break
            time.sleep(0.02)
        return code
    note(f"{at}/shown", str(said))
    now = {}
    if runner:
        try:
            runner.stdin.write(b"go on")
            runner.stdin.flush()
        except OSError as error:
            # Windows can report a child closing its control pipe as EINVAL.
            if error.errno != errno.EPIPE and (os.name != "nt" or error.errno != errno.EINVAL):
                raise
        for _ in range(500):
            if os.path.exists(f"{at}/exit") or runner.poll() is not None:
                return watch(at, 0, runner)
            now = json.loads(read(f"{at}/now") or "{}")
            # An empty status can arrive just before the final output is flushed.
            if now.get("going") or now.get("waiting"):
                break
            time.sleep(0.01)
    else:
        now = json.loads(read(f"{at}/now") or "{}")
    for i, (c, t) in now.get("going", {}).items():
        log = f"{at}/{i}.log"
        rows = [x for x in open(log, encoding="utf-8", errors="replace").read()[-2000:].split("\n") if x.strip()] if os.path.exists(log) else []
        print(f"== {i} STILL GOING, {time.time() - t:.0f}s so far" + (f", last heard from {time.time() - os.path.getmtime(log):.0f}s ago: {rows[-1][:200]}" if rows else ", nothing said yet") + f"  {c}")
    print(f"== {len(now.get('going', {}))} still going, {now.get('waiting', 0)} waiting for a place. They carry on without this call. The rest of it:\n"
          f"{'python' if os.name == 'nt' else 'python3'} -B \"{os.path.abspath(__file__)}\" --more \"{at}\"")
    return 3


def main():
    at = os.environ.pop("FRONTIER_BATCH", "")           # set in the runner, which does the work and outlives the call
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace", **({"newline": "\n"} if at else {}))       # the call that shows it turns the lines into this computer's own
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("commands", nargs="*")
    ap.add_argument("--file", help="more commands, one a line")
    ap.add_argument("--read", nargs="+", action="extend", default=[], metavar="PATH", help="files to show with line numbers")
    ap.add_argument("--require-reads", action="store_true", help="exit 1 when a requested file cannot be read")
    ap.add_argument("--steps", action="store_true", help="in order, stop at the first failure")
    ap.add_argument("--cwd", default=".")
    ap.add_argument("--then", nargs="+", action="append", default=[], metavar="COMMAND", help="another wave, once the one before has passed")
    ap.add_argument("--at-once", type=int, default=16, help="how many run together (default 16). Fewer for heavy builds, so they do not fight each other")
    ap.add_argument("--from", dest="first", type=int, default=1, metavar="N", help="start at this one")
    ap.add_argument("--deadline", type=float, default=110, help="seconds this call waits before it goes home (default 110). The jobs carry on")
    ap.add_argument("--timeout", type=float, help="end a command after this many seconds (default: never)")
    ap.add_argument("--more", metavar="FOLDER", help="what has come in since, from a list still going")
    ap.add_argument("--stop", metavar="FOLDER", help="end a list still going")
    ap.add_argument("--lines", type=int, default=200, help="most lines shown of each result, the end kept (default 200)")
    ap.add_argument("--shell", help="bash, pwsh, powershell or cmd")
    ap.add_argument("--out", help="write it here instead, for a bare agent's packet")
    a = ap.parse_args()
    if old := a.more or a.stop:
        if not os.path.isfile(f"{old}/said"):
            print("batch: that list is through, and all of it has been shown", file=sys.stderr)
            return 1
        if a.stop:
            note(f"{old}/stop", "")
        return watch(old, 20 if a.stop else a.deadline)
    todo = a.commands + ([x.strip() for x in open(a.file, encoding="utf-8-sig") if x.strip() and not x.startswith("#")] if a.file else [])
    waves = [len(todo), *map(len, a.then)]
    todo += [c for w in a.then for c in w]
    if not todo and not a.read:
        ap.error("give at least one command or --read a file")
    if bad := [c for c in todo if ALONE.search(c)]:
        print("batch: not in a batch, run it by itself: " + " | ".join(bad), file=sys.stderr)
        return 2
    sh = a.shell or next((s for s in (("pwsh", "powershell") if os.name == "nt" else ("bash", "sh")) if shutil.which(s)), "sh")
    how = {"cmd": ["cmd", "/d", "/s", "/c"], "pwsh": ["pwsh", "-NoProfile", "-Command"], "powershell": ["powershell", "-NoProfile", "-Command"]}.get(sh, [sh, "-c"])

    if not at:
        at = tempfile.mkdtemp(prefix="batch-")
        with open(f"{at}/said", "wb") as f:
            p = subprocess.Popen([sys.executable, "-B", "-S", os.path.abspath(__file__), *sys.argv[1:]], env={**os.environ, "FRONTIER_BATCH": at}, stdin=subprocess.PIPE, stdout=f, stderr=f, **HIDE)
        return watch(at, a.deadline, p)

    start, blocks, done, going, home, lock = time.time(), {}, {}, {}, [], threading.Lock()

    def tell():
        if home:
            note(f"{at}/now", json.dumps(dict(going={i: (c, t) for i, (c, t, _) in going.items()}, waiting=len(jobs) - len(done) - len(going))))

    def mind():
        """If the chat stops the call, its jobs stop too. If the call only went home, they carry on until somebody says stop."""
        # A buffered read can hold Python's stdin lock while the finished runner shuts down.
        if os.read(sys.stdin.fileno(), 5) == b"go on":
            a.out or blocks.clear()                     # the next call has its own room
            with lock:
                home.append(1)
                tell()
            while not os.path.exists(f"{at}/stop"):
                time.sleep(0.3)
        with lock:
            for _, _, p in going.values():
                end(p)
            print("== stopped, as asked. What had not finished is not done", flush=True)
            note(f"{at}/exit", "1") if os.path.exists(f"{at}/stop") else shutil.rmtree(at, ignore_errors=True)
            os._exit(1)

    def run(i, c):
        want = re.match(r"(\d+): ", c)
        c, t = c[want.end():] if want else c, time.time()
        with open(f"{at}/{i}.log", "w+b") as told:       # a file, not a pipe: what a command leaves running cannot hold the batch up
            with lock:
                # cmd strips the outer quotes with /s; preserve the command's own quoting.
                command = f'{subprocess.list2cmdline(how)} "{c}"' if os.name == "nt" and sh == "cmd" else [*how, c]
                p = subprocess.Popen(command, cwd=a.cwd, stdin=subprocess.DEVNULL, stdout=told, stderr=subprocess.STDOUT, **HIDE)
                going[i] = c, t, p
                tell()
            try:
                code, late = p.wait(a.timeout), b""
            except subprocess.TimeoutExpired:
                end(p)
                code, late = 124, f"\nstopped after {time.time() - t:.0f} s, as --timeout asked".encode()
                p.wait()
            with lock:
                going.pop(i, None)
            told.seek(0)
            text = told.read() + late
        return 0 if want and code == int(want[1]) else code or (1 if want else 0), text.decode("utf-8", "replace"), time.time() - t

    def put(i, text):
        if not a.out and sum(map(len, list(blocks.values()))) + len(text) > 26_000:            # more than one tool call shows, and it shows almost nothing
            head, *rows = text.split("\n")
            text = "\n".join([head, "(cut to fit one call: its last lines. --out FILE keeps it all)", *rows[-6:]])[:2_000]
        blocks[i] = text
        if a.out:
            with open(a.out, "w", encoding="utf-8", newline="\n") as f:
                f.write("\n\n".join(blocks[k] for k in sorted(blocks)) + "\n")
        else:
            print(text + "\n", flush=True)

    def show(i, c, got):
        code, text, took = got
        with lock:
            done[i] = got
            tell()
        rows = text.rstrip().split("\n")
        most = min(a.lines, 10) if a.steps and code == 0 else a.lines       # a step that passed needs few words
        cut = [f"... {len(rows) - most} earlier lines left out"] if len(rows) > most else []
        put(i, "\n".join([f"== {i}/{len(todo)} {'ok' if code == 0 else 'NOT RUN' if code is None else f'FAILED, exit {code}'} {took:.1f}s  {c}", *cut, *(x if len(x) < 1200 else x[:1200] + " ..." for x in rows[-most:])]))
    missed_reads = 0
    for k, p in enumerate(a.read, len(todo) + 1):
        try:
            with open(os.path.join(a.cwd, p), encoding="utf-8", errors="replace") as f:
                put(k, f"== {p}\n" + "".join(f"{i}  {row}" for i, row in enumerate(f, 1)).rstrip())
        except OSError as e:
            missed_reads += 1
            put(k, f"== {p}\nNOT READ: {e.strerror}")
    jobs = list(enumerate(todo, 1))[a.first - 1:]
    threading.Thread(target=mind, daemon=True).start()
    if a.steps:
        for i, c in jobs:
            show(i, c, run(i, c))
            if done[i][0] != 0:
                break
    else:
        first = 0
        for size in waves:
            wave = [(i, c) for i, c in jobs if first < i <= first + size]
            first += size
            with ThreadPoolExecutor(max(1, min(a.at_once, len(wave)))) as pool:
                out = {pool.submit(run, i, c): (i, c) for i, c in wave}
                for f in as_completed(out):
                    show(*out[f], f.result())
            if any(d[0] != 0 for d in done.values()):
                break
    failed, skipped = [str(i) for i, d in sorted(done.items()) if d[0]], len(jobs) - len(done) + sum(d[0] is None for d in done.values())
    ran = sum(d[0] is not None for d in done.values())
    failed_reads = missed_reads if a.require_reads else 0
    read_summary = f", {failed_reads} read{'s' if failed_reads != 1 else ''} failed" if failed_reads else ""
    last = f"== {ran - len(failed)} passed" + (f", failed: {', '.join(failed)}" if failed else "") + (f", {skipped} not run" if skipped else "") + read_summary + f", {time.time() - start:.1f}s"
    print(last + (f"  {a.out}" if a.out else ""))
    if a.steps and failed:
        print(f"next: fix it, then run the same again with --from {failed[0]}")
    sys.stdout.flush()
    code = int(bool(failed or skipped or failed_reads))
    note(f"{at}/exit", str(code))
    return code


if __name__ == "__main__":
    sys.exit(main())
