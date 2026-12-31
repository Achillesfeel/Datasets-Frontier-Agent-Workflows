#!/usr/bin/env python3
"""Start here. One command puts the whole kit to work on a project, and hands back what a job needs first.

  prefetch.py PROJECT                                              warm it, and say where things stand
  prefetch.py PROJECT "the late fee is wrong on the last page"     and the places nearest to that
  prefetch.py PROJECT "..." --run "python -m pytest -q" "npm test" --read src/fees.py --out job.md

What it does, all at the same time:
  RAM    reads the project off the drive once and holds it, for you and every worker, until lane.py close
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
    ap.add_argument("project")
    ap.add_argument("about", nargs="*", help="what the job is, in words, or places such as src/a.py:120")
    ap.add_argument("--run", nargs="+", default=[], metavar="COMMAND")
    ap.add_argument("--read", nargs="+", default=[], metavar="PATH")
    ap.add_argument("--deadline", type=float, default=100, help="seconds for the commands (default 100)")
    ap.add_argument("--out", help="save it all here as a packet for a worker")
    a = ap.parse_args()
    t0, root = time.time(), Path(a.project).resolve()
    tool = lambda name, *x: subprocess.run([sys.executable, "-B", str(HERE / f"{name}.py"), *map(str, x)], capture_output=True, text=True, encoding="utf-8", errors="replace")  # noqa: E731
    first = ["git status -sb", "git log -8 --date=short --format='%h %ad %s'"] if (root / ".git").exists() else []
    with ThreadPoolExecutor(3) as pool:
        opened = pool.submit(tool, "lane", "open", root)
        batch = pool.submit(tool, "batch", *first, *a.run, "--cwd", root, "--deadline", a.deadline, *(["--read", *a.read] if a.read else [])) if first or a.run or a.read else None
        cards = pool.submit(lane.card)
        opened.result()
        at = lane.post(root) or {}
        near = ""
        if a.about:
            spot = lane.home(root) / "packet.md"
            got = tool("pack", root, *a.about, "--out", spot)
            near = spot.read_text(encoding="utf-8") if got.returncode == 0 else got.stderr.strip()
        done = batch.result() if batch else None
        cards = cards.result()
    on = str(at.get("search", ""))
    gpu = on.rpartition(" on ")[2] if "dml" in on or "cuda" in on else f"NOT IN USE, there is one here ({cards[0]}). Run: python {HERE / 'lane.py'} setup ." if cards else "none on this computer"
    head = "\n".join(["# Prefetch", f"RAM    {at.get('files', 0)} files held, {at.get('ram_mb', 0)} MB, ready for you and every worker" if at else "RAM    NOT HELD: " + opened.result().stdout.strip()[-200:],
                      f"GPU    {gpu}", f"search {on or 'none'}", f"ready in {time.time() - t0:.1f} s"])
    text = "\n\n".join(x for x in (head, done.stdout.strip() or done.stderr.strip() if done else "", near) if x)
    if a.out:
        Path(a.out).write_text(text + "\n", encoding="utf-8")
        print(head + f"\n{a.out}: {len(text):,} characters")
    else:
        print(text)
    return 0 if at else 1


if __name__ == "__main__":
    sys.exit(main())
