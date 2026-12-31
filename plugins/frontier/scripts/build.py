#!/usr/bin/env python3
"""The builder: a whole job in ten steps, from one ask to one finished thing.

  build.py "what you want, and what a good one has" --cap-usd 25                    something new, from nothing
  build.py "what you want" --root PROJECT --check "COMMAND" --cap-usd 25            a big change to a project
  build.py --go-on FOLDER                                                           carry on from where it stopped

  1 read        warms the project, or starts from the ask alone
  2 plan        cuts it into pieces that can be made at the same time
  3 doubt       a judge and an adversary try to break the plan before anything is made
  4 build       one crew for each piece, all at once: haiku, sonnet, opus, fable
  5 attack      someone new, who sees only the ask and the piece, tries to break it
  6 patch       what broke goes back round its own crew
  7 verify      someone new again checks what was patched
  8 wire in     the pieces become one thing, and your command has to pass
  9 hand over   it says how to put it in. It never pushes, merges or publishes
  10 sum up     JOB.md: what was made, what is still open, time and money

JOB.md and state.json in the --out folder are the job's memory. Every step that is done stays done. PROJECT is not touched.
Exit codes: 0 finished, 1 finished with something open, 2 wrong arguments, 4 nothing usable came back, 11 a usage limit.
"""
import argparse
import asyncio
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

from crew import Crew, Lane, Stop, quiet, remember

HERE = Path(__file__).resolve().parent
PLAN = """Plan this job so that different makers can build it at the same time without talking to each other.

THE JOB, WORD FOR WORD:
{ask}

Give one file, plan.json: {{"together": "...", "pieces": [...]}}. "together" is what every maker must share: names, formats, look, words, how the pieces meet. Be exact.
Each piece has "id" (short-lowercase-with-hyphens), "what" (one line), "files" (the paths it makes or changes: no file in two pieces) and "brief": everything its maker
needs, with one worked example that shows it is right. Cut where the pieces really come apart, and never finer: {pieces} pieces at most, and one is fine."""
PIECE = """Make one piece of a bigger job. Others are making the rest right now.

THE WHOLE JOB, FOR THE PICTURE:
{ask}

WHAT EVERY PIECE SHARES. KEEP TO IT EXACTLY:
{together}

YOUR PIECE: {what}
{brief}

Make or change only these files: {files}"""
ATTACK = """# What was asked for
{ask}

# What this piece has to do
{what}
{brief}

# What came back
{made}

# Your part
Someone else made this. Try to break it the way the person who has to use it would. Work the example through line by line. Look for what is wrong, missing, made up, or
does not fit what every piece shares: {together}
Only what would really go wrong counts, with how it goes wrong. Not taste, and not what could be nicer. A piece that holds is a good answer.
{rules}Then answer in exactly this form:
HOLDS or BROKEN
then, only after BROKEN, at most 6 short lines: what breaks, when, and where"""
WIRE = """These pieces were made apart and now have to be one finished thing. Here is the job, word for word:
{ask}

What they share:
{together}

The pieces are in place already: {ids}. Do only what joins them: what starts it, lists it, imports it or links it, and anything two of them see differently.{open}"""


class Build:
    def __init__(self, a):
        self.a, self.t0, self.out = a, time.time(), Path(a.go_on or a.out or Path.home() / ".frontier" / "builds" / time.strftime("%Y%m%d-%H%M%S")).resolve()
        self.out.mkdir(parents=True, exist_ok=True)
        f = self.out / "state.json"
        self.s = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else dict(ask=a.ask, root=a.root and str(Path(a.root).resolve()), check=a.check, pieces=a.pieces, usd=0.0, seconds=0.0, steps=[], made={}, attacks={})
        self.s["cap"], self.before = a.cap_usd or self.s.get("cap", 25.0), self.s["seconds"]

    def say(self, n, name, text):
        self.s["seconds"] = round(self.before + time.time() - self.t0, 1)
        self.s["steps"].append(f"{n} {name}: {text}")
        print(f"[{self.s['seconds']:5.0f}s US${self.s['usd']:.2f}] {n:>2} {name:10} {text}", flush=True)
        self.save()

    def save(self):
        (self.out / "state.json").write_text(json.dumps(self.s, indent=1), encoding="utf-8")

    async def loop(self, ask, out, *more, share):
        """One run of loop.py. (its exit code, its folder)"""
        if (out / "run.json").is_file() and "--again" not in more:
            return 0, out
        if out.is_dir():
            shutil.rmtree(out)
        left = self.s["cap"] - self.s["usd"]
        if left <= 0.2:
            raise Stop(f"the cap of US${self.s['cap']:.2f} is reached. Go on with --go-on {self.out} --cap-usd MORE", 1)
        words = self.out / f"{out.name}.ask.txt"
        words.write_text(ask, encoding="utf-8")
        with open(self.out / f"{out.name}.log", "wb") as log:
            p = await asyncio.create_subprocess_exec(sys.executable, "-B", str(HERE / "loop.py"), f"@{words}", "--out", str(out), "--cap-usd", f"{min(left, share):.2f}", *more,
                                                     stdout=log, stderr=log, **quiet())
            code = await p.wait()
        if (out / "run.json").is_file():
            self.s["usd"] = round(self.s["usd"] + json.loads((out / "run.json").read_text(encoding="utf-8"))["usd"], 4)
        if code == 11:
            raise Stop(f"a usage limit. Go on later with --go-on {self.out}", 11)
        return code, out

    def files(self, folder):
        return {f.relative_to(folder / "files").as_posix(): f for f in sorted((folder / "files").rglob("*")) if f.is_file()} if (folder / "files").is_dir() else {}

    async def attack(self, crew, lane, piece, folder):
        made = "\n\n".join(f"=== {n}\n{f.read_text(encoding='utf-8', errors='replace')[:60_000]}" for n, f in self.files(folder).items())
        rules = "You can look at the project the piece goes into.\n" if lane else ""
        said = await crew.ask("opus", ATTACK.format(ask=self.s["ask"], together=self.s["together"], made=made, rules=rules, **{k: piece[k] for k in ("what", "brief")})) or ""
        return "" if re.search(r"(?m)^\W*HOLDS\b", said) else re.split(r"(?m)^\W*BROKEN\b", said)[-1].strip()

    async def run(self):
        s, a = self.s, self.a
        root = ["--root", s["root"]] if s["root"] else []
        gate = asyncio.Semaphore(a.at_once)
        lane = Lane(s["root"], None) if s["root"] else None
        if not s["steps"]:
            if lane:
                await lane.open()
            self.say(1, "read", f"{len(lane.names)} files, {lane.state}" if lane else "nothing to read, it starts from the ask")
        if "together" not in s:
            code, folder = await self.loop(PLAN.format(ask=s["ask"], pieces=s["pieces"]), self.out / "plan", *root, "--whole", "--check", f'"{sys.executable}" -B "{HERE / "build.py"}" --plan-ok plan.json',
                                           "--shape", "6,2,2,1", "--rounds", "2", share=6)
            plan = self.files(folder).get("plan.json")
            if not plan:
                raise Stop(f"no plan came back. See {self.out / 'plan.log'}")
            plan = json.loads(plan.read_text(encoding="utf-8"))
            s["together"], s["plan"] = plan["together"] if isinstance(plan["together"], str) else json.dumps(plan["together"], indent=1), plan["pieces"]
            self.say(2, "plan", f"{len(s['plan'])} pieces: " + ", ".join(p["id"] for p in s["plan"]))
            self.say(3, "doubt", "the judge and the adversary passed it" if code == 0 else "not passed by the judge, so look at it: " + str(folder / "files" / "plan.json"))
        share = max(1.0, (s["cap"] - s["usd"]) * 0.6 / len(s["plan"]))

        async def make(p):
            async with gate:
                code, folder = await self.loop(PIECE.format(ask=s["ask"], together=s["together"], what=p["what"], brief=p["brief"], files=", ".join(p["files"])), self.out / "pieces" / p["id"],
                                               *root, "--files", "--shape", "3,1,2,1", "--rounds", "2", "--at-once", "5", share=share)
                s["made"][p["id"]] = "passed" if code == 0 else "not passed"
                print(f"      {p['id']}: {s['made'][p['id']]}", flush=True)
                self.save()
        todo = [p for p in s["plan"] if p["id"] not in s["made"]]
        if todo:
            (self.out / "pieces").mkdir(exist_ok=True)
            for x in await asyncio.gather(*map(make, todo), return_exceptions=True):
                if isinstance(x, Exception):
                    raise x
            self.say(4, "build", f"{sum(v == 'passed' for v in s['made'].values())} of {len(s['plan'])} pieces passed by their judge")
        room = self.out / f"crew-{os.getpid()}"
        room.mkdir()
        crew = Crew(argparse.Namespace(cap_usd=max(0.5, s["cap"] - s["usd"]), at_once=12, timeout=600, turns=0), room)
        try:
            for n, name in ((5, "attack"), (7, "verify")):
                if name in s:
                    continue
                todo = [p for p in s["plan"] if n == 5 or s["attacks"].get(p["id"])]
                found = await asyncio.gather(*(self.attack(crew, lane, p, self.out / "pieces" / p["id"]) for p in todo))
                s["attacks"], s[name] = {p["id"]: f for p, f in zip(todo, found)}, True
                bad = [p for p, f in zip(todo, found) if f]
                self.say(n, name, "nothing to check again" if not todo else f"all {len(todo)} hold" if not bad else f"{len(bad)} of {len(todo)} broke: " + ", ".join(p["id"] for p in bad))
                if n == 5 and bad:
                    async def patch(p):
                        old, new = self.out / "pieces" / p["id"], self.out / "pieces" / (p["id"] + ".new")
                        async with gate:
                            await self.loop("Someone tried it, and this is what broke:\n" + s["attacks"][p["id"]], new, "--again", str(old), "--shape", "2,1,1,1", "--rounds", "1", "--at-once", "5", share=share)
                        if self.files(new):
                            old.rename(old.with_name(p["id"] + ".first"))
                            new.rename(old)
                    await asyncio.gather(*map(patch, bad))
                    self.say(6, "patch", f"{len(bad)} went back round")
                elif n == 5:
                    self.say(6, "patch", "nothing to patch")
        finally:
            crew.close()
            s["usd"] = round(s["usd"] + crew.spent, 4)
            shutil.rmtree(room, ignore_errors=True)
        still = {k: v for k, v in s["attacks"].items() if v}
        if "wired" not in s:
            whole, mine = self.out / "whole", {}
            shutil.rmtree(whole, ignore_errors=True)
            whole.mkdir()
            for n in lane.names if lane else []:
                if (lane.root / n).is_file():
                    (whole / n).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(lane.root / n, whole / n)
            for p in s["plan"]:
                mine.update(self.files(self.out / "pieces" / p["id"]))
            for n, f in mine.items():
                (whole / n).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, whole / n)
            passes = lambda: subprocess.run(s["check"], shell=True, cwd=whole, capture_output=True, stdin=subprocess.DEVNULL, timeout=900, **quiet()).returncode == 0  # noqa: E731
            s["wired"] = bool(s["check"]) and passes()
            if not s["wired"] and (len(s["plan"]) > 1 or s["check"] or still):
                ask = WIRE.format(ask=s["ask"], together=s["together"], ids=", ".join(p["id"] for p in s["plan"]), open="".join(f"\nStill broken in {k}: {v}" for k, v in still.items()))
                code, folder = await self.loop(ask, self.out / "wire", "--root", str(whole), *(["--check", s["check"]] if s["check"] else ["--files"]), "--shape", "4,1,2,1", "--rounds", "2", share=8)
                for n, f in self.files(folder).items():
                    (whole / n).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(f, whole / n)
                    mine[n] = whole / n
                s["wired"] = code == 0
            elif not s["check"]:
                s["wired"] = True
            for n in mine:
                (self.out / "files" / n).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(whole / n, self.out / "files" / n)
            (self.out / "run.json").write_text(json.dumps(dict(root=s["root"], ask=s["ask"])), encoding="utf-8")
            self.say(8, "wire in", f"{len(mine)} files. " + ("your command passes" if s["wired"] and s["check"] else "one thing now" if s["wired"] else "NOT passed, see wire/RESULT.md"))
            self.say(9, "hand over", f'python "{HERE / "loop.py"}" --apply "{self.out}"' if s["root"] else str(self.out / "files"))
        self.say(10, "sum up", f"{'finished' if s['wired'] else 'finished, with something open'}, {s['seconds'] / 60:.1f} minutes, US${s['usd']:.2f}")
        (self.out / "JOB.md").write_text(f"# The job\n\n{s['ask']}\n\n# What happened\n\n" + "\n".join(f"- {x}" for x in s["steps"]) + "\n\n# Still open\n\n" +
                                         ("" if s["wired"] else "- The whole is not passed yet: wire/RESULT.md\n") + ("\n".join(f"- {k}: {v}" for k, v in still.items()) or "Nothing that anyone found.") + "\n", encoding="utf-8")
        return 0 if s["wired"] and not still else 1


def plan_ok(path):
    p = json.loads(Path(path).read_text(encoding="utf-8"))
    ids, files = [x["id"] for x in p["pieces"]], [f for x in p["pieces"] for f in x["files"]]
    assert p["together"] and ids, "it needs what they share, and at least one piece"
    assert all(re.fullmatch(r"[a-z0-9][a-z0-9-]*", i) for i in ids) and len(set(ids)) == len(ids), "each id is its own, in small letters and hyphens"
    assert all(x["what"].strip() and len(x["brief"]) > 80 and x["files"] for x in p["pieces"]), "each piece needs what, files and a full brief"
    twice = {f for f in files if files.count(f) > 1}
    assert not twice, f"in two pieces: {', '.join(twice)}"
    print("ok", len(ids), "pieces")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ask", nargs="?", default="", help="what you want, in your own words, or @FILE")
    ap.add_argument("--root", help="the project it goes into")
    ap.add_argument("--check", metavar="COMMAND", help="has to pass when it is all wired in")
    ap.add_argument("--pieces", type=int, default=8, help="most pieces to cut it into (default 8)")
    ap.add_argument("--cap-usd", type=float, help="what the person approved for all of it (default 25)")
    ap.add_argument("--at-once", type=int, default=6, help="crews building at one time, about 450 MB each (default 6)")
    ap.add_argument("--out", metavar="DIR")
    ap.add_argument("--go-on", metavar="FOLDER")
    ap.add_argument("--plan-ok", metavar="FILE", help=argparse.SUPPRESS)
    a = ap.parse_args()
    if a.plan_ok:
        return plan_ok(a.plan_ok)
    a.ask = Path(a.ask[1:]).read_text(encoding="utf-8-sig").strip() if a.ask.startswith("@") else a.ask.strip()
    if not a.ask and not a.go_on:
        ap.error("say what you want, or --go-on FOLDER")
    if a.root and not Path(a.root).is_dir():
        ap.error(f"no such folder: {a.root}")
    b = Build(a)
    try:
        code = asyncio.run(b.run())
    except Stop as e:
        b.save()
        print(f"stopped: {e}")
        code = e.code
    remember(b.s["ask"], "build", b.s["seconds"], b.s["usd"], "finished" if code == 0 else f"exit {code}", {})
    print(b.out)
    return code


if __name__ == "__main__":
    sys.exit(main())
