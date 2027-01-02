import errno
import os
import subprocess
import sys
from contextlib import suppress
from pathlib import Path

import pytest


BATCH = Path(__file__).resolve().parents[1] / "plugins/frontier-loadout/scripts/batch.py"
SHELL = "cmd" if os.name == "nt" else "sh"


def test_batch_runner_exits_with_control_pipe_still_open(tmp_path):
    said = tmp_path / "said"
    env = {**os.environ, "FRONTIER_BATCH": str(tmp_path)}
    with said.open("wb") as output:
        with subprocess.Popen(
            [sys.executable, "-B", "-S", str(BATCH), "--shell", SHELL, "echo quick"],
            cwd=tmp_path, env=env, stdin=subprocess.PIPE, stdout=output, stderr=subprocess.STDOUT,
        ) as runner:
            try:
                code = runner.wait(timeout=10)
            finally:
                if runner.poll() is None:
                    runner.kill()

    report = said.read_text(encoding="utf-8")
    assert "1 passed" in report and "\nquick\n" in report
    assert (tmp_path / "exit").read_text(encoding="utf-8") == "0"
    assert code == 0, (code, report)


def test_batch_handoff_keeps_running_and_more_collects_the_result(tmp_path):
    if os.name == "nt":
        (tmp_path / "slow.cmd").write_text(
            "@echo off\n"
            "for /l %%i in (1,1,20) do (\n"
            "    if exist release (echo collected & exit /b 0)\n"
            "    ping -n 2 127.0.0.1 >nul\n"
            ")\n"
            "exit /b 1\n",
            encoding="utf-8",
        )
        slow = "call slow.cmd"
    else:
        (tmp_path / "slow.sh").write_text(
            "attempts=0\n"
            "while [ \"$attempts\" -lt 200 ]; do\n"
            "    if test -f release; then echo collected; exit 0; fi\n"
            "    attempts=$((attempts + 1))\n"
            "    sleep 0.1\n"
            "done\n"
            "exit 1\n",
            encoding="utf-8",
        )
        slow = "sh slow.sh"

    env = {**os.environ, "TMPDIR": str(tmp_path), "TEMP": str(tmp_path), "TMP": str(tmp_path)}
    env.pop("FRONTIER_BATCH", None)

    def call(*args):
        return subprocess.run(
            [sys.executable, "-B", str(BATCH), *args], cwd=tmp_path, env=env,
            capture_output=True, text=True, encoding="utf-8", timeout=15,
        )

    try:
        first = call("--shell", SHELL, "--deadline", "0.05", slow)
        assert first.returncode == 3, first.stdout + first.stderr
        assert "--more" in first.stdout and "\ncollected\n" not in first.stdout
        batch_dir, = tmp_path.glob("batch-*")
    finally:
        (tmp_path / "release").touch()

    later = call("--deadline", "10", "--more", str(batch_dir))
    assert later.returncode == 0, later.stdout + later.stderr
    assert "\ncollected\n" in later.stdout and "1 passed" in later.stdout
    assert not batch_dir.exists()



@pytest.mark.parametrize("empty_acknowledgement", [False, True])
def test_batch_collects_results_that_finish_during_handoff(tmp_path, monkeypatch, capsys, empty_acknowledgement):
    monkeypatch.syspath_prepend(str(BATCH.parent))
    from batch import watch

    (tmp_path / "said").touch()

    class Runner:
        def __init__(self):
            self.stdin = self
            self.handing_off = self.checked_handoff = False

        def poll(self):
            if self.checked_handoff:
                self.finish()
            self.checked_handoff = self.handing_off
            return None

        def write(self, message):
            assert message == b"go on"

        def flush(self):
            if empty_acknowledgement:
                (tmp_path / "now").write_bytes(b'{"going": {}, "waiting": 0}')
                self.handing_off = True
            else:
                self.finish()

        def finish(self):
            (tmp_path / "said").write_bytes(b"finished during handoff\n")
            (tmp_path / "exit").write_text("0", encoding="utf-8")

    assert watch(str(tmp_path), 0, Runner()) == 0
    assert capsys.readouterr().out == "finished during handoff\n"


def test_batch_collects_completion_when_the_control_pipe_closes(tmp_path, monkeypatch, capsys):
    monkeypatch.syspath_prepend(str(BATCH.parent))
    from batch import watch

    (tmp_path / "said").touch()
    program = (
        "from pathlib import Path\n"
        "from time import sleep\n"
        "while not Path('release').is_file(): sleep(0.005)\n"
        "Path('said').write_bytes(b'finished before pipe flush\\n')\n"
        "Path('exit').write_text('0', encoding='utf-8')\n"
    )

    with subprocess.Popen(
        [sys.executable, "-B", "-c", program], cwd=tmp_path, stdin=subprocess.PIPE,
    ) as child:
        class Runner:
            poll = child.poll

            def __init__(self):
                self.stdin = self

            def write(self, message):
                child.stdin.write(message)

            def flush(self):
                (tmp_path / "release").touch()
                assert child.wait(timeout=5) == 0
                child.stdin.flush()

        try:
            assert watch(str(tmp_path), 0, Runner()) == 0
            assert capsys.readouterr().out == "finished before pipe flush\n"
        finally:
            if child.poll() is None:
                child.kill()
            with suppress(OSError):
                child.stdin.close()


def test_batch_does_not_ignore_unexpected_control_pipe_errors(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(BATCH.parent))
    from batch import watch

    (tmp_path / "said").touch()

    class Runner:
        def __init__(self):
            self.stdin = self

        def poll(self):
            return None

        def write(self, message):
            raise OSError(errno.EACCES, "control write failed")

    with pytest.raises(OSError, match="control write failed"):
        watch(str(tmp_path), 0, Runner())
