"""Runs the real scripts on a small project. Only the Claude command is a stand-in, so it costs nothing."""
import json
import os
import sqlite3
import subprocess
import sys
import time
from contextlib import closing
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = {p.stem: p for p in ROOT.glob("plugins/frontier-loadout/scripts/*.py") if p.stem != "crew"}
CLAUDE = r'''
import json, sys, time
held = 0
if "--input-format" not in sys.argv:
    sys.stdin.read()
    open("made.txt", "w").write("made")
    print(json.dumps({"type": "result", "is_error": False, "result": "Made it.", "total_cost_usd": 0.01, "usage": {}, "num_turns": 2}))
    sys.exit()
for line in sys.stdin:
    ask = json.loads(line)["message"]["content"]
    held += 1
    fixed = "x // 5" in ask or "Make one piece of a bigger job" in ask
    if ask == "/clear": text, held = "", 0
    elif "Others read the other files" in ask: text = "=== tax.py:2\nthe rate is set here" if "2      return x // 10" in ask else "a line is missing"
    elif "Plan this job so that" in ask and "Bring the whole" in ask: text = "=== FILE plan.json\n" + json.dumps({"together": "one rate", "pieces": [{"id": p, "what": "part " + p, "files": [p + ".txt"], "brief": "Write the word " + p + " in the file. " * 9} for p in ("one", "two")]}) + "\n=== NOTE\nTwo pieces."
    elif "Make one piece of a bigger job" in ask and "Bring the whole" in ask: n = "one" if "YOUR PIECE: part one" in ask else "two"; text = f"=== FILE {n}.txt\n{'mended' if 'this is what broke' in ask else n}\n=== NOTE\ndone"
    elif "Try to break it" in ask: text = "BROKEN\nit says one" if "=== one.txt\none" in ask else "HOLDS\nCOULD NOT CHECK: none"
    elif "You run this job" in ask: text = "FINISHED: the right rate\nTHREADS:\n- find where the rate is set\n- find who uses the rate"
    elif "# Your thread" in ask: text = "FIND def tax"
    elif "tax.py:1" in ask and held == 2: text = "=== tax.py:2\nthe rate is set here\n=== nowhere.py:9\nmade up"
    elif "Check these findings" in ask: text = "=== tax.py:2\nODD the rate is set here" if "made up" not in ask else "=== tax.py:1\nmade up got in"
    elif "Bring the whole finished thing" in ask:
        text = "=== EDIT tax.py\n<<<<\n    return x // 10\n====\n    return x // " + ("5" if "Judge:" in ask else "7") + "\n>>>>\n=== NOTE\nThe rate is right now."
    elif "You are the last judge" in ask: text = "BEST: 1\nPASS\nCOULD NOT CHECK: none" if fixed else "BEST: 1\nBACK\nthe rate is a fifth"
    elif "You know nothing else" in ask: text = "TRUE\nCOULD NOT CHECK: none\nit is what was asked"
    elif "half of this" in ask: text = "=== FILE 1\nanswered\n=== FILE nine\nwhat nobody asked for"
    elif "Do this for each file" in ask: text = "\n".join(f"{l}\nanswered" for l in ask.splitlines() if l.startswith("=== "))
    elif "slow but at work" in ask:
        for _ in range(6): time.sleep(0.5); print('{"type": "stream_event"}', flush=True)
        text = "answered late"
    elif "stuck for good" in ask: time.sleep(30)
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


def test_nothing_opens_a_window():
    """Run with no console, a program started without this flag opens a terminal window on the person's screen."""
    import ast
    for path in SCRIPTS.values():
        text = path.read_text(encoding="utf-8")
        for call in (n for n in ast.walk(ast.parse(text)) if isinstance(n, ast.Call)):
            name, said = ast.unparse(call.func), ast.unparse(call)
            if name in ("subprocess.run", "subprocess.Popen", "asyncio.create_subprocess_exec", "asyncio.create_subprocess_shell") and "pip" not in said:
                assert any(k.arg in (None, "creationflags") for k in call.keywords), f"{path.name}: {said[:90]}"
        assert "DETACHED_PROCESS" not in text, path.name


def test_batch(shop):
    out = shop("batch", "git log --oneline", "exit 3", "echo hello", "--read", "tax.py", code=1)
    assert "first" in out and "hello" in out and "failed: 2" in out and "2      return x // 10" in out
    assert "1 not run" in shop("batch", "--steps", "exit 3", "echo hello", code=1)
    shop("batch", "git push origin main", code=2)


def test_one_command_turns_it_all_on(shop):
    out = shop("prefetch", shop.root, "how the tax is worked out", "--run", "echo mine", "--run", "echo two", "--read", "shop.py")
    assert "3 files held" in out and "GPU    " in out and "mine" in out and "\ntwo" in out and "first" in out and "# The code" in out and "return x // 10" in out
    assert "Search uses the files included in the index." in out
    assert "bare-worker-ask" in out and "bare-worker-fix" in out
    assert "Do not read around" not in out and "One to three questions" not in out
    shop("lane", "close", shop.root)


@pytest.mark.parametrize("requested, step, detail", [
    (("--run", "exit 7"), "batch", "FAILED, exit 7"),
    (("--read", "gone.py"), "batch", "NOT READ"),
    (("tax.py:999-999",), "packet", "so there is no 999"),
    (("missing.py:1-2",), "packet", "no project file named missing.py"),
])
def test_prefetch_saves_context_and_reports_requested_failures(shop, requested, step, detail):
    saved = shop.tmp / "job.md"
    out = shop("prefetch", shop.root, *requested, "--read", "tax.py", "--out", saved, code=1)
    assert f"{step}  FAILED" in out and str(saved) in out
    packet = saved.read_text(encoding="utf-8")
    assert "3 files held" in packet and "return x // 10" in packet and detail in packet


@pytest.mark.parametrize("query", ["axqwzfneverinthisproject", "axqwzfneverinthisproject localhost:8080"])
def test_prefetch_keeps_an_indexed_miss_and_an_exact_read_distinct(shop, query):
    out = shop("prefetch", shop.root, query, "--read", "tax.py")
    assert "packet  NO MATCH" in out and "return x // 10" in out


def test_prefetch_reports_a_refused_batch_with_a_saved_packet(shop):
    saved = shop.tmp / "job.md"
    out = shop("prefetch", shop.root, "tax.py:1-2", "--run", "git push origin main",
               "--out", saved, code=2)
    assert "batch  REFUSED (exit 2)." in out
    packet = saved.read_text(encoding="utf-8")
    assert "not in a batch" in packet and "return x // 10" in packet


def test_prefetch_reports_where_to_resume_a_saved_batch(shop):
    saved = shop.tmp / "job.md"
    out = shop("prefetch", shop.root, "--run", "sleep 4; echo finished",
               "--deadline", "1", "--out", saved, code=3)
    resume = out.split("batch  STILL GOING (exit 3).\n", 1)[1].splitlines()[0]
    folder = resume.split('--more "')[1].split('"')[0]
    assert resume in saved.read_text(encoding="utf-8") and Path(folder).is_dir()
    assert "finished" in shop("batch", "--more", folder)


def prefetch_with_stubbed_pack(monkeypatch, tmp_path, write):
    import argparse
    import threading

    monkeypatch.syspath_prepend(str(SCRIPTS["prefetch"].parent))
    import prefetch

    args = threading.local()
    parse = argparse.ArgumentParser.parse_intermixed_args
    monkeypatch.setattr(argparse.ArgumentParser, "parse_intermixed_args",
                        lambda parser: parse(parser, args.value))
    monkeypatch.setattr(prefetch.lane, "home", lambda root: tmp_path)
    monkeypatch.setattr(prefetch.lane, "card", lambda: [])

    def run(command, **_):
        script = Path(command[2]).stem
        if script == "lane":
            return subprocess.CompletedProcess(command, 0, stdout='{"files": 2}', stderr="")
        if script == "pack":
            spot = Path(command[command.index("--out") + 1])
            write(command[4], spot)
        return subprocess.CompletedProcess(command, 0, stdout="", stderr="")

    monkeypatch.setattr(prefetch.subprocess, "run", run)

    def prefetch_call(*values):
        args.value = [str(tmp_path), *map(str, values)]
        return prefetch.main()

    return prefetch_call


def test_prefetch_keeps_its_packet_when_another_request_writes(monkeypatch, tmp_path):
    import threading
    from concurrent.futures import ThreadPoolExecutor

    first_written, second_written = threading.Event(), threading.Event()

    def write(place, spot):
        if place == "first.py:1-1":
            spot.write_text("FIRST_MARKER\n", encoding="utf-8")
            first_written.set()
            assert second_written.wait(5)
        else:
            assert first_written.wait(5)
            spot.write_text("SECOND_MARKER\n", encoding="utf-8")
            second_written.set()

    run = prefetch_with_stubbed_pack(monkeypatch, tmp_path, write)
    first, second = tmp_path / "first.md", tmp_path / "second.md"
    with ThreadPoolExecutor(2) as pool:
        one = pool.submit(run, "first.py:1-1", "--out", first)
        two = pool.submit(run, "second.py:1-1", "--out", second)
        assert one.result() == two.result() == 0
    assert "FIRST_MARKER" in first.read_text(encoding="utf-8")
    assert "SECOND_MARKER" in second.read_text(encoding="utf-8")
    assert sorted(p.name for p in tmp_path.iterdir()) == ["first.md", "second.md"]


def test_prefetch_keeps_a_returned_packet_path_after_a_later_request(monkeypatch, tmp_path, capsys):
    long_packet = "FIRST_MARKER\n" * 3000

    def write(place, spot):
        spot.write_text(long_packet if place == "first.py:1-1" else "SECOND_MARKER\n",
                        encoding="utf-8")

    run = prefetch_with_stubbed_pack(monkeypatch, tmp_path, write)
    assert run("first.py:1-1") == 0
    marker = next(line for line in capsys.readouterr().out.splitlines() if line.startswith("(there is more: "))
    saved = Path(marker.removeprefix("(there is more: ").removesuffix(")"))
    assert saved.read_text(encoding="utf-8") == long_packet
    assert run("second.py:1-1") == 0
    assert saved.read_text(encoding="utf-8") == long_packet
    assert list(tmp_path.iterdir()) == [saved]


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


def test_named_coverage_and_large_file_handoff(shop):
    marker = b"required_large_file_marker\n"
    large = shop.root / "large.txt"
    limit = 1_000_000
    large.write_bytes(marker + b"a" * (limit - len(marker)) + b"\n")
    (shop.root / "binary.bin").write_bytes(b"\0data")

    label = "Files above the size limit in the last index scan:"
    assert f"{label} 1." in shop("prefetch", shop.root)
    assert json.loads(shop("lane", "coverage", shop.root, "tax.py", "large.txt", "binary.bin", "missing.txt")) == [
        {"path": "tax.py", "state": "indexed"},
        {"path": "large.txt", "state": "excluded-by-size", "bytes": limit + 1, "limit_bytes": limit},
        {"path": "binary.bin", "state": "no-searchable-text"},
        {"path": "missing.txt", "state": "not-listed"},
    ]
    assert json.loads(shop("lane", "coverage", shop.root, "./tax.py")) == [
        {"path": "./tax.py", "state": "indexed"},
    ]
    assert "nowhere" in shop("lane", "find", shop.root, "required_large_file_marker")
    assert marker.decode().strip() in shop("lane", "read", shop.root, "large.txt:1-1")
    packet = shop.tmp / "large-packet.md"
    shop("pack", shop.root, "large.txt:1-1", "--out", packet)
    assert "## large.txt:1-1\n1  required_large_file_marker" in packet.read_text(encoding="utf-8")

    large.write_bytes(marker)
    assert f"{label} 1." in shop("prefetch", shop.root)
    assert json.loads(shop("lane", "coverage", shop.root, "large.txt")) == [
        {"path": "large.txt", "state": "indexed"},
    ]
    assert json.loads(shop("lane", "status", shop.root))["skipped_large"] == 0
    assert f"{label} 0." in shop("prefetch", shop.root)
    assert "large.txt:1" in shop("lane", "find", shop.root, "required_large_file_marker")


def test_exact_find_refreshes_during_a_slow_scan_cooldown(monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPTS["lane"].parent))
    from lane import Held

    held = object.__new__(Held)
    held.busy = False
    held.checked, held.gap = time.time(), 5
    with closing(sqlite3.connect(":memory:")) as held.db:
        held.db.execute("create table chunks (path, first, text)")

        def refresh():
            held.db.execute("insert into chunks values ('fresh.txt', 1, 'new line')")

        held.refresh = refresh
        assert held.find("new line") == [("fresh.txt", 1, "new line")]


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


def test_repair_preserves_a_live_edit_during_its_successful_check(shop):
    from hashlib import sha256

    source = shop.root / "tax.py"
    original = source.read_bytes()
    live_edit = original + b"# saved while the candidate is being checked\n"
    shop.env["LIVE_TAX"] = str(source)
    (shop.root / "verify.py").write_text(
        "import os\nfrom pathlib import Path\n"
        "assert 'x // 5' in Path('tax.py').read_text()\n"
        f"Path(os.environ['LIVE_TAX']).write_bytes({live_edit!r})\n",
        encoding="utf-8",
    )
    run = shop.tmp / "out"
    out = shop("loop", "the tax is a fifth", "--root", shop.root, "--check",
               f'"{sys.executable}" verify.py', "--shape", "2,1,1,1", "--out", run)
    assert "Passed" in out
    assert "LEFT" in shop("loop", "--apply", run, code=1)
    assert source.read_bytes() == live_edit
    assert json.loads((run / "was.json").read_text(encoding="utf-8"))["tax.py"] == sha256(original).hexdigest()


def test_the_builder_goes_all_ten_steps(shop):
    out = shop("build", "two small files", "--check", f'"{sys.executable}" -c "assert open(\'one.txt\').read() == \'mended\' + chr(10) and open(\'two.txt\').read()"', "--out", shop.tmp / "big")
    for step in ("read", "plan", "doubt", "build", "attack", "patch", "verify", "wire in", "hand over", "sum up"):
        assert f" {step} " in out, out
    assert "1 of 2 broke: one" in out and "your command passes" in out and "Nothing that anyone found" in (shop.tmp / "big/JOB.md").read_text(encoding="utf-8")
    assert "sum up" in shop("build", "--go-on", shop.tmp / "big")           # what is done stays done


def test_the_builder_killed_after_every_step_still_finishes(shop):
    big, seen = shop.tmp / "big", []
    live = shop.root / "one.txt"
    live.write_bytes(b"original\n")
    interrupted_swap = False
    first = ["two small files", "--root", shop.root, "--check", f'"{sys.executable}" -c "open(\'one.txt\'); open(\'two.txt\'); open(\'tax.py\')"', "--out", big]
    for _ in range(13):
        p = subprocess.Popen([sys.executable, str(SCRIPTS["build"]), *map(str, ["--go-on", big] if (big / "state.json").is_file() else first)], cwd=shop.root, env=shop.env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, text=True, encoding="utf-8")
        line = next((x for x in p.stdout if x.startswith("[")), "")
        seen.append(line[line.find("]") + 1:].split()[1:2])
        if len(seen) == 1:
            live.write_bytes(b"edited after the build started\n")
        if "sum up" in line:
            break
        p.kill()
        p.wait()
        if seen[-1] == ["patch"] and not interrupted_swap:
            # Restore the on-disk state between the two piece renames.
            old = big / "pieces/one"
            assert old.with_suffix(".first").is_dir()
            old.rename(old.with_suffix(".new"))
            state = big / "state.json"
            saved = json.loads(state.read_text(encoding="utf-8"))
            saved.pop("patched")
            state.write_text(json.dumps(saved), encoding="utf-8")
            interrupted_swap = True
    p.wait()
    assert interrupted_swap and seen[-1] == ["sum"], seen
    assert seen.count(["attack"]) == seen.count(["hand"]) == 1, seen
    assert (big / "files/one.txt").read_text(encoding="utf-8") == "mended\n"
    assert "LEFT" in shop("loop", "--apply", big, code=1)
    assert live.read_bytes() == b"edited after the build started\n"
    assert (shop.root / "two.txt").is_file()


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


def test_slow_is_not_stuck(shop):
    (shop.root / "p").mkdir()
    (shop.root / "p" / "a.md").write_text("one")
    out = shop("send", "slow but at work", "--packets", "p", "--out", "o", "--timeout", "2")         # three seconds of work, never quiet for more than half
    assert "1 of 1 answered" in out and "late" in (shop.root / "o" / "a.md").read_text()
    out = shop("send", "stuck for good", "--packets", "p", "--out", "o2", "--timeout", "1", code=1)
    assert "0 of 1" in out and "2 went quiet for 1 s" in out and "not in the total" in out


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


def test_a_job_ends_when_it_ends_and_never_by_the_clock(shop):
    release = shop.root / "release"
    (shop.root / "slow.py").write_text(
        "import time\nfrom pathlib import Path\nprint('begun', flush=True)\n"
        "while not Path('release').exists(): time.sleep(0.02)\nprint('suite passed')\n",
        encoding="utf-8",
    )
    shell = "cmd" if os.name == "nt" else "sh"
    try:
        out = shop("batch", "echo quick", f'"{sys.executable}" slow.py', "3: exit 3", "echo after",
                   "--shell", shell, "--at-once", "2", "--deadline", "0.25", code=3)
        at = out.split('--more "')[1].split('"')[0]
        until = time.monotonic() + 10
        while ("4/4 ok" not in out or "begun" not in out) and time.monotonic() < until:
            out += shop("batch", "--more", at, "--deadline", "0.25", code=3)
        assert "quick" in out and "3/4 ok" in out and "4/4 ok" in out
        assert "2 STILL GOING" in out and "begun" in out and "FAILED" not in out
    finally:
        release.touch()
    rest = shop("batch", "--more", at)
    assert "2/4 ok" in rest and "suite passed" in rest and "4 passed" in rest and "quick" not in rest and not Path(at).exists()
    assert "1/1 FAILED, exit 124" in shop("batch", "sleep 30", "--timeout", "1", code=1)      # only when it was asked for
    at = shop("batch", "--steps", "sleep 30", "echo never", "--deadline", "1", code=3).split('--more "')[1].split('"')[0]
    out = shop("batch", "--stop", at, code=1)
    assert "stopped, as asked" in out and "never" not in out and not Path(at).exists()


def test_a_call_that_is_cut_off_takes_its_jobs_with_it(shop):
    p = subprocess.Popen([sys.executable, str(SCRIPTS["batch"]), "sleep 3; echo late > late.txt"], cwd=shop.root, env=shop.env, stdout=subprocess.DEVNULL)
    time.sleep(1.2)
    p.kill()
    p.wait()
    time.sleep(3)
    assert not (shop.root / "late.txt").exists()


def test_batch_keeps_to_its_list(shop):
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
    assert "first" in hook("opened") and hook("opened", cwd=str(shop.tmp)) == ""
    (shop.root / "fees.py").write_text("def late_fee(days):\n    return days * 2\n")
    shop("lane", "open", shop.root)
    assert "fees.py:1" in hook("message", prompt="late_fee charges too much on day one")
    shop("lane", "close", shop.root)                                # as after a quiet spell
    assert "fees.py:1" in hook("message", prompt="late_fee charges too much on day one")       # it is back, in time for this message
    assert hook("message", prompt="cheers that worked, talk later") == "" and hook("message", prompt="/clear late_fee late_fee") == ""
    shop("hook", "off")
    assert hook("message", prompt="late_fee charges too much on day one") == ""
    shop("hook", "on")


@pytest.fixture
def pushing(shop):
    """A project with its own remote, and the hook run the way Claude Code runs it: (exit code, what the chat hears)."""
    def sh(c, at=shop.root):
        return subprocess.run(c, shell=True, cwd=at, check=True, capture_output=True, text=True).stdout.strip()
    sh(f'git init -q --bare "{shop.tmp / "hub.git"}"')
    sh(f'git remote add origin "{shop.tmp / "hub.git"}"')
    (shop.root / "tests").mkdir()

    def push(rate, said="git push origin HEAD", **given):
        (shop.root / "tests" / "__init__.py").write_text("")
        (shop.root / "tests" / "test_tax.py").write_text(f"import unittest\nfrom tax import tax\n\n\nclass T(unittest.TestCase):\n    def test_tax(self):\n        self.assertEqual(tax(100), {rate})\n")
        sh("git add -A && git -c user.name=a -c user.email=a@a commit -qm change --allow-empty && git push -q origin HEAD")
        (shop.root / "tax.py").write_text("the chat is half way through a change")           # what was pushed is tested, not this
        r = subprocess.run([sys.executable, str(SCRIPTS["pushed"])], input=json.dumps({"cwd": str(shop.root), "tool_input": {"command": said}, **given}), env=shop.env, capture_output=True, text=True, encoding="utf-8")
        sh("git checkout -q -- tax.py")
        return r.returncode, r.stderr
    push.sh = sh
    return push


def test_after_a_push_the_chat_hears_only_of_a_failure(shop, pushing):
    assert pushing(10) == (0, "")
    code, heard = pushing(11, "git add -A && git commit -m 'tax' && git push origin HEAD 2>&1 | tail -3")
    assert code == 2 and "They FAIL" in heard and "test_tax" in heard and "Tell the person" in heard
    assert pushing(12, f'cd "{shop.root}" && git push', cwd=str(shop.tmp))[0] == 2 and pushing(13, f'git -C "{shop.root}" push -u origin x', cwd=str(shop.tmp))[0] == 2
    for said in ("git status", "git push --dry-run", "git stash push", "echo 'then git push it'", "git commit -m 'ready to git push'", "git push origin --delete old", "git commit -F - <<'EOF'\nnow\ngit push works\nEOF"):
        assert pushing(14, said) == (0, ""), said
    (shop.root / "extra.txt").write_text("x")
    pushing.sh("git add -A && git -c user.name=a -c user.email=a@a commit -qm unsent")
    r = subprocess.run([sys.executable, str(SCRIPTS["pushed"])], input=json.dumps({"cwd": str(shop.root), "tool_input": {"command": "git push"}}), env=shop.env, capture_output=True, text=True)
    assert r.returncode == 0                                                                # the push did not go through
    shop("hook", "off")
    assert pushing(15) == (0, "")
    shop("hook", "on")


def test_a_push_is_seen_however_a_chat_types_it(shop, monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPTS["pushed"].parent))
    import pushed
    by = "Co-Authored-By: Somebody <a@b.c>"
    first = f'cd "{shop.root.as_posix()}" && sed -i \'3s/a/b/\' README.md && git diff -U0 && '
    for push in (f'git commit -qm "Fix typo" -m "{by}" && git push origin main', f'git commit -qam "Fix: a\n\n{by}" && git push', f'git commit -qam "$(cat <<\'EOF\'\nFix\n\n{by}\nEOF\n)" && git push 2>&1 | tail -3',
                 f"git commit -qa -F - <<'EOF' && git push\nFix\n\n{by}\nEOF", "git commit -qa -F - <<'MSG'\nFix it\nMSG\ngit push -q", 'git commit -qam "Fix the README\'s typo" && git push',
                 'git -c user.name="Me" commit -qam x && git -c core.x=1 push', 'git commit -qam x &&\n  git push origin HEAD:main', 'git commit -qam "Say \\"gauge\\"" && git push && git log -n 2'):
        assert pushed.where({"cwd": str(shop.tmp), "tool_input": {"command": first + push}}) == shop.root, push
    for no in ('git commit -qam "then git push it"', "git commit -qam 'x && git push'", "git commit -qa -F - <<'EOF'\nnow\ngit push works\nEOF", "git push --dry-run"):
        assert pushed.where({"cwd": str(shop.tmp), "tool_input": {"command": first + no}}) is None, no


def test_after_a_push_the_project_says_what_its_tests_are(shop, pushing):
    assert "unittest" in shop("pushed", shop.root) or "pytest" in shop("pushed", shop.root)
    (shop.root / ".gitignore").write_text("node_modules\n")
    (shop.root / "node_modules" / "kit").mkdir(parents=True)
    (shop.root / "node_modules" / "kit" / "it.txt").write_text("installed")
    look = f'"{sys.executable}" -c "import pathlib, sys; sys.exit(pathlib.Path(\'node_modules/kit/it.txt\').read_text() != \'installed\')"'
    shop("pushed", shop.root, "--use", look)
    assert pushing(11) == (0, "")                                                           # what is installed is lent to the copy
    shop("pushed", shop.root, "--use", f'"{sys.executable}" -c "raise SystemExit(3)"')
    assert pushing(10)[0] == 2
    shop("pushed", shop.root, "--use", f'"{sys.executable}" -c "import nowhere_to_be_found"')
    assert pushing(10) == (0, "")                                                           # it could not run here, which is no failure
    shop("pushed", shop.root, "--use", "")
    assert pushing(11) == (0, "")
    assert (shop.root / "node_modules" / "kit" / "it.txt").read_text() == "installed"         # and the real one is still here


def test_after_a_push_githubs_own_checks_are_watched(shop, pushing):
    (shop.root / ".github" / "workflows").mkdir(parents=True)
    (shop.root / ".github" / "workflows" / "check.yml").write_text("name: check\n")
    hub, asked = shop.tmp / "bin" / "hub.py", shop.tmp / "asked"
    gh = shop.tmp / "bin" / ("gh.cmd" if os.name == "nt" else "gh")
    gh.write_text(f'@echo off\n"{sys.executable}" "{hub}" %*\n' if os.name == "nt" else f'#!/bin/sh\nexec "{sys.executable}" "{hub}" "$@"\n')
    gh.chmod(0o755)
    shop.env["FRONTIER_WATCH"] = "0.1"
    for end, code in (("success", 0), ("failure", 2)):
        hub.write_text(f"""import json, pathlib
p = pathlib.Path({str(asked)!r}); n = len(p.read_text()) if p.exists() else 0; p.write_text("x" * (n + 1))
row = lambda name, end: dict(name=name, status="completed" if end else "in_progress", conclusion=end, html_url="https://github.com/me/shop/runs/1")
print(json.dumps(dict(check_runs=[] if n < 2 else [row("tests", None)] if n < 4 else [row("tests", {end!r})])))
""")
        asked.unlink(missing_ok=True)
        pushing.sh(f'git remote set-url origin https://github.com/me/shop.git && git config url."{(shop.tmp / "hub.git").as_uri()}".insteadOf https://github.com/me/shop.git')
        got = pushing(11)                                                                   # the tests here would fail. GitHub's word counts
        assert got[0] == code and ("GitHub's checks" in got[1]) == bool(code) and len(asked.read_text()) > 4


def test_a_huge_project_is_answered_first_and_looked_over_after(shop, monkeypatch):
    monkeypatch.setenv("HOME", str(shop.tmp))
    monkeypatch.setenv("USERPROFILE", str(shop.tmp))
    monkeypatch.syspath_prepend(str(SCRIPTS["lane"].parent))
    import lane
    (shop.root / "fees.py").write_text("def late_fee(days):\n    return days * 2\n")
    held, looks = lane.Held(shop.root, None), []
    monkeypatch.setattr(held, "refresh", lambda: looks.append(1))
    held.gap, held.checked = 3, 0                                   # too big to look over each time, and last seen long ago
    (shop.root / "fees.py").write_text("def late_fee(days):\n    return days * 3 + 0\n")
    found = held.near("late_fee charges too much on day one")
    assert looks == [] and held.late and "days * 3" in found[0][2] and found[0][1] == 1        # from memory, and still true
    (shop.root / "fees.py").unlink()
    assert held.near("late_fee charges too much on day one") == []
    held.gap = 0
    held.near("late_fee charges too much on day one")
    assert looks == [1] and not held.late                           # a small one is looked over first, as before


def test_a_holder_that_is_only_slow_is_left_alone(shop, monkeypatch):
    import socket
    monkeypatch.setenv("HOME", str(shop.tmp))
    monkeypatch.setenv("USERPROFILE", str(shop.tmp))
    monkeypatch.syspath_prepend(str(SCRIPTS["lane"].parent))
    import hook
    import lane
    started, ask = [], {"cwd": str(shop.root), "prompt": "the total and the tax_rate are wrong"}
    monkeypatch.setattr(hook, "hold", started.append)
    with socket.create_server(("127.0.0.1", 0)) as quiet:           # somebody is there, and does not answer
        lane.home(shop.root).mkdir(parents=True)
        (lane.home(shop.root) / "live.json").write_text(json.dumps({"port": quiet.getsockname()[1], "key": "k", "pid": 1}))
        assert hook.message(ask) == "" and started == []
    (lane.home(shop.root) / "live.json").unlink()
    assert hook.message(ask) == "" and len(started) == 1            # nobody is there


def test_words_answer_while_the_model_is_still_loading(shop, monkeypatch):
    monkeypatch.setenv("HOME", str(shop.tmp))
    monkeypatch.setenv("USERPROFILE", str(shop.tmp))
    monkeypatch.syspath_prepend(str(SCRIPTS["lane"].parent))
    import lane
    up, early = [], []

    class Slow:
        def __init__(self, folder):                                 # here the model has not loaded yet
            early.extend(up and up[0].ask("tax_rate", 3))
            raise RuntimeError("left out")
    monkeypatch.setattr(lane, "Model", Slow)
    held = lane.Held(shop.root, shop.tmp, ready=up.append)
    assert early and not held.busy and "left out" in held.why


def test_a_busy_card_is_looked_at_again(monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPTS["lane"].parent))
    import lane

    class Kit:
        def get_available_providers(self):
            return ["DmlExecutionProvider", "CPUExecutionProvider"]

        def InferenceSession(self, file, providers):
            name = providers[0] if isinstance(providers[0], str) else providers[0][0]
            return type("Session", (), {"get_providers": lambda s: [name]})()
    m, at_work = lane.Model.__new__(lane.Model), [True]
    monkeypatch.setattr(lane, "busy", lambda: at_work[0])
    m.ort, m.file, m.embed = Kit(), "model.onnx", lambda texts: time.sleep(0.03 if m.run.get_providers()[0].startswith("CPU") else 0)
    m.pick()
    assert m.device == "cpu" and m.passed
    at_work[0] = False
    m.again()
    assert m.device == "cpu"                                        # not every time it is asked
    m.passed -= 61
    m.again()
    assert m.device.startswith("dml") and not m.passed


def test_a_tool_call_comes_home_before_the_chat_walks_off():
    """Claude Code puts a call in the background at 120 seconds, and some chats end a tool call at 60 unless the plugin says otherwise."""
    at = ROOT / "plugins/frontier-loadout"
    wait = int((at / "scripts/serve.py").read_text(encoding="utf-8").split("\nWAIT = ")[1].split()[0])
    assert wait < 120 and json.loads((at / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))["mcpServers"]["loadout"]["timeout"] > 1000 * wait


def test_a_project_comes_in_waves_and_a_late_file_goes_on_from_where_it_was(shop):
    import threading
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    git = lambda *x, at=shop.root: subprocess.run(["git", "-C", str(at), *x], capture_output=True, text=True, check=True).stdout  # noqa: E731
    data, second = bytes(range(256)) * 1200, bytes(range(255, -1, -1)) * 400
    asked = []
    release, stall_finished = threading.Event(), threading.Event()
    (shop.root / "big.bin").write_bytes(data)
    (shop.root / "second.bin").write_bytes(second)
    clock = shop.tmp / ".frontier/line.json"
    clock.parent.mkdir(exist_ok=True)
    clock.write_text(json.dumps({len(data).bit_length(): [[len(data), 1.0]] * 4}), encoding="utf-8")
    git("add", "-A")
    git("-c", "user.name=a", "-c", "user.email=a@a", "commit", "-qm", "big")
    git("config", "uploadpack.allowFilter", "true")
    rows = [dict(mode=m, type=t, sha=h, size=int(n), path=p) for line in git("ls-tree", "-r", "-l", "HEAD").splitlines() for (m, t, h, n), p in [(line.split("\t")[0].split(), line.split("\t")[1])]]

    class Raw(BaseHTTPRequestHandler):
        def do_GET(self):
            r = self.headers.get("Range")
            name = self.path.rsplit("/", 1)[-1]
            asked.append((name, r))
            at, _, last = r[6:].partition("-") if r else ("0", "", "")
            part = (data if name == "big.bin" else second)[int(at):int(last) + 1 if last else None]
            self.send_response(206 if r else 200)
            self.send_header("Content-Length", str(len(part)))
            self.end_headers()
            if r or name == "second.bin":
                return self.wfile.write(part)
            self.wfile.write(part[:5000])
            self.wfile.flush()
            release.wait(12)
            stall_finished.set()

        def log_message(self, *_):
            pass
    server = ThreadingHTTPServer(("127.0.0.1", 0), Raw)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    hub = shop.tmp / "bin" / "hub.py"
    hub.write_text(f"print({json.dumps(json.dumps(dict(tree=rows)))})\n")
    gh = shop.tmp / "bin" / ("gh.cmd" if os.name == "nt" else "gh")
    gh.write_text(f'@echo off\n"{sys.executable}" "{hub}" %*\n' if os.name == "nt" else f'#!/bin/sh\nexec "{sys.executable}" "{hub}" "$@"\n')
    gh.chmod(0o755)
    shop.env.update(GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0=f"url.{shop.root.as_uri()}.insteadOf", GIT_CONFIG_VALUE_0="https://github.com/me/shop.git",
                    FRONTIER_RAW=f"http://127.0.0.1:{server.server_port}", NO_PROXY="127.0.0.1", no_proxy="127.0.0.1")
    try:
        out = shop("wave", "me/shop", "--to", shop.tmp / "copy", "--at-once", "1")
        assert not stall_finished.is_set(), "the stalled response held the only slot until the server closed it"
    finally:
        release.set()
    assert out.index("small files are here") < out.index("2 of 2 big ones are here. 1 ran late") < out.index(f"{len(rows)} of {len(rows)} files are here")
    assert asked == [("second.bin", "bytes=0-0"), ("big.bin", None),
                     ("second.bin", None), ("big.bin", "bytes=5000-")]
    assert (shop.tmp / "copy" / "big.bin").read_bytes() == data
    assert (shop.tmp / "copy" / "second.bin").read_bytes() == second
    assert not git("status", "--porcelain", at=shop.tmp / "copy")

    resumed = shop.tmp / "resumed"
    git("clone", "-q", "--no-checkout", str(shop.root), str(resumed))
    git("read-tree", "HEAD", at=resumed)
    (resumed / ".git/wave").touch()
    git("checkout-index", "--", "shop.py", "check.py", at=resumed)
    original_check = (resumed / "check.py").read_bytes()
    local_edit = b"# keep this local edit\n"
    (resumed / "shop.py").write_bytes(local_edit)
    (resumed / "big.bin.part").write_bytes(data[:5000])
    out = shop("wave", "me/shop", "--to", resumed, "--at-once", "1", code=1)
    assert "small files are here" in out and "NOT RIGHT shop.py" in out
    assert (resumed / "shop.py").read_bytes() == local_edit
    assert (resumed / "check.py").read_bytes() == original_check
    assert (resumed / "tax.py").read_text(encoding="utf-8") == (shop.root / "tax.py").read_text(encoding="utf-8")
    assert (resumed / "big.bin").read_bytes() == data
    assert asked[-3:] == [("second.bin", "bytes=0-0"), ("big.bin", "bytes=5000-"), ("second.bin", None)]

    complete = shop.tmp / "copy"
    big_edit = b"keep this edit to a completed big file\n"
    (complete / "big.bin").write_bytes(big_edit)
    before = asked[:]
    out = shop("wave", "me/shop", "--to", complete, code=1)
    assert "NOT RIGHT big.bin" in out and (complete / "big.bin").read_bytes() == big_edit
    assert asked == before
    local_blob = git("hash-object", "--no-filters", "big.bin", at=complete).strip()
    assert subprocess.run(["git", "-C", str(complete), "cat-file", "-e", local_blob], capture_output=True).returncode != 0

    (shop.tmp / "mine").mkdir()
    (shop.tmp / "mine" / "work.txt").write_text("x")
    shop("wave", "me/shop", "--to", shop.tmp / "mine", code=1)
    assert (shop.tmp / "mine" / "work.txt").read_text() == "x"

    unavailable = {**next(x for x in rows if x["size"] < 64 * 1024), "path": "missing.txt"}
    hub.write_text(f"print({json.dumps(json.dumps(dict(tree=[*rows, unavailable])))})\n")
    out = shop("wave", "me/shop", "--to", shop.tmp / "incomplete", code=1)
    assert "could not check out the small files" in out
    assert "small files are here" not in out


def test_a_batch_still_going_is_not_an_error(shop, monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPTS["serve"].parent))
    import serve
    for code, error in ((0, 0), (1, 1), (2, 2), (3, 0)):            # 3: some jobs carry on after the call has come home
        monkeypatch.setattr(serve, "run", lambda *_, code=code: (code, "what it said"))
        assert serve.work(1, "burst", {"commands": ["echo x"], "project": str(shop.root)}) == (error, "what it said")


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
    assert "tax.py  =  twin.py" in shop("files", shop.root) or "twin.py  =  tax.py" in shop("files", shop.root)
    assert "warm" in shop("db", "warm lane")
    assert shop("db", "--sql", "select count(*) from results where study <> 'front-door-local'").splitlines()[-1] == "1158"
    assert shop("db", "--sql", "select count(*) from results where study = 'front-door-local'").splitlines()[-1] == "3"
