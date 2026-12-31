"""Tests for alive.py: a job is called running only after the operating system confirms its process. Offline.

Real processes only: this test process, a child that is still going and a child that has ended.
"""
import os
import subprocess
import sys

import pytest

import alive

NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
NO_SUCH_PID = str(0x7FFFFFFC)   # far above any pid a system gives out


@pytest.fixture
def run(capsys):
    def call(*argv):
        code = alive.main(list(argv))
        return code, capsys.readouterr().out
    return call


@pytest.fixture
def child():
    started = []

    def start(code):
        proc = subprocess.Popen([sys.executable, "-B", "-c", code], creationflags=NO_WINDOW)
        started.append(proc)
        return proc
    yield start
    for proc in started:
        proc.kill()
        proc.wait()


@pytest.fixture
def judge(run, monkeypatch):
    def call(path, answer=alive.RUNNING):
        monkeypatch.setattr(alive, "probe", lambda pid: answer)
        return run("4", "--output", str(path))
    return call


def test_its_own_pid_is_running_verified(run):
    assert run(str(os.getpid())) == (0, f"pid {os.getpid()}: running (verified)\n")


def test_command_line_on_this_process_exits_0():
    r = subprocess.run([sys.executable, "-I", "-B", alive.__file__, str(os.getpid())], capture_output=True,
                       text=True, creationflags=NO_WINDOW)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "running (verified)" in r.stdout


def test_a_child_is_running_until_it_ends_and_then_it_is_not(run, child):
    p = child("import time; time.sleep(60)")
    assert run(str(p.pid))[0] == 0
    p.kill()
    p.wait()
    code, out = run(str(p.pid))
    assert code == 1 and "running" not in out and "not found" in out


@pytest.mark.skipif(not os.path.exists("/proc/self/stat"), reason="needs Linux /proc")
def test_an_ended_child_nobody_collected_is_not_running(run, child):
    p = child("pass")
    os.waitid(os.P_PID, p.pid, os.WEXITED | os.WNOWAIT)   # it has ended and still holds its pid
    assert run(str(p.pid))[0] == 1


def test_wait_returns_only_when_the_job_has_ended(run, child):
    p = child("import time; time.sleep(1)")
    assert run(str(p.pid), "--wait", "--every", "0.1") == (
        0, f"pid {p.pid}: ended (it was running, verified, when the wait began)\n")
    assert p.wait(timeout=1) is not None


def test_wait_shows_the_last_line_written_while_it_waited(run, child, tmp_path):
    log = tmp_path / "run.out"
    p = child(f"import time; time.sleep(1); open({str(log)!r}, 'w').write('END ok\\n')")
    code, out = run(str(p.pid), "--wait", "--every", "0.1", "--output", str(log))
    assert code == 0 and "ended" in out and "last output line: END ok\n" in out


def test_wait_on_a_pid_that_is_not_there_exits_1_at_once(run):
    code, out = run(NO_SUCH_PID, "--wait")
    assert code == 1 and "not found" in out


def test_wait_that_loses_sight_of_the_process_is_cannot_decide_not_ended(run, monkeypatch):
    answers = iter([alive.RUNNING, "access denied"])
    monkeypatch.setattr(alive, "probe", lambda pid: next(answers))
    assert run("4", "--wait", "--every", "0") == (2, "pid 4: cannot decide (access denied)\n")


@pytest.mark.parametrize("every", ["nan", "inf", "-1", "soon", "1e300"])
def test_a_wait_step_that_is_not_a_time_is_bad_usage(run, every):
    assert run(str(os.getpid()), "--wait", "--every", every)[0] == 2


def test_a_pid_that_ended_by_itself_exits_1_and_never_says_running(run, child):
    p = child("pass")
    p.wait()
    code, out = run(str(p.pid))
    assert code == 1 and "running" not in out


def test_a_pid_no_process_has_exits_1_and_never_says_running(run):
    code, out = run(NO_SUCH_PID)
    assert code == 1 and "running" not in out


@pytest.mark.parametrize("text", ["abc", "0", "-1", "12.5", "", "1 2", str(2 ** 40), "9" * 5000])
def test_a_pid_that_cannot_be_read_exits_2_with_cannot_decide(run, text):
    code, out = run(text)
    assert code == 2 and "cannot decide" in out and "running" not in out


def _refused(pid):
    raise PermissionError("made-up refusal")


@pytest.mark.parametrize("probe", [lambda pid: "access denied", _refused])
def test_a_process_the_system_will_not_show_is_cannot_decide(run, monkeypatch, probe):
    monkeypatch.setattr(alive, "probe", probe)
    code, out = run(str(os.getpid()))
    assert code == 2 and "cannot decide" in out and "running" not in out


@pytest.mark.parametrize("answer, want", [(alive.RUNNING, 0), (alive.GONE, 1), ("", 2), ("Running", 2), (None, 2)])
def test_only_the_running_answer_exits_0(run, monkeypatch, answer, want):
    monkeypatch.setattr(alive, "probe", lambda pid: answer)
    assert run("4")[0] == want


def test_a_running_job_shows_its_last_output_line(judge, tmp_path):
    log = tmp_path / "run.out"
    log.write_bytes(b"start\n" * 30000 + b"page 7 of 9\r\n\n  \n")
    assert judge(log) == (0, "pid 4: running (verified)\nlast output line: page 7 of 9\n")


def test_a_job_with_no_output_line_is_not_proven_alive(judge, tmp_path):
    (tmp_path / "empty.out").write_bytes(b"")
    (tmp_path / "blank.out").write_bytes(b"\n \n")
    # the last two: a folder, and an unset $LOG
    for path in (tmp_path / "empty.out", tmp_path / "blank.out", tmp_path / "none.out", tmp_path, ""):
        code, out = judge(path)
        assert code == 2 and "cannot decide" in out and "running (verified)" not in out


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="needs a named pipe")
def test_a_named_pipe_is_refused_and_does_not_hang(judge, tmp_path):
    os.mkfifo(tmp_path / "pipe")
    assert judge(tmp_path / "pipe")[0] == 2


def test_an_output_line_never_proves_an_ended_job_alive(judge, tmp_path):
    (tmp_path / "run.out").write_bytes(b"END ok\n")
    code, out = judge(tmp_path / "run.out", alive.GONE)
    assert code == 1 and "running" not in out and "last output line: END ok\n" in out


@pytest.mark.parametrize("encoding", ["utf-16", "utf-16-le", "utf-16-be", "utf-8-sig"])
def test_a_windows_redirect_is_read(judge, tmp_path, encoding):
    (tmp_path / "run.out").write_bytes("first line\r\npage 7 of 9\r\n".encode(encoding))
    assert judge(tmp_path / "run.out")[1].endswith("last output line: page 7 of 9\n")


def test_colour_codes_and_control_bytes_are_dropped(judge, tmp_path):
    (tmp_path / "run.out").write_bytes(b"\x1b]0;title\x07\x1b[32mdone\x1b[0m\x08\n\x1b[0m\n")
    assert judge(tmp_path / "run.out")[1].endswith("last output line: done\n")


# Built from pieces, so that no secret scanner takes this file for a leak.
SECRETS = [
    ("using {}", "gh" + "p_" + "a1B2" * 9),
    ("using {}", "s" + "k-ant-" + "a1B2" * 9),
    ("Authorization: Bearer {}", "abc" + "DEF123" * 3),
    ("API_KEY={}", "madeup" + "value99"),
    ('{{"password": "{}"}}', "madeup" + "value99"),
    ("tool --token {} --fast", "madeup" + "value99"),
    ("clone https://me:{}@example.com/x", "madeup" + "value99"),
    ('password="{} never closed', "madeup" + "value99"),
    ('tool --token "{} never closed', "madeup" + "value99"),
    (r'{{"password": "ab\"{}"}}', "madeup" + "value99"),
    (r'{{\"password\": \"{}\"}}', "madeup" + "value99"),
]


@pytest.mark.parametrize("line, value", SECRETS)
def test_a_secret_value_in_the_last_line_is_masked(judge, tmp_path, line, value):
    (tmp_path / "run.out").write_text(line.format(value) + "\n", encoding="utf-8")
    code, out = judge(tmp_path / "run.out")
    assert code == 0 and value not in out and "<hidden>" in out


@pytest.mark.parametrize("line", ["tokens: 1200 in, 300 out", "page 7 of 9", "https://example.com/a?b=1",
                                  "wrote src/token_reader.py", "sha256 " + "ab" * 32])
def test_an_ordinary_line_is_shown_as_written(judge, tmp_path, line):
    (tmp_path / "run.out").write_text(line + "\n", encoding="utf-8")
    assert judge(tmp_path / "run.out")[1].endswith(f"last output line: {line}\n")


def test_a_line_too_long_to_mask_whole_is_not_shown(judge, tmp_path):
    (tmp_path / "run.out").write_bytes(b"x" * (alive.TAIL + 10) + b"\n")
    code, out = judge(tmp_path / "run.out")
    assert code == 0 and "xxxx" not in out and "not shown" in out


@pytest.mark.parametrize("line", ["-" * 60000, "-a" * 30000])
def test_a_long_line_of_dashes_does_not_hang(tmp_path, line):
    (tmp_path / "run.out").write_text(line + "\n", encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-B", alive.__file__, str(os.getpid()), "--output",
                        str(tmp_path / "run.out")], capture_output=True, timeout=20, creationflags=NO_WINDOW)
    assert r.returncode == 0


def test_a_mark_that_turns_text_around_is_dropped(judge, tmp_path):
    (tmp_path / "run.out").write_text("a\u202eb\n", encoding="utf-8")
    assert judge(tmp_path / "run.out")[1].endswith("last output line: ab\n")
