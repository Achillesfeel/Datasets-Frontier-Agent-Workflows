#!/usr/bin/env python3
"""The helper that starts with every chat. It puts the loadout's work beside Bash, as five tools: burst, find, ask, write and fix.

Claude Code starts it when the plugin is on, and talks to it in lines of JSON (the Model Context Protocol). Each tool runs one of the scripts here and
hands back what it prints. It ends with the chat, and so does everything it started, other than the warm project and the standing crew, which other chats share.

The tools that cost money stop at US$2 for each chat. FRONTIER_CAP_USD sets another figure.
"""
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
WAIT = 100                      # at 120 seconds Claude Code puts a tool call in the background, and a chat can end before it is back
CAP = float(os.environ.get("FRONTIER_CAP_USD") or 2)
FITS = 26_000
lock, spent, going = threading.Lock(), [0.0], {}


def shell():
    """Prefer a working Git Bash on Windows. Otherwise use the batcher's default shell."""
    if os.name != "nt":
        return None
    git = shutil.which("git")
    near = [Path(os.environ.get("CLAUDE_CODE_GIT_BASH_PATH") or "none"), *([p / "bin/bash.exe" for p in Path(git).resolve().parents[:3]] if git else [])]
    for path in dict.fromkeys(near):
        if path.is_file():
            try:
                probe = subprocess.run([str(path), "--version"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                       stderr=subprocess.DEVNULL, timeout=2, creationflags=subprocess.CREATE_NO_WINDOW)
            except (OSError, subprocess.TimeoutExpired):
                continue
            if probe.returncode == 0:
                return str(path)
    return None


SHELL = shell()
KIND = "bash" if os.name != "nt" or SHELL else "PowerShell"
some = lambda what: {"type": "array", "items": {"type": "string"}, "description": what}  # noqa: E731
PROJECT = {"type": "string", "description": "The project's folder. Leave it out for the one this chat is in"}
TOOLS = {
    "burst": (f"Run a batch of known commands or file reads and get their results together. Use steps for commands that depend on the previous result. "
              f"Commands run in {KIND}. Anything that deletes, pushes, merges or publishes is refused: run that by itself in Bash.",
              {"commands": some("Shell commands"), "read": some("Files to show with line numbers"), "steps": {"type": "boolean", "description": "One after another, stopping at the first failure"},
               "seconds": {"type": "number", "description": "How long to wait here, 100 at most. What is not through by then carries on, and the answer says how to get the rest"}, "project": PROJECT}, []),
    "find": ("Find relevant code by what it does, by a named place, or by exact text. Returns matches from the project index or a packet with available callers, dependencies and tests. "
             "For a known file or missing index coverage, an exact source read can be enough.",
             {"about": some("What it does in plain words, or names and places such as late_fee or src/billing.py:120"), "exact": some("Exact text: every line it stands on"), "wide": {"type": "boolean", "description": "Up to 25,000 characters, not 12,000"}, "project": PROJECT}, []),
    "ask": ("Trace questions about code with workers that return short answers and source references. Use it when following callers or checking separate questions would help. "
            "Supply file globs for a reading job over those files. Check what was covered before relying on the result.",
            {"questions": some("Questions the job needs answered"), "files": some('Read matching files, such as "notes/*.md"'),
             "sure": {"type": "boolean", "description": "Two look and a better one settles it, for when a wrong answer would cost a lot"}, "project": PROJECT}, ["questions"]),
    "write": ("Ask a fresh worker for a self-contained draft, such as a missing test, doc page or second opinion. It receives a packet about each named place and returns draft text for review and verification.",
              {"what": {"type": "string", "description": "Exactly what to bring back, in what style, and nothing else"}, "places": some("Functions, classes or path:line. Each gets its own agent"), "project": PROJECT}, ["what", "places"]),
    "fix": ("Try a repair against a command that reproduces the failure. The model ladder works in a copy and returns a candidate, check result and apply command for review.",
            {"what": {"type": "string", "description": "What is wrong, what done looks like and what to leave alone, in the person's own words"}, "check": {"type": "string", "description": "The command that fails now and passes when it is fixed"},
             "project": PROJECT}, ["what", "check"]),
}


def project(a):
    at = Path(a.get("project") or os.environ.get("CLAUDE_PROJECT_DIR") or ".").expanduser().resolve()
    if not at.is_dir():
        raise ValueError(f"no such folder: {at}")
    return at


def held(a):
    """The project, when it is one. Nobody's whole home folder is ever read into memory."""
    at = project(a)
    top = next((d for d in (at, *at.parents) if (d / ".git").exists()), None)
    if top in (None, Path.home()) and (not a.get("project") or at in (Path.home(), Path(at.anchor))):
        raise ValueError(f"{at} is not a project. Name one with project")
    return at


def end(p):
    """This one and everything it started."""
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
        return
    rows = [r.split() for r in subprocess.run(["ps", "-eo", "pid=,ppid="], capture_output=True, text=True, creationflags=0).stdout.splitlines()]
    todo, gone = [str(p.pid)], []
    while todo:
        gone.append(todo.pop())
        todo += [k for k, parent in rows if parent == gone[-1]]
    for k in gone:
        try:
            os.kill(int(k), signal.SIGKILL)
        except OSError:
            pass


def run(call, script, *args, cwd=None):
    how = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}
    with tempfile.TemporaryFile() as told:              # a file, so that nothing left running can hold the answer up
        p = subprocess.Popen([sys.executable, "-B", str(HERE / f"{script}.py"), *map(str, args)], cwd=cwd, stdin=subprocess.DEVNULL, stdout=told, stderr=subprocess.STDOUT, **how)
        with lock:
            going[call] = p
        p.wait()
        told.seek(0)
        return p.returncode, told.read().decode("utf-8", "replace").strip()


def paid(call, most, script, *args):
    """Runs one that costs money, inside what this chat has left."""
    with lock:
        most = min(most, CAP - spent[0])
        if most < 0.01:
            raise ValueError(f"this chat has used its US${CAP:.2f} for agents. FRONTIER_CAP_USD sets another figure, and the same scripts can be run from the skills with a cap of their own")
        spent[0] += most                                # held while it runs, so two at once cannot both have it
    said, was = "", most
    try:
        code, said = run(call, script, *args, "--cap-usd", f"{most:.2f}")
        found = re.findall(r"US\$(\d+\.\d+)", said)
        was = float(found[-1]) if found else 0
        return code, short(said, keep_end=script == "loop" or code != 0)
    finally:
        with lock:
            spent[0] += was - most


def short(text, most=FITS, *, keep_end=False):
    if len(text) <= most:
        return text
    notice = "\n(cut here to fit one call. Ask for less at a time)"
    ending = ""
    if keep_end:
        # Paid scripts can report the saved folder and receipt status after the answer.
        tail = text[-(most // 4):]
        ending = "\n" + (tail.partition("\n")[2] or tail)
    head = text[:most - len(notice) - len(ending)]
    return (head.rpartition("\n")[0] or head) + notice + ending


def work(call, name, a):
    if name == "burst":
        todo, read = a.get("commands") or [], a.get("read") or []
        if not todo and not read:
            raise ValueError("give commands or files to read")
        code, said = run(call, "batch", *(["--read", *read] if read else []), *(["--steps"] if a.get("steps") else []), *(["--shell", SHELL] if SHELL else []), "--deadline", min(a.get("seconds") or WAIT, WAIT), "--cwd", project(a), "--", *todo)
        return 0 if code == 3 else code, said           # 3: some are still going, which is no fault
    if name == "find":
        at, about, exact, out = held(a), a.get("about") or [], a.get("exact") or [], []
        if not about and not exact:
            raise ValueError("say what to find, in about or exact")
        run(call, "lane", "open", at, "--wait", 30)
        code = 0
        if exact:
            code, said = run(call, "lane", "find", at, *exact)
            out.append(said)
        if about:
            with tempfile.TemporaryDirectory() as d:
                status, said = run(call, "pack", at, *about, "--max", FITS - 1000 if a.get("wide") else 12_000, "--out", Path(d) / "p.md")
                out.append((Path(d) / "p.md").read_text(encoding="utf-8") if status == 0 else said)
                code = code or status
        return code, short("\n\n".join(out), FITS if a.get("wide") else 13_000)
    if name == "ask":
        q = [x.lstrip("- ") for x in a["questions"] if x.strip()]
        if a.get("files"):
            return paid(call, 2, "send", "Answer from the supplied files. Give the file and line for relevant facts, and say if a question needs context these files do not provide.\n" + "\n".join(q), "--model", "sonnet", "--read", held(a), *a["files"])
        return paid(call, 0.5, "trace", held(a), *q, *(["--sure"] if a.get("sure") else []))
    if name == "write":
        return paid(call, 1, "send", a["what"].lstrip("- "), "--model", "sonnet", "--about", held(a), *a["places"])
    if name == "fix":
        return paid(call, 1, "loop", a["what"].lstrip("- "), "--root", held(a), f"--check={a['check']}")
    raise ValueError(f"no tool called {name}")


def main():
    if len(sys.argv) > 1:
        return print(__doc__ + "\nusage: Claude Code starts it. There is nothing to give it")
    for s in (sys.stdin, sys.stdout):
        s.reconfigure(encoding="utf-8", errors="replace", newline="\n")

    def tell(i, **row):
        with lock:
            print(json.dumps({"jsonrpc": "2.0", "id": i, **row}), flush=True)

    def serve(i, name, a):
        try:
            code, text = work(i, name, a)
            bad = code != 0
        except Exception as e:
            text, bad = f"{e}" if isinstance(e, ValueError) else f"{type(e).__name__}: {e}", True
        with lock:
            stopped = going.pop(i, None) == "stopped"
        if not stopped:
            tell(i, result={"content": [{"type": "text", "text": text or "nothing came back"}], "isError": bad})

    for line in sys.stdin:
        try:
            m = json.loads(line)
        except ValueError:
            continue
        i, what, given = m.get("id"), m.get("method"), m.get("params") or {}
        if what == "initialize":
            tell(i, result={"protocolVersion": given.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}}, "serverInfo": {"name": "loadout", "version": "1"},
                            "instructions": "Choose the tool for the result you need. burst: batch known commands or reads. find: locate source. ask: trace questions. write: get a draft from a packet. fix: try a repair against a check."})
        elif what == "tools/list":
            tell(i, result={"tools": [{"name": n, "description": d, "inputSchema": {"type": "object", "properties": p, "required": r}, "annotations": {"readOnlyHint": n in ("find", "ask")}} for n, (d, p, r) in TOOLS.items()]})
        elif what == "tools/call":
            threading.Thread(target=serve, args=(i, given.get("name"), given.get("arguments") or {}), daemon=True).start()
        elif what == "notifications/cancelled":
            with lock:
                p, going[given.get("requestId")] = going.get(given.get("requestId")), "stopped"
            if isinstance(p, subprocess.Popen) and p.poll() is None:
                end(p)
        elif i is not None:
            tell(i, result={}) if what == "ping" else tell(i, error={"code": -32601, "message": f"no {what} here"})
    for p in list(going.values()):                      # the chat is over
        if isinstance(p, subprocess.Popen) and p.poll() is None:
            end(p)


if __name__ == "__main__":
    main()
