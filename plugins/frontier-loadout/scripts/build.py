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
  9 hand over   it says how to put it in. Pushing, merging and publishing are left to you
  10 sum up     JOB.md: what was made, what is still open, time and money

JOB.md and state.json in the --out folder are the job's memory. Every step that is done stays done. PROJECT is not touched.
Exit codes: 0 finished, 1 finished with something open, 2 wrong arguments, 4 nothing usable came back, 11 a usage limit.
"""
import argparse
import asyncio
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

from crew import LANE, ONCE_MORE, RECEIPT_ERRORS, VERDICT, Crew, Lane, Stop, quiet, remember, verdict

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
""" + VERDICT.format(good="HOLDS", bad="BROKEN") + """
then, after BROKEN or CANNOT TELL, at most 6 short lines: what breaks, when, and where"""
WIRE = """These pieces were made apart and now have to be one finished thing. Here is the job, word for word:
{ask}

What they share:
{together}

The pieces are in place already: {ids}. Do only what joins them: what starts it, lists it, imports it or links it, and anything two of them see differently.{open}"""

JUDGED = {0: "passed", 5: "can't tell"}        # how a run of loop.py ended. Anything else is not passed


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Build:
    def __init__(self, a):
        self.a, self.t0, self.out = a, time.time(), Path(a.go_on or a.out or Path.home() / ".frontier" / "builds" / f"{time.strftime('%Y%m%d-%H%M%S')}-{os.getpid()}").resolve()
        self.out.mkdir(parents=True, exist_ok=True)
        f = self.out / "state.json"
        self.s = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else dict(ask=a.ask, root=a.root and str(Path(a.root).resolve()), check=a.check, pieces=a.pieces, usd=0.0, paid={}, seconds=0.0, steps=[], made={}, attacks={}, unseen=[])
        self.s["cap"], self.before, self.held = a.cap_usd or self.s.get("cap", 25.0), self.s["seconds"], 0.0
        self.now = {}                               # the project's files as they are today, by fingerprint

    def say(self, n, name, text):
        self.s["seconds"] = round(self.before + time.time() - self.t0, 1)
        self.s["steps"].append(f"{n} {name}: {text}")
        self.save()
        print(f"[{self.s['seconds']:5.0f}s US${self.s['usd']:.2f}] {n:>2} {name:10} {text}", flush=True)

    def save(self):
        new = self.out / "state.new"                # swapped in whole, so being killed while it saves loses nothing
        new.write_text(json.dumps(self.s, indent=1), encoding="utf-8")
        os.replace(new, self.out / "state.json")

    async def loop(self, ask, out, *more, share, on=None):
        """One run of loop.py. (its exit code, its folder). One that ended is not run again, as long as the ask, the options, the project and the files it works on are still the same."""
        old = json.loads((out / "run.json").read_text(encoding="utf-8")) if (out / "run.json").is_file() else {}
        made_from = hashlib.sha256(json.dumps([ask, more, self.now, {n: digest(f) for n, f in (on or {}).items()}], sort_keys=True).encode()).hexdigest()
        if "code" in old and not old["stopped"] and self.s.get("made_from", {}).get(out.name) == made_from:
            self.pay(out.name, old["usd"])
            return old["code"], out
        if out.is_dir():                            # it was stopped half way, or what it was made from has changed
            self.pay(f"{out.name}, stopped", self.s["paid"].get(f"{out.name}, stopped", 0) + max(old.get("usd", 0), self.s["paid"].pop(out.name, 0)))
            shutil.rmtree(out)
        mine = min(share, self.s["cap"] - self.s["usd"] - self.held)
        if mine <= 0.2:
            raise Stop(f"the cap of US${self.s['cap']:.2f} is reached. Go on with --go-on {self.out} --cap-usd MORE", 1)
        self.s.setdefault("made_from", {})[out.name] = made_from
        self.save()
        words = self.out / f"{out.name}.ask.txt"
        words.write_text(ask, encoding="utf-8")
        self.held += mine
        with open(self.out / f"{out.name}.log", "wb") as log:
            p = await asyncio.create_subprocess_exec(sys.executable, "-B", str(HERE / "loop.py"), f"@{words}", "--out", str(out), "--cap-usd", f"{mine:.2f}", *more,
                                                     stdout=log, stderr=log, **quiet())
            code = await p.wait()
        self.held -= mine
        if (out / "run.json").is_file():
            self.pay(out.name, json.loads((out / "run.json").read_text(encoding="utf-8"))["usd"])
        if code == 11:
            raise Stop(f"a usage limit. Go on later with --go-on {self.out}", 11)
        return code, out

    def pay(self, name, usd):
        self.s["paid"][name] = usd
        self.s["usd"] = round(sum(self.s["paid"].values()), 4)
        self.save()

    def files(self, folder):
        return {f.relative_to(folder / "files").as_posix(): f for f in sorted((folder / "files").rglob("*")) if f.is_file()} if (folder / "files").is_dir() else {}

    async def attack(self, crew, lane, piece, folder):
        if not self.files(folder):
            return "it brought no files"
        made = "\n\n".join(f"=== {n}\n{f.read_text(encoding='utf-8', errors='replace')[:60_000]}" for n, f in self.files(folder).items())
        rules = LANE.format(turns=4) if lane else ""
        for more in ("", ONCE_MORE.format(good="HOLDS", bad="BROKEN")):
            said = await crew.ask("opus", ATTACK.format(ask=self.s["ask"], together=self.s["together"], made=made, rules=rules, **{k: piece[k] for k in ("what", "brief")}) + more, lane.look if lane else None) or ""
            word, why = verdict(said, "HOLDS", "BROKEN")
            if word == "HOLDS":
                return ""
            if word == "BROKEN":
                return why or "it broke, and the attacker did not say how"
        self.s["unseen"].append(piece["id"])
        self.s.setdefault("unclear", {})[piece["id"]] = said.strip()[:600] or "nothing came back, twice"
        return ""

    def judged(self, piece):
        """What the last judge of this piece said. A patched piece has the judge of its patch."""
        f = self.out / "pieces" / piece["id"] / "run.json"
        return JUDGED.get(json.loads(f.read_text(encoding="utf-8")).get("code"), "not passed") if f.is_file() else self.s["made"].get(piece["id"], "not passed")

    async def attack_all(self, crew, lane, pieces, n, name):
        found = await asyncio.gather(*(self.attack(crew, lane, p, self.out / "pieces" / p["id"]) for p in pieces))
        self.s["attacks"] = {p["id"]: f for p, f in zip(pieces, found)}
        self.s["attacked" if n == 5 else "verified"] = True         # saved with the line below, so it is never done twice
        bad = [p["id"] for p, f in zip(pieces, found) if f]
        unclear = [p["id"] for p, f in zip(pieces, found) if not f and p["id"] in self.s["unseen"]]
        told = [f"{len(bad)} of {len(pieces)} broke: {', '.join(bad)}"] if bad else []
        told += [f"can't tell for {', '.join(unclear)}"] if unclear else []
        self.say(n, name, "nothing to check again" if not pieces else ". ".join(told) or f"all {len(pieces)} hold")

    def today(self, lane):
        """The project's files as they stand this minute, by fingerprint. What this build wrote itself is not among them."""
        if lane:
            lane.refresh()
        return {n: h for n, h in lane.baseline().items() if self.out not in (lane.root / n).resolve().parents} if lane else {}

    async def run(self):
        s, a = self.s, self.a
        root = ["--root", s["root"]] if s["root"] else []
        gate = asyncio.Semaphore(a.at_once)
        lane = Lane(s["root"], None) if s["root"] else None
        baseline = self.out / "was.json"
        self.now = self.today(lane)
        if not s["steps"]:
            temporary = baseline.with_suffix(".new")
            temporary.write_text(json.dumps(self.now), encoding="utf-8")
            os.replace(temporary, baseline)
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
            try:
                plan_ok(plan)
                plan = json.loads(plan.read_text(encoding="utf-8"))
            except (AssertionError, AttributeError, KeyError, TypeError, ValueError) as e:
                raise Stop(f"the plan cannot be used: {e!r}. See {folder}")
            s["together"], s["plan"] = plan["together"] if isinstance(plan["together"], str) else json.dumps(plan["together"], indent=1), plan["pieces"]
            self.say(2, "plan", f"{len(s['plan'])} pieces: " + ", ".join(p["id"] for p in s["plan"]))
            self.say(3, "doubt", "the judge and the adversary passed it" if code == 0 else f"{JUDGED.get(code, 'not passed')} by the judge, so look at it: " + str(folder / "files" / "plan.json"))
        share = (s["cap"] - s["usd"]) * 0.6 / len(s["plan"])
        if share < 0.6 and len(s["made"]) < len(s["plan"]):
            raise Stop(f"US${s['cap']:.2f} is too little for {len(s['plan'])} pieces. Go on with --go-on {self.out} --cap-usd MORE", 1)

        async def make(p):
            async with gate:
                code, folder = await self.loop(PIECE.format(ask=s["ask"], together=s["together"], what=p["what"], brief=p["brief"], files=", ".join(p["files"])), self.out / "pieces" / p["id"],
                                               *root, "--files", "--shape", "3,1,2,1", "--rounds", "2", "--at-once", "5", share=share)
                s["made"][p["id"]] = JUDGED.get(code, "not passed")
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
        crew = Crew(argparse.Namespace(cap_usd=s["cap"] - s["usd"], at_once=12, timeout=600, turns=4), room)
        try:
            if "attacked" not in s:
                await self.attack_all(crew, lane, s["plan"], 5, "attack")
            bad = [p for p in s["plan"] if s["attacks"].get(p["id"])]
            if "patched" not in s:
                async def patch(p):
                    old, new = self.out / "pieces" / p["id"], self.out / "pieces" / (p["id"] + ".new")
                    first = old.with_name(p["id"] + ".first")
                    if first.is_dir():
                        if not old.is_dir():
                            (new if self.files(new) else first).rename(old)
                        return
                    async with gate:
                        await self.loop("Someone tried it, and this is what broke:\n" + s["attacks"][p["id"]], new, "--again", str(old), "--shape", "2,1,1,1", "--rounds", "1", "--at-once", "5", share=max(share, 0.6), on=self.files(old))
                    if self.files(new):
                        old.rename(first)
                        new.rename(old)
                for x in await asyncio.gather(*map(patch, bad), return_exceptions=True):
                    if isinstance(x, Exception):
                        raise x
                s["patched"] = True
                self.say(6, "patch", f"{len(bad)} went back round" if bad else "nothing to patch")
            if "verified" not in s:
                await self.attack_all(crew, lane, bad, 7, "verify")
        finally:
            await crew.close()
            self.pay(f"attackers {os.getpid()}", crew.spent)
            shutil.rmtree(room, ignore_errors=True)
        still = {k: v for k, v in s["attacks"].items() if v}
        if "wired" not in s:
            whole, mine = self.out / "whole", {}
            shutil.rmtree(whole, ignore_errors=True)
            whole.mkdir()
            self.now = self.today(lane)             # taken before the copy, so an edit from here on shows
            for p in s["plan"]:
                mine.update(self.files(self.out / "pieces" / p["id"]))
            for n in lane.every if lane else []:
                if n not in mine and (lane.root / n).is_file():
                    (whole / n).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(lane.root / n, whole / n)
            for n, f in mine.items():
                (whole / n).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, whole / n)
            passes = lambda: subprocess.run(s["check"], shell=True, cwd=whole, capture_output=True, stdin=subprocess.DEVNULL, timeout=900, **quiet()).returncode == 0  # noqa: E731
            wired = bool(s["check"]) and passes()
            if not wired and (len(s["plan"]) > 1 or s["check"] or still):
                ask = WIRE.format(ask=s["ask"], together=s["together"], ids=", ".join(p["id"] for p in s["plan"]), open="".join(f"\nStill broken in {k}: {v}" for k, v in still.items()))
                code, folder = await self.loop(ask, self.out / "wire", "--root", str(whole), *(["--check", s["check"]] if s["check"] else ["--files"]), "--shape", "4,1,2,1", "--rounds", "2", share=8, on=mine)
                for n, f in self.files(folder).items():
                    (whole / n).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(f, whole / n)
                    mine[n] = whole / n
                wired, s["whole"] = code == 0, f"{JUDGED.get(code, 'not passed')}: wire/RESULT.md"
            elif not s["check"]:                    # one piece and no command, so its own judge is all there is
                word = self.judged(s["plan"][0])
                wired, s["whole"] = word == "passed", f"{word}: pieces/{s['plan'][0]['id']}/RESULT.md"
            for n in mine:
                (self.out / "files" / n).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(whole / n, self.out / "files" / n)
            (self.out / "run.json").write_text(json.dumps(dict(root=s["root"], ask=s["ask"])), encoding="utf-8")
            s["wired"] = wired
            (self.out / "joined.json").write_text(json.dumps(self.now), encoding="utf-8")           # the project as it was when the pieces were joined, and the command run
            self.say(8, "wire in", f"{len(mine)} files. " + ("your command passes" if s["wired"] and s["check"] else "one thing now" if s["wired"] else "NOT finished, " + s["whole"]))
        if not any(row.startswith("9 hand over:") for row in s["steps"]):
            handover = str(self.out / "files")
            if s["root"]:
                if baseline.is_file():
                    handover = f'python "{HERE / "loop.py"}" --apply "{self.out}"'
                else:
                    handover += " (the earlier build has no starting baseline for Apply)"
            self.say(9, "hand over", handover)
        read = lambda name: json.loads((self.out / name).read_text(encoding="utf-8")) if (self.out / name).is_file() else {}  # noqa: E731
        self.now = self.today(lane)
        mine = {n: digest(f) for n, f in self.files(self.out).items()}
        start, joined = (read("was.json"), read("joined.json")) if "made_from" in s else (self.now, self.now)      # an earlier version did not keep what a build was made from
        other = lambda old: {n for n in {*old, *self.now} if old.get(n) != self.now.get(n) and mine.get(n, "") != self.now.get(n)}  # noqa: E731
        edited = other(start)
        moved = sorted(other(joined) | {n for n in edited if n in mine or not s["check"]})         # with a command, an edit it has passed with is no longer open
        tried = sorted(edited - set(moved)) if s["wired"] else []
        some = lambda names: ", ".join(names[:8]) + (" ..." if len(names) > 8 else "")  # noqa: E731
        left = [] if s["wired"] else [f"The whole is {s.get('whole', 'not passed: wire/RESULT.md')}"]
        left += [f"{p['id']}: {word} by its own judge, see pieces/{p['id']}/RESULT.md" for p in s["plan"] if (word := self.judged(p)) != "passed"]
        left += [f"{k}: can't tell, the attacker gave no clear verdict. {' '.join(s.get('unclear', {}).get(k, '').split())}" for k in s["unseen"]]
        left += [f"The project changed after this was made, so check it again: {some(moved)}"] if moved else []
        left += [f"{k}: {v}" for k, v in still.items()]
        self.say(10, "sum up", f"{'finished, with something open' if left else 'finished'}, {s['seconds'] / 60:.1f} minutes, US${s['usd']:.2f}")
        done = s["steps"] + ([f"The project changed while this was made, and the command passed with it in: {some(tried)}"] if tried else [])
        (self.out / "JOB.md").write_text(f"# The job\n\n{s['ask']}\n\n# What happened\n\n" + "\n".join(f"- {x}" for x in done) + "\n\n# Still open\n\n" +
                                         ("\n".join(f"- {x}" for x in left) or "Nothing that anyone found.") + "\n", encoding="utf-8")
        return 1 if left else 0


def plan_ok(path):
    p = json.loads(Path(path).read_text(encoding="utf-8"))
    ids, files = [x["id"] for x in p["pieces"]], [f for x in p["pieces"] for f in x["files"]]
    assert str(p["together"]).strip() and ids, "it needs what they share, and at least one piece"
    assert all(re.fullmatch(r"[a-z0-9][a-z0-9-]*", i) for i in ids) and len(set(ids)) == len(ids), "each id is its own, in small letters and hyphens"
    full = lambda text: len(" ".join(text.split())) > 80 and len(set(re.findall(r"[^\W\d_]{2,}", text.lower()))) > 5  # noqa: E731
    assert all(x["what"].strip() and full(x["brief"]) and x["files"] for x in p["pieces"]), "each piece needs what, files and a full brief. Blanks or the same few words again are not one"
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
    if a.go_on and not (Path(a.go_on) / "state.json").is_file():
        ap.error(f"nothing to go on from in {a.go_on}")
    if a.root and not Path(a.root).is_dir():
        ap.error(f"no such folder: {a.root}")
    b = Build(a)
    try:
        code = asyncio.run(b.run())
    except Stop as e:
        b.save()
        print(f"stopped: {e}")
        code = e.code
    print(b.out, flush=True)
    try:
        remember(b.s["ask"], "build", b.s["seconds"], b.s["usd"], "finished" if code == 0 else f"exit {code}", {})
    except RECEIPT_ERRORS as e:
        print(f"build: receipt failed: {e}. Results folder: {b.out}", file=sys.stderr)
        return code or 1
    return code


if __name__ == "__main__":
    sys.exit(main())
