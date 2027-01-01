"""Prefetch can report lane startup without replacing requested work's result."""
import subprocess
import sys
from pathlib import Path

import pytest
from test_it_works import SCRIPTS


@pytest.mark.parametrize("batch_code", [0, 1, 3])
def test_prefetch_reports_the_open_result_while_waiting(monkeypatch, tmp_path, capsys, batch_code):
    monkeypatch.syspath_prepend(str(SCRIPTS["prefetch"].parent))
    import prefetch

    calls, probes = [], []

    def run(command, **_):
        script = Path(command[2]).stem
        calls.append(script)
        if script == "lane":
            return subprocess.CompletedProcess(command, 3, stdout='{"loading": "starting", "seconds": 5}', stderr="")
        if script == "pack":
            packet = Path(command[command.index("--out") + 1])
            packet.write_text("EXACT PACKET CONTENT", encoding="utf-8")
            return subprocess.CompletedProcess(command, 0, stdout="", stderr="")
        return subprocess.CompletedProcess(command, batch_code, stdout="REQUESTED BATCH CONTENT", stderr="")

    monkeypatch.setattr(prefetch.subprocess, "run", run)
    monkeypatch.setattr(prefetch.lane, "card", lambda: [])
    monkeypatch.setattr(prefetch.lane, "post", lambda root: probes.append(root))
    monkeypatch.setattr(sys, "argv", [
        "prefetch.py", str(tmp_path), "fee.py:1-2", "--run", "echo example",
    ])

    code = prefetch.main()
    output = capsys.readouterr().out
    assert "RAM    still loading: starting" in output
    assert code == batch_code
    assert sorted(calls) == ["batch", "lane", "pack"]
    assert not probes
    assert "EXACT PACKET CONTENT" in output and "REQUESTED BATCH CONTENT" in output
