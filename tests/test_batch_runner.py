import os
import subprocess
import sys
from pathlib import Path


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
