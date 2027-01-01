import hashlib
import importlib.util
import io
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from types import SimpleNamespace


def test_wave_only_records_complete_first_transfers(tmp_path, monkeypatch):
    script = Path(__file__).resolve().parents[1] / "plugins/frontier-loadout/scripts/wave.py"
    spec = importlib.util.spec_from_file_location("loadout_wave", script)
    wave = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(wave)

    data = bytes(range(256)) * 512
    offset = len(data) - 1024
    paths = ("continued.bin", "whole.bin")
    asked = []
    checkout = tmp_path / "checkout"
    (checkout / ".git").mkdir(parents=True)
    (checkout / ".git/wave").touch()
    (checkout / "continued.bin.part").write_bytes(data[:offset])
    kept = tmp_path / "state/line.json"
    digest = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    tree = {"tree": [dict(type="blob", mode="100644", size=len(data), sha=digest, path=name) for name in paths]}

    class Raw(BaseHTTPRequestHandler):
        def do_GET(self):
            name = self.path.rsplit("/", 1)[-1]
            requested = self.headers.get("Range")
            asked.append((name, requested))
            body = data[:1] if requested == "bytes=0-0" else data[offset:] if requested else data
            self.send_response(206 if requested else 200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *_):
            pass

    def command(args, **_):
        if "api" in args:
            stdout = json.dumps(tree).encode()
        elif "rev-parse" in args:
            stdout = b"0123456"
        else:
            stdout = b""
        return SimpleNamespace(returncode=0, stdout=stdout, stderr=b"")

    monkeypatch.setattr(wave, "KEPT", kept)
    monkeypatch.setattr(wave.subprocess, "run", command)
    monkeypatch.setattr(sys, "argv", ["wave.py", "me/project", "--to", str(checkout), "--at-once", "1"])
    monkeypatch.setattr(sys, "stdout", io.TextIOWrapper(io.BytesIO(), encoding="utf-8"))
    with ThreadingHTTPServer(("127.0.0.1", 0), Raw) as server:
        monkeypatch.setattr(wave, "RAW", f"http://127.0.0.1:{server.server_port}")
        monkeypatch.setenv("NO_PROXY", "127.0.0.1")
        monkeypatch.setenv("no_proxy", "127.0.0.1")
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            assert wave.main() == 0
        finally:
            server.shutdown()
            thread.join()

    assert asked == [("whole.bin", "bytes=0-0"), ("continued.bin", f"bytes={offset}-"), ("whole.bin", None)]
    assert all((checkout / name).read_bytes() == data for name in paths)
    samples = json.loads(kept.read_text(encoding="utf-8"))[str(len(data).bit_length())]
    assert len(samples) == 1
    assert samples[0][0] == len(data)
