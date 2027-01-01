import importlib.util
from pathlib import Path
from types import SimpleNamespace

import pytest


def test_a_stalled_wave_read_uses_the_remaining_transfer_time(tmp_path, monkeypatch):
    script = Path(__file__).resolve().parents[1] / "plugins/frontier-loadout/scripts/wave.py"
    spec = importlib.util.spec_from_file_location("loadout_wave", script)
    wave = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(wave)

    elapsed = 0.0
    allowance = 1.0
    attempted = []

    def time_left(seconds):
        nonlocal allowance
        allowance = seconds

    class Download:
        status = 200
        fp = SimpleNamespace(raw=SimpleNamespace(_sock=SimpleNamespace(settimeout=time_left)))

        def __enter__(self):
            return self

        def __exit__(self, *_):
            pass

        def read1(self, _):
            nonlocal elapsed
            attempted.append(allowance)
            if len(attempted) == 1:
                elapsed += 0.8
                return b"a" * 5000
            elapsed += allowance
            raise TimeoutError

    monkeypatch.setattr(wave, "time", SimpleNamespace(time=lambda: elapsed, monotonic=lambda: elapsed))
    monkeypatch.setattr(wave.urllib.request, "urlopen", lambda *args, **kwargs: Download())
    ok, received, took = wave.fetch("http://localhost/file", {"path": "file", "size": 10000},
                                    tmp_path, 1.0, "")
    assert not ok and received == 5000
    assert took == pytest.approx(1.0)
    assert attempted == pytest.approx([1.0, 0.2])
    assert (tmp_path / "file.part").read_bytes() == b"a" * 5000
