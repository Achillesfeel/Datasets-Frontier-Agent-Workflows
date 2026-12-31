"""Tests for stage.py. Offline: every staged command is this Python running a one-line program."""
import ast
import inspect
import json
import os
import shutil
import subprocess
import sys
import textwrap
import time
from pathlib import Path

import pytest

import packet
import prefetch
import stage


script = Path(__file__).resolve().parents[1] / "skills/datasets-frontier-prefetch/scripts/stage.py"


def py(code, *args):
    return [sys.executable, "-c", code, *args]


def run(tmp_path, items, *flags, out="PACKET.md", capsys=None):
    """Run main on a command file. Returns (exit code, rows, stderr, packet text or None)."""
    commands = tmp_path / "commands.json"
    commands.write_text(json.dumps(items), encoding="utf-8")
    work = tmp_path / "work"
    work.mkdir(exist_ok=True)
    packet = tmp_path / out
    try:
        code = stage.main(["--commands", str(commands), "--out", str(packet), "--cwd", str(work), *flags])
    except SystemExit as exc:
        code = exc.code
    captured = capsys.readouterr()
    text = captured.out.strip()
    if "--jsonl" in flags:
        rows = [json.loads(line) for line in text.splitlines()]
    else:
        rows = json.loads(text) if text else None
    return code, rows, captured.err, packet.read_text(encoding="utf-8") if packet.exists() else None


def test_commands_run_without_a_shell_and_the_packet_keeps_input_order(tmp_path, capsys):
    items = [{"name": "slow one", "argv": py("import time; time.sleep(0.4); print('first $HOME *')")},
             {"name": "quick one", "argv": py("print('second'); print('line two')")}]
    code, rows, err, packet = run(tmp_path, items, "--jobs", "2", capsys=capsys)
    assert code == 0
    assert [row["name"] for row in rows] == ["slow one", "quick one"]
    assert all(row["ok"] and row["exit"] == 0 and row["clipped"] is False for row in rows)
    assert set(rows[0]) == {"name", "ok", "exit", "seconds", "bytes", "clipped"}
    assert rows[0]["seconds"] >= 0.4 and rows[1]["bytes"] == len("second\nline two\n".replace("\n", os.linesep))
    assert packet.splitlines()[0] == stage.MARKER
    assert packet.index("slow one") < packet.index("quick one")
    assert "    1  first $HOME *" in packet, "no shell: the text is passed as written"
    assert "    1  second\n    2  line two" in packet
    assert json.dumps(items[1]["argv"]) in packet, "the exact command is in the packet"
    assert "2 commands" in err and "0 failed" in err


def test_a_shell_item_is_refused_unless_allowed(tmp_path, capsys):
    mark = tmp_path / "ran.txt"
    items = [{"name": "plain", "argv": py("open(__import__('sys').argv[1], 'w').close()", str(mark))},
             {"name": "piped", "shell": "echo one | sort"}]
    code, rows, err, packet = run(tmp_path, items, capsys=capsys)
    assert code == 2 and rows is None and packet is None
    assert "piped" in err and "--allow-shell" in err
    assert not mark.exists(), "nothing runs when one item is refused"


def test_a_shell_item_runs_through_the_shell_when_allowed(tmp_path, capsys):
    code, rows, err, packet = run(tmp_path, [{"name": "piped", "shell": "echo staged && echo again"}],
                                  "--allow-shell", capsys=capsys)
    assert code == 0 and rows[0]["ok"]
    assert "    1  staged" in packet and "    2  again" in packet
    assert "echo staged && echo again" in packet


def test_a_failed_command_gives_exit_1_and_its_stderr_is_kept(tmp_path, capsys):
    items = [{"name": "fine", "argv": py("print('ok')")},
             {"name": "broken", "argv": py("import sys; print('why it failed', file=sys.stderr); sys.exit(3)")}]
    code, rows, err, packet = run(tmp_path, items, capsys=capsys)
    assert code == 1
    assert [(row["ok"], row["exit"]) for row in rows] == [(True, 0), (False, 3)]
    assert "    1  why it failed" in packet and "Exit code: 3" in packet
    assert "1 failed" in err


def test_a_command_that_runs_too_long_is_stopped_with_exit_124(tmp_path, capsys):
    mark = tmp_path / "late.txt"
    late = "import sys, time; print('started', flush=True); time.sleep(8); open(sys.argv[1], 'w').close()"
    started = time.monotonic()
    code, rows, err, packet = run(tmp_path, [{"name": "sleeper", "argv": py(late, str(mark))}],
                                  "--per-command-timeout", "1", capsys=capsys)
    assert time.monotonic() - started < 6
    assert code == 1 and rows[0]["exit"] == 124 and rows[0]["ok"] is False
    assert "timed out" in rows[0]["error"]
    assert "Exit code: 124" in packet and "    1  started" in packet, "what it printed before the stop is kept"
    time.sleep(0.2)
    assert not mark.exists(), "the command was killed, not left running"


def test_the_batch_stops_at_the_deadline_and_unfinished_items_are_124(tmp_path, capsys):
    mark = tmp_path / "second.txt"
    items = [{"name": "long", "argv": py("import time; time.sleep(8)")},
             {"name": "never started", "argv": py("open(__import__('sys').argv[1], 'w').close()", str(mark))}]
    started = time.monotonic()
    code, rows, err, packet = run(tmp_path, items, "--jobs", "1", "--deadline", "1", capsys=capsys)
    assert time.monotonic() - started < 6
    assert code == 1 and [row["exit"] for row in rows] == [124, 124]
    assert all(row["error"] == stage.DEADLINE_ERROR for row in rows)
    assert not mark.exists()
    assert packet.count("Exit code: 124") == 2


def test_output_over_the_limit_for_one_command_is_clipped_and_said_so(tmp_path, capsys):
    items = [{"name": "wordy", "argv": py("for i in range(2000): print('line', i)")},
             {"name": "short", "argv": py("print('small')")}]
    code, rows, err, packet = run(tmp_path, items, "--max-bytes-each", "500", capsys=capsys)
    assert code == 0, "a clipped command still succeeded"
    assert [row["clipped"] for row in rows] == [True, False]
    assert rows[0]["bytes"] > 15000, "bytes is what the command wrote, not what was kept"
    assert "    1  line 0" in packet and "line 1999" not in packet
    assert "Output clipped: yes" in packet and "Output clipped: no" in packet
    assert len(packet.encode("utf-8")) < 3000


def test_the_whole_packet_stays_under_max_bytes(tmp_path, capsys):
    items = [{"name": f"wordy {i}", "argv": py("for i in range(3000): print('line', i)")} for i in range(4)]
    code, rows, err, packet = run(tmp_path, items, "--max-bytes", "10000", capsys=capsys)
    assert code == 0
    assert len(packet.encode("utf-8")) <= 10000
    assert all(row["clipped"] for row in rows)
    assert all(f"wordy {i}" in packet and "    1  line 0" in packet for i in range(4)), "every command keeps a share"


def test_invalid_utf8_and_control_characters_are_replaced(tmp_path, capsys):
    code_text = "import sys; sys.stdout.buffer.write(b'caf\\xe9 \\xff\\x1b[31mred\\x00\\n')"
    code, rows, err, packet = run(tmp_path, [{"name": "bytes", "argv": py(code_text)}], capsys=capsys)
    assert code == 0
    assert "    1  caf\ufffd \ufffd\ufffd[31mred\ufffd" in packet
    assert "\x1b" not in packet and "\x00" not in packet


def test_stdin_is_closed_so_a_command_that_reads_it_does_not_wait(tmp_path, capsys):
    started = time.monotonic()
    code, rows, err, packet = run(tmp_path, [{"name": "reader", "argv": py("import sys; print(repr(sys.stdin.read()))")}],
                                  capsys=capsys)
    assert code == 0 and time.monotonic() - started < 10
    assert "    1  ''" in packet


def test_commands_run_in_cwd(tmp_path, capsys):
    code, rows, err, packet = run(tmp_path, [{"name": "where", "argv": py("import os; print(os.path.basename(os.getcwd()))")}],
                                  capsys=capsys)
    assert code == 0 and "    1  work" in packet


def test_a_program_that_is_not_there_is_exit_127_and_the_environment_is_never_printed(tmp_path, capsys, monkeypatch):
    monkeypatch.setenv("STAGE_TEST_TOKEN", "do-not-print-7781")
    items = [{"name": "absent", "argv": ["no-such-program-7781", "--version"]},
             {"name": "present", "argv": py("print('here')")}]
    code, rows, err, packet = run(tmp_path, items, capsys=capsys)
    assert code == 1 and rows[0]["exit"] == 127 and "could not start" in rows[0]["error"]
    assert rows[1]["ok"], "one command that cannot start does not lose the others"
    path = os.environ.get("PATH", "")
    for text in (json.dumps(rows), err, packet):
        assert "do-not-print-7781" not in text
        assert not path or path not in text


def git_checkout(tmp_path):
    repo = tmp_path / "repo"
    (repo / ".git").mkdir(parents=True)
    (repo / "src").mkdir()
    return repo


def test_a_packet_inside_the_checkout_of_cwd_is_refused(tmp_path, capsys):
    repo = git_checkout(tmp_path)
    commands = tmp_path / "commands.json"
    commands.write_text(json.dumps([{"name": "one", "argv": py("print(1)")}]), encoding="utf-8")
    out = repo / "PACKET.md"
    with pytest.raises(SystemExit) as stopped:
        stage.main(["--commands", str(commands), "--out", str(out), "--cwd", str(repo / "src")])
    err = capsys.readouterr().err
    assert stopped.value.code == 2 and "--allow-inside" in err and not out.exists()
    assert stage.main(["--commands", str(commands), "--out", str(out), "--cwd", str(repo / "src"), "--allow-inside"]) == 0
    assert out.read_text(encoding="utf-8").startswith(stage.MARKER)
    capsys.readouterr()
    outside = tmp_path / "OUTSIDE.md"
    assert stage.main(["--commands", str(commands), "--out", str(outside), "--cwd", str(repo / "src")]) == 0


def test_a_file_this_script_did_not_write_is_not_replaced(tmp_path, capsys):
    notes = tmp_path / "PACKET.md"
    notes.write_text("my notes\n", encoding="utf-8")
    code, rows, err, packet = run(tmp_path, [{"name": "one", "argv": py("print(1)")}], capsys=capsys)
    assert code == 2 and packet == "my notes\n" and "refusing to replace" in err
    notes.write_text("", encoding="utf-8")
    assert run(tmp_path, [{"name": "one", "argv": py("print(1)")}], capsys=capsys)[0] == 0
    code, rows, err, packet = run(tmp_path, [{"name": "two", "argv": py("print(2)")}], capsys=capsys)
    assert code == 0 and "## 1. two" in packet, "its own earlier packet is replaced"


def test_plan_prints_what_would_run_and_neither_runs_nor_writes(tmp_path, capsys):
    mark = tmp_path / "ran.txt"
    items = [{"name": "touch", "argv": py("open(__import__('sys').argv[1], 'w').close()", str(mark))},
             {"name": "piped", "shell": "echo one"}]
    code, rows, err, packet = run(tmp_path, items, "--plan", "--allow-shell", "--per-command-timeout", "7", capsys=capsys)
    assert code == 0 and packet is None and not mark.exists()
    assert [row["name"] for row in rows] == ["touch", "piped"]
    assert rows[0]["argv"] == items[0]["argv"] and rows[1]["shell"] == "echo one"
    assert rows[0]["timeout"] == 7 and rows[0]["cwd"].endswith("work")
    assert "nothing was run" in err.lower()


def test_plan_still_refuses_a_shell_item_that_is_not_allowed(tmp_path, capsys):
    code, rows, err, packet = run(tmp_path, [{"name": "piped", "shell": "echo one"}], "--plan", capsys=capsys)
    assert code == 2 and "piped" in err


@pytest.mark.parametrize("items, word", [
    ({"name": "x", "argv": ["a"]}, "list"),
    ([], "at least one"),
    (["git log"], "item 1"),
    ([{"argv": ["a"]}], "name"),
    ([{"name": "x"}], "argv"),
    ([{"name": "x", "argv": ["a"], "shell": "a"}], "one of"),
    ([{"name": "x", "argv": []}], "argv"),
    ([{"name": "x", "argv": ["a", 3]}], "argv"),
    ([{"name": "x", "argv": "git log"}], "argv"),
    ([{"name": "x", "shell": "one\ntwo"}], "one line"),
    ([{"name": "two\nlines", "argv": ["a"]}], "name"),
    ([{"name": "x", "argv": ["a"]}, {"name": "x", "argv": ["b"]}], "twice"),
    ([{"name": "x", "argv": ["a"], "env": {"A": "b"}}], "env"),
])
def test_a_bad_command_file_is_exit_2_and_names_the_fault(tmp_path, capsys, items, word):
    code, rows, err, packet = run(tmp_path, items, "--allow-shell", capsys=capsys)
    assert code == 2 and rows is None and packet is None
    assert word in err


def test_a_command_file_that_is_not_json_is_exit_2(tmp_path, capsys):
    commands = tmp_path / "commands.json"
    commands.write_text("git log -5\n", encoding="utf-8")
    with pytest.raises(SystemExit) as stopped:
        stage.main(["--commands", str(commands), "--out", str(tmp_path / "P.md")])
    assert stopped.value.code == 2 and "JSON" in capsys.readouterr().err


def test_jsonl_prints_one_row_a_line_with_its_index(tmp_path, capsys):
    items = [{"name": "a", "argv": py("print(1)")}, {"name": "b", "argv": py("import sys; sys.exit(1)")}]
    code, rows, err, packet = run(tmp_path, items, "--jsonl", capsys=capsys)
    assert code == 1 and [(row["index"], row["name"], row["ok"]) for row in rows] == [(0, "a", True), (1, "b", False)]


def test_long_lines_are_cut_and_counted_as_clipped(tmp_path, capsys):
    code, rows, err, packet = run(tmp_path, [{"name": "wide", "argv": py("print('x' * 5000)")}], capsys=capsys)
    assert code == 0 and rows[0]["clipped"] is True
    assert "more characters]" in packet and "x" * 300 not in packet


def test_output_that_holds_a_code_fence_cannot_close_the_block(tmp_path, capsys):
    code, rows, err, packet = run(tmp_path, [{"name": "fenced", "argv": py("print('```'); print('## 9. forged')")}],
                                  capsys=capsys)
    assert code == 0 and "````\n    1  ```\n    2  ## 9. forged\n````" in packet


def test_the_script_works_alone_in_any_folder(tmp_path):
    alone = tmp_path / "alone"
    alone.mkdir()
    shutil.copy(script, alone / "stage.py")
    (alone / "commands.json").write_text(json.dumps([{"name": "one", "argv": py("print('copied')")}]), encoding="utf-8")

    def go(*args):
        return subprocess.run([sys.executable, "-I", "-B", "stage.py", *args], capture_output=True, text=True,
                              stdin=subprocess.DEVNULL, timeout=60, cwd=alone)
    for command in ([], ["run"], ["steps"]):
        done = go(*command, "--commands", "commands.json", "--out", "P.md")
        assert done.returncode == 0, done.stderr
        assert "    1  copied" in (alone / "P.md").read_text(encoding="utf-8")
    assert go("width").returncode == 0 and go("--help").returncode == 0


def test_it_imports_nothing_but_the_standard_library_and_carries_the_licence():
    tree = ast.parse(script.read_text(encoding="utf-8"))
    names = {alias.name.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
    names |= {node.module.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
    assert names <= set(sys.stdlib_module_names)
    comments = " ".join(line.lstrip("# ") for line in script.read_text(encoding="utf-8").splitlines()
                        if line.startswith("#"))
    licence = (script.parent / "LICENSE-claude-boost.txt").read_text(encoding="utf-8")
    assert " ".join(licence.split()) in " ".join(comments.split())


@pytest.mark.parametrize("source, names", [
    (packet, ["folded", "looks_secret", "secret_path", "text_lines", "decode", "fence", "clip", "is_packet",
              "write_packet", "on_windows", "read_list_file"]),
    (prefetch, ["endpoint", "find_gh"]),
])
def test_the_copied_functions_have_not_drifted_from_the_originals(source, names):
    def body(module, name):
        node = ast.parse(textwrap.dedent(inspect.getsource(getattr(module, name)))).body[0]
        if ast.get_docstring(node):
            node.body = node.body[1:]
        return ast.dump(node)
    assert [name for name in names if body(stage, name) != body(source, name)] == []


def test_the_copied_constants_have_not_drifted_from_the_originals():
    assert all(getattr(stage, n) == getattr(packet, n) for n in ("SECRET_NAMES", "SECRET_FOLDERS", "MAX_LINE_CHARS"))
    assert all(getattr(stage, n) == getattr(prefetch, n) for n in ("REFUSED", "PLACEHOLDER"))


def test_run_as_a_script_it_exits_with_the_batch_result(tmp_path):
    commands = tmp_path / "commands.json"
    commands.write_text(json.dumps([{"name": "bad", "argv": py("import sys; sys.exit(5)")}]), encoding="utf-8")
    done = subprocess.run([sys.executable, "-I", "-B", str(script), "--commands", str(commands), "--out",
                           str(tmp_path / "P.md"), "--cwd", str(tmp_path)], capture_output=True, text=True,
                          stdin=subprocess.DEVNULL, timeout=60)
    assert done.returncode == 1 and json.loads(done.stdout)[0]["exit"] == 5


posix_only = pytest.mark.skipif(os.name == "nt", reason="uses POSIX signals and process ids")


def gone(pid):
    """True when no live process has this id (a zombie nobody has collected yet counts as gone)."""
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return True
    except PermissionError:
        return False
    try:
        return Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0] == "Z"
    except (OSError, IndexError):
        return False


def wait_until(check, seconds=5.0):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if check():
            return True
        time.sleep(0.05)
    return check()


def read_pid(path):
    assert wait_until(lambda: path.exists() and path.read_text().strip().isdigit(), 20), f"{path.name} never appeared"
    return int(path.read_text())


WRITE_PID_AND_SLEEP = "import os, sys, time; open(sys.argv[1], 'w').write(str(os.getpid())); time.sleep(40)"


@posix_only
@pytest.mark.parametrize("name, code", [("SIGTERM", 143), ("SIGHUP", 129), ("SIGINT", 130)])
def test_a_signal_that_ends_the_script_stops_the_running_commands(tmp_path, name, code):
    pid_file = tmp_path / "pid.txt"
    commands = tmp_path / "commands.json"
    commands.write_text(json.dumps([{"name": "sleeper", "argv": py(WRITE_PID_AND_SLEEP, str(pid_file))}]),
                        encoding="utf-8")
    out = tmp_path / "P.md"
    proc = subprocess.Popen([sys.executable, "-I", "-B", str(script), "--commands", str(commands), "--out", str(out),
                             "--cwd", str(tmp_path), "--deadline", "300", "--per-command-timeout", "300"],
                            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    pid = None
    try:
        pid = read_pid(pid_file)
        proc.send_signal(getattr(stage.signal, name))
        stdout, stderr = proc.communicate(timeout=20)
        assert proc.returncode == code
        assert wait_until(lambda: gone(pid)), f"the command outlived stage.py after {name}"
        assert "stopped" in stderr and "no packet" in stderr and "Traceback" not in stderr
        assert not out.exists() and stdout == ""
    finally:
        proc.kill()
        if pid and not gone(pid):
            os.kill(pid, stage.signal.SIGKILL)


def test_a_command_past_the_deadline_is_never_started(tmp_path, capsys, monkeypatch):
    starts = []
    real = subprocess.Popen

    def counting(*args, **kwargs):
        starts.append(args[0])
        return real(*args, **kwargs)

    monkeypatch.setattr(stage.subprocess, "Popen", counting)
    items = [{"name": "long", "argv": py("import time; time.sleep(8)")},
             {"name": "never started", "argv": py("print('late')")}]
    code, rows, err, packet = run(tmp_path, items, "--jobs", "1", "--deadline", "1", capsys=capsys)
    assert len(starts) == 1 and starts[0] == items[0]["argv"]
    assert rows[1]["exit"] == 124 and rows[1]["seconds"] == 0 and rows[1]["bytes"] == 0


def test_stdin_is_closed_even_when_the_script_itself_has_an_open_one(tmp_path):
    commands = tmp_path / "commands.json"
    commands.write_text(json.dumps([{"name": "reader", "argv": py("import sys; print(repr(sys.stdin.read()))")}]),
                        encoding="utf-8")
    proc = subprocess.Popen([sys.executable, "-I", "-B", str(script), "--commands", str(commands), "--out",
                             str(tmp_path / "P.md"), "--cwd", str(tmp_path), "--per-command-timeout", "3"],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        assert wait_until(lambda: proc.poll() is not None, 20), "the command waited for input that never came"
        row = json.loads(proc.stdout.read())[0]
        assert row["exit"] == 0 and "    1  ''" in (tmp_path / "P.md").read_text(encoding="utf-8")
    finally:
        proc.kill()
        proc.communicate()


@posix_only
def test_a_timed_out_command_takes_the_processes_it_started_with_it(tmp_path, capsys):
    pid_file = tmp_path / "child.txt"
    parent = ("import subprocess, sys, time; subprocess.Popen([sys.executable, '-c', sys.argv[1], sys.argv[2]]); "
              "time.sleep(40)")
    code, rows, err, packet = run(tmp_path, [{"name": "family", "argv": py(parent, WRITE_PID_AND_SLEEP, str(pid_file))}],
                                  "--per-command-timeout", "2", capsys=capsys)
    pid = read_pid(pid_file)
    try:
        assert rows[0]["exit"] == 124
        assert wait_until(lambda: gone(pid)), "the command's child outlived the timeout"
    finally:
        if not gone(pid):
            os.kill(pid, stage.signal.SIGKILL)


def test_a_line_cut_in_half_by_the_limit_is_left_out(tmp_path, capsys):
    code_text = "import sys; sys.stdout.buffer.write(b'line 0\\nline 1\\nline 2\\n')"
    code, rows, err, packet = run(tmp_path, [{"name": "three", "argv": py(code_text)}], "--max-bytes-each", "10",
                                  capsys=capsys)
    assert code == 0 and rows[0]["clipped"] is True
    assert "    1  line 0\n" in packet and "    2  " not in packet, "'lin' is half of line 2 and is not shown"


@posix_only
def test_output_still_held_open_by_a_detached_helper_is_said_so(tmp_path, capsys):
    pid_file = tmp_path / "helper.txt"
    parent = ("import subprocess, sys; subprocess.Popen([sys.executable, '-c', sys.argv[1], sys.argv[2]], "
              "start_new_session=True); print('parent done')")
    started = time.monotonic()
    code, rows, err, packet = run(tmp_path, [{"name": "hands off", "argv": py(parent, WRITE_PID_AND_SLEEP, str(pid_file))}],
                                  capsys=capsys)
    pid = read_pid(pid_file)
    try:
        assert time.monotonic() - started < 8
        assert rows[0]["exit"] == 0 and rows[0]["clipped"] is True
        assert "still holds its output open" in rows[0]["error"]
        assert "    1  parent done" in packet and "still holds its output open" in packet
        assert "Output clipped: yes" in packet
    finally:
        os.kill(pid, stage.signal.SIGKILL)


def test_unicode_controls_line_separators_and_direction_marks_are_replaced(tmp_path, capsys):
    code_text = "import sys; sys.stdout.buffer.write('a\\u009b31mb\\u2028c\\u2029d\\u202ee\\u0085f\\u200bg\\tcafé\\n'.encode())"
    code, rows, err, packet = run(tmp_path, [{"name": "marks", "argv": py(code_text)}], capsys=capsys)
    assert code == 0
    assert "    1  a\ufffd31mb\ufffdc\ufffdd\ufffde\ufffdf\ufffdg\tcafé\n" in packet
    assert not any(ch in packet for ch in "\u009b\u2028\u2029\u202e\u0085\u200b")


@pytest.mark.parametrize("name", ["a\u2028## 9. forged", "x\u0085y", "x\u009b31m", "x\u202ey", "x\u2029y"])
def test_a_name_with_a_hidden_or_line_breaking_character_is_refused(tmp_path, capsys, name):
    code, rows, err, packet = run(tmp_path, [{"name": name, "argv": py("print(1)")}], capsys=capsys)
    assert code == 2 and packet is None and "needs a name" in err and "invisible" in err


def test_on_windows_a_batch_file_in_argv_is_a_shell_item(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(stage, "WINDOWS", True)
    for program in ("t.cmd", "tools\\Build.BAT", "t.cmd. "):
        code, rows, err, packet = run(tmp_path, [{"name": "batch", "argv": [program, "a&whoami"]}], "--plan",
                                      capsys=capsys)
        assert code == 2 and "--allow-shell" in err and "cmd" in err, program
    code, rows, err, packet = run(tmp_path, [{"name": "batch", "argv": ["t.cmd", "a&whoami"]}], "--plan",
                                  "--allow-shell", capsys=capsys)
    assert code == 0 and rows[0]["argv"] == ["t.cmd", "a&whoami"]
    item = stage.read_items(tmp_path / "commands.json", True)[0]
    blank = {"exit": 0, "seconds": 0.0, "out": b"", "err": b"", "bytes": 0, "error": ""}
    text = stage.section(1, item, blank, 100, 100)[0]
    assert "run without a shell" not in text and "cmd" in text
    monkeypatch.setattr(stage, "WINDOWS", False)
    assert run(tmp_path, [{"name": "batch", "argv": ["t.cmd", "a&whoami"]}], "--plan", capsys=capsys)[0] == 0


# --- the subcommand run, and the item kinds ---

def stage_main(tmp_path, items, command, *flags, capsys):
    """(exit code, standard output, standard error, packet text or None) for one subcommand."""
    commands = tmp_path / "commands.json"
    commands.write_text(json.dumps(items), encoding="utf-8")
    out = tmp_path / "PACKET.md"
    work = tmp_path / "work"
    work.mkdir(exist_ok=True)
    try:
        code = stage.main([command, "--commands", str(commands), "--out", str(out), "--cwd", str(work), *flags])
    except SystemExit as exc:
        code = exc.code
    captured = capsys.readouterr()
    return code, captured.out, captured.err, out.read_text(encoding="utf-8") if out.exists() else None


def test_the_run_subcommand_is_the_old_form(tmp_path, capsys):
    items = [{"name": "one", "argv": py("print('same')")}]
    code, out, err, packet_text = stage_main(tmp_path, items, "run", capsys=capsys)
    assert code == 0 and json.loads(out)[0]["ok"] and "    1  same" in packet_text


def test_a_files_item_puts_numbered_text_in_the_packet_and_starts_no_process(tmp_path, capsys, monkeypatch):
    work = tmp_path / "work"
    work.mkdir()
    (work / "a.py").write_text("one\n```\n", encoding="utf-8")
    (work / "b.txt").write_bytes("\ufeffcaf\u00e9\r\nlast".encode())
    monkeypatch.setattr(stage.subprocess, "Popen", lambda *a, **k: pytest.fail("a process was started"))
    code, rows, err, text = run(tmp_path, [{"name": "both", "files": ["a.py", "b.txt"]}], capsys=capsys)
    assert code == 0 and rows[0]["bytes"] == 8 + len((work / "b.txt").read_bytes()) and rows[0]["clipped"] is False
    assert "### File: a.py\n````\n    1  one\n    2  ```\n````" in text
    assert "### File: b.txt\n```\n    1  café\n    2  last\n```" in text


def test_a_file_that_cannot_be_shown_is_named_and_fails_the_item(tmp_path, capsys):
    work = tmp_path / "work"
    (work / "folder").mkdir(parents=True)
    (work / "ok.txt").write_text("fine\n", encoding="utf-8")
    (work / ".env").write_text("TOKEN=abc123\n", encoding="utf-8")
    (work / "blob").write_bytes(b"\0\1")
    items = [{"name": "mixed", "files": ["ok.txt", "gone.txt", ".env", "blob", "folder"]}]
    code, rows, err, text = run(tmp_path, items, capsys=capsys)
    assert code == 1 and rows[0]["exit"] == 1 and "gone.txt" in rows[0]["error"] and "4 of 5" in rows[0]["error"]
    assert "    1  fine" in text and "abc123" not in text
    for reason in ("not found", "looks like a secret", "binary file", "not a regular file"):
        assert reason in text


@pytest.mark.skipif(os.name == "nt", reason="links need a privilege on Windows")
def test_a_link_with_a_plain_name_to_a_secret_is_not_opened(tmp_path, capsys):
    work = tmp_path / "work"
    work.mkdir()
    (work / "id_rsa").write_text("PRIVATE-9\n", encoding="utf-8")
    (work / "notes.txt").symlink_to("id_rsa")
    code, rows, err, text = run(tmp_path, [{"name": "linked", "files": ["notes.txt"]}], capsys=capsys)
    assert code == 1 and "PRIVATE-9" not in text


def test_many_files_share_the_room_and_small_ones_stay_whole(tmp_path, capsys):
    work = tmp_path / "work"
    work.mkdir()
    (work / "big.txt").write_text("".join(f"big {i}\n" for i in range(3000)), encoding="utf-8")
    (work / "small.txt").write_text("small whole\n", encoding="utf-8")
    code, rows, err, text = run(tmp_path, [{"name": "two", "files": ["big.txt", "small.txt"]}],
                                "--max-bytes-each", "500", capsys=capsys)
    assert code == 0 and rows[0]["clipped"] is True
    assert "    1  small whole" in text and "    1  big 0" in text and "big 2999" not in text


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """A throwaway repository with two commits and one annotated tag. Returns (folder, first, second, tag, tree)."""
    for name, value in {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_AUTHOR_NAME": "A",
                        "GIT_AUTHOR_EMAIL": "a@example.com", "GIT_COMMITTER_NAME": "A",
                        "GIT_COMMITTER_EMAIL": "a@example.com"}.items():
        monkeypatch.setenv(name, value)
    folder = tmp_path / "history"

    def git(*args):
        return subprocess.run(["git", "-C", str(folder), *args], check=True, capture_output=True, text=True,
                              stdin=subprocess.DEVNULL).stdout.strip()
    folder.mkdir()
    git("init", "-q")
    ids = []
    for subject in ("first caf\u00e9\tsubject", "second subject"):
        (tmp_path / "message").write_text(subject + "\n\nbody line\n", encoding="utf-8")
        git("commit", "-q", "--allow-empty", "-F", str(tmp_path / "message"))
        ids.append(git("rev-parse", "HEAD"))
    git("tag", "-a", "v1", "-m", "tagged")
    return folder, *ids, git("rev-parse", "v1"), git("rev-parse", "HEAD^{tree}")


def test_subjects_keep_input_order_and_repeats_and_name_what_is_missing(tmp_path, capsys, repo):
    folder, first, second, tag, tree = repo
    gone = "0" * 39 + "1"
    ids = [second, first, gone, second, tag, tree]
    code, rows, err, text = run(tmp_path, [{"name": "subjects", "subjects": ids, "repo": str(folder)}], capsys=capsys)
    assert code == 1 and rows[0]["exit"] == 1 and rows[0]["missing"] == [gone, tag, tree]
    assert "3 of 6" in rows[0]["error"]
    lines = [f"{second}\tsecond subject", f"{first}\tfirst caf\u00e9\tsubject", f"{gone}\t[missing]",
             f"{second}\tsecond subject", f"{tag}\t[tag]", f"{tree}\t[tree]"]
    assert "\n".join(f"{n:5}  {line}" for n, line in enumerate(lines, 1)) in text
    code, rows, err, text = run(tmp_path, [{"name": "all here", "subjects": [first, first.upper()], "repo": "../history"}],
                                capsys=capsys)
    assert code == 0 and "missing" not in rows[0] and text.count("first caf\u00e9") == 2


def test_subjects_run_one_check_and_one_show_and_never_fetch(tmp_path, capsys, repo, monkeypatch):
    calls = []
    real = subprocess.Popen

    def watching(argv, **kwargs):
        calls.append((argv, (kwargs.get("env") or {}).get("GIT_NO_LAZY_FETCH")))
        return real(argv, **kwargs)
    monkeypatch.setattr(stage.subprocess, "Popen", watching)
    folder, first, second, *_ = repo
    assert run(tmp_path, [{"name": "s", "subjects": [first, second], "repo": str(folder)}], capsys=capsys)[0] == 0
    words = [" ".join(argv) for argv, _ in calls]
    assert sum("cat-file --batch-check" in w for w in words) == 1 and sum(" show " in w for w in words) == 1
    assert all(value == "1" for _, value in calls)
    assert next(i for i, w in enumerate(words) if "cat-file" in w) < next(i for i, w in enumerate(words) if " show " in w)


@pytest.mark.parametrize("version, refused", [("git version 2.44.1", True), ("git version 2.45.0.windows.1", False)])
def test_an_older_git_in_a_partial_clone_is_a_gap_and_reads_no_commit(tmp_path, capsys, repo, monkeypatch, version, refused):
    folder, first, *_ = repo
    subprocess.run(["git", "-C", str(folder), "config", "remote.origin.promisor", "true"], check=True)
    monkeypatch.setattr(stage, "git_version_text", lambda *args: version)
    code, rows, err, text = run(tmp_path, [{"name": "s", "subjects": [first], "repo": str(folder)}], capsys=capsys)
    assert (code == 1 and "partial clone" in rows[0]["error"]) if refused else code == 0


def test_a_folder_that_is_not_a_repository_fails_with_the_reason(tmp_path, capsys, monkeypatch):
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    code, rows, err, text = run(tmp_path, [{"name": "s", "subjects": ["a" * 40]}], capsys=capsys)
    assert code == 1 and rows[0]["exit"] != 0 and "git cat-file failed" in rows[0]["error"]


@pytest.fixture
def fake_gh(tmp_path, monkeypatch):
    """Stands in for gh: prints its own arguments, or a set answer. Nothing reaches the network."""
    answer = tmp_path / "answer.json"
    real, calls = subprocess.Popen, []

    def popen(argv, **kwargs):
        assert argv[0] == "the-gh"
        calls.append(argv[1:])
        return real(py("import sys; sys.stdout.write(open(sys.argv[1], encoding='utf-8').read())", str(answer)), **kwargs)
    monkeypatch.setattr(stage, "find_gh", lambda: "the-gh")
    monkeypatch.setattr(stage.subprocess, "Popen", popen)
    return answer, calls


@pytest.fixture
def fake_gh_beside_git(tmp_path, monkeypatch):
    """The same stand-in for gh, with git still real."""
    answer, real = tmp_path / "answer.txt", subprocess.Popen

    def popen(argv, **kwargs):
        reply = py("import sys; sys.stdout.write(open(sys.argv[1], encoding='utf-8').read())", str(answer))
        return real(reply if argv[0] == "the-gh" else argv, **kwargs)
    monkeypatch.setattr(stage, "find_gh", lambda: "the-gh")
    monkeypatch.setattr(stage.subprocess, "Popen", popen)
    return answer


def test_a_gh_item_is_one_get_request(tmp_path, capsys, fake_gh):
    answer, calls = fake_gh
    answer.write_text(json.dumps({"title": "one", "body": "x" * 200, "labels": ["a", "b"]}), encoding="utf-8")
    code, rows, err, text = run(tmp_path, [{"name": "pull", "gh": "repos/OWNER/REPO/pulls/1"}], capsys=capsys)
    assert code == 0 and calls == [["api", "--method", "GET", "--", "repos/OWNER/REPO/pulls/1"]]
    assert '    2   "title": "one"' in text, "one long line of JSON is laid out over several"
    assert '    2   "title": "one",' in text and '    5    "a",' in text
    answer.write_text("1.10\n", encoding="utf-8")
    code, rows, err, text = run(tmp_path, [{"name": "pull", "gh": "/repos/OWNER/REPO/pulls/1", "jq": ".v"}], capsys=capsys)
    assert calls[-1] == ["api", "--method", "GET", "--jq", ".v", "--", "repos/OWNER/REPO/pulls/1"]
    assert code == 0 and "    1  1.10" in text


def test_laying_out_json_changes_no_value(tmp_path, capsys, fake_gh):
    answer, _ = fake_gh
    long = '{"v":1.10,"id":12345678901234567890.5,"b":1,"b":2,"e":1e400,"n":[],"o":{ },"s":"a, {b}: \\" \\u0000","w":"' + "x" * 200
    answer.write_text(long + '"}', encoding="utf-8")
    code, rows, err, text = run(tmp_path, [{"name": "big", "gh": "big"}], capsys=capsys)
    lines = ['{', ' "v": 1.10,', ' "id": 12345678901234567890.5,', ' "b": 1,', ' "b": 2,', ' "e": 1e400,', ' "n": [],',
             ' "o": {},', ' "s": "a, {b}: \\" \\u0000",']
    assert code == 0 and "\n".join(f"{n:5}  {line}" for n, line in enumerate(lines, 1)) in text
    answer.write_text('{"a":  1.10,\n    "b": 2}\n', encoding="utf-8")
    code, rows, err, text = run(tmp_path, [{"name": "short", "gh": "short"}], capsys=capsys)
    assert '    1  {"a":  1.10,\n    2      "b": 2}' in text, "lines that can be shown stay as they were"


def test_a_slow_gh_item_is_stopped_at_its_own_timeout(tmp_path, capsys, monkeypatch):
    real = subprocess.Popen
    monkeypatch.setattr(stage, "find_gh", lambda: "the-gh")
    monkeypatch.setattr(stage.subprocess, "Popen", lambda argv, **kw: real(py("import time; time.sleep(8)"), **kw))
    code, rows, err, text = run(tmp_path, [{"name": "ask", "gh": "x"}], "--per-command-timeout", "0.5", "--deadline", "5",
                                capsys=capsys)
    assert rows[0]["exit"] == 124 and rows[0]["error"] == "timed out after 0.5 seconds"


def test_a_slow_subjects_item_is_stopped_at_its_own_timeout(tmp_path, capsys, monkeypatch):
    real = subprocess.Popen
    monkeypatch.setattr(stage, "git_version_text", lambda *args: "git version 2.45.0")
    monkeypatch.setattr(stage.subprocess, "Popen", lambda argv, **kw: real(py("import time; time.sleep(8)"), **kw))
    code, rows, err, text = run(tmp_path, [{"name": "s", "subjects": ["a" * 40]}], "--per-command-timeout", "0.5",
                                "--deadline", "5", capsys=capsys)
    assert rows[0]["exit"] == 124 and rows[0]["error"] == "timed out after 0.5 seconds"


def test_long_subjects_output_is_cut_to_the_limit_for_one_item(tmp_path, capsys, repo):
    folder, first, second, *_ = repo
    code, rows, err, text = run(tmp_path, [{"name": "s", "subjects": [first] * 20 + [second], "repo": str(folder)}],
                                "--max-bytes-each", "150", capsys=capsys)
    assert code == 0 and rows[0]["clipped"] is True and "    1  " + first in text and "second subject" not in text
    result = stage.read_subjects({"subjects": [first] * 20, "repo": str(folder)}, tmp_path, 60, 150, time.monotonic() + 60,
                                 stage.Running())
    assert len(result["out"]) == 150 and result["bytes"] > 1000


def test_subjects_ignore_a_replaced_commit(tmp_path, capsys, repo):
    folder, first, second, *_ = repo
    subprocess.run(["git", "-C", str(folder), "replace", first, second], check=True, capture_output=True)
    code, rows, err, text = run(tmp_path, [{"name": "s", "subjects": [first], "repo": str(folder)}], capsys=capsys)
    assert code == 0 and f"{first}\tfirst caf\u00e9\tsubject" in text and "second subject" not in text


@posix_only
def test_subjects_never_start_the_signature_program(tmp_path, capsys, repo):
    folder, first, *_ = repo
    mark, checker = tmp_path / "ran", tmp_path / "gpg"
    checker.write_text(f"#!/bin/sh\ntouch '{mark}'\n", encoding="utf-8")
    checker.chmod(0o755)

    def git(*args, feed=None):
        return subprocess.run(["git", "-C", str(folder), *args], check=True, capture_output=True, text=True, input=feed).stdout
    git("config", "log.showSignature", "true")
    git("config", "gpg.program", str(checker))
    head, body = git("cat-file", "commit", first).split("\n\n", 1)
    seal = "gpgsig -----BEGIN PGP SIGNATURE-----\n \n abc\n -----END PGP SIGNATURE-----"
    signed = git("hash-object", "-t", "commit", "-w", "--stdin", feed=f"{head}\n{seal}\n\n{body}").strip()
    git("show", "--no-patch", signed)
    assert mark.exists(), "a plain git show starts it, so the check below means something"
    mark.unlink()
    code, rows, err, text = run(tmp_path, [{"name": "s", "subjects": [signed], "repo": str(folder)}], capsys=capsys)
    assert code == 0 and "first caf" in text and not mark.exists()


def test_a_list_over_the_item_limit_is_refused(tmp_path, capsys):
    items = [{"name": str(i), "argv": ["a"]} for i in range(stage.MAX_COMMANDS + 1)]
    code, rows, err, text = run(tmp_path, items, "--plan", capsys=capsys)
    assert code == 2 and "the most is 200" in err
    assert run(tmp_path, items[:-1], "--plan", capsys=capsys)[0] == 0


@pytest.mark.parametrize("path", ["https://api.github.com/user", "//host/x", "--method", "-X", "repos/{owner}/{repo}",
                                  "repos/:owner/x", "a/../b", "a b", "", "graphql", 7])
def test_a_gh_path_that_is_not_a_relative_endpoint_is_refused_before_anything_runs(tmp_path, capsys, path):
    code, rows, err, text = run(tmp_path, [{"name": "ask", "gh": path}], capsys=capsys)
    assert code == 2 and "ask" in err and text is None


def test_a_machine_without_gh_gets_a_127_row(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(stage, "find_gh", lambda: None)
    code, rows, err, text = run(tmp_path, [{"name": "ask", "gh": "rate_limit"}], capsys=capsys)
    assert code == 1 and rows[0]["exit"] == 127 and "GitHub CLI" in rows[0]["error"]


@pytest.mark.parametrize("item, word", [
    ({"files": []}, "files"), ({"files": "a.py"}, "files"), ({"files": ["a", 3]}, "files"), ({"files": [""]}, "files"),
    ({"files": ["a"], "repo": "."}, "repo"), ({"subjects": []}, "subjects"), ({"subjects": ["HEAD"]}, "HEAD"),
    ({"subjects": ["abc1234"]}, "full"), ({"subjects": ["a" * 40], "repo": 3}, "repo"),
    ({"gh": "user", "jq": 3}, "jq"), ({"argv": ["a"], "jq": "."}, "jq"), ({"files": ["a"], "gh": "user"}, "one of"),
    ({"argv": ["a"], "expect": 1}, "expect"), ({"argv": ["a"], "timeout": 1}, "timeout"),
])
def test_a_bad_item_of_the_new_kinds_is_exit_2(tmp_path, capsys, item, word):
    code, rows, err, text = run(tmp_path, [{"name": "x", **item}], capsys=capsys)
    assert code == 2 and rows is None and word in err


# --- steps ---

def ok(name):
    return {"name": name, "argv": py(f"print('did {name}')")}


def bad(name, code=3):
    return {"name": name, "argv": py(f"import sys; print('why', file=sys.stderr); sys.exit({code})")}


def test_steps_run_in_order_and_stop_at_the_first_failure(tmp_path, capsys):
    code, out, err, text = stage_main(tmp_path, [ok("lint"), bad("tests"), ok("build"), ok("status")], "steps",
                                      capsys=capsys)
    lines = out.splitlines()
    assert code == 1
    assert [line for line in lines if line.startswith("==")] == ["== 1/4 lint ==", "== 2/4 tests =="]
    assert "  did lint" in lines and "  why" in lines
    assert lines[-1] == "1 of 4 steps passed: lint. Failed: tests (exit 3). Never ran: build, status."
    assert "    1  did lint" in text and "    1  why" in text and "did build" not in text
    assert "Never ran: build, status" in text


def test_steps_that_all_pass_say_so(tmp_path, capsys):
    code, out, err, text = stage_main(tmp_path, [ok("a"), ok("b")], "steps", capsys=capsys)
    assert code == 0 and out.splitlines()[-1] == "All 2 steps passed: a, b."


def test_keep_going_runs_every_step_and_judges_at_the_end(tmp_path, capsys):
    code, out, err, text = stage_main(tmp_path, [bad("one"), ok("two"), bad("three", 4)], "steps", "--keep-going",
                                      capsys=capsys)
    assert code == 1 and "== 3/3 three ==" in out
    assert out.splitlines()[-1] == "1 of 3 steps passed: two. Failed: one (exit 3), three (exit 4)."


def test_from_resumes_at_a_step(tmp_path, capsys):
    items = [bad("one"), ok("two"), ok("three")]
    code, out, err, text = stage_main(tmp_path, items, "steps", "--from", "two", capsys=capsys)
    assert code == 0 and "== 1/3" not in out and "== 2/3 two ==" in out
    assert out.splitlines()[-1] == "All 2 steps passed: two, three. Skipped by --from: one."
    code, out, err, text = stage_main(tmp_path, items, "steps", "--from", "four", capsys=capsys)
    assert code == 2 and "four" in err and "one, two, three" in err


def test_bulky_output_goes_to_the_packet_and_only_its_last_lines_are_printed(tmp_path, capsys):
    items = [{"name": "wordy", "argv": py("for i in range(5000): print('line', i)")}]
    code, out, err, text = stage_main(tmp_path, items, "steps", "--tail", "3", "--max-bytes-each", "2000", capsys=capsys)
    assert code == 0 and [line for line in out.splitlines() if "line " in line] == ["  line 4997", "  line 4998", "  line 4999"]
    assert " 5000  line 4999\n" in text and "  line 0\n" not in text, "a step keeps the end, with its true line numbers"
    assert "Output clipped: yes" in text and len(text) < 6000


def test_a_step_can_expect_another_exit_code(tmp_path, capsys):
    items = [{**bad("must fail", 3), "expect": 3}, {**ok("should not pass"), "expect": 1}]
    code, out, err, text = stage_main(tmp_path, items, "steps", capsys=capsys)
    assert code == 1
    assert out.splitlines()[-1] == "1 of 2 steps passed: must fail. Failed: should not pass (exit 0, expected 1)."


def test_a_step_has_its_own_timeout_and_a_timeout_is_never_expected(tmp_path, capsys):
    items = [{"name": "slow", "argv": py("import time; print('began', flush=True); time.sleep(9)"), "timeout": 1, "expect": 124},
             ok("next")]
    started = time.monotonic()
    code, out, err, text = stage_main(tmp_path, items, "steps", capsys=capsys)
    assert time.monotonic() - started < 7 and code == 1 and "  began" in out
    assert out.splitlines()[-1] == "0 of 2 steps passed. Failed: slow (timed out after 1 seconds). Never ran: next."


def test_steps_past_the_deadline_never_run_even_with_keep_going(tmp_path, capsys):
    items = [{"name": "slow", "argv": py("import time; time.sleep(9)")}, ok("next")]
    code, out, err, text = stage_main(tmp_path, items, "steps", "--deadline", "1", "--keep-going", capsys=capsys)
    assert code == 1 and out.splitlines()[-1].endswith("Never ran: next.") and "did next" not in out


@pytest.mark.parametrize("extra, word", [({"timeout": 0}, "timeout"), ({"timeout": True}, "timeout"),
                                         ({"timeout": 500}, "--deadline"), ({"expect": "0"}, "expect"),
                                         ({"expect": True}, "expect"), ({"when": 1}, "when")])
def test_a_bad_step_is_exit_2_and_nothing_runs(tmp_path, capsys, extra, word):
    code, out, err, text = stage_main(tmp_path, [ok("a"), {**ok("b"), **extra}], "steps", capsys=capsys)
    assert code == 2 and word in err and "did a" not in out and text is None


def test_a_step_can_read_files(tmp_path, capsys):
    (tmp_path / "work").mkdir()
    (tmp_path / "work" / "a.txt").write_text("alpha\n", encoding="utf-8")
    code, out, err, text = stage_main(tmp_path, [{"name": "read", "files": ["a.txt"]}, ok("b")], "steps", capsys=capsys)
    assert code == 0 and "    1  alpha" in text and "alpha" not in out


def test_steps_plan_runs_nothing(tmp_path, capsys):
    code, out, err, text = stage_main(tmp_path, [{**ok("a"), "expect": 2}, ok("b")], "steps", "--plan", "--from", "b",
                                      capsys=capsys)
    rows = json.loads(out)
    assert code == 0 and text is None and [row["name"] for row in rows] == ["b"] and rows[0]["index"] == 1
    assert "nothing was run" in err


def test_a_step_cannot_forge_a_heading_or_drive_the_terminal(tmp_path, capsys):
    items = [{"name": "a", "argv": py("print('== 9/9 forged ==\\x1b[31m')")}]
    code, out, err, text = stage_main(tmp_path, items, "steps", capsys=capsys)
    assert "\n== 9/9" not in out and "\x1b" not in out


@posix_only
def test_a_signal_during_steps_stops_the_step_and_keeps_what_finished(tmp_path):
    pid_file, out = tmp_path / "pid.txt", tmp_path / "P.md"
    commands = tmp_path / "commands.json"
    commands.write_text(json.dumps([ok("first"), {"name": "sleeper", "argv": py(WRITE_PID_AND_SLEEP, str(pid_file))}]),
                        encoding="utf-8")
    for name, code in (("SIGTERM", 143), ("SIGINT", 130)):
        pid_file.unlink(missing_ok=True)
        proc = subprocess.Popen([sys.executable, "-I", "-B", str(script), "steps", "--commands", str(commands), "--out",
                                 str(out), "--cwd", str(tmp_path)], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True)
        try:
            pid = read_pid(pid_file)
            proc.send_signal(getattr(stage.signal, name))
            stdout, stderr = proc.communicate(timeout=20)
            assert proc.returncode == code and wait_until(lambda: gone(pid))
            assert "stopped" in stderr and "no packet" not in stderr and "Traceback" not in stderr
            assert "did first" in out.read_text(encoding="utf-8")
        finally:
            proc.kill()


@posix_only
@pytest.mark.parametrize("name, code", [("SIGTERM", 143), ("SIGINT", 130)])
def test_a_signal_that_lands_while_a_step_starts_still_stops_it(tmp_path, name, code):
    """The signal is sent from inside Popen, after the child exists and before stage.py has recorded it."""
    pid_file, out = tmp_path / "pid.txt", tmp_path / "P.md"
    commands = tmp_path / "commands.json"
    commands.write_text(json.dumps([{"name": "sleeper", "argv": ["sleep", "40"]}]), encoding="utf-8")
    wrapper = textwrap.dedent("""
        import os, signal, subprocess, sys
        sys.path.insert(0, sys.argv[1])
        import stage
        real = subprocess.Popen
        def popen(*args, **kwargs):
            proc = real(*args, **kwargs)
            open(sys.argv[2], "w").write(str(proc.pid))
            os.kill(os.getpid(), getattr(signal, sys.argv[3]))
            return proc
        stage.subprocess.Popen = popen
        sys.exit(stage.main(sys.argv[4:]))
    """)
    done = subprocess.run([sys.executable, "-B", "-c", wrapper, str(script.parent), str(pid_file), name, "steps", "--commands",
                           str(commands), "--out", str(out), "--cwd", str(tmp_path)], stdin=subprocess.DEVNULL,
                          capture_output=True, text=True, timeout=30)
    pid = read_pid(pid_file)
    try:
        assert done.returncode == code and "stopped" in done.stderr and "Traceback" not in done.stderr
        assert wait_until(lambda: gone(pid)), f"the step outlived stage.py after {name}"
    finally:
        if not gone(pid):
            os.kill(pid, stage.signal.SIGKILL)


@posix_only
@pytest.mark.parametrize("name", ["SIGTERM", "SIGINT"])
def test_a_signal_in_the_first_step_leaves_no_older_packet(tmp_path, capsys, name):
    out, pid_file = tmp_path / "PACKET.md", tmp_path / "pid.txt"
    assert "OLD RUN" in stage_main(tmp_path, [{"name": "old", "argv": py("print('OLD RUN')")}], "steps", capsys=capsys)[3]
    commands = tmp_path / "commands.json"
    commands.write_text(json.dumps([{"name": "slow", "argv": py(WRITE_PID_AND_SLEEP, str(pid_file))}]), encoding="utf-8")
    proc = subprocess.Popen([sys.executable, "-I", "-B", str(script), "steps", "--commands", str(commands), "--out", str(out),
                             "--cwd", str(tmp_path)], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True)
    pid = None
    try:
        pid = read_pid(pid_file)
        proc.send_signal(getattr(stage.signal, name))
        stderr = proc.communicate(timeout=20)[1]
        text = out.read_text(encoding="utf-8")
        assert "OLD RUN" not in text and "Not run yet: slow." in text
        assert "holds only the steps that had finished" in stderr
        assert wait_until(lambda: gone(pid)), "the running step outlived stage.py"
    finally:
        proc.kill()
        if pid and not gone(pid):
            os.kill(pid, stage.signal.SIGKILL)


def test_ctrl_c_in_steps_stops_the_running_step(tmp_path, capsys, monkeypatch):
    stopped = []

    def interrupted(*args):
        raise KeyboardInterrupt
    monkeypatch.setattr(stage, "run_one", interrupted)
    monkeypatch.setattr(stage.Running, "stop_all", lambda self: stopped.append(True))
    assert stage_main(tmp_path, [ok("a")], "steps", capsys=capsys)[0] == 130 and stopped


def test_steps_keep_the_end_of_subjects_and_gh_output(tmp_path, capsys, repo, fake_gh_beside_git):
    folder, first, second, *_ = repo
    items = [{"name": "subjects", "subjects": [first] * 20 + [second], "repo": str(folder)}, {"name": "ask", "gh": "x"}]
    fake_gh_beside_git.write_text("".join(f"row {i}\n" for i in range(1, 9001)), encoding="utf-8")
    code, out, err, text = stage_main(tmp_path, items, "steps", "--max-bytes-each", "150", "--tail", "2", capsys=capsys)
    assert code == 0
    assert [line for line in out.splitlines() if "\t" in line or "row " in line] == [
        f"  {first}\tfirst caf\u00e9\tsubject", f"  {second}\tsecond subject", "  row 8999", "  row 9000"]
    assert f"   21  {second}\tsecond subject\n```" in text and " 9000  row 9000\n" in text and "  row 1\n" not in text
    assert text.count("Output clipped: yes (the end is kept)") == 2


def test_the_last_lines_of_a_clipped_step_leave_out_half_a_line(tmp_path, capsys):
    items = [{"name": "wordy", "argv": py("for i in range(1000, 1100): print('line', i)")}]
    code, out, err, text = stage_main(tmp_path, items, "steps", "--max-bytes-each", "25", capsys=capsys)
    assert code == 0 and out.splitlines()[1:3] == ["  line 1098", "  line 1099"]


@posix_only
def test_a_deadline_that_passes_between_two_steps_is_named(tmp_path, capsys, monkeypatch):
    def slow(*args, **kwargs):
        time.sleep(1.1)
        return stage.outcome(0, "")
    monkeypatch.setattr(stage, "run_one", slow)
    code, out, err, text = stage_main(tmp_path, [ok("a"), ok("b")], "steps", "--deadline", "1", capsys=capsys)
    assert code == 1
    assert out.splitlines()[-1] == "1 of 2 steps passed: a. The --deadline of 1 seconds passed. Never ran: b."
    assert "The --deadline of 1 seconds passed.\nNever ran: b." in text


@posix_only
def test_a_helper_left_in_the_background_is_stopped_with_its_step(tmp_path, capsys):
    pid_file = tmp_path / "helper.txt"
    parent = ("import os, subprocess, sys, time; subprocess.Popen([sys.executable, '-c', sys.argv[1], sys.argv[2]])\n"
              "while not (os.path.exists(sys.argv[2]) and os.path.getsize(sys.argv[2])): time.sleep(0.02)")
    code, rows, err, text = run(tmp_path, [{"name": "a", "argv": py(parent, WRITE_PID_AND_SLEEP, str(pid_file))}], capsys=capsys)
    pid = read_pid(pid_file)
    try:
        assert code == 0 and "error" not in rows[0] and rows[0]["clipped"] is False
        assert wait_until(lambda: gone(pid)), "the helper outlived its step"
    finally:
        if not gone(pid):
            os.kill(pid, stage.signal.SIGKILL)


def test_a_negative_tail_is_refused(tmp_path, capsys):
    code, out, err, text = stage_main(tmp_path, [ok("a")], "steps", "--tail", "-1", capsys=capsys)
    assert code == 2 and "--tail" in err and out == ""


# --- the guard on steps that are hard to undo ---

REFUSED_ARGV = [
    ["rm", "x"], ["/bin/rm", "-rf", "x"], ["rmdir", "x"], ["C:\\tools\\RM.EXE", "x"], ["Remove-Item", "x"],
    ["git", "push"], ["git", "-C", "repo", "push", "--force"], ["git", "-c", "a=b", "merge", "x"], ["git", "rebase", "main"],
    ["git", "reset", "--hard"], ["git", "reset", "HEAD~1", "--hard"], ["git", "clean", "-fdx"], ["git", "branch", "-D", "x"],
    ["git", "branch", "-d", "x"], ["git", "checkout", "--", "a.py"], ["git", "checkout", "HEAD", "--", "a.py"],
    ["git", "restore", "a.py"], ["git", "stash", "drop"], ["git", "tag", "-d", "v1"], ["git", "pull"],
    ["git", "worktree", "remove", "x"],
    ["gh", "pr", "merge", "3"], ["gh", "-R", "a/b", "pr", "merge", "3"], ["gh", "release", "create", "v1"],
    ["gh", "repo", "delete", "x"], ["gh", "api", "-X", "DELETE", "repos/a/b"], ["gh", "api", "-XPOST", "x"],
    ["gh", "api", "repos/a/b/issues", "-f", "title=x"],
    ["pip", "install", "x"], ["pip3.12", "uninstall", "x"], ["python", "-m", "pip", "install", "x"],
    ["python3.12", "-I", "-B", "-m", "pip", "install", "x"], ["py", "-3", "-m", "pip", "install", "x"],
    ["npm", "install"], ["npm", "ci"], ["npm", "--prefix", "web", "i", "x"], ["npm", "publish"], ["npm.cmd", "install"],
    ["apt", "install", "x"], ["apt-get", "-y", "install", "x"], ["winget", "install", "x"], ["brew", "uninstall", "x"],
    ["pacman", "-Syu"], ["cargo", "publish"], ["twine", "upload", "dist/x"], ["uv", "pip", "install", "x"], ["uv", "add", "x"],
    ["yarn"], ["make", "install"], ["docker", "push", "x"],
    ["bash", "-c", "cd x && rm -rf y"], ["bash", "-lc", "git push"], ["sh", "-c", "echo a; (git push)"],
    ["bash", "-euo", "pipefail", "-c", "x=1 rm y"], ["bash", "-c", "one\nrm two"], ["bash", "-c", "echo $(rm x)"],
    ["bash", "-c", "echo \"$(rm x)\""], ["bash", "-c", "bash -c 'git push'"], ["bash", "-c", "if true; then rm x; fi"],
    ["cmd", "/c", "del x"], ["cmd.exe", "/s", "/c", "echo a & rd /s /q x"],
    ["pwsh", "-NoProfile", "-Command", "Remove-Item x -Recurse"], ["powershell.exe", "-c", "git push"],
    ["powershell", "Get-ChildItem | Remove-Item"], ["pwsh", "-Command", "ls | ForEach-Object { Remove-Item $_ }"],
    ["sudo", "-u", "me", "rm", "x"], ["env", "A=1", "rm", "x"], ["timeout", "5", "git", "push"], ["nohup", "rm", "x"],
    ["xargs", "-0", "rm"], ["find", ".", "-name", "x", "-delete"], ["find", ".", "-exec", "rm", "{}", ";"],
]


@pytest.mark.parametrize("argv", REFUSED_ARGV, ids=" ".join)
def test_a_plain_hard_to_undo_command_is_seen(argv):
    assert stage.hard_to_undo({"name": "x", "argv": argv})


@pytest.mark.parametrize("argv", [
    ["git", "log", "--grep", "push"], ["git", "status"], ["git", "merge-base", "a", "b"], ["git", "branch", "-vv"],
    ["git", "branch", "--show-current"], ["git", "diff", "--", "rm"], ["git", "reset", "x"], ["git", "restore", "--staged", "x"],
    ["git", "clean", "--dry-run", "-d"], ["git", "clean", "-nd"], ["git", "push", "--dry-run"], ["git", "stash", "list"],
    ["git", "tag", "--list"], ["git", "checkout", "-b", "new"], ["git", "worktree", "list"], ["git", "commit", "-m", "rm x; git push"],
    ["gh", "pr", "view", "3"], ["gh", "release", "list"], ["gh", "api", "repos/a/b"],
    ["gh", "api", "--method", "GET", "search/issues", "-f", "q=x"], ["gh", "api", "graphql", "-f", "query=query { a }"],
    ["pip", "list"], ["python", "-m", "pytest", "install"], ["python", "tool.py", "-m", "pip", "install"],
    ["npm", "test"], ["npm", "run", "build"], ["apt", "list"], ["pacman", "-Ss", "x"], ["make", "test"],
    ["echo", "rm", "x"], ["grep", "-r", "git push", "."], ["bash", "-c", "echo 'rm x; git push'"], ["bash", "build.sh"],
    ["xargs", "grep", "rm"], ["timeout", "5", "grep", "rm", "x"], ["find", ".", "-name", "rm"], ["pwsh", "-File", "x.ps1"],
    ["rmlint"], ["docker", "ps"], ["cargo", "test"],
], ids=" ".join)
def test_an_ordinary_command_is_left_alone(argv):
    assert stage.hard_to_undo({"name": "x", "argv": argv}) == ""


def sh(script):
    return ["bash", "-c", script]


@pytest.mark.parametrize("argv", [
    # escaped brackets and semicolons are arguments
    sh(r"find a \( -name x.pyc -o -name y.pyo \) -delete"), sh(r"find a -name z.log -exec ls {} \; -exec rm {} \;"),
    sh(r"find . -name '*.log' -exec gzip {} \; -delete"), sh("find . -name x -exec gzip {} ';' -delete"),
    # joined lines, comments and here-documents
    sh("find a -name w.pyc \\\n  -delete"), sh("git -C repo \\\n push origin main"),
    sh("# don't keep the old build\nrm -rf build\n# it's rebuilt later"), sh("echo a#b; rm x"), sh("echo '#'; rm x"),
    sh("cat > n <<'EOF'\nI don't\nEOF\nrm x\ncat <<EOF\nit's\nEOF"), sh("bash <<EOF\nrm x\nEOF"),
    sh("cat <<EOF | sh\nrm x\nEOF"), sh("cat 2>/dev/null <<A; rm x\nrm\nA"),
    # commands inside others
    sh('echo "$(git -C g push ../b.git $(git -C g branch --show-current) 2>&1)"'), sh('echo "$(echo ")" "$(rm x)")"'),
    sh('echo "`rm x`"'), sh("echo $(rm x"), sh('git commit -m "$(cat <<\'EOF\'\nit\'s in\nEOF\n)" && git push'),
    sh("git push # already tried with --dry-run"), sh("npm publish # checked with --dry-run"), sh("echo it's; rm x"),
    sh("echo \\' ; rm x ; echo \\'"), sh('echo "a\\"" ; rm x ; echo "b"'), sh(">log rm x"), sh("yarn > log 2>&1"),
    ["pwsh", "-c", "ls | % {Remove-Item $_}"], ["pwsh", "-c", "git `\n push"], ["cmd", "/c", "echo it's & del x & echo it's"],
    ["cmd", "/c", "cd C:\\a\\& del x"],
    # gh api
    sh("gh api repos/o/graphql-tools/issues -f title=x"), sh("gh api repos/o/r/issues -f title='graphql is slow'"),
    sh("gh api -H 'A: graphql' repos/o/r/issues -f title=x"),
    ["gh", "api", "graphql", "-f", "query=mutation { a }"], ["gh", "api", "-f", "query=mutation { a }", "/graphql"],
    # checkout and switch
    *[["git", *line.split()] for line in (
        "checkout -qf main", "checkout -f", "checkout HEAD f", "checkout -q HEAD~1 a b", "checkout ./src", "checkout ../x",
        "checkout .", "checkout -p main f", "switch -fq main", "switch -f main", "remote remove origin", "remote rm origin",
        "branch -f main HEAD~3", "branch -M main", "branch --sort -committerdate -D x", "tag -f v1", "branch -rd o/x")],
    # options, prefixes and extra words before the subcommand
    *[line.split() for line in (
        "npm --registry https://r publish", "npm --loglevel error install", "cargo +nightly publish", "yarn global add x",
        "yarn workspace web add x", "yarn npm publish", "uv run twine upload x", "uv run --with twine python -m twine upload x",
        "uvx twine upload x", "uv tool run twine upload x", "poetry run twine upload x", "pdm run rm x",
        "conda run -n e rm x", "docker image push x", "docker compose down -v", "docker compose -f a.yml down --volumes",
        "docker-compose -p x down -v", "gh release delete-asset v1 a.zip -y", "gh pr -R o/r merge 5",
        "gh secret remove X", "conda env remove -n x")],
    # cmd
    ["cmd", "/c", "if exist build rmdir /s /q build"], ["cmd", "/c", "if /i not exist a.txt del b"],
    ["cmd", "/c", "if defined X rd x"], ["cmd", "/c", 'if "%A%"=="b c" del x'], ["cmd", "/c", "if %A% equ 1 (del x)"],
    ["cmd", "/c", "rd/s/q build"], ["cmd", "/c", "DEL/q x"],
    # a preview option that is not one
    ["make", "-C", "n", "clean"], ["make", "-Cbin", "clean"], ["git", "merge", "-n", "x"], ["xargs", "rm", "-v"],
    ["git", "push", "--no-verify"], ["rsync", "-a", "--delete", "a/", "b/"], ["npm", "install", "--", "--dry-run"],
    ["rm", "--", "--help"], ["conda", "install", "-n", "x", "y"],
], ids=" ".join)
def test_a_hard_to_undo_command_is_seen_in_its_other_forms(argv):
    assert stage.hard_to_undo({"name": "x", "argv": argv})


@pytest.mark.parametrize("argv", [
    ["yarn", "--version"], ["yarn", "-v"], sh("command -v yarn"), sh("command -V rm"), ["rm", "--version"],
    ["pip", "install", "--help"], ["git", "push", "--help"],
    *[line.split() for line in (
        "git branch --sort -committerdate", "git tag -l --sort -creatordate", "git checkout main", "git checkout -q main",
        "git checkout -b new main", "git checkout -qb fix main", "git checkout --orphan new main", "git checkout --track o/fix",
        "git checkout -t o/fix", "git checkout HEAD~1", "git switch -c fix main", "git remote -v", "git branch -r",
        "make -n clean", "make clean -Bn", "rsync -avn --delete a/ b/", "git push -n", "git worktree prune -nv",
        "uv sync --dry-run", "brew install --dry-run x", "gh pr create --dry-run", "apt-get -s install x",
        "cargo install --list", "conda install -d x", "uv run pytest", "poetry run python x.py", "docker compose down",
        "gh pr -R o/r view 5", "cargo +nightly test", "gh api graphql -f owner=x")],
    sh("grep -rn '`git push`' docs"), sh("echo '$(rm x)'"), sh("echo a # rm x; git push"), sh("git checkout main 2>&1"),
    sh("git checkout main > log"), sh("cat > n <<EOF\nrm x\nEOF\nls"), sh("echo \\`git push\\`"), sh("echo a\\;rm b"),
    ["cmd", "/c", "if exist build dir build"], ["cmd", "/c", 'echo "a & del b"'],
], ids=" ".join)
def test_an_ordinary_command_in_those_forms_is_left_alone(argv):
    assert stage.hard_to_undo({"name": "x", "argv": argv}) == ""


@posix_only
def test_a_delete_with_escaped_brackets_is_refused_and_deletes_nothing(tmp_path, capsys):
    (tmp_path / "work").mkdir()
    (tmp_path / "work" / "x.pyc").touch()
    for item in ({"shell": r"find . \( -name x.pyc -o -name y \) -delete"},
                 {"argv": sh("# don't\nfind . -name x.pyc \\\n -delete\n# it's")}):
        code, out, err, text = stage_main(tmp_path, [{"name": "a", **item}], "run", "--allow-shell", capsys=capsys)
        assert code == 2 and "deletes: find" in err and (tmp_path / "work" / "x.pyc").exists()


@pytest.mark.parametrize("command", ["run", "steps"])
def test_one_hard_to_undo_item_refuses_the_whole_list(tmp_path, capsys, command):
    items = [ok("fine"), {"name": "tidy up", "argv": ["rm", "x"]}, {"name": "send it", "shell": "echo a && git push"}]
    code, out, err, text = stage_main(tmp_path, items, command, "--allow-shell", capsys=capsys)
    assert code == 2 and out == "" and text is None
    assert "tidy up" in err and "send it" in err and "fine" not in err and "--allow-step" in err


def test_a_step_the_user_named_runs_only_on_its_own(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(stage, "HARD_TO_UNDO", ((r"echo", "is a test"),) + stage.HARD_TO_UNDO)
    named = {"name": "named", "shell": "echo went ahead"}
    assert stage_main(tmp_path, [named], "steps", "--allow-shell", capsys=capsys)[0] == 2
    code, out, err, text = stage_main(tmp_path, [named], "steps", "--allow-shell", "--allow-step", "named", capsys=capsys)
    assert code == 0 and "went ahead" in out
    code, out, err, text = stage_main(tmp_path, [ok("tests"), named], "steps", "--allow-shell", "--allow-step", "named",
                                      capsys=capsys)
    assert code == 2 and "only step" in err and "did tests" not in out
    code, out, err, text = stage_main(tmp_path, [ok("tests")], "steps", "--allow-step", "nmaed", capsys=capsys)
    assert code == 2 and "nmaed" in err


def test_the_help_says_the_guard_is_not_a_sandbox(capsys):
    for args in (["--help"], ["run", "--help"], ["steps", "--help"]):
        with pytest.raises(SystemExit) as stopped:
            stage.main(args)
        words = " ".join(capsys.readouterr().out.split())
        assert stopped.value.code == 0 and "guard against slips, not a sandbox" in words
