# Number 4721, as it was. Kept to read, not to run. Names and paths taken out.
"""Swarm (the owner 22 Oct 2026: "a bare bones mass launch of sub agents working en mass on very small isolated sections of
code, for a huge reduction in token cost"; "there can be 2 versions to launch the bare bones one and the cross talking
one, there should be a patch version to"; "i want to work through my token budget here ... so i dont need to use a
console or linux remote connector or use the claude API hub").

Each worker is one headless Claude Code process (`claude -p`) on the owner's word Claude subscription - never the API key:
ANTHROPIC_API_KEY is removed from every worker's environment and CLAUDE_CODE_OAUTH_TOKEN (from `claude setup-token`,
the owner's word hand) is passed instead. A worker gets a one-paragraph system prompt (not Claude Code's default), no tools, no
project settings or CLAUDE.md (it runs in a scratch folder), one small piece of code, and answers once in JSON. That is
the whole saving: no exploring, no conversation re-read, no hooks.

  swarm.py chunks [--paths P ...] [--max-lines 160]              split the code into function/class chunks (Python ast)
  swarm.py run bare      --task T [--limit N] [-j 20]            one worker per chunk, findings JSON
  swarm.py run crosstalk --task T [--limit N] [-j 20]            bare wave, then a second wave on chunks whose call
                                                                 neighbours had findings, given those findings + code
  swarm.py run patch     --findings F [-j 20]                    one worker per finding: a unified diff for its chunk;
                                                                 then ONE packaged patch (patch.diff + apply.py:
                                                                 dry run / --live / --undo)
  swarm.py trial --sizes 20,30,40,50,60 [--mode bare]            concurrency trials until a batch fails; TRIALS.tsv
  swarm.py check                                                 sign-in check (no tokens spent beyond one 'OK')

Runs land in %USERPROFILE%/private-project-agents/swarm/<stamp>-<mode>/ (chunks.jsonl, results.jsonl, run.tsv, SUMMARY.md).
Every chunk with no answer is listed (no silent gaps). Workers never write files; patches go in only through the
packaged apply.py on the owner's word word, then the switchboard isolates anything that misbehaves.
"""
import argparse
import ast
import concurrent.futures as cf
import datetime
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import time

VERSION = "swarm 2 (2026-10-22)"   # 2: SWARM_ROOT / SWARM_PATHS / SWARM_RUNS so another repo (another project) can use it
HUB = os.environ.get("SWARM_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = os.environ.get("SWARM_RUNS") or os.path.join(os.path.expanduser("~"), "private-project-agents", "swarm")
PATHS = [p.strip() for p in os.environ.get("SWARM_PATHS", "").split(";") if p.strip()] or \
    ["tools", "stage1_library/tools", "bespoke-ocr-tool/bespoke_ocr", "bespoke-ocr-tool/private-project"]
MODEL = "claude-sonnet-5-5"
TIMEOUT = 300
RULES = ("Project rules that bind any fix: never change, drop or reorder words of the library text; every removal of "
         "page content is logged with picture, place and reason; edit in place; no network or API calls; numbers are "
         "MEASURED or GUESS.")
SYS = {
    "bare": "You review ONE small piece of Python from a document-conversion project. Find real defects only: wrong "
            "results, crashes, silent data loss, unsafe file writes, wrong edge cases. No style notes. " + RULES +
            " Answer with JSON only: {\"findings\": [{\"line\": <int>, \"severity\": \"high|medium|low\", "
            "\"defect\": \"<one sentence>\", \"why\": \"<one sentence>\", \"fix\": \"<one sentence>\"}]} - empty list "
            "if none.",
    "crosstalk": "You review ONE small piece of Python from a document-conversion project, together with notes other "
                 "reviewers wrote about the functions it calls or is called by, and their code. Find real defects, "
                 "especially ones that only show across these functions (a wrong assumption about what a callee "
                 "returns, a contract one side breaks). Confirm or reject the neighbours' notes where this code "
                 "decides it. " + RULES + " Answer with JSON only: {\"findings\": [...same fields...], \"confirms\": "
                 "[\"<note id>\"], \"rejects\": [\"<note id>\"]}.",
    "patch": "You fix ONE confirmed defect in ONE small piece of Python. Change as little as possible. " + RULES +
             " Answer with JSON only: {\"diff\": \"<unified diff against the file path given, with correct @@ line "
             "numbers>\", \"note\": \"<one sentence>\"} - or {\"diff\": \"\", \"note\": \"<why no fix>\"}.",
}


def stamp():
    return datetime.datetime.now().strftime("%Y%m%d-%H%M%S")


def worker_env():
    """the owner's word subscription only: no API key ever reaches a worker; the long-lived OAuth token comes from the process or
    his Windows user environment (never printed)."""
    env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}
    if not env.get("CLAUDE_CODE_OAUTH_TOKEN") and sys.platform == "win32":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
                env["CLAUDE_CODE_OAUTH_TOKEN"] = winreg.QueryValueEx(k, "CLAUDE_CODE_OAUTH_TOKEN")[0]
        except OSError:
            pass
    return env


def claude_exe():
    exe = shutil.which("claude")
    if not exe:
        sys.exit("claude (Claude Code CLI) not on PATH")
    return exe


# ---------- chunks ----------
def chunks(paths, max_lines):
    out = []
    for root in paths:
        for f in sorted(glob.glob(os.path.join(HUB, root, "**", "*.py"), recursive=True)):
            rel = os.path.relpath(f, HUB).replace("\\", "/")
            if "/tests/" in "/" + rel or rel.endswith("_test.py"):
                continue
            src = open(f, encoding="utf-8", errors="replace").read()
            try:
                tree = ast.parse(src)
            except SyntaxError:
                continue
            lines = src.splitlines()
            imports = "\n".join(lines[n.lineno - 1] for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom)))[:1500]
            defs = {}
            for n in ast.walk(tree):
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    defs.setdefault(n.name, lines[n.lineno - 1].strip())
            for n in tree.body:
                items = [n] if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) else (
                    [m for m in n.body if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))] if isinstance(n, ast.ClassDef) else [])
                for m in items:
                    a, b = m.lineno, m.end_lineno
                    for s in range(a, b + 1, max_lines):
                        e = min(b, s + max_lines - 1)
                        calls = sorted({c.func.id if isinstance(c.func, ast.Name) else c.func.attr
                                        for c in ast.walk(m) if isinstance(c, ast.Call)
                                        and isinstance(c.func, (ast.Name, ast.Attribute))})
                        qual = (n.name + "." if isinstance(n, ast.ClassDef) else "") + m.name
                        out.append({"id": f"{rel}:{qual}:{s}", "file": rel, "name": qual, "start": s, "end": e,
                                    "code": "\n".join(f"{i:5d}  {lines[i - 1]}" for i in range(s, e + 1)),
                                    "imports": imports, "calls": calls,
                                    "callee_sigs": "\n".join(defs[c] for c in calls if c in defs)[:2000]})
    return out


# ---------- workers ----------
def ask(exe, system, prompt, model, workdir):
    t0 = time.time()
    try:
        p = subprocess.run([exe, "-p", prompt, "--system-prompt", system, "--tools", "", "--setting-sources", "",
                            "--output-format", "json", "--max-turns", "1", "--model", model],
                           cwd=workdir, env=worker_env(), capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=TIMEOUT)
        d = json.loads(p.stdout or "{}")
        text = d.get("result") or ""
        ok = not d.get("is_error") and bool(text)
        m = re.search(r"\{.*\}", text, re.S)
        parsed = json.loads(m.group(0)) if (ok and m) else None
        u = d.get("usage") or {}
        return {"ok": ok and parsed is not None, "answer": parsed, "raw": None if parsed else text[:600],
                "error": None if ok else (text or p.stderr)[:400], "secs": round(time.time() - t0, 1),
                "tokens_in": (u.get("input_tokens") or 0) + (u.get("cache_read_input_tokens") or 0)
                + (u.get("cache_creation_input_tokens") or 0), "tokens_out": u.get("output_tokens") or 0}
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": f"timeout {TIMEOUT}s", "secs": round(time.time() - t0, 1)}
    except Exception as e:
        return {"ok": False, "error": f"{type(e).__name__}: {e}"[:400], "secs": round(time.time() - t0, 1)}


def pool(jobs, j, run_dir, label):
    exe, work = claude_exe(), os.path.join(run_dir, "work")
    os.makedirs(work, exist_ok=True)
    res, t0 = [], time.time()
    with cf.ThreadPoolExecutor(max_workers=j) as ex, open(os.path.join(run_dir, f"{label}.jsonl"), "a", encoding="utf-8") as fo:
        futs = {ex.submit(ask, exe, jb["system"], jb["prompt"], jb["model"], work): jb for jb in jobs}
        for f in cf.as_completed(futs):
            r = {"id": futs[f]["id"], **f.result()}
            res.append(r)
            fo.write(json.dumps(r) + "\n"); fo.flush()
            print(f"  {len(res)}/{len(jobs)} {'ok ' if r['ok'] else 'ERR'} {r['secs']:6.1f}s {r['id'][:90]}", flush=True)
    return res, round(time.time() - t0, 1)


def summary(run_dir, mode, j, res, wall, extra=""):
    ok = sum(r["ok"] for r in res)
    tin, tout = sum(r.get("tokens_in", 0) for r in res), sum(r.get("tokens_out", 0) for r in res)
    errs = [r for r in res if not r["ok"]]
    s = (f"# swarm {mode} - {os.path.basename(run_dir)}\n\n{VERSION}; concurrency {j}; workers {len(res)}; ok {ok}; "
         f"failed {len(errs)}; wall {wall}s; tokens in {tin:,} / out {tout:,} (MEASURED from each worker's usage)\n\n"
         + extra + ("\n## No answer (every one listed - no silent gaps)\n" + "\n".join(f"- {r['id']}: {r.get('error')}" for r in errs) if errs else ""))
    open(os.path.join(run_dir, "SUMMARY.md"), "w", encoding="utf-8").write(s)
    print(s[:1500])
    return ok, len(errs)


def review_prompt(c, task, notes=""):
    return (f"Task: {task}\nFile: {c['file']}  function: {c['name']}  lines {c['start']}-{c['end']}\n"
            f"Imports:\n{c['imports']}\nSignatures of functions it calls (same file):\n{c['callee_sigs'] or '(none)'}\n"
            f"{notes}\nCode (line numbers on the left):\n{c['code']}")


def run(a):
    run_dir = os.path.join(RUNS, f"{stamp()}-{a.mode}")
    os.makedirs(run_dir, exist_ok=True)
    if a.mode == "patch":
        return run_patch(a, run_dir)
    cs = chunks(a.paths or PATHS, a.max_lines)[: a.limit or None]
    with open(os.path.join(run_dir, "chunks.jsonl"), "w", encoding="utf-8") as f:
        for c in cs:
            f.write(json.dumps({k: c[k] for k in ("id", "file", "name", "start", "end")}) + "\n")
    task = open(a.task, encoding="utf-8").read() if a.task and os.path.isfile(a.task) else (a.task or "find real defects")
    jobs = [{"id": c["id"], "system": SYS["bare"], "prompt": review_prompt(c, task), "model": a.model} for c in cs]
    res, wall = pool(jobs, a.j, run_dir, "wave1")
    found = {r["id"]: (r.get("answer") or {}).get("findings") or [] for r in res if r["ok"]}
    extra = f"wave 1: {sum(len(v) for v in found.values())} findings in {sum(1 for v in found.values() if v)} chunks\n"
    if a.mode == "crosstalk":
        byname = {}
        for c in cs:
            byname.setdefault(c["name"].split(".")[-1], []).append(c)
        wave2 = []
        for c in cs:
            neigh = [n for name in c["calls"] for n in byname.get(name, []) if n["file"] == c["file"]]
            neigh += [n for n in cs if n["file"] == c["file"] and c["name"].split(".")[-1] in n["calls"]]
            notes = [(n, f) for n in neigh for f in found.get(n["id"], [])] + [(c, f) for f in found.get(c["id"], [])]
            if not notes:
                continue
            txt = "\n".join(f"[note {n['id']}#{i}] {f.get('severity')}: {f.get('defect')} (line {f.get('line')})"
                            for i, (n, f) in enumerate(notes))
            code = "\n\n".join(f"Neighbour {n['id']}:\n{n['code'][:4000]}" for n in {x['id']: x for x in neigh}.values())[:12000]
            wave2.append({"id": c["id"], "system": SYS["crosstalk"], "model": a.model,
                          "prompt": review_prompt(c, task, f"Other reviewers' notes:\n{txt}\n\nNeighbour code:\n{code}\n")})
        res2, wall2 = pool(wave2, a.j, run_dir, "wave2") if wave2 else ([], 0)
        extra += f"wave 2 (cross-talk): {len(wave2)} chunks re-read with their neighbours' notes, wall {wall2}s\n"
        res, wall = res + res2, round(wall + wall2, 1)
    with open(os.path.join(run_dir, "findings.jsonl"), "w", encoding="utf-8") as f:
        for r in res:
            for x in (r.get("answer") or {}).get("findings") or []:
                f.write(json.dumps({"chunk": r["id"], **x}) + "\n")
    summary(run_dir, a.mode, a.j, res, wall, extra)
    print("findings:", os.path.join(run_dir, "findings.jsonl"))
    return 0


def run_patch(a, run_dir):
    cs = {c["id"]: c for c in chunks(a.paths or PATHS, a.max_lines)}
    fs = [json.loads(l) for l in open(a.findings, encoding="utf-8") if l.strip()]
    fs = [f for f in fs if f.get("severity") in (a.severity or ["high", "medium"])][: a.limit or None]
    jobs = []
    for i, f in enumerate(fs):
        c = cs.get(f["chunk"])
        if not c:
            continue
        jobs.append({"id": f"{f['chunk']}#{i}", "system": SYS["patch"], "model": a.model,
                     "prompt": f"File path for the diff: {c['file']}\nDefect (line {f.get('line')}): {f.get('defect')}\n"
                               f"Why: {f.get('why')}\nSuggested fix: {f.get('fix')}\n\n" + review_prompt(c, "fix this defect")})
    res, wall = pool(jobs, a.j, run_dir, "patches")
    diffs, skipped = [], []
    for r in res:
        d = (r.get("answer") or {}).get("diff") or ""
        if not d.strip():
            skipped.append(r["id"]); continue
        chk = subprocess.run(["git", "-C", HUB, "apply", "--check", "-"], input=d, text=True, capture_output=True)
        (diffs if chk.returncode == 0 else skipped).append(d if chk.returncode == 0 else f"{r['id']}: {chk.stderr.strip()[:200]}")
    open(os.path.join(run_dir, "patch.diff"), "w", encoding="utf-8").write("\n".join(diffs))
    open(os.path.join(run_dir, "apply.py"), "w", encoding="utf-8").write(APPLY.replace("@HUB@", HUB.replace("\\", "/")))
    summary(run_dir, "patch", a.j, res, wall, f"diffs that apply cleanly: {len(diffs)}; skipped or not applying: {len(skipped)}\n"
            + "\n".join(f"- {s}" for s in skipped if isinstance(s, str) and ":" in s))
    print("one packaged patch:", os.path.join(run_dir, "apply.py"), "(dry run by default)")
    return 0


APPLY = '''"""Packaged swarm patch: dry run by default; --live applies patch.diff to the hub; --undo reverses it. Never commits."""
import os, subprocess, sys
HUB, P = "@HUB@", os.path.join(os.path.dirname(os.path.abspath(__file__)), "patch.diff")
args = ["git", "-C", HUB, "apply"] + (["-R"] if "--undo" in sys.argv else []) + ([] if "--live" in sys.argv else ["--check"]) + [P]
r = subprocess.run(args, capture_output=True, text=True)
print(r.stdout or "", r.stderr or "", "OK" if r.returncode == 0 else "REFUSED", "(dry run)" if "--live" not in sys.argv else "")
sys.exit(r.returncode)
'''


def trial(a):
    cs = chunks(a.paths or PATHS, a.max_lines)
    tsv = os.path.join(RUNS, "TRIALS.tsv")
    os.makedirs(RUNS, exist_ok=True)
    new = not os.path.isfile(tsv)
    for n in [int(x) for x in a.sizes.split(",")]:
        run_dir = os.path.join(RUNS, f"{stamp()}-trial{n}")
        os.makedirs(run_dir)
        jobs = [{"id": c["id"], "system": SYS["bare"], "prompt": review_prompt(c, "find real defects"), "model": a.model}
                for c in cs[:n]]
        res, wall = pool(jobs, n, run_dir, "trial")
        ok, bad = summary(run_dir, f"trial x{n}", n, res, wall)
        with open(tsv, "a", encoding="utf-8") as f:
            if new:
                f.write("when\tconcurrency\tok\tfailed\twall_s\tslowest_s\terrors\n"); new = False
            errs = sorted({str(r.get("error"))[:60] for r in res if not r["ok"]})
            f.write(f"{stamp()}\t{n}\t{ok}\t{bad}\t{wall}\t{max(r['secs'] for r in res)}\t{'; '.join(errs)}\n")
        if bad > a.fail_at * n:
            print(f"STOP at x{n}: {bad} of {n} failed (limit {a.fail_at:.0%}) - TRIALS.tsv"); return 1
    print("all sizes passed - TRIALS.tsv"); return 0


def main():
    ap = argparse.ArgumentParser(description=VERSION)
    ap.add_argument("--version", action="version", version=VERSION)
    sub = ap.add_subparsers(dest="cmd", required=True)
    pc, pr, pt, pk = sub.add_parser("chunks"), sub.add_parser("run"), sub.add_parser("trial"), sub.add_parser("check")
    for p in (pc, pr, pt, pk):
        p.add_argument("--paths", nargs="*"); p.add_argument("--max-lines", type=int, default=160)
        p.add_argument("--model", default=MODEL); p.add_argument("--limit", type=int)
    pr.add_argument("mode", choices=["bare", "crosstalk", "patch"]); pr.add_argument("--task")
    pr.add_argument("--findings"); pr.add_argument("--severity", nargs="*"); pr.add_argument("-j", type=int, default=20)
    pt.add_argument("--sizes", default="20,30,40,50,60"); pt.add_argument("--fail-at", type=float, default=0.1)
    a = ap.parse_args()
    if a.cmd == "chunks":
        cs = chunks(a.paths or PATHS, a.max_lines)
        print(f"{len(cs)} chunks from {len({c['file'] for c in cs})} files; lines per chunk max {a.max_lines}")
        return 0
    if a.cmd == "check":
        if not worker_env().get("CLAUDE_CODE_OAUTH_TOKEN"):
            print("no CLAUDE_CODE_OAUTH_TOKEN - the owner runs `claude setup-token` and stores it (setx CLAUDE_CODE_OAUTH_TOKEN ...)")
        r = ask(claude_exe(), "Reply with JSON only: {\"ok\": true}", "ping", a.model, RUNS if os.path.isdir(RUNS) else HUB)
        print("sign-in OK (subscription, no API key)" if r["ok"] else f"FAILED: {r.get('error')}")
        return 0 if r["ok"] else 1
    if a.cmd == "trial":
        return trial(a)
    if a.mode == "patch" and not a.findings:
        sys.exit("run patch needs --findings <findings.jsonl from a bare or crosstalk run>")
    return run(a)


if __name__ == "__main__":
    sys.exit(main())
