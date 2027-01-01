#!/usr/bin/env python3
"""The two hooks that fetch. They never ask, block or remind. When one is slow or fails, the message goes through without it.

  hook.py opened      a chat opens in a project: hold it in memory, and say where things stand
  hook.py message     a message about that project: add the places in the code it is about, if some fit well.
                      After a quiet spell it brings the project back first, and waits 3 seconds at most
  hook.py off         switch them off on this computer, and the one after a push (pushed.py). hook.py on switches them back
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import lane

OFF = Path.home() / ".frontier" / "hooks.off"
MOST = 3_000                    # characters added to a message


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


def message(ask):
    said, root = (ask.get("prompt") or "").strip(), top(ask.get("cwd"))
    if not root or len(said) < 12 or said[0] in "/!<":
        return ""
    began, out, found = time.time(), "", lane.post(root, timeout=1.5, near=said[:3000])
    if found is None and time.time() - began < 1.2:     # let go after a quiet spell, not just slow to answer. It comes back from its saved copy, mostly in time for this message
        hold(root)
        while not isinstance(found, list) and time.time() - began < 3:
            time.sleep(0.1)
            found = lane.post(root, timeout=1, near=said[:3000])
    for path, first, text in found if isinstance(found, list) else []:
        piece = f"== {path}:{first}\n" + "\n".join(f"{first + i}  {t[:200]}" for i, t in enumerate(text.split("\n"))) + "\n"
        if len(out) + len(piece) <= MOST:
            out += piece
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
