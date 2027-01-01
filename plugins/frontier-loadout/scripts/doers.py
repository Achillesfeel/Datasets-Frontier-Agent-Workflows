#!/usr/bin/env python3
"""Bare agents with hands: each gets its own folder and tools, and does the whole job in there.

  doers.py "Make the test in check.py pass. Change only src/." --folders work/a work/b --model sonnet
  doers.py @task.md --copies PROJECT 3 --out work        three bare agents, each in its own copy of PROJECT
  doers.py @task.md --copies PROJECT 1 --skill skills/debugging        and it works by that skill

Give a skill when its method is what the job needs. It makes a bare agent heavier and slower, and on plain repairs Haiku did worse with one.

They can read, write and run commands, so give them copies, not the real thing. Each leaves REPORT.md in its folder.
"""
import argparse
import asyncio
import json
import os
import shutil
import sys
import tempfile
import time
from pathlib import Path

from crew import KEEP_ENV, LIMIT, quiet, remember, off

LEAN = "You work alone in one folder with a few tools. Do the task you are given, prove it works, and report plainly what is true. No preamble."
TRIPS = """Work in as few round trips as you can. Reading: send every Read, Grep and Glob you need together in one message, never one file per turn, or read several
files with one shell command. Shell: run the steps you already know in one call (write a script and run it in the same message when it is more than one line), and
stop on the first error. Run only the tests that cover your change: the full suite is run once, afterwards. A delete, push or other step that is hard to undo is
never chained onto another command: run it as its own call after you have read the result it depends on."""


async def run(a):
    claude = shutil.which("claude") or sys.exit("doers: Claude Code (claude) is not on PATH")
    task, t0, stats, spent = Path(a.task[1:]).read_text(encoding="utf-8-sig") if a.task.startswith("@") else a.task, time.time(), {}, [0.0]
    folders = [Path(f).resolve() for f in a.folders]
    if a.copies:
        for i in range(int(a.copies[1])):
            folders.append(Path(a.out).resolve() / f"copy{i + 1}")
            shutil.copytree(a.copies[0], folders[-1], ignore=shutil.ignore_patterns(".git", "node_modules", "__pycache__", ".env*", Path(a.out).resolve().name))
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

    async def stop(worker):
        try:
            await asyncio.to_thread(off, worker)
        except ProcessLookupError:
            pass
        await worker.wait()

    async def one(folder):
        async with room:
            if stopped:
                return folder, False, f"not started: {stopped[0]}"
            if spent[0] + a.budget_usd > a.cap_usd:
                return folder, False, "not started: the cap is reached"
            spent[0] += a.budget_usd                    # held while it works
            try:
                p = await asyncio.create_subprocess_exec(
                    claude, "-p", "--model", a.model, "--tools", tools, "--allowedTools", tools, *extra, "--permission-mode", "acceptEdits", "--strict-mcp-config", "--mcp-config",
                    '{"mcpServers":{}}', "--setting-sources", "", "--no-session-persistence", "--system-prompt", LEAN, "--effort", a.effort, "--max-budget-usd", str(a.budget_usd), "--output-format", "stream-json", "--verbose", "--include-partial-messages", cwd=folder, env=env,
                    stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL, limit=1 << 26, **quiet())
            except OSError as e:
                spent[0] -= a.budget_usd
                return folder, False, f"could not start worker: {e}"
            known = "\n\n# Already looked up for you\n" + Path(a.packet).read_text(encoding="utf-8") if a.packet else ""
            ask = f"{first}{task}{known}\n\n{TRIPS}\n\nWork only inside this folder: {folder}. Finish with a short report: what you did, how you know it works, what is left."
            try:
                p.stdin.write(ask.encode())
                await p.stdin.drain()
                p.stdin.close()
                row = {}
                while line := await asyncio.wait_for(p.stdout.readline(), a.timeout):       # it has as long as it needs, while it shows it is at work
                    if b'"result"' in line and line.startswith(b"{") and (got := json.loads(line)).get("type") == "result":
                        row = got
                        break
            except (asyncio.TimeoutError, ValueError, OSError) as e:
                await stop(p)
                return folder, False, f"it went quiet for {a.timeout:g} s and was taken off. Its work so far is in the folder" if isinstance(e, asyncio.TimeoutError) else "it did not finish"
            if not row:
                return folder, False, "it ended without an answer"
            # The result ends a print-mode run. Give the launcher time to exit,
            # then reclaim it if it still has the output pipe open.
            try:
                await asyncio.wait_for(p.wait(), 0.2)
            except asyncio.TimeoutError:
                await stop(p)
            if row.get("is_error") and LIMIT.search(str(row.get("result"))):
                stopped.append(str(row.get("result"))[:120])
            usd, use = float(row.get("total_cost_usd") or 0), row.get("usage") or {}
            spent[0] += usd - a.budget_usd
            s["workers"], s["turns"], s["usd"] = s["workers"] + 1, s["turns"] + (row.get("num_turns") or 0), s["usd"] + usd
            s["tokens_in"] += sum(use.get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
            s["tokens_out"] += use.get("output_tokens") or 0
            (folder / "REPORT.md").write_text(str(row.get("result") or row.get("subtype")), encoding="utf-8")
            return folder, not row.get("is_error"), str(row.get("result") or row.get("subtype")).strip().splitlines()[-1][:200]
    ends = []
    for x in asyncio.as_completed(map(one, folders)):       # told as each comes in
        folder, ok, said = await x
        ends.append((folder, ok, said))
        print(f"{'done  ' if ok else 'FAILED'} {len(ends)}/{len(folders)} {time.time() - t0:.0f} s US${s['usd']:.2f}  {folder}  {said}", flush=True)
    if a.skill:
        shutil.rmtree(kit, ignore_errors=True)
    remember(task, "doers", time.time() - t0, s["usd"], f"{sum(e[1] for e in ends)} of {len(ends)} done", stats)
    print(f"{time.time() - t0:.0f} s, US${s['usd']:.2f}")
    return 0 if all(e[1] for e in ends) else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("task", help="what to do, or @FILE")
    ap.add_argument("--packet", help="a file with what they need, from pack.py. It saves them looking")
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
    ap.add_argument("--timeout", type=float, default=900, help="seconds without a word before one counts as stuck (default 900). --budget-usd is what ends one that goes on and on")
    a = ap.parse_args()
    if not a.folders and not a.copies:
        ap.error("give --folders or --copies")
    for x in a.skill:
        if not (Path(x) / "SKILL.md").is_file():
            ap.error(f"no SKILL.md in {x}")
    return asyncio.run(run(a))


if __name__ == "__main__":
    sys.exit(main())
