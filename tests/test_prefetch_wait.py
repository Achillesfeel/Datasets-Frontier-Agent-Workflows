"""Prefetch can report lane startup without replacing requested work's result."""
import subprocess
import sys
from pathlib import Path

import pytest
from test_it_works import SCRIPTS, shop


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


def test_prefetch_reuses_the_ready_open_reply(shop):
    import hashlib
    import json
    import threading
    from http.server import BaseHTTPRequestHandler, HTTPServer

    calls = []
    state = {
        "files": 3, "ram_mb": 0.12, "search": "words", "skipped_large": 1,
    }

    class Holder(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            calls.append(body)
            self.send_response(200)
            self.end_headers()
            self.wfile.write(json.dumps(state).encode())

        def log_message(self, *_):
            pass

    key = "test-holder"
    folder = shop.tmp / ".frontier" / "lanes" / hashlib.sha256(str(shop.root.resolve()).encode()).hexdigest()[:12]
    folder.mkdir(parents=True)
    with HTTPServer(("127.0.0.1", 0), Holder) as server:
        (folder / "live.json").write_text(json.dumps({"port": server.server_port, "key": key}), encoding="utf-8")
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            out = shop("prefetch", shop.root, "tax.py:1-2", "--read", "shop.py")
        finally:
            server.shutdown()
            thread.join(timeout=5)

    assert calls == [{"key": key}]
    assert "3 files held, 0.12 MB" in out
    assert "Files above the size limit in the last index scan: 1." in out
    assert "## tax.py:1-2" in out and "from tax import tax" in out


@pytest.mark.parametrize(("status", "detail"), [
    ('{"broken": "could not load the index"}', "could not load the index"),
    ("not open. log.txt", "not open. log.txt"),
])
def test_prefetch_reports_open_failure_with_available_reads(shop, status, detail, monkeypatch, capsys):
    monkeypatch.syspath_prepend(str(SCRIPTS["prefetch"].parent))
    import prefetch

    def run(command, **_):
        if Path(command[2]).stem == "lane":
            return subprocess.CompletedProcess(command, 1, stdout=status, stderr="")
        return subprocess.CompletedProcess(command, 0, stdout="READ CONTENT", stderr="")

    def extra_probe(*_):
        pytest.fail("Prefetch started a second holder request")

    monkeypatch.setattr(prefetch.subprocess, "run", run)
    monkeypatch.setattr(prefetch.lane, "post", extra_probe)
    monkeypatch.setattr(prefetch.lane, "card", lambda: [])
    monkeypatch.setattr(sys, "argv", [
        "prefetch.py", str(shop.root), "--read", "shop.py",
    ])

    assert prefetch.main() == 1
    output = capsys.readouterr().out
    assert f"RAM    NOT HELD: {detail}" in output and "READ CONTENT" in output
