#!/usr/bin/env python3
"""Start here. One command puts the whole kit to work on a project, and hands back what a job needs first.

  prefetch.py PROJECT                                              warm it, and say where things stand
  prefetch.py PROJECT "the late fee is wrong on the last page"     and the places nearest to that
  prefetch.py PROJECT "..." --run "python -m pytest -q" "npm test" --read src/fees.py --out job.md

What it does, all at the same time:
  RAM    reads the project off the drive once and holds it, for you and every bare agent, until lane.py close
  GPU    searches by meaning on the graphics card when there is one that is set up. It says so when it is not
  batch  runs git status, the last commits and your own commands side by side
Then a full packet of the places your words point at. It starts no model and changes nothing.
"""
import argparse
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import lane

HERE = Path(__file__).resolve().parent


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", nargs="?", default=".")
    ap.add_argument("--here", action="store_true", help="this folder, if it is a project. For a skill to run as it loads")
    ap.add_argument("about", nargs="*", help="what the job is, in words, or places such as src/a.py:120")
    ap.add_argument("--run", nargs="+", action="extend", default=[], metavar="COMMAND")
    ap.add_argument("--read", nargs="+", action="extend", default=[], metavar="PATH")
    ap.add_argument("--deadline", type=float, default=100, help="seconds for the commands (default 100)")
    ap.add_argument("--out", help="save it all here as a packet for a bare agent")
    a = ap.parse_intermixed_args()
    if a.here:                                      # fired as a skill loads: only ever in a project, and never a reason to stop
        if not any((d / ".git").exists() for d in (Path.cwd(), *Path.cwd().parents)):
            return print("Not in a project folder yet. Name one: PROJECT")
        a.project = "."
    t0, root = time.time(), Path(a.project).resolve()
    if not root.is_dir():
        sys.exit(f"prefetch: no such folder: {root}")
    tool = lambda name, *x: subprocess.run([sys.executable, "-B", str(HERE / f"{name}.py"), *map(str, x)], capture_output=True, text=True, encoding="utf-8", errors="replace", **lane.HIDE)  # noqa: E731
    first = ["git status -sb", "git log -8 --date=short --format='%h %ad %s'"] if (root / ".git").exists() else []
    with ThreadPoolExecutor(3) as pool:
        opened = pool.submit(tool, "lane", "open", root, "--wait", 5 if a.here else 60)
        batch = pool.submit(tool, "batch", *first, *a.run, "--cwd", root, "--deadline", a.deadline, *(["--read", *a.read] if a.read else [])) if first or a.run or a.read else None
        cards = pool.submit(lane.card)
        opened.result()
        near = ""
        if a.about:
            spot = lane.home(root) / "packet.md"
            got = tool("pack", root, *a.about, "--out", spot)
            near = spot.read_text(encoding="utf-8") if got.returncode == 0 else got.stderr.strip()
        at = lane.post(root) or {}
        done = batch.result() if batch else None
        cards = cards.result()
    on, slow = str(at.get("search", "")), at.get("loading")
    gpu = on.rpartition(" on ")[2] if "dml" in on or "cuda" in on else "loading the search now. It says which card when it is done" if slow or on.startswith("words now") else f"NOT IN USE, there is one here ({cards[0]}). Run: python {HERE / 'lane.py'} setup ." if cards else "none on this computer"
    ram = "NOT HELD: " + str(at.get("broken") or opened.result().stdout.strip()[-200:])
    if slow:
        ram = f"still loading: {slow}. lane.py status PROJECT shows progress"
    elif "files" in at:
        ram = f"{at.get('files', 0)} files held, {at.get('ram_mb', 0)} MB"
    coverage = "coverage   Search uses the files included in the index."
    if "skipped_large" in at:
        coverage += f" Files above the size limit in the last index scan: {at['skipped_large']}."
    head = "\n".join([
        "# Preload", f"RAM    {ram}", f"GPU    {gpu}", f"search {on or 'none'}",
        coverage + " Check a named file with lane.py coverage PROJECT PATH.",
        "next   Trace questions: bare-worker-ask. Handoff: payload. Checked repair: bare-worker-fix.",
        f"returned in {time.time() - t0:.1f} s",
    ])
    ran = (done.stdout.strip() or done.stderr.strip()) if done else ""
    whole = "\n\n".join(x for x in (head, ran, near) if x)
    if not a.out:                   # one tool call shows about 30,000 characters, so it has to fit
        ran = ran if len(ran) < 14_000 else ran[:14_000] + "\n(cut here: run that one by itself for the rest)"
        room = 27_000 - len(ran)
        near = near if len(near) < room else near[:room].rpartition("\n")[0] + f"\n\n(there is more: {lane.home(root) / 'packet.md'})"
    text = whole if a.out else "\n\n".join(x for x in (head, ran, near) if x)
    if a.out:
        Path(a.out).write_text(text + "\n", encoding="utf-8")
        print(head + f"\n{a.out}: {len(text):,} characters")
    else:
        print(text)
    return 0 if slow or "files" in at else 1


if __name__ == "__main__":
    sys.exit(main())
