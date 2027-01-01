import importlib.util
import json
import os
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path

import pytest


HELPER = Path(__file__).resolve().parents[1] / "tools/codex_local.py"
spec = importlib.util.spec_from_file_location("codex_local", HELPER)
codex_local = importlib.util.module_from_spec(spec)
spec.loader.exec_module(codex_local)


@pytest.fixture
def checkout(tmp_path, monkeypatch):
    empty_config = tmp_path / "git-config"
    empty_config.touch()
    for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_PREFIX", "GIT_COMMON_DIR"):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(empty_config))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CONFIG_COUNT", "0")
    root = (tmp_path / "checkout").resolve()
    root.mkdir()

    def git(*args, env=None):
        return subprocess.check_output(
            ["git", "--no-optional-locks", "-C", str(root), "-c", "user.name=Fixture",
             "-c", "user.email=fixture@example.invalid", *args],
            text=True, encoding="utf-8", env=env, stderr=subprocess.PIPE,
        ).strip()

    git("init", "-q", "-b", "main")
    (root / "tracked.txt").write_bytes(b"first")
    git("add", "tracked.txt")
    git("commit", "-qm", "first revision")
    return root, git


def test_payload_uses_the_named_checkout_index(checkout, tmp_path):
    root, git = checkout
    (root / "untracked.txt").write_bytes(b"disposable fixture")
    alternate = tmp_path / "alternate-index"
    alternate.write_bytes((root / ".git/index").read_bytes())
    env = os.environ | {"GIT_INDEX_FILE": str(alternate)}
    git("add", "untracked.txt", env=env)
    assert git("ls-files", "--", "untracked.txt", env=env) == "untracked.txt"

    command = [sys.executable, "-B", str(HELPER), "payload", str(root)]
    rejected = subprocess.run([*command, "untracked.txt"], env=env, capture_output=True, text=True)
    assert rejected.returncode == 2 and not rejected.stdout
    assert "exact tracked paths" in rejected.stderr

    normal = json.loads(subprocess.check_output([*command, "tracked.txt"], env=env, text=True))
    assert normal["files"] == [{"path": "tracked.txt", "text": "first"}]
    assert normal["checkout"] == {"revision": git("rev-parse", "HEAD"), "working_tree_clean": False}
    assert not git("ls-files", "--", "untracked.txt")


@pytest.mark.parametrize("branch_switch", [False, True])
def test_payload_rejects_changes_after_reading_selected_bytes(checkout, monkeypatch, branch_switch):
    root, git = checkout
    path = root / "tracked.txt"
    if branch_switch:
        git("switch", "-qc", "other")
        path.write_bytes(b"other")
        git("commit", "-qam", "other revision")
        git("switch", "-q", "main")
    else:
        path.write_bytes(b"dirty")

    before = codex_local.payload(root, ["tracked.txt"], 5)
    assert before["files"][0]["text"] == ("first" if branch_switch else "dirty")
    assert before["checkout"]["working_tree_clean"] is branch_switch

    actual_open = Path.open
    changed = False

    @contextmanager
    def first_read(stream):
        nonlocal changed
        with stream:
            yield stream
        changed = True
        if branch_switch:
            git("switch", "-q", "other")
        else:
            path.write_bytes(b"edits")

    def open_for_read(self, mode="r", *args, **kwargs):
        stream = actual_open(self, mode, *args, **kwargs)
        return first_read(stream) if self == path and mode == "rb" and not changed else stream

    monkeypatch.setattr(Path, "open", open_for_read)
    with pytest.raises(ValueError, match="changed while the packet was read"):
        codex_local.payload(root, ["tracked.txt"], 5)
    assert changed
    after = codex_local.payload(root, ["tracked.txt"], 5)
    assert after["files"][0]["text"] == ("other" if branch_switch else "edits")
    assert after["checkout"]["revision"] == git("rev-parse", "HEAD")
