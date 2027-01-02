import csv
import os
import subprocess

import pytest

from test_it_works import shop


@pytest.fixture
def worker_shop(shop):
    (shop.tmp / "bin/stub.py").write_text(
        'import json, os, sys, time\n'
        'from pathlib import Path\n'
        'sys.stdin.read()\n'
        'Path("worker.pid").write_text(str(os.getpid()))\n'
        'print(json.dumps(dict(type="result", result="verified marker", total_cost_usd=0.01)), flush=True)\n'
        'if Path.cwd().name == "linger": time.sleep(30)\n',
        encoding="utf-8",
    )
    return shop


def test_doers_collects_the_final_result_and_reaps_a_lingering_worker(worker_shop):
    folder = worker_shop.tmp / "linger"
    folder.mkdir()
    out = worker_shop("doers", "collect a report", "--timeout", "5", "--folders", folder)
    assert "verified marker" in out and "US$0.01" in out
    assert (folder / "REPORT.md").read_text(encoding="utf-8") == "verified marker"

    pid = int((folder / "worker.pid").read_text(encoding="utf-8"))
    if os.name == "nt":
        listing = subprocess.check_output(
            ["tasklist", "/FI", f"PID eq {pid}", "/FO", "CSV", "/NH"],
            text=True, timeout=10, creationflags=subprocess.CREATE_NO_WINDOW,
        )
        assert not any(len(row) > 1 and row[1] == str(pid) for row in csv.reader(listing.splitlines()))
    else:
        with pytest.raises(ProcessLookupError):
            os.kill(pid, 0)


def test_doers_reports_a_launch_error_and_collects_the_other_worker(worker_shop):
    good, missing = (worker_shop.tmp / name for name in ("good", "missing"))
    good.mkdir()
    out = worker_shop("doers", "collect a report", "--folders", good, missing, code=1)
    assert "could not start worker" in out and str(missing) in out
    assert (good / "REPORT.md").read_text(encoding="utf-8") == "verified marker"
