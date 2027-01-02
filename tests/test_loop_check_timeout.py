import asyncio
import sys
from pathlib import Path
from types import SimpleNamespace


SCRIPTS = Path(__file__).resolve().parents[1] / "plugins" / "frontier-loadout" / "scripts"


def check_fixture(tmp_path, monkeypatch, timeout):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    from loop import Loop

    loop = object.__new__(Loop)
    loop.lane = None
    loop.out = tmp_path / "run"
    loop.a = SimpleNamespace(again=None, timeout=timeout, check=f'"{sys.executable}" verify.py')
    return loop


def test_timeout_stops_the_shell_and_its_check(tmp_path, monkeypatch):
    loop = check_fixture(tmp_path, monkeypatch, 1)
    late = tmp_path / "late.txt"
    release = tmp_path / "release.txt"
    proposal = (
        "=== FILE verify.py\n"
        "import time\nfrom pathlib import Path\n"
        "print('check started', flush=True)\n"
        f"release = Path({str(release)!r})\n"
        "for _ in range(500):\n"
        "    if release.exists():\n"
        f"        Path({str(late)!r}).touch()\n"
        "        break\n"
        "    time.sleep(0.02)\n"
    )

    async def run():
        try:
            passed, report, _, _ = await loop.test(0, 1, proposal)
        finally:
            release.touch()
        # A surviving child can write only after the check has returned.
        await asyncio.sleep(0.4)
        assert not passed and "exit 124" in report
        assert "check started" in report and "it did not end in time" in report
        assert not late.exists()

    asyncio.run(run())


def test_completed_check_is_not_held_by_inherited_output(tmp_path, monkeypatch):
    loop = check_fixture(tmp_path, monkeypatch, 0.75)
    proposal = (
        "=== FILE verify.py\n"
        "import subprocess, sys\n"
        f"subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(1.2)'], cwd={str(tmp_path.parent)!r})\n"
        "print('check completed', flush=True)\n"
    )

    async def run():
        passed, report, _, _ = await loop.test(0, 1, proposal)
        assert passed and "exit 0" in report and "check completed" in report
        assert "it did not end in time" not in report

    asyncio.run(run())
