#!/usr/bin/env python3
"""Bare agents with hands: each gets its own folder and tools, and does the whole job in there.

  doers.py "Make the test in check.py pass. Change only src/." --folders work/a work/b --model sonnet
  doers.py @task.md --copies PROJECT 3 --out work        three bare agents, each in its own copy of PROJECT
  doers.py @task.md --copies PROJECT 3 --about src/a.py:120 --check "python -m pytest -q tests/test_a.py"       given the full packet, and the best that passes is picked
  doers.py @task.md --copies PROJECT 1 --skill skills/debugging        and it works by that skill

Give a skill when its method is what the job needs. It makes a bare agent heavier and slower, and on plain repairs Haiku did worse with one.

They can read, write and run commands, so give them copies, not the real thing. Each leaves REPORT.md in its folder.
"""
import argparse
import asyncio
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from crew import KEEP_ENV, LIMIT, quiet, remember

LEAN = "You work alone in one folder with a few tools. Do the task you are given, prove it works, and report plainly what is true. No preamble."
TRIPS = """Work in as few round trips as you can. Reading: send every Read, Grep and Glob you need together in one message, never one file per turn, or read several
files with one shell command. Shell: run the steps you already know in one call (write a script and run it in the same message when it is more than one line), and
stop on the first error. Run only the tests that cover your change: the full suite is run once, afterwards. A delete, push or other step that is hard to undo is
never chained onto another command: run it as its own call after you have read the result it depends on."""


async def run(a):
    task, t0, stats, spent = Path(a.task[1:]).read_text(encoding="utf-8-sig") if a.task.startswith("@") else a.task, time.time(), {}, [0.0]
    folders = [Path(f).resolve() for f in a.folders]
    if a.skill and a.model == "haiku":
        print("a skill made Haiku worse at this kind of work, 15 of 48 right against 24, so Sonnet does it")
        a.model = "sonnet"
    if a.about:
        Path(a.out).mkdir(parents=True, exist_ok=True)
        a.packet = str(Path(a.out) / "packet.md")
        got = subprocess.run([sys.executable, "-B", str(Path(__file__).with_name("pack.py")), a.copies[0], *a.about, "--out", a.packet], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if got.returncode:
            raise SystemExit(got.stdout + got.stderr)
    task += f"\n\nThis command has to pass in your folder, and it is run again afterwards: {a.check}" if a.check else ""
    if a.copies:
        for i in range(int(a.copies[1])):
            folders.append(Path(a.out).resolve() / f"copy{i + 1}")
            shutil.copytree(a.copies[0], folders[-1], ignore=shutil.ignore_patterns(".git", "node_modules", "__pycache__", ".env*", Path(a.out).resolve().name))
    if a.check and folders and subprocess.run(a.check, shell=True, cwd=folders[0], stdin=subprocess.DEVNULL, capture_output=True).returncode == 0:
        print("nothing spent: the check passes already, before anyone has started, so it cannot pick the best one")
        return 2
    env, room = {k: v for k, v in os.environ.items() if k.upper() in KEEP_ENV or k.upper().startswith("ANTHROPIC_")}, asyncio.Semaphore(a.at_once)
    stopped, extra, tools, first = [], [], a.tools, ""
    if a.skill:                         # a plugin that holds only these, so nothing is written in the job's folder and no memory comes with it
        kit = Path(tempfile.mkdtemp(prefix="skill-"))
        (kit / ".claude-plugin").mkdir()
        (kit / ".claude-plugin/plugin.json").write_text('{"name": "with", "version": "1.0.0", "description": "The skills this job was given"}', encoding="utf-8")
        for x in map(Path, a.skill):
            shutil.copytree(x, kit / "skills" / x.resolve().name)
        extra, tools, first = ["--plugin-dir", str(kit)], a.tools + ",Skill", f"/with:{Path(a.skill[0]).resolve().name} "       # named on the first line, it loads
    s = stats.setdefault(a.model, dict(workers=0, turns=0, usd=0.0, tokens_in=0, tokens_out=0))

    async def one(folder):
        async with room:
            if stopped:
                return folder, False, f"not started: {stopped[0]}"
            if spent[0] + a.budget_usd > a.cap_usd:
                return folder, False, "not started: the cap is reached"
            spent[0] += a.budget_usd                    # held while it works
            p = await asyncio.create_subprocess_exec(
                shutil.which("claude"), "-p", "--model", a.model, "--tools", tools, "--allowedTools", tools, *extra, "--permission-mode", "acceptEdits", "--strict-mcp-config", "--mcp-config",
                '{"mcpServers":{}}', "--setting-sources", "", "--no-session-persistence", "--system-prompt", LEAN, "--effort", a.effort, "--max-turns", str(a.turns), "--max-budget-usd", str(a.budget_usd), "--output-format", "json", cwd=folder, env=env,
                stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE, **quiet())
            known = "\n\n# Already looked up for you\n" + Path(a.packet).read_text(encoding="utf-8") if a.packet else ""
            ask = f"{first}{task}{known}\n\n{TRIPS}\n\nWork only inside this folder: {folder}. Finish with a short report: what you did, how you know it works, what is left."
            try:
                out, err = await asyncio.wait_for(p.communicate(ask.encode()), a.timeout)
                row = json.loads(out)
            except (asyncio.TimeoutError, ValueError):
                if p.returncode is None:
                    p.kill()
                return folder, False, "it did not finish"
            if row.get("is_error") and LIMIT.search(str(row.get("result"))):
                stopped.append(str(row.get("result"))[:120])
            usd, use = float(row.get("total_cost_usd") or 0), row.get("usage") or {}
            spent[0] += usd - a.budget_usd
            s["workers"], s["turns"], s["usd"] = s["workers"] + 1, s["turns"] + (row.get("num_turns") or 0), s["usd"] + usd
            s["tokens_in"] += sum(use.get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
            s["tokens_out"] += use.get("output_tokens") or 0
            (folder / "REPORT.md").write_text(str(row.get("result") or row.get("subtype")), encoding="utf-8")
            if row.get("subtype") == "error_max_turns":
                return folder, False, f"stopped after {a.turns} turns. What it made is in its folder"
            return folder, not row.get("is_error"), str(row.get("result") or row.get("subtype")).strip().splitlines()[-1][:200]
    ends = []
    for x in asyncio.as_completed(map(one, folders)):       # told as each comes in
        folder, ok, said = await x
        ends.append((folder, ok, said))
        print(f"{'done  ' if ok else 'FAILED'} {len(ends)}/{len(folders)} {time.time() - t0:.0f} s US${s['usd']:.2f}  {folder}  {said}", flush=True)
    if a.skill:
        shutil.rmtree(kit, ignore_errors=True)
    if a.check:
        passed = []
        for folder in sorted(folders):
            try:
                ok = subprocess.run(a.check, shell=True, cwd=folder, stdin=subprocess.DEVNULL, capture_output=True, timeout=600).returncode == 0
            except subprocess.TimeoutExpired:
                ok = False
            size = len(subprocess.run(["git", "diff", "--no-index", a.copies[0], str(folder)], capture_output=True).stdout) if a.copies else 0
            passed += [(size, folder)] if ok else []
            print(f"{'passes' if ok else 'FAILS '}  {folder}")
        print(f"best: {min(passed)[1]}, the smallest change that passes" if passed else "none passes")
        ends = ends if passed else [(None, False, "")]
    remember(task, "doers", time.time() - t0, s["usd"], f"{sum(e[1] for e in ends)} of {len(ends)} done", stats)
    print(f"{time.time() - t0:.0f} s, US${s['usd']:.2f}")
    return 0 if all(e[1] for e in ends) else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("task", help="what to do, or @FILE")
    ap.add_argument("--packet", help="a file with what they need, from pack.py. It saves them looking")
    ap.add_argument("--about", nargs="+", default=[], metavar="PLACE", help="with --copies: pack these places for them first")
    ap.add_argument("--check", metavar="COMMAND", help="run this in each folder at the end, and name the best that passes")
    ap.add_argument("--turns", type=int, default=25, help="most turns for each (default 25). Past that they cost far more and seldom get there")
    ap.add_argument("--folders", nargs="+", default=[])
    ap.add_argument("--skill", action="append", default=[], metavar="FOLDER", help="a skill to work by: the folder that holds its SKILL.md. The first one is the main one")
    ap.add_argument("--copies", nargs=2, metavar=("PROJECT", "N"))
    ap.add_argument("--out", default="work", help="where --copies go (default work)")
    ap.add_argument("--model", default="sonnet", choices=("haiku", "sonnet", "opus", "fable"))
    ap.add_argument("--effort", default="medium", choices=("low", "medium", "high"))
    ap.add_argument("--tools", default="Bash,Read,Write,Edit,Glob,Grep")
    ap.add_argument("--budget-usd", type=float, default=2.0, help="for each bare agent (default 2)")
    ap.add_argument("--cap-usd", type=float, default=10.0, help="for all of them (default 10)")
    ap.add_argument("--at-once", type=int, default=8)
    ap.add_argument("--timeout", type=float, default=1800)
    a = ap.parse_args()
    if not a.folders and not a.copies:
        ap.error("give --folders or --copies")
    if a.about and not a.copies:
        ap.error("--about needs --copies")
    for x in a.skill:
        if not (Path(x) / "SKILL.md").is_file():
            ap.error(f"no SKILL.md in {x}")
    return asyncio.run(run(a))


if __name__ == "__main__":
    sys.exit(main())
