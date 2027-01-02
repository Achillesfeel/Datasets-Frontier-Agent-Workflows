"""Exercise Build and Apply through their public commands at saved resume boundaries."""
from __future__ import annotations

import hashlib
import json

from test_it_works import shop


def saved_build(shop, *, wired=False):
    run = shop.tmp / "build"
    piece_files = run / "pieces" / "part" / "files"
    piece_files.mkdir(parents=True)
    (piece_files / "example.txt").write_bytes(b"proposed\n")
    state = {
        "ask": "Update the example",
        "root": str(shop.root),
        "check": None,
        "pieces": 1,
        "usd": 0.0,
        "paid": {},
        "seconds": 0.0,
        "steps": ["7 verify: all pieces hold"],
        "made": {"part": "passed"},
        "attacks": {},
        "unseen": [],
        "together": "One example",
        "plan": [{"id": "part"}],
        "attacked": True,
        "patched": True,
        "verified": True,
    }
    if wired:
        state["wired"] = True
        state["steps"].append("8 wire in: 1 file")
        (run / "files").mkdir()
        (run / "files" / "example.txt").write_bytes(b"proposed\n")
        (run / "run.json").write_text(json.dumps({"root": str(shop.root)}), encoding="utf-8")
        (run / "was.json").write_text(
            json.dumps({"example.txt": hashlib.sha256(b"original\n").hexdigest()}),
            encoding="utf-8",
        )
    (run / "state.json").write_text(json.dumps(state), encoding="utf-8")
    return run


def test_resume_before_legacy_integration_cannot_apply_over_live_file(shop):
    live = shop.root / "example.txt"
    live.write_bytes(b"edit after the original build started\n")
    run = saved_build(shop)

    assert "sum up" in shop("build", "--go-on", run)
    assert (run / "files" / "example.txt").read_bytes() == b"proposed\n"
    shop("loop", "--apply", run, code=1)
    assert live.read_bytes() == b"edit after the original build started\n"


def test_resume_after_wire_in_emits_handover_once(shop):
    run = saved_build(shop, wired=True)

    resumed = shop("build", "--go-on", run)
    assert sum("hand over" in line and "--apply" in line for line in resumed.splitlines()) == 1
    resumed_again = shop("build", "--go-on", run)
    assert not any("hand over" in line for line in resumed_again.splitlines())
    report = (run / "JOB.md").read_text(encoding="utf-8")
    assert sum("hand over" in line and "--apply" in line for line in report.splitlines()) == 1
