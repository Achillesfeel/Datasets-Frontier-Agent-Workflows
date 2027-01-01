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
CAP = float(os.environ.get("FRONTIER_CAP_USD") or 2)
FITS = 26_000
lock, spent, going = threading.Lock(), [0.0], {}


def shell():
    """The shell a chat expects: bash. On Windows that is the one that comes with Git, never the one of WSL."""
    if os.name != "nt":
        return None
    git = shutil.which("git")
    near = [Path(os.environ.get("CLAUDE_CODE_GIT_BASH_PATH") or "none"), *([p / "bin/bash.exe" for p in Path(git).resolve().parents[:3]] if git else [])]
    return next((str(p) for p in near if p.is_file()), None)


SHELL = shell()
KIND = "bash" if os.name != "nt" or SHELL else "PowerShell"
some = lambda what: {"type": "array", "items": {"type": "string"}, "description": what}  # noqa: E731
PROJECT = {"type": "string", "description": "The project's folder. Leave it out for the one this chat is in"}
TOOLS = {
    "burst": (f"Run several shell commands and read several files in one call, side by side, and get every result back together. Use it in place of Bash and Read whenever you already know "
              f"two or more commands or files: git status, the log, tests, lint, searches. Free. Commands run in {KIND}. Anything that deletes, pushes, merges or publishes is refused: run that by itself in Bash.",
              {"commands": some("Shell commands"), "read": some("Files to show with line numbers"), "steps": {"type": "boolean", "description": "One after another, stopping at the first failure"},
               "seconds": {"type": "number", "description": "Time for the whole list (default 110)"}, "project": PROJECT}, []),
    "find": ("Find code by what it does, or everything about a place, before you use Grep or open files. Gives the whole function, what it relies on, who uses it, its tests, docs and last changes, "
             "from a copy of the project held in memory. Free.",
             {"about": some("What it does in plain words, or names and places such as late_fee or src/billing.py:120"), "exact": some("Exact text: every line it stands on"), "wide": {"type": "boolean", "description": "Up to 25,000 characters, not 12,000"}, "project": PROJECT}, []),
    "ask": ("Send a cheap agent after each question about the code, all at once, and get short answers with line numbers that were checked to exist. Use it for two or more questions, or one about a big project: "
            "who uses this, is it still needed, where is it set, what breaks if it changes. Under a cent each, and none of the reading stays in this chat. "
            "With files it reads every line of those files for the questions, which finds every fact in a pile of notes, logs or reports.",
            {"questions": some("The questions. Ask everything you want to know in one go"), "files": some('Read every line of the files that match, such as "notes/*.md"'),
             "sure": {"type": "boolean", "description": "Two look and a better one settles it, for when a wrong answer would cost a lot"}, "project": PROJECT}, ["questions"]),
    "write": ("Have a fresh agent write something that stands by itself: missing tests, a doc page, docstrings, a changelog entry, a second opinion on a function. It gets the whole packet about each place, so you "
              "need not open them first. A few cents and some seconds each, side by side. It has not run anything: put it in and run it.",
              {"what": {"type": "string", "description": "Exactly what to bring back, in what style, and nothing else"}, "places": some("Functions, classes or path:line. Each gets its own agent"), "project": PROJECT}, ["what", "places"]),
    "fix": ("Fix a fault: a failing test, a broken build, a bug somebody reported, with or without a test for it. The cheapest model tries first and better ones only if it does not hold up, in a copy, so the project is not touched. "
            "It prints the line that puts the fix in. Start one for each fault, together. It took 21 to 29 seconds and about 7 cents on two reported bugs. Use it before you edit the code yourself, unless the fix is one line you can already see.",
            {"what": {"type": "string", "description": "What is wrong, what done looks like and what to leave alone, in the person's own words"}, "check": {"type": "string", "description": "The command that fails now and passes when it is fixed. Leave it out when there is none: a strong model writes one first"},
             "project": PROJECT}, ["what"]),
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


def warm():
    """The project this chat opened in is read into memory now, so the first question does not wait for it. The hook does it too, where hooks are on."""
    try:
        at = str(held({}))
    except ValueError:
        return                      # no project here
    how = {"creationflags": subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
    subprocess.Popen([sys.executable, "-B", str(HERE / "lane.py"), "open", at, "--wait", "0"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=Path.home(), **how)


def end(p):
    """This one and everything it started."""
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True)
        return
    rows = [r.split() for r in subprocess.run(["ps", "-eo", "pid=,ppid="], capture_output=True, text=True).stdout.splitlines()]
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
        found = re.findall(r"US\$(\d+\.\d+)", said)            # send.py says it first, before the answers. The others say it last
        if going.get(call) != "stopped":                        # one that was stopped has spent some of it, and cannot say how much
            was = float(found[0 if script == "send" else -1]) if found else 0
        return said
    finally:
        with lock:
            spent[0] += was - most


def short(text, most=FITS):
    return text if len(text) <= most else text[:most].rpartition("\n")[0] + "\n(cut here to fit one call. Ask for less at a time)"


def work(call, name, a):
    if name == "burst":
        todo, read = a.get("commands") or [], a.get("read") or []
        if not todo and not read:
            raise ValueError("give commands or files to read")
        return run(call, "batch", *(["--read", *read] if read else []), *(["--steps"] if a.get("steps") else []), *(["--shell", SHELL] if SHELL else []), "--deadline", a.get("seconds") or 110, "--cwd", project(a), "--", *todo)[1]
    if name == "find":
        at, about, exact, out = held(a), a.get("about") or [], a.get("exact") or [], []
        if not about and not exact:
            raise ValueError("say what to find, in about or exact")
        run(call, "lane", "open", at, "--wait", 30)
        if exact:
            out.append(run(call, "lane", "find", at, *exact)[1])
        if about:
            with tempfile.TemporaryDirectory() as d:
                code, said = run(call, "pack", at, *about, "--max", FITS - 1000 if a.get("wide") else 12_000, "--out", Path(d) / "p.md")
                out.append((Path(d) / "p.md").read_text(encoding="utf-8") if code == 0 else said)
        return short("\n\n".join(out), FITS if a.get("wide") else 13_000)
    if name == "ask":
        q = [x.lstrip("- ") for x in a["questions"] if x.strip()]
        if a.get("files"):
            return short(paid(call, 2, "send", "Answer from these files only, naming the file and line for each fact. Miss none. Say nothing where a file holds nothing on it.\n" + "\n".join(q), "--model", "sonnet", "--read", held(a), *a["files"]))
        return short(paid(call, 0.5, "trace", held(a), *q, *(["--sure"] if a.get("sure") else [])))
    if name == "write":
        return short(paid(call, 1, "send", a["what"].lstrip("- "), "--model", "sonnet", "--about", held(a), *a["places"]))
    if name == "fix":
        return short(paid(call, 1, "loop", a["what"].lstrip("- "), "--root", held(a), f"--check={a['check']}" if a.get("check") else "--draft-check"))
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
            text, bad = work(i, name, a), False
        except Exception as e:
            text, bad = f"{e}" if isinstance(e, ValueError) else f"{type(e).__name__}: {e}", True
        with lock:
            stopped = going.pop(i, None) == "stopped"
        if not stopped:
            tell(i, result={"content": [{"type": "text", "text": text or "nothing came back"}], "isError": bad})

    for name in ("SIGINT", "SIGTERM", "SIGHUP"):
        if hasattr(signal, name):
            signal.signal(getattr(signal, name), lambda *_: sys.exit(0))
    try:
        listen(tell, serve)
    finally:                                            # the chat is over, however it ended
        for p in list(going.values()):
            if isinstance(p, subprocess.Popen) and p.poll() is None:
                end(p)


def listen(tell, serve):
    for line in sys.stdin:
        try:
            m = json.loads(line)
        except ValueError:
            continue
        i, what, given = m.get("id"), m.get("method"), m.get("params") or {}
        if what == "initialize":
            warm()
            tell(i, result={"protocolVersion": given.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}}, "serverInfo": {"name": "loadout", "version": "1"},
                            "instructions": "Reach for these before Bash, Read and Grep. burst: two or more commands or files. find: code by what it does. ask: questions about the code. write: a piece that stands by itself. fix: a fault, with or without a test for it."})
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


if __name__ == "__main__":
    main()
