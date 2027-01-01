#!/usr/bin/env python3
"""After a push: the project's tests, behind the chat and to their own end. It speaks only when they fail. Claude Code runs it as a hook.

Where GitHub tests a push, it watches GitHub's result, so nothing runs on this computer. Otherwise it finds the project's own test command and runs that
on a clean copy of what was pushed, at low priority, so the chat can go on changing files. A push is never held up, and no clock stops the tests.

  pushed.py PROJECT                      what it would do there, and nothing else
  pushed.py PROJECT --use "npm run check"    use this command for that project on this computer. --use "" means none

hook.py off switches it off, with the other two.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from hook import OFF, top

KEPT = Path.home() / ".frontier" / "tests.json"         # {project folder: its command}
HIDE = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}
PUSH = re.compile(r"(?m)(?:^|[;&|(]|\b(?:then|do)\s)\s*git(?:\s+-C\s+(\"[^\"]+\"|'[^']+'|\S+)|\s+-c\s+\S+|\s+--[\w-]+)*\s+push\b(?![^;&|\n]*\s(?:--dry-run|-n|--delete|-d)\b)")
MOVED = re.compile(r"(?:^|[;&|(\n])\s*(?:cd|Set-Location)\s+(\"[^\"]+\"|'[^']+'|[^\s;&|]+)")
AWAY = re.compile(r"No module named '?([\w.]+)|Cannot find (?:module|package) '([^'./][^']*)'|(command not found|is not recognized as|No such file or directory: '(?:npm|cargo|go))")


def git(root, *a):
    return subprocess.run(["git", "-C", str(root), *a], capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, **HIDE).stdout.strip()


def where(ask):
    """The project that was pushed, or None when this was no push."""
    said = str((ask.get("tool_input") or {}).get("command") or "")
    said = re.sub(r"(?s)<<-?\s*['\"]?(\w+)['\"]?([^\n]*)\n.*?\n\s*\1\b", r"\2", said)              # words in a message are no command
    said = re.sub(r"(?s)((?:-C|\bcd|Set-Location)\s+)?(\"(?:[^\"\\]|\\.)*\"|'[^']*')", lambda m: m[0] if m[1] else "''", said)      # a folder's name stays
    if not (m := PUSH.search(said)):
        return None
    at = Path(ask.get("cwd") or ".")
    for step in [*(x[1] for x in MOVED.finditer(said[:m.start() + 1])), *([m[1]] if m[1] else [])]:
        at = at / os.path.expanduser(step.strip("\"'"))
    return top(at)


def own(root):
    try:
        return json.loads(KEPT.read_text(encoding="utf-8")).get(str(root))
    except (OSError, ValueError):
        return None


def command(root):
    """The project's own way to run its tests, or None."""
    if (mine := own(root)) is not None:
        return mine or None
    has = lambda *n: any((root / x).exists() for x in n)  # noqa: E731
    try:
        test = json.loads((root / "package.json").read_text(encoding="utf-8"))["scripts"]["test"]
        if "no test specified" not in test:
            return "npm test --silent"
    except (OSError, ValueError, KeyError, TypeError):
        pass
    if has("Cargo.toml"):
        return "cargo test --quiet"
    if has("go.mod"):
        return "go test ./..."
    if has("tests", "test") and (has("pyproject.toml", "pytest.ini", "setup.cfg", "tox.ini", "conftest.py", "tests/conftest.py") or next(root.glob("test*/test_*.py"), None)):
        py = next((str(p) for p in (root / ".venv/bin/python", root / ".venv/Scripts/python.exe") if p.is_file()), sys.executable)
        if subprocess.run([py, "-c", "import pytest"], capture_output=True, stdin=subprocess.DEVNULL, **HIDE).returncode == 0:
            return f'"{py}" -B -m pytest -q -p no:cacheprovider'
        return f'"{py}" -B -m unittest discover -s {"tests" if has("tests") else "test"} -t .' if has("tests/__init__.py", "test/__init__.py") else None
    return None


def github(root, sha, first=90, every=float(os.environ.get("FRONTIER_WATCH") or 15)):
    """GitHub's own checks on this commit: None when it has none, else what failed."""
    m = re.search(r"github\.com[:/]+([\w.-]+/[\w.-]+?)(?:\.git)?/?$", git(root, "config", "--get", "remote.origin.url"))
    gh = shutil.which("gh")
    if not m or not gh or not any((root / ".github/workflows").glob("*.y*ml")):
        return None
    began, ended = time.time(), 0
    while True:
        r = subprocess.run([gh, "api", f"repos/{m[1]}/commits/{sha}/check-runs?per_page=100"], capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, **HIDE)
        try:
            runs = json.loads(r.stdout)["check_runs"] if r.returncode == 0 else []
        except (ValueError, KeyError):
            runs = []
        if not runs and time.time() - began > first:            # it does not test this branch, or it cannot be asked
            return None
        ended = ended + 1 if runs and all(x["status"] == "completed" for x in runs) else 0
        if ended > 1:                                           # twice, because a check can start when another ends
            return [f"{x['name']}: {x['html_url']}" for x in runs if x["conclusion"] in ("failure", "timed_out", "startup_failure")]
        time.sleep(every)


def run(root, sha, cmd):
    """(did it pass, or None when it could not run here, its last lines)"""
    at = Path(tempfile.mkdtemp(prefix="pushed-"))
    try:
        pack = at / "copy.tar"
        subprocess.run(["git", "-C", str(root), "archive", "-o", str(pack), sha], check=True, capture_output=True, **HIDE)
        copy = at / "copy"
        shutil.unpack_archive(pack, copy, "tar")
        for name in ("node_modules", ".venv"):          # what was installed is lent to the copy, not installed again
            if (root / name).is_dir() and not (copy / name).exists():
                if os.name == "nt":
                    subprocess.run(["cmd", "/d", "/c", "mklink", "/J", str(copy / name), str(root / name)], capture_output=True, **HIDE)
                else:
                    (copy / name).symlink_to(root / name)
        calm = {"creationflags": subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS} if os.name == "nt" else {"preexec_fn": lambda: os.nice(10)}
        r = subprocess.run(cmd, shell=True, cwd=copy, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", **calm)
        last = r.stdout.strip()[-3000:]
        gone = AWAY.search(last) if r.returncode else None
        if gone and not (gone[1] and next(copy.glob(f"**/{gone[1].split('.')[0]}*"), None)):       # something is not installed here, which says nothing of the code
            return None, last
        return r.returncode == 0, last
    finally:
        for name in ("node_modules", ".venv"):          # the loan goes first, so clearing up cannot reach the real one
            lent = at / "copy" / name
            if lent.is_symlink():
                lent.unlink()
            elif os.name == "nt" and lent.exists() and (root / name).is_dir():
                subprocess.run(["cmd", "/d", "/c", "rmdir", str(lent)], capture_output=True, **HIDE)
        if not any((at / "copy" / n).exists() and (root / n).is_dir() for n in ("node_modules", ".venv")):
            shutil.rmtree(at, ignore_errors=True)


def after(ask):
    """What to tell the chat, or nothing."""
    root = where(ask)
    if not root or own(root) == "":
        return ""
    sha = git(root, "rev-parse", "HEAD")
    if not sha or not git(root, "branch", "-r", "--contains", sha):         # it did not go
        return ""
    done = KEPT.parent / "pushed" / hashlib.sha256(str(root).encode()).hexdigest()[:12]
    if done.is_file() and done.read_text() == sha:                          # a second push of the same commit has nothing new to say
        return ""
    done.parent.mkdir(parents=True, exist_ok=True)
    done.write_text(sha)
    began = time.time()
    found = github(root, sha) if own(root) is None else None
    if found is not None:
        return f"GitHub's checks on {sha[:7]}, the commit that was just pushed, have ended. These FAILED:\n" + "\n".join(found) + "\nTell the person." if found else ""
    cmd = command(root)
    if not cmd:
        return ""
    ok, last = run(root, sha, cmd)
    return f"The tests on {sha[:7]}, the commit that was just pushed, have ended after {time.time() - began:.0f} s. They FAIL:\n$ {cmd}\n{last}\nTell the person." if ok is False else ""


def main():
    for s in (sys.stdin, sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) > 1:
        ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
        ap.add_argument("project")
        ap.add_argument("--use", metavar="COMMAND")
        a = ap.parse_args()
        root = top(a.project)
        if not root:
            sys.exit(f"pushed: {a.project} is not in a git project")
        if a.use is not None:
            try:
                kept = json.loads(KEPT.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                kept = {}
            KEPT.parent.mkdir(exist_ok=True)
            KEPT.write_text(json.dumps(kept | {str(root): a.use}, indent=1), encoding="utf-8")
        watch = own(root) is None and any((root / ".github/workflows").glob("*.y*ml"))
        return print(f"after a push from {root}: " + ("watch GitHub's checks, and if none start, run: " if watch else "run: ") + (command(root) or "nothing, no test command was found"))
    if OFF.is_file() or os.environ.get("BARE_AGENTS_WORKER"):
        return
    try:
        told = after(json.loads(sys.stdin.read() or "{}"))
    except Exception:           # it is only a help: nothing it does may stand in the way
        return
    if told:                    # exit code 2 is what wakes the chat
        print(told, file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
