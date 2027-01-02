#!/usr/bin/env python3
"""The two hooks that fetch. They never ask, block or remind. When one is slow or fails, the message goes through without it.

  hook.py opened      a chat opens in a project: hold it in memory, and say where things stand
  hook.py message     a message about that project: add the places in the code it is about, if some fit well.
                      A weak match adds nothing, and a chat is given a place once
                      After a quiet spell it brings the project back first, and waits 3 seconds at most
  hook.py off         switch them off on this computer, and the one after a push (pushed.py). hook.py on switches them back
"""
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import lane

OFF = Path.home() / ".frontier" / "hooks.off"
MOST = 3_000                    # characters added to a message
ENOUGH = 0.6                    # how strong a match has to be before it is worth a place in the chat. lane.py works it out


def top(cwd):
    at = Path(cwd or ".").resolve()
    found = next((d for d in (at, *at.parents) if (d / ".git").exists()), None)
    return None if found == Path.home() else found


def hold(root):
    how = {"creationflags": subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
    subprocess.Popen([sys.executable, "-B", lane.__file__, "open", str(root), "--wait", "0"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=Path.home(), **how)


def opened(ask):
    root = top(ask.get("cwd"))
    if not root:
        return ""
    hold(root)

    def git(*x):
        try:
            return subprocess.run(["git", "-C", str(root), *x], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=4,
                                  **({"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {})).stdout.strip()
        except subprocess.TimeoutExpired:           # a huge project: the rest is still worth saying
            return f"(git {x[0]} was slow, so it was left out)"
    now = git("status", "-sb").split("\n")
    return "\n".join([f"Frontier Loadout requested a warm index for {root}. Checkout status:", *now[:15], *([f"... {len(now) - 15} more"] if len(now) > 15 else []), "", git("log", "-5", "--date=short", "--format=%h %ad %s")])


def told(chat):
    """The places this chat has been given: a small file of its own, which goes after 30 days."""
    folder = Path.home() / ".frontier" / "told"
    at = folder / (hashlib.sha256(str(chat).encode()).hexdigest()[:16] + ".jsonl")
    if not at.is_file():
        folder.mkdir(parents=True, exist_ok=True)
        for old in folder.glob("*.jsonl"):
            if time.time() - old.stat().st_mtime > 30 * 86_400:
                old.unlink(missing_ok=True)
    return at, [json.loads(x) for x in at.read_text(encoding="utf-8").splitlines()] if at.is_file() else []


def message(ask):
    said, root = (ask.get("prompt") or "").strip(), top(ask.get("cwd"))
    if not root or len(said) < 12 or said[0] in "/!<":
        return ""
    began, out, found = time.time(), "", lane.post(root, timeout=1.5, near=said[:3000], least=ENOUGH)
    if found is None and time.time() - began < 1.2:     # let go after a quiet spell, not just slow to answer. It comes back from its saved copy, mostly in time for this message
        hold(root)
        while not (isinstance(found, list) or found and "near" in found) and time.time() - began < 3:
            time.sleep(0.1)
            found = lane.post(root, timeout=1, near=said[:3000], least=ENOUGH)
    if isinstance(found, list):                     # an earlier version is holding the project, and cannot say how strong a match is. This one takes over for the next message
        lane.post(root, timeout=1, stop=True)
        hold(root)
    found = found.get("near", []) if isinstance(found, dict) else []
    given, before = told(ask["session_id"]) if found and ask.get("session_id") else (None, [])
    for path, first, text, strength in found:
        last = first + text.count("\n")
        if strength < ENOUGH or any(r == str(root) and p == path and a <= last and first <= b for r, p, a, b in before):
            continue
        piece = f"== {path}:{first}\n" + "\n".join(f"{first + i}  {t[:200]}" for i, t in enumerate(text.split("\n"))) + "\n"
        if len(out) + len(piece) <= MOST:
            out += piece
            if given:
                with given.open("a", encoding="utf-8") as f:
                    f.write(json.dumps([str(root), path, first, last]) + "\n")
    return "Possible source matches for this message. Check their relevance to the request:\n" + out if out else ""


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what in ("on", "off"):
        OFF.parent.mkdir(exist_ok=True)
        OFF.touch() if what == "off" else OFF.unlink(missing_ok=True)
        return print(f"the three hooks are {what}")
    if what not in ("opened", "message"):
        return print("usage:" + __doc__)
    if OFF.is_file() or os.environ.get("BARE_AGENTS_WORKER"):
        return
    sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    try:
        ask = json.loads(sys.stdin.read() or "{}")
        if text := (opened if what == "opened" else message)(ask):
            print(json.dumps({"suppressOutput": True, "hookSpecificOutput": {"hookEventName": "SessionStart" if what == "opened" else "UserPromptSubmit", "additionalContext": text}}))
    except Exception:           # it is only a help: nothing it does may stand in the way
        pass


if __name__ == "__main__":
    main()
