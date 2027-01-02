import hashlib
import json
from pathlib import Path
import subprocess
import sys


LOOP = Path(__file__).resolve().parents[1] / "plugins/frontier-loadout/scripts/loop.py"


def make_run(tmp_path, **outputs):
    project = tmp_path / "project"
    project.mkdir()
    run = tmp_path / "run"
    files = run / "files"
    for name, contents in outputs.items():
        output = files / name
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(contents)
    (run / "run.json").write_text(json.dumps({"root": str(project)}), encoding="utf-8")
    return project, run


def run_loop(run, *options):
    return subprocess.run(
        [sys.executable, "-B", str(LOOP), "--apply", str(run), *options],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=15,
    )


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


def test_partial_apply_undo_preserves_an_unapplied_matching_file(tmp_path):
    project, run = make_run(tmp_path, **{
        "a-applied.txt": b"created",
        "b-blocked/child.txt": b"blocked",
        "y-applied.txt": b"also created",
        "z-user.txt": b"matching proposal",
    })
    (project / "b-blocked").write_bytes(b"blocking file")
    (project / "z-user.txt").write_bytes(b"matching proposal")

    applied = run_loop(run)
    assert applied.returncode == 1 and "conflicts with" in applied.stdout, applied
    assert (project / "a-applied.txt").read_bytes() == b"created"
    assert (project / "y-applied.txt").read_bytes() == b"also created"

    undone = run_loop(run, "--undo")
    assert undone.returncode == 1, undone
    assert not (project / "a-applied.txt").exists()
    assert not (project / "y-applied.txt").exists()
    assert (project / "b-blocked").read_bytes() == b"blocking file"
    assert (project / "z-user.txt").read_bytes() == b"matching proposal"
    assert f"{project / 'z-user.txt'} has no recorded application" in undone.stdout


def test_create_retry_and_undo_are_tied_to_the_destination(tmp_path):
    project, run = make_run(tmp_path, **{"new.txt": b"new"})
    alternate = tmp_path / "alternate"
    alternate.mkdir()
    (alternate / "new.txt").write_bytes(b"new")

    applied = run_loop(run)
    assert applied.returncode == 0 and "new" in applied.stdout, applied
    assert (project / "new.txt").read_bytes() == b"new"
    retry = run_loop(run)
    assert retry.returncode == 0 and "unchanged" in retry.stdout, retry

    other = run_loop(run, "--undo", "--root", str(alternate))
    assert other.returncode == 1 and "has no recorded application" in other.stdout, other
    assert (alternate / "new.txt").read_bytes() == b"new"

    (run / "files" / "new.txt").write_bytes(b"proposal changed after application")
    undone = run_loop(run, "--undo")
    assert undone.returncode == 0 and "taken out" in undone.stdout, undone
    assert not (project / "new.txt").exists()


def test_apply_preserves_a_removed_baseline_file(tmp_path):
    project, run = make_run(tmp_path, **{"removed.txt": b"result", "new.txt": b"new"})
    (run / "was.json").write_text(json.dumps({
        "removed.txt": hashlib.sha256(b"before").hexdigest(),
    }), encoding="utf-8")

    applied = run_loop(run)
    assert applied.returncode == 1 and f"LEFT     {project / 'removed.txt'}" in applied.stdout, applied
    assert not (project / "removed.txt").exists()
    assert (project / "new.txt").read_bytes() == b"new"


def test_undo_for_a_legacy_run_leaves_a_matching_file(tmp_path):
    project, run = make_run(tmp_path, **{"old.txt": b"applied"})
    (project / "old.txt").write_bytes(b"applied")
    (run / "before").mkdir()
    (run / "before" / "old.txt").write_bytes(b"original")

    undone = run_loop(run, "--undo")
    assert undone.returncode == 1 and "has no recorded application" in undone.stdout, undone
    assert (project / "old.txt").read_bytes() == b"applied"



def test_apply_leaves_a_redirected_destination_outside_the_checkout(tmp_path):
    project, run = make_run(tmp_path, **{"linked/new.txt": b"outside", "local.txt": b"inside"})
    outside = tmp_path / "outside"
    outside.mkdir()
    link = project / "linked"
    if sys.platform == "win32":
        subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(outside)],
                       check=True, capture_output=True, timeout=15)
    else:
        link.symlink_to(outside, target_is_directory=True)

    result = run_loop(run)
    assert result.returncode == 1 and "points outside the project" in result.stdout, result
    assert (project / "local.txt").read_bytes() == b"inside"
    assert list(outside.iterdir()) == []


def test_apply_leaves_edits_and_new_files_saved_during_staging(tmp_path, monkeypatch, capsys):
    monkeypatch.syspath_prepend(str(LOOP.parent))
    import loop

    project, run = make_run(tmp_path, **{
        "a-existing.txt": b"revision",
        "b-new.txt": b"proposed new file",
        "c-independent.txt": b"independent output",
    })
    (project / "a-existing.txt").write_bytes(b"original")
    (run / "was.json").write_text(json.dumps({
        "a-existing.txt": hashlib.sha256(b"original").hexdigest(),
    }), encoding="utf-8")

    copy = loop.shutil.copy2

    def save_as_stage_finishes(source, destination):
        result = copy(source, destination)
        if Path(destination).parent.parent == project and Path(source).name != "c-independent.txt":
            (project / Path(source).name).write_bytes(b"saved by the editor")
        return result

    monkeypatch.setattr(loop.shutil, "copy2", save_as_stage_finishes)
    assert loop.apply_files(run, project, False) == 1
    assert capsys.readouterr().out.count("changed while") == 2
    assert (project / "a-existing.txt").read_bytes() == b"saved by the editor"
    assert (project / "b-new.txt").read_bytes() == b"saved by the editor"
    assert (project / "c-independent.txt").read_bytes() == b"independent output"

    assert loop.apply_files(run, project, True) == 1
    assert (project / "a-existing.txt").read_bytes() == b"saved by the editor"
    assert (project / "b-new.txt").read_bytes() == b"saved by the editor"
    assert not (project / "c-independent.txt").exists()


def test_undo_leaves_an_edit_saved_during_restore(tmp_path, monkeypatch, capsys):
    monkeypatch.syspath_prepend(str(LOOP.parent))
    import loop

    project, run = make_run(tmp_path, **{"file.txt": b"revision", "independent.txt": b"new"})
    destination = project / "file.txt"
    destination.write_bytes(b"original")
    (run / "was.json").write_text(json.dumps({
        "file.txt": hashlib.sha256(b"original").hexdigest(),
    }), encoding="utf-8")
    assert loop.apply_files(run, project, False) == 0

    copy = loop.shutil.copy2

    def save_as_restore_finishes(source, staged):
        result = copy(source, staged)
        destination.write_bytes(b"later editor save")
        return result

    monkeypatch.setattr(loop.shutil, "copy2", save_as_restore_finishes)
    assert loop.apply_files(run, project, True) == 1
    assert "changed while" in capsys.readouterr().out
    assert destination.read_bytes() == b"later editor save"
    assert not (project / "independent.txt").exists()

    monkeypatch.setattr(loop.shutil, "copy2", copy)
    destination.write_bytes(b"revision")
    assert "put back" in run_loop(run, "--undo").stdout
    assert destination.read_bytes() == b"original"
