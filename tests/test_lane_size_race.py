from contextlib import closing
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1] / "plugins/frontier-loadout/scripts"


def test_index_scan_excludes_a_file_that_grows_during_the_read(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    import lane

    project = tmp_path / "project"
    project.mkdir()
    source = project / "growing.txt"
    marker = b"required exact line\n"
    expanded = marker + b"x" * lane.BIGGEST
    source.write_bytes(marker)

    monkeypatch.setattr(lane, "home", lambda _: tmp_path / "lane")
    monkeypatch.setattr(lane, "listing", lambda _: [source.name])
    monkeypatch.setattr(lane.Held, "load", lambda *_: None)
    original_stat = Path.stat
    grew = False

    def grow_after_stat(path, *args, **kwargs):
        nonlocal grew
        result = original_stat(path, *args, **kwargs)
        if path == source and not grew:
            source.write_bytes(expanded)
            grew = True
        return result

    monkeypatch.setattr(Path, "stat", grow_after_stat)
    held = lane.Held(project, None)
    with closing(held.db), closing(held.disk):
        assert grew
        assert held.oversized == {source.name: len(expanded)}
        assert held.files == held.count == 0
        assert held.read(f"{source.name}:1-1") == [(source.name, 1, marker.decode().strip())]

        source.write_bytes(marker)
        assert held.coverage([source.name]) == [{"path": source.name, "state": "indexed"}]
        assert held.oversized == {}



def test_index_retries_a_file_locked_during_the_first_read(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    import lane

    project = tmp_path / "project"
    project.mkdir()
    source = project / "locked.txt"
    source.write_text("required line\n", encoding="utf-8")
    monkeypatch.setattr(lane, "home", lambda _: tmp_path / "lane")
    monkeypatch.setattr(lane, "listing", lambda _: [source.name])
    monkeypatch.setattr(lane.Held, "load", lambda *_: None)
    original_open = Path.open
    attempts = 0

    def fail_once(path, *args, **kwargs):
        nonlocal attempts
        if path == source:
            attempts += 1
            if attempts == 1:
                raise PermissionError("temporary lock")
        return original_open(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", fail_once)
    held = lane.Held(project, None)
    with closing(held.db), closing(held.disk):
        assert held.count == 0
        assert held.coverage([source.name]) == [{"path": source.name, "state": "indexed"}]
        assert attempts == 2
