"""Runs the real scripts on a small project. Only the Claude command is a stand-in, so it costs nothing."""
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = {p.stem: p for p in ROOT.glob("plugins/frontier-loadout/scripts/*.py") if p.stem != "crew"}
CLAUDE = r'''
import json, sys
held = 0
if "--input-format" not in sys.argv:
    sys.stdin.read()
    open("made.txt", "w").write("made")
    print(json.dumps({"is_error": False, "result": "Made it.", "total_cost_usd": 0.01, "usage": {}, "num_turns": 2}))
    sys.exit()
for line in sys.stdin:
    ask = json.loads(line)["message"]["content"]
    held += 1
    fixed = "x // 5" in ask
    if ask == "/clear": text, held = "", 0
    elif "Others read the other files" in ask: text = "=== tax.py:2\nthe rate is set here" if "2      return x // 10" in ask else "a line is missing"
    elif "Plan this job so that" in ask and "Bring the whole" in ask: text = "=== FILE plan.json\n" + json.dumps({"together": "one rate", "pieces": [{"id": p, "what": "part " + p, "files": [p + ".txt"], "brief": "Write the word " + p + " in the file. " * 9} for p in ("one", "two")]}) + "\n=== NOTE\nTwo pieces."
    elif "Make one piece of a bigger job" in ask and "Bring the whole" in ask: n = "one" if "YOUR PIECE: part one" in ask else "two"; text = f"=== FILE {n}.txt\n{'mended' if 'this is what broke' in ask else n}\n=== NOTE\ndone"
    elif "Try to break it" in ask: text = "BROKEN\nit says one" if "=== one.txt\none" in ask else "HOLDS"
    elif "You run this job" in ask: text = "FINISHED: the right rate\nTHREADS:\n- find where the rate is set\n- find who uses the rate"
    elif "# Your thread" in ask: text = "FIND def tax"
    elif "tax.py:1" in ask and held == 2: text = "=== tax.py:2\nthe rate is set here\n=== nowhere.py:9\nmade up"
    elif "Check these findings" in ask: text = "=== tax.py:2\nODD the rate is set here" if "made up" not in ask else "=== tax.py:1\nmade up got in"
    elif "Bring the whole finished thing" in ask:
        text = "=== EDIT tax.py\n<<<<\n    return x // 10\n====\n    return x // " + ("5" if "Judge:" in ask or "did not pass" in ask else "7") + "\n>>>>\n=== NOTE\nThe rate is right now."
    elif "You are the last judge" in ask: text = "BEST: 1\nPASS" if fixed else "BEST: 1\nBACK\nthe rate is a fifth"
    elif "You know nothing else" in ask: text = "TRUE\nit is what was asked"
    elif "Write the check that proves it" in ask: text = "```python\ndef check():\n    from tax import tax\n    assert tax(100) == 20, tax(100)\n```"
    elif "half of this" in ask: text = "=== FILE 1\nanswered\n=== FILE nine\nwhat nobody asked for"
    elif "Do this for each file" in ask: text = "\n".join(f"{l}\nanswered" for l in ask.splitlines() if l.startswith("=== "))
    else: text = "answered"
    print(json.dumps({"type": "result", "is_error": False, "result": text, "total_cost_usd": 0.001 * held, "usage": {"input_tokens": 700, "output_tokens": 9}}), flush=True)
'''


@pytest.fixture
def shop(tmp_path):
    root, bin_ = tmp_path / "my shop", tmp_path / "bin"
    root.mkdir()
    bin_.mkdir()
    for name, text in {"shop.py": "from tax import tax\n\ndef total(x):\n    return x + tax(x)\n", "tax.py": "def tax(x):\n    return x // 10\n",
                       "check.py": "from shop import total\nassert total(100) == 120, total(100)\n"}.items():
        (root / name).write_text(text, encoding="utf-8", newline="\n")
    subprocess.run("git init -q && git add -A && git -c user.name=a -c user.email=a@a commit -qm first", shell=True, cwd=root, check=True)
    (bin_ / "stub.py").write_text(CLAUDE, encoding="utf-8")
    shim = bin_ / ("claude.cmd" if os.name == "nt" else "claude")
    shim.write_text(f'@echo off\n"{sys.executable}" "{bin_ / "stub.py"}" %*\n' if os.name == "nt" else f'#!/bin/sh\nexec "{sys.executable}" "{bin_ / "stub.py"}" "$@"\n')
    shim.chmod(0o755)
    env = dict(os.environ, PATH=f"{bin_}{os.pathsep}{os.environ['PATH']}", HOME=str(tmp_path), USERPROFILE=str(tmp_path), PYTHONDONTWRITEBYTECODE="1")

    def run(script, *args, code=0):
        r = subprocess.run([sys.executable, str(SCRIPTS[script]), *map(str, args)], cwd=root, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
        assert r.returncode == code, r.stdout + r.stderr
        return r.stdout
    run.root, run.tmp, run.env = root, tmp_path, env
    yield run
    subprocess.run([sys.executable, str(SCRIPTS["lane"]), "close", str(root)], env=env, capture_output=True)


@pytest.mark.parametrize("name", sorted(SCRIPTS))
def test_it_starts(name):
    assert "usage" in subprocess.run([sys.executable, "-B", str(SCRIPTS[name]), "--help"], capture_output=True, text=True, encoding="utf-8").stdout


def test_batch(shop):
    out = shop("batch", "git log --oneline", "exit 3", "echo hello", "--read", "tax.py", code=1)
    assert "first" in out and "hello" in out and "failed: 2" in out and "2      return x // 10" in out
    assert "1 not run" in shop("batch", "--steps", "exit 3", "echo hello", code=1)
    shop("batch", "git push origin main", code=2)


def test_one_command_turns_it_all_on(shop):
    out = shop("prefetch", shop.root, "how the tax is worked out", "--run", "echo mine", "--run", "echo two", "--read", "shop.py")
    assert "3 files held" in out and "GPU    " in out and "mine" in out and "\ntwo" in out and "first" in out and "# The code" in out and "return x // 10" in out
    shop("lane", "close", shop.root)


def test_lane_and_pack(shop):
    assert '"files": 3' in shop("lane", "open", shop.root)
    assert "tax.py:1" in shop("lane", "ask", shop.root, "where is the tax worked out")
    assert "tax.py:2" in shop("lane", "find", shop.root, "x // 10") and "2      return x // 10" in shop("lane", "read", shop.root, "tax.py:2-2")
    (shop.root / "just.py").write_text("def just_now():\n    pass\n")
    assert "just.py:1" in shop("lane", "find", shop.root, "just_now")          # no gap in which an old answer comes back
    (shop.root / "just.py").unlink()
    (shop.root / "new.py").write_text("def discount(x):\n    return x - 1\n")
    shop("pack", shop.root, "shop.py:4", "--out", shop.tmp / "p.md")
    shop("pack", shop.root, "how the tax is worked out", "--out", shop.tmp / "w.md")
    assert "return x + tax(x)" in (shop.tmp / "p.md").read_text() and "check.py" in (shop.tmp / "p.md").read_text()
    assert "return x // 10" in (shop.tmp / "w.md").read_text()
    shop("pack", shop.root, "shop.py:3-4", "--out", shop.tmp / "e.md")
    assert "## shop.py:3-4" in (shop.tmp / "e.md").read_text()
    assert "4 files in 1 packets" in shop("pack", shop.root, "*.py", "--fill", "9000", "--out", shop.tmp / "big")
    shop("lane", "close", shop.root)


def test_the_loop_goes_round_until_it_is_right(shop):
    out = shop("loop", "the tax is a fifth", "--root", shop.root, "--check", f'"{sys.executable}" check.py', "--whole", "--read", "*.py", "--shape", "2,1,1,1", "--out", shop.tmp / "out")
    assert "Passed after 2 round(s)" in out and "The rate is right now." in out
    assert "x // 5" in (shop.tmp / "out/files/tax.py").read_text() and "x // 10" in (shop.root / "tax.py").read_text()     # the project is not touched
    assert "passed" in shop("db", "--runs")


def test_a_small_fix_climbs_the_ladder(shop):
    r = shop("loop", "the tax is a fifth", "--root", shop.root, "--check", f'"{sys.executable}" check.py', "--shape", "2,1,1,1", "--out", shop.tmp / "out")
    assert "Passed" in r and "x // 5" in (shop.tmp / "out/files/tax.py").read_text()
    assert "changed" in shop("loop", "--apply", shop.tmp / "out") and "x // 5" in (shop.root / "tax.py").read_text()
    assert "put back" in shop("loop", "--apply", shop.tmp / "out", "--undo") and "x // 10" in (shop.root / "tax.py").read_text()


def test_the_builder_goes_all_ten_steps(shop):
    out = shop("build", "two small files", "--check", f'"{sys.executable}" -c "assert open(\'one.txt\').read() == \'mended\' + chr(10) and open(\'two.txt\').read()"', "--out", shop.tmp / "big")
    for step in ("read", "plan", "doubt", "build", "attack", "patch", "verify", "wire in", "hand over", "sum up"):
        assert f" {step} " in out, out
    assert "1 of 2 broke: one" in out and "your command passes" in out and "Nothing that anyone found" in (shop.tmp / "big/JOB.md").read_text(encoding="utf-8")
    assert "sum up" in shop("build", "--go-on", shop.tmp / "big")           # what is done stays done


def test_the_builder_killed_after_every_step_still_finishes(shop):
    big, seen = shop.tmp / "big", []
    first = ["two small files", "--root", shop.root, "--check", f'"{sys.executable}" -c "open(\'one.txt\'); open(\'two.txt\'); open(\'tax.py\')"', "--out", big]
    for _ in range(12):
        p = subprocess.Popen([sys.executable, str(SCRIPTS["build"]), *map(str, ["--go-on", big] if (big / "state.json").is_file() else first)], cwd=shop.root, env=shop.env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, text=True, encoding="utf-8")
        line = next((x for x in p.stdout if x.startswith("[")), "")
        seen.append(line[line.find("]") + 1:].split()[1:2])
        if "sum up" in line:
            break
        p.kill()
    p.wait()
    assert seen[-1] == ["sum"] and seen.count(["attack"]) == 1, seen
    shop("loop", "--apply", big)
    assert (shop.root / "one.txt").read_text() == "mended\n" and (shop.root / "two.txt").is_file()


def test_a_held_project_can_still_be_moved(shop):
    shop("lane", "open", ".", "--wait", "20")
    moved = shop.root.with_name("moved")
    shop.root.rename(moved)                    # Windows refuses while anything still stands in the folder
    moved.rename(shop.root)


def test_a_second_fix_never_wipes_the_first(shop):
    run = shop.tmp / "run"
    (run / "files").mkdir(parents=True)
    (run / "files/tax.py").write_text("theirs\n")
    (run / "run.json").write_text(json.dumps({"root": str(shop.root)}))
    (run / "was.json").write_text(json.dumps({"tax.py": "the file as it was when that run began"}))
    before = (shop.root / "tax.py").read_text()
    assert "LEFT" in shop("loop", "--apply", run, code=1) and (shop.root / "tax.py").read_text() == before


def test_an_answer_that_was_paid_for_is_kept(shop):
    (shop.tmp / "in").mkdir()
    for n in ("a", "b", "c"):                     # one comes back each time, and there are two goes
        (shop.tmp / f"in/{n}.md").write_text("half of this")
    shop("send", "say it", "--packets", shop.tmp / "in", "--out", shop.tmp / "ans", code=1)
    assert (shop.tmp / "ans/a.md").is_file() and "nobody asked" in next((shop.tmp / "ans").glob("*.unread.txt")).read_text()


def test_one_bare_agent_for_a_small_job(shop):
    out = shop("send", "say what it does", "--about", shop.root, "tax.py:1", "shop.py:1")
    assert "2 of 2 answered by 2 bare agents" in out and out.count("## ") == 2


def test_send_and_doers(shop):
    shop("pack", shop.root, "*.py", "--cut", "2", "--out", shop.tmp / "cut")
    shop("send", "what is this?", "--packets", shop.tmp / "cut", "--out", shop.tmp / "said")
    assert len(list((shop.tmp / "said").glob("*.md"))) == len(list((shop.tmp / "cut").glob("*.md")))
    shop("doers", "make it", "--copies", shop.root, "2", "--out", shop.tmp / "work")
    (shop.tmp / "how").mkdir()
    (shop.tmp / "how/SKILL.md").write_text("---\nname: how\ndescription: x\n---\nslowly")
    shop("doers", "make it", "--copies", shop.root, "1", "--out", shop.tmp / "skilled", "--skill", shop.tmp / "how")
    assert (shop.tmp / "skilled/copy1/REPORT.md").is_file() and not (shop.tmp / "skilled/copy1/.claude").exists()
    assert (shop.tmp / "work/copy2/made.txt").is_file() and not (shop.root / "made.txt").exists()


def test_batch_keeps_what_is_done_when_time_runs_out(shop):
    out = shop("batch", "echo quick", "sleep 30", "3: exit 3", "--deadline", "3", code=1)
    assert "quick" in out and "2/3 FAILED, exit 124" in out and "3/3 ok" in out
    assert "beside" in shop("batch", "sleep 20 &" if os.name != "nt" else "echo x", "echo beside", "--read", "gone.py") and "tax" in shop("batch", "--read", "gone.py", "tax.py")
    assert "one" not in shop("batch", "--steps", "--from", "2", "echo one", "echo two")


def test_what_comes_back_fits_one_call(shop):
    (shop.root / "long.py").write_text("\n".join(f"tax_{i} = '{'x' * 90}'" for i in range(900)))
    shop("lane", "open", shop.root)
    for out in (shop("lane", "ask", shop.root, "tax", "the tax rate", "long"), shop("lane", "read", shop.root, "long.py", "tax.py"), shop("lane", "find", shop.root, "tax_", "x // 10"),
                shop("batch", "echo first", "--read", "long.py", "long.py", "tax.py")):
        assert len(out) < 30_000
    assert "x // 10" in out


def test_the_helper_gives_a_chat_its_five_tools(shop):
    p = subprocess.Popen([sys.executable, str(SCRIPTS["serve"])], cwd=shop.root, env={**shop.env, "FRONTIER_CAP_USD": "1"}, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8")

    def ask(method, **params):
        p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": method, "method": method, "params": params}) + "\n")
        p.stdin.flush()
        return json.loads(p.stdout.readline())["result"]

    def use(tool, **given):
        got = ask("tools/call", name=tool, arguments=given)
        return got["content"][0]["text"], got["isError"]
    try:
        assert ask("initialize", protocolVersion="2025-06-18")["serverInfo"]["name"] == "loadout"
        assert [t["name"] for t in ask("tools/list")["tools"]] == ["burst", "find", "ask", "write", "fix"]
        text = use("burst", commands=["git log --oneline", "echo hello"], read=["tax.py"])[0]
        assert "first" in text and "hello" in text and "2      return x // 10" in text
        assert "by itself" in use("burst", commands=["git push origin main"])[0]
        assert "return x // 10" in use("find", about=["how the tax is worked out"])[0] and "tax.py:2" in use("find", exact=["x // 10"])[0]
        assert "1 of 1 answered" in use("ask", questions=["where is the tax set"])[0] and "answered" in use("ask", questions=["what is the rate"], files=["*.py"])[0]
        assert "1 of 1 answered" in use("write", what="a test for it", places=["tax.py:1"])[0]
        text = use("fix", what="the tax is a fifth", check=f'"{sys.executable}" check.py')[0]
        assert "Passed" in text and "--apply" in text and "x // 10" in (shop.root / "tax.py").read_text()
        assert use("find", about=["x"], project=str(shop.tmp / "nowhere"))[1]
    finally:
        p.stdin.close()
        shop("trace", "--stop")
    assert p.wait(20) == 0


def test_the_hooks_fetch_and_never_get_in_the_way(shop):
    def hook(what, **given):
        r = subprocess.run([sys.executable, str(SCRIPTS["hook"]), what], input=json.dumps({"cwd": str(shop.root), **given}), env=shop.env, capture_output=True, text=True, encoding="utf-8")
        assert r.returncode == 0 and not r.stderr
        return json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"] if r.stdout.strip() else ""
    assert hook("message", prompt="the total and the tax_rate are wrong") == ""            # nothing is held yet, so it says nothing
    assert "first" in hook("opened") and hook("opened", cwd=str(shop.tmp)) == ""
    (shop.root / "fees.py").write_text("def late_fee(days):\n    return days * 2\n")
    shop("lane", "open", shop.root)
    assert "fees.py:1" in hook("message", prompt="late_fee charges too much on day one")
    assert hook("message", prompt="cheers that worked, talk later") == "" and hook("message", prompt="/clear late_fee late_fee") == ""
    shop("hook", "off")
    assert hook("message", prompt="late_fee charges too much on day one") == ""
    shop("hook", "on")


def test_a_fix_with_no_command_gets_one_first(shop):
    out = shop("loop", "the tax is a fifth", "--root", shop.root, "--draft-check", "--out", shop.tmp / "out")
    assert "Passed" in out and "x // 5" in (shop.tmp / "out/files/tax.py").read_text()
    again = shop("loop", "--again", shop.tmp / "out", "same", "--check", f'"{sys.executable}" check.py', "--out", shop.tmp / "two")          # what was paid for is tried on the new check
    assert "Passed" in again and "x // 5" in (shop.tmp / "two/files/tax.py").read_text()


def test_several_fixes_go_in_and_one_that_breaks_another_stays_out(shop):
    runs = []
    for name, file, text, check in (("a", "one.txt", "1", "open('one.txt')"), ("b", "check.py", "broken(", "open('check.py')"), ("c", "two.txt", "2", "open('nowhere')")):
        run = shop.tmp / name
        (run / "files").mkdir(parents=True)
        (run / "files" / file).write_text(text)
        was = {file: hashlib.sha256((shop.root / file).read_bytes()).hexdigest()} if (shop.root / file).is_file() else {}
        (run / "was.json").write_text(json.dumps(was))
        (run / "run.json").write_text(json.dumps({"root": str(shop.root), "check": f'"{sys.executable}" -c "{check}"'}))
        runs.append(run)
    (shop.root / "check.py").write_text("")             # changed since b began
    out = shop("loop", "--apply", *runs, code=1)
    assert "1 of 3 are in" in out and out.count("SET ASIDE") == 2
    assert (shop.root / "one.txt").is_file() and not (shop.root / "two.txt").exists() and (shop.root / "check.py").read_text() == ""


def test_undo_never_touches_what_a_person_did_since(shop):
    run = shop.tmp / "r"
    (run / "files").mkdir(parents=True)
    (run / "files/new.txt").write_text("made\n")
    (run / "files/tax.py").write_text("theirs\n")
    (run / "run.json").write_text(json.dumps({"root": str(shop.root)}))
    (run / "was.json").write_text(json.dumps({"tax.py": "as it was when that run began"}))
    shop("loop", "--apply", run, code=1)                       # new.txt goes in, tax.py was changed since and is left
    (shop.root / "new.txt").write_text("made\nand worked on\n")
    before = (shop.root / "tax.py").read_text()
    assert shop("loop", "--apply", run, "--undo", code=1).count("LEFT") == 2
    assert (shop.root / "tax.py").read_text() == before and "worked on" in (shop.root / "new.txt").read_text()


def test_a_fix_that_hangs_comes_out_again(shop):
    runs = []
    for name, check in (("a", "pass"), ("b", "import time; time.sleep(60)")):
        (shop.tmp / name / "files").mkdir(parents=True)
        (shop.tmp / name / "files" / f"{name}.txt").write_text("x")
        (shop.tmp / name / "was.json").write_text("{}")
        (shop.tmp / name / "run.json").write_text(json.dumps({"root": str(shop.root), "check": f'"{sys.executable}" -c "{check}"'}))
        runs.append(shop.tmp / name)
    assert "1 of 2 are in" in shop("loop", "--apply", *runs, "--timeout", "3", code=1)
    assert (shop.root / "a.txt").is_file() and not (shop.root / "b.txt").exists()


def test_doers_are_packed_checked_and_picked(shop):
    out = shop("doers", "make it", "--copies", shop.root, "2", "--about", "tax", "--check", f'"{sys.executable}" -c "open(\'made.txt\')"', "--out", shop.tmp / "w")
    assert out.count("passes") == 3 and "best: " in out and "return x // 10" in (shop.tmp / "w/packet.md").read_text()


def test_it_counts_how_often_it_is_used(shop):
    home = shop.tmp / ".claude/projects/x"
    home.mkdir(parents=True)
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    ask = lambda text: {"type": "user", "timestamp": now, "gitBranch": "main", "message": {"content": text}}  # noqa: E731
    tool = lambda name, **given: {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": name, "input": given}]}}  # noqa: E731
    rows = [ask("one"), tool("Read"), tool("Bash", command="git log"), ask("two"), tool("mcp__plugin_frontier-loadout_loadout__burst"), ask("thanks"), tool("Read")]
    (home / "a.jsonl").write_text("\n".join(json.dumps({**r, "uuid": str(i)}, separators=(",", ":")) for i, r in enumerate(rows)))
    assert "all\t2\t1\t50%\t2" in shop("db", "--use", "2")


def test_batch_in_waves(shop):
    out = shop("batch", "sleep 1; echo built > made.txt", "echo beside", "--then", "cat made.txt", "--then", "echo last")
    assert out.index("beside") < out.index("built\n\n==") < out.index("4/4 ok") and "4 passed" in out
    assert "1 not run" in shop("batch", "exit 3", "--then", "echo never", code=1)


def test_tracers_and_the_standing_crew(shop):
    try:
        assert "standing by" in shop("trace", shop.root)
        assert "answered" in shop("trace", shop.root, "where is the tax set") and "answered" in shop("trace", shop.root, "--sure", "a", "b")
    finally:
        shop("trace", shop.root, "--stop")


def test_files_and_db(shop):
    (shop.root / "twin.py").write_bytes((shop.root / "tax.py").read_bytes())
    assert "def total(x):" in shop("files", shop.root, "--page")
    assert "tax.py  =  twin.py" in shop("files", shop.root) or "twin.py  =  tax.py" in shop("files", shop.root)
    assert "warm" in shop("db", "warm lane")
    assert "1158" in shop("db", "--sql", "select count(*) from results")
