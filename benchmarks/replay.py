#!/usr/bin/env python3
"""Replay real fixes: rewind each file to just before a fix, fire the engine at it, and see whether it points at what was fixed.

  replay.py make REPO... --out DIR [--most 24]     pick small past fixes to Python scripts and write the files as they were
  replay.py score DIR ENGINE_HOME WAVE             which fixes each stage pointed at, and which stage lost the rest

Git history is the answer sheet, so nobody has to mark the answers. A hit is an output within 8 lines of a line the fix changed.
That is only a place. In the first runs fewer than half of the hits named the fault that was fixed, so read them with --show. DIR is outside every repository.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

FIX = re.compile(r"\bfix|no longer|refus|wrong|crash|lost|missing|instead of|must not", re.I)
NEAR = 8


def git(repo, *a):
    return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout


def make(a):
    out, answers, seen = Path(a.out), [], set()
    (out / "before").mkdir(parents=True)
    each = max(1, a.most // len(a.repos))
    for repo in a.repos:
        took = 0
        for line in git(repo, "log", "--all", "--no-merges", "--format=%H|%s").splitlines():
            h, subject = line.split("|", 1)
            if took >= each or not FIX.search(subject) or subject in seen:
                continue
            rows = [x.split("\t") for x in git(repo, "show", "--numstat", "--format=", h).splitlines() if x.count("\t") == 2]
            code = [x for x in rows if x[2].endswith(".py") and "test" not in x[2].lower() and " => " not in x[2] and x[0] != "-"]
            for x in code if len(code) <= 5 else []:
                if took >= each or not 1 <= int(x[1]) <= 25 or int(x[0]) > 70 or "benchmarks/" in x[2]:
                    continue
                old, diff = git(repo, "show", f"{h}~1:{x[2]}"), git(repo, "show", "-U0", "--format=", h, "--", x[2])
                lines = [n for m in re.finditer(r"^@@ -(\d+)(?:,(\d+))? ", diff, re.M) if int(m[1]) > 40       # not the notes at the top
                         for n in range(int(m[1]), int(m[1]) + max(1, int(m[2] or 1)))]
                if not lines or not 60 <= old.count("\n") <= 2500 or (x[2].rsplit("/")[-1], lines[0]) in seen:
                    continue
                seen |= {subject, (x[2].rsplit("/")[-1], lines[0])}
                took += 1
                name = f"f{len(answers) + 1:02d}_{Path(x[2]).name}"
                (out / "before" / name).write_text(old, encoding="utf-8", newline="\n")
                answers.append({"file": name, "lines": lines, "fix": subject, "diff": diff[-2500:]})
    (out / "answers.json").write_text(json.dumps(answers, indent=1), encoding="utf-8")
    print(f"{len(answers)} fixes, {sum((out / 'before' / x['file']).read_text(encoding='utf-8').count(chr(10)) for x in answers)} lines of code")


def score(a):
    answers, found, given = json.loads((Path(a.dir) / "answers.json").read_text(encoding="utf-8")), {}, {}
    waves = [p for p in (Path(a.home) / "waves").iterdir() if p.name.split(".")[0] == a.wave and (p / "stages.json").is_file()]
    for p in waves:
        stages = json.loads((p / "stages.json").read_text(encoding="utf-8"))
        stages["out"] = json.loads((p / "outputs.json").read_text(encoding="utf-8"))
        for stage, items in stages.items():
            given[stage] = given.get(stage, 0) + len(items)
            for x in items:
                path, _, n = x["where"].rpartition(":")
                for i, y in enumerate(answers):
                    if path.endswith(y["file"]) and any(abs(int(n) - m) <= NEAR for m in y["lines"]):
                        found.setdefault(stage, {}).setdefault(i, x["text"])
    order = [s for s in ("haiku", "sonnet", "opus", "out") if s in given]
    for s in order:
        print(f"{s:<7} pointed at {len(found.get(s, {})):>2} of {len(answers)} fixes, in {given[s]} outputs")
    for i, y in enumerate(answers):
        last = [s for s in order if i in found.get(s, {})]
        print(f"{'out' if 'out' in last else last[-1] + ' only' if last else 'never':<12} {y['file']}:{y['lines'][0]}  {y['fix'][:80]}")
    if a.show:
        for i, text in found.get("out", {}).items():
            print(f"\n--- {answers[i]['file']}  {answers[i]['fix']}\nSAID: {text}\nFIX:\n{answers[i]['diff'][-700:]}")


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(errors="backslashreplace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    subs = ap.add_subparsers(dest="verb", required=True)
    m, s = subs.add_parser("make"), subs.add_parser("score")
    m.add_argument("repos", nargs="+")
    m.add_argument("--out", required=True)
    m.add_argument("--most", type=int, default=24)
    s.add_argument("dir")
    s.add_argument("home")
    s.add_argument("wave")
    s.add_argument("--show", action="store_true", help="print each hit beside the real fix")
    a = ap.parse_args()
    make(a) if a.verb == "make" else score(a)


if __name__ == "__main__":
    main()
