import pytest

from test_codex_local import checkout, codex_local


def test_packet_rejects_changed_rename_source_when_names_look_like_git_headers(checkout, monkeypatch):
    root, git = checkout
    originals = ("# A.txt", "# B.txt")
    for name in originals:
        (root / name).write_bytes(b"same contents")
    git("add", "--", *originals)
    git("commit", "-qm", "identical files with hash-prefixed names")
    git("mv", "--", originals[0], "renamed.txt")
    assert codex_local.status(root)["working_tree_clean"] is False

    read_bytes = codex_local.source_bytes
    changed = False

    def change_rename_source(path, limit):
        nonlocal changed
        data = read_bytes(path, limit)
        if not changed:
            git("mv", "--", "renamed.txt", originals[0])
            git("mv", "--", originals[1], "renamed.txt")
            changed = True
        return data

    monkeypatch.setattr(codex_local, "source_bytes", change_rename_source)
    with pytest.raises(ValueError, match="checkout changed while the packet was read"):
        codex_local.payload(root, ["tracked.txt"], 5)
    assert changed

def test_status_reports_nested_untracked_files_and_packet_state_keeps_their_paths(checkout):
    root, _ = checkout
    assert codex_local.status(root)["working_tree_clean"] is True
    generated = root / "generated"
    generated.mkdir()
    scratch = generated / "first.txt"
    scratch.touch()
    assert codex_local.status(root)["working_tree_clean"] is False
    before = codex_local.checkout_state(root)
    assert b"? generated/first.txt" in before[1]
    scratch.rename(generated / "second.txt")
    assert codex_local.checkout_state(root) != before
    assert codex_local.status(root)["working_tree_clean"] is False
