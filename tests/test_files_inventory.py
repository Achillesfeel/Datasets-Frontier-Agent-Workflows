import subprocess
import sys
from pathlib import Path

import pytest


FILES = Path(__file__).resolve().parents[1] / "plugins/frontier-loadout/scripts/files.py"


def call(*args):
    return subprocess.run(
        [sys.executable, "-B", str(FILES), *map(str, args)],
        capture_output=True, text=True, encoding="utf-8", timeout=15,
    )


def test_compare_matches_renamed_empty_files(tmp_path):
    folder = tmp_path / "here"
    other = tmp_path / "there"
    folder.mkdir()
    other.mkdir()
    (folder / "empty.txt").touch()
    (folder / "unique.txt").write_bytes(b"here")
    renamed = other / "renamed.txt"
    renamed.touch()

    result = call(folder, "--against", other)

    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == [
        f"1 of 2 files are also in {other}", "1 are only here:", "unique.txt",
    ]

    renamed.unlink()
    result = call(folder, "--against", other)
    assert result.returncode == 0, result.stderr
    assert "0 of 2 files are also in" in result.stdout
    assert set(result.stdout.splitlines()[2:]) == {"empty.txt", "unique.txt"}


@pytest.mark.parametrize("compare", [False, True])
def test_missing_folder_reports_an_error(tmp_path, compare):
    missing = tmp_path / "missing"
    result = call(tmp_path, "--against", missing) if compare else call(missing)

    assert result.returncode == 2
    assert f"not a directory: {missing}" in result.stderr
    assert not result.stdout
