#!/usr/bin/env python3
"""Send out tracers. One call finds it, reads it, checks it and brings back the short answer, each as it lands, in place of a string of your own look-ups.

  trace.py PROJECT "where is the late fee worked out, and who calls it"
  trace.py PROJECT "is old_export still used?" "which settings does the login read?" "what breaks if Page.size is 0?"
  trace.py PROJECT --sure "..."        two haikus on each, and a sonnet settles it from the real lines
  trace.py PROJECT                     no question: load a crew and open the lane, so that everything after it is quick

Each question goes to its own haiku tracer in the warm lane, all at once, and a script checks that every line it names is real. Nothing is changed. The first call loads a crew that then stands by, so the
next ones skip the start. It goes home after 15 quiet minutes, or with --stop. Exit codes: 0 all answered, 1 some not, 11 a usage limit.
"""
import argparse
import asyncio
import copy
import hashlib
import json
import os
import re
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from crew import LANE, RECEIPT_ERRORS, Crew, Lane, Stop, remember
from db import runs_db_path

ASK = """# Find this out
{q}

{rules}
{angle}
Then answer in this form, and nothing else:
the answer in at most 5 short lines, with (path/of/file:LINE) after each fact
If it is not there, say so and where you looked. Never guess.{map}"""
SETTLE = """# The question
{q}

# What tracers brought back
{said}

# The real lines they name
{lines}

# Your part
{rules}
Settle the answer. Where the lines above do not prove it, or the tracers differ, look for yourself. Then give only the answer: the plain answer first, then
what proves it, at most 8 short lines, with (path/of/file:LINE) after each fact. Say plainly what could not be proven."""
ANGLES = ("Go by meaning: LOOK first, then OPEN what is near.", "Go by names: FIND the exact words the code would use, then follow who calls whom.", "Start from the tests and docs, then the code they point at.")


async def answer(a, crew, lane, tell):
    """Tells each answer as it lands. Gives the last line and an exit code."""
    t0, rules, kept = time.time(), LANE.format(turns=a.turns), {}
    a.tracers = a.tracers or (2 if a.sure else 1)

    lazy = re.compile(r"(?i)not confirmed|(did|could|can)( ?no|n')t (open|see|confirm|find|run|check)|not (in|found in) the (excerpt|looked)|unconfirmed")

    def eyes():
        sent = []

        async def look(said, left):
            more = await lane.look(said, left)
            if more is None and left > 1 and not sent and lazy.search(said):
                sent.append(1)
                return f"You still have {left} rounds of looking, so do not guess and do not leave it open. Answer now with only LOOK, FIND or OPEN lines for what you have not seen."
            return more
        return look

    async def one(q):
        near = "\n\n# The nearest places, already looked up\n" + await asyncio.to_thread(lane.LOOK, q)
        said = await asyncio.gather(*(crew.ask("haiku", ASK.format(q=q, rules=rules, angle=ANGLES[i % 3], map=lane.map()) + near, eyes()) for i in range(a.tracers)), return_exceptions=True)
        if limit := next((s for s in said if isinstance(s, Stop)), None):
            raise limit
        said = [s for s in said if isinstance(s, str) and s.strip()]
        kept[q] = "\n\n".join(said)
        if said and a.sure:
            lines = lane.cited(kept[q])
            kept[q] = await crew.ask("sonnet", SETTLE.format(q=q, said="\n\n---\n".join(said), lines=lines or "none", rules=rules), lane.look) or kept[q]
        wrong = [k for k in re.findall(r"[\w./\\-]+\.\w+:\d+", kept[q]) if lane.real(k.rpartition(":")[0]) and not lane.real(k.rpartition(":")[0], int(k.rpartition(":")[2]))]
        kept[q] = kept[q].strip() + (f"\n(no such line: {', '.join(wrong)})" if wrong else "")
        await tell(f"## {q}\n{kept[q] or 'nothing came back'}\n")
    got = await asyncio.gather(*map(one, a.questions), return_exceptions=True)
    n = sum(map(bool, kept.values()))
    text = f"{n} of {len(a.questions)} answered, {time.time() - t0:.0f} s, US${crew.spent:.3f}, {lane.state}"
    stop = next((g for g in got if isinstance(g, Stop)), None)
    code = stop.code if stop else 0 if n == len(a.questions) else 1
    if stop:
        text += f"\nstopped: {stop}"
    try:
        remember(" | ".join(a.questions), "trace", time.time() - t0, crew.spent, f"{n} of {len(a.questions)}", crew.stats)
    except RECEIPT_ERRORS as e:
        text += f"\ntrace: receipt failed: {e}"
        code = code or 1
    return text, code


def note():
    """Where the standing crew says how to reach it, by login and receipt override."""
    login = hashlib.sha256(os.environ.get("CLAUDE_CONFIG_DIR", "").encode()).hexdigest()[:8]
    if os.environ.get("FRONTIER_RUNS_DB"):
        receipt = hashlib.sha256(os.fsencode(os.path.normcase(runs_db_path()))).hexdigest()[:12]
        login += f"-{receipt}"
    return Path.home() / ".frontier" / f"crew-{login}.json"


def version():
    return str([p.stat().st_mtime_ns for p in (Path(__file__), Path(__file__).with_name("crew.py"))])


async def hold(minutes):
    """The standing crew: loaded bare agents and open lanes, kept between calls. It ends by itself."""
    a = argparse.Namespace(cap_usd=1e9, at_once=40, timeout=120, turns=4)
    out, key, lanes, last, busy = Path(tempfile.mkdtemp()), secrets.token_hex(16), {}, time.time(), 0
    crew, end = Crew(a, out), asyncio.Event()

    async def serve(r, w):
        nonlocal last, busy
        busy += 1
        try:
            ask = json.loads(await r.readline())
            if ask.pop("key", "") != key:
                return
            if ask.get("stop"):
                end.set()
                note().unlink(missing_ok=True)      # nobody new comes here
                return
            if ask.get("ping"):
                w.write(b'["here", 0]\n')
                return await w.drain()
            b, mine = argparse.Namespace(**ask), copy.copy(crew)            # the same bare agents, its own purse
            mine.a, mine.spent, mine.stats, mine.limit = b, 0.0, {}, []
            if b.project not in lanes:
                lanes[b.project] = Lane(b.project, None)
            lane = lanes[b.project]
            lane.refresh()
            opening = asyncio.ensure_future(lane.open())                    # quick when it is open. It also picks up what changed

            async def tell(x):
                w.write(json.dumps(x).encode() + b"\n")
                await w.drain()
            if b.questions:
                text, code = await answer(b, mine, lane, tell)
            else:
                await asyncio.gather(opening, crew.warm("haiku", max(0, 6 - len(crew.idle["haiku"]))), crew.warm("sonnet", max(0, 3 - len(crew.idle["sonnet"]))))
                text, code = f"warm: {len(lane.names)} files, {lane.state}, {sum(map(len, crew.idle.values()))} bare agents standing by for {minutes:g} minutes", 0
            w.write(json.dumps([text, code]).encode() + b"\n")
            await w.drain()
        finally:
            w.close()
            try:
                for tier, most in (("haiku", 10), ("sonnet", 4)):
                    while busy == 1 and len(crew.idle[tier]) > most:
                        await crew.stop(crew.idle[tier].pop())
            finally:
                busy, last = busy - 1, time.time()
    if call({"ping": True}, 5) is not None:                     # another chat was quicker
        return await crew.close()
    server = await asyncio.start_server(serve, "127.0.0.1", 0, limit=1 << 24)
    note().parent.mkdir(exist_ok=True)
    note().write_text(json.dumps(dict(port=server.sockets[0].getsockname()[1], key=key, version=version())), encoding="utf-8")
    note().chmod(0o600)
    while busy or (not end.is_set() and time.time() - last < minutes * 60):         # whoever is waiting gets their answer first
        try:
            await asyncio.wait_for(end.wait(), 5) if not end.is_set() else await asyncio.sleep(0.1)
        except asyncio.TimeoutError:
            pass
        if not note().is_file() or key not in note().read_text(encoding="utf-8"):       # another crew took over, so this one goes home
            end.set()
    if note().is_file() and key in note().read_text(encoding="utf-8"):
        note().unlink()
    await crew.close()
    shutil.rmtree(out, ignore_errors=True)


def call(body, wait=600):
    """What the standing crew says, or None when there is none."""
    try:
        n = json.loads(note().read_text(encoding="utf-8"))
        if n["version"] != version() and not body.get("stop"):
            call({"stop": True})
            return None
        with socket.create_connection(("127.0.0.1", n["port"]), timeout=3) as s:
            s.settimeout(wait if body.get("ping") or body.get("stop") else None)        # a question has as long as it needs. If the crew dies, the line drops
            s.sendall(json.dumps({**body, "key": n["key"]}).encode() + b"\n")
            for line in s.makefile(encoding="utf-8"):
                row = json.loads(line)
                if isinstance(row, list):
                    return row
                print(row, flush=True)
                body["questions"].remove(row[3:].split("\n")[0])       # if the crew is lost, only the rest is asked again
    except (OSError, ValueError, KeyError):
        return None


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", nargs="?", default=".")
    ap.add_argument("--here", action="store_true", help="this folder, if it is a project. For a skill to run as it loads")
    ap.add_argument("questions", nargs="*")
    ap.add_argument("--sure", action="store_true")
    ap.add_argument("--stop", action="store_true", help="send the standing crew home")
    ap.add_argument("--tracers", type=int, help="haikus on each question (default 1, or 2 with --sure)")
    ap.add_argument("--turns", type=int, default=4, help="rounds of looking each has (default 4)")
    ap.add_argument("--cap-usd", type=float, default=1.0)
    ap.add_argument("--stay", type=float, default=15, metavar="MINUTES", help="how long the crew stands by after the last call (default 15)")
    a = ap.parse_intermixed_args()
    a.questions = list(dict.fromkeys(" ".join(q.split()) for q in a.questions))
    if a.here:                                      # fired as a skill loads: only ever in a project, and never a reason to stop
        if not any((d / ".git").exists() for d in (Path.cwd(), *Path.cwd().parents)):
            return print("Not in a project folder yet. Name one: PROJECT")
        a.project = "."
    if a.project == "hold":
        return asyncio.run(hold(a.stay))
    if a.stop:
        call({"stop": True})
        return print("sent home")
    if not Path(a.project).is_dir():
        ap.error(f"no such folder: {a.project}")
    body = dict(project=str(Path(a.project).resolve()), questions=a.questions, sure=a.sure, tracers=a.tracers, turns=a.turns, cap_usd=a.cap_usd, at_once=40, timeout=120)
    answering = bool(body["questions"])
    got = call(body)
    if got is None:
        if answering and not body["questions"]:
            sys.exit("trace: streamed answers arrived without a completion status. Check the receipt before retrying.")
        how = {"creationflags": subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
        env = os.environ | {"FRONTIER_RUNS_DB": str(runs_db_path())} if os.environ.get("FRONTIER_RUNS_DB") else None
        note().parent.mkdir(exist_ok=True)
        with open(note().with_suffix(".log"), "w") as log:
            subprocess.Popen([sys.executable, "-B", os.path.abspath(__file__), "hold", "--stay", str(a.stay)], stdin=subprocess.DEVNULL, stdout=log, stderr=log, cwd=Path.home(), env=env, **how)
        for _ in range(100):
            time.sleep(0.1)
            if note().is_file() and version() in json.loads(note().read_text(encoding="utf-8") or "{}").get("version", ""):
                got = call(body)
                break
    if got is None:
        sys.exit(f"trace: the crew did not answer. See {note().with_suffix('.log')}")
    print(got[0])
    return got[1]


if __name__ == "__main__":
    sys.exit(main())
