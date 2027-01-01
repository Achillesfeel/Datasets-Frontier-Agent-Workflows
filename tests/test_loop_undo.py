import hashlib
import json
from pathlib import Path
import subprocess
import sys


LOOP = Path(__file__).resolve().parents[1] / "plugins/frontier-loadout/scripts/loop.py"


def test_undo_leaves_later_edits_and_deletions(tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    run = tmp_path / "run"
    files = run / "files"
    files.mkdir(parents=True)
    existing = ("edited.txt", "deleted.txt", "unchanged.txt")
    new = ("new-edited.txt", "new-unchanged.txt")
    original = b"before the run\n"
    applied = b"from the run\n"
    later = b"later work\r\n"

    for name in existing:
        (project / name).write_bytes(original)
    for name in (*existing, *new):
        (files / name).write_bytes(applied)
    (run / "run.json").write_text(json.dumps({"root": str(project)}), encoding="utf-8")
    (run / "was.json").write_text(
        json.dumps({name: hashlib.sha256(original).hexdigest() for name in existing}),
        encoding="utf-8",
    )
    command = [sys.executable, "-B", str(LOOP), "--apply", str(run)]
    subprocess.run(command, capture_output=True, check=True, timeout=15)
    assert {p.name: p.read_bytes() for p in project.iterdir()} == dict.fromkeys((*existing, *new), applied)

    (project / "edited.txt").write_bytes(later)
    (project / "deleted.txt").unlink()
    (project / "new-edited.txt").write_bytes(later)

    undo = subprocess.run([*command, "--undo"], capture_output=True, text=True, encoding="utf-8", timeout=15)

    assert {p.name: p.read_bytes() for p in project.iterdir()} == {
        "edited.txt": later,
        "new-edited.txt": later,
        "unchanged.txt": original,
    }
    assert undo.returncode == 1, undo.stdout + undo.stderr
    refused = [line for line in undo.stdout.splitlines() if line.startswith("LEFT")]
    for name in ("deleted.txt", "edited.txt", "new-edited.txt"):
        assert any(f"{project / name} " in line for line in refused), undo.stdout
    assert "put back " + str(project / "unchanged.txt") in undo.stdout
    assert "taken out " + str(project / "new-unchanged.txt") in undo.stdout
