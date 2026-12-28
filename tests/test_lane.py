"""Tests for lane.py. Offline."""
import argparse
import ast
import builtins
import codecs
import contextlib
import ctypes
import errno
import io
import json
import os
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import threading
import time
import types
import unicodedata
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path, PurePosixPath
from types import SimpleNamespace
from unittest import mock
from unittest.mock import patch

import pytest

import lane
import packet

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/datasets-frontier-prefetch/scripts"


def test_open_refuses_mean_suffix(tmp_path, monkeypatch, capsys):
    root = tmp_path / "root"
    root.mkdir()
    (root / "a.py").write_text("x = 1\n", encoding="utf-8")
    where = tmp_path / "lane"
    monkeypatch.setenv("PREFETCH_MODEL_DIR", str(tmp_path / "models" / "jina-code@mean"))
    code = lane.main(["open", str(root), str(where)])
    out = json.loads(capsys.readouterr().out)
    assert code == lane.EXIT_USAGE, out
    assert "@mean" in out["error"] and "cls" in out["error"]
    assert not (where / "LANE.json").exists()


def test_lane_inside_root_typed_another_way(tmp_path, monkeypatch):
    def fold(p):
        return unicodedata.normalize("NFC", os.fspath(p)).casefold()

    # Stand-in for a volume that ignores case (and accent form), as the default macOS one does: two spellings, one folder.
    monkeypatch.setattr(lane.os.path, "samefile", lambda a, b: fold(a) == fold(b))
    root = tmp_path / "caf\u00e9"
    (root / "lane").mkdir(parents=True)
    # pathlib on Windows folds case itself, so the second spelling is the one that shows the fault there.
    for typed in ("Caf\u00e9", "cafe\u0301"):
        prefix = lane.lane_prefix(root, tmp_path / typed / "lane")
        assert prefix == "lane", f"{typed!r}: a lane inside ROOT was taken as outside it"
        assert lane.in_lane("lane/LANE.json", prefix)


class Entry(ctypes.Structure):
    _fields_ = [("size", ctypes.c_uint32), ("pid", ctypes.c_uint32), ("parent", ctypes.c_uint32)]


def test_unopenable_older_process_not_blamed(monkeypatch):
    pid_at = 80 if ctypes.sizeof(ctypes.c_void_p) == 8 else 68      # UniqueProcessId; CreateTime is at 32

    def left(start_of_4, status=0):
        dead, rows, sizes = set(), [], []

        def next_row(snap, ref):
            if not rows:
                return 0
            ref._obj.pid, ref._obj.parent = rows.pop(0)
            return 1

        def first_row(snap, ref):
            rows[:] = [(100, 1), (4, 100)]      # process 4 names the holder, 100, as its parent
            return next_row(snap, ref)

        def query(kind, buf, size, needed):
            sizes.append(size)
            if status:
                return status
            if len(sizes) == 1:
                return 0xC0000004 - (1 << 32)      # too small: ask again with more room
            for at, following, pid, born in ((0, 256, 100, 1000), (256, 0, 4, start_of_4)):
                struct.pack_into("<I", buf, at, following)
                struct.pack_into("<q", buf, at + 32, born)
                struct.pack_into("<I", buf, at + pid_at, pid)
            return 0

        k = types.SimpleNamespace(
            CreateToolhelp32Snapshot=lambda flags, pid: 1, Process32FirstW=first_row, Process32NextW=next_row,
            OpenProcess=lambda access, inherit, pid: 0 if pid == 4 else pid,      # denied whatever access is asked for
            TerminateProcess=lambda handle, code: dead.add(handle) or 1,
            WaitForSingleObject=lambda handle, ms: 0 if handle in dead else 258, CloseHandle=lambda handle: 1)
        monkeypatch.setattr(lane, "windows_kernel", lambda: (k, Entry))
        monkeypatch.setattr(lane, "started_at", lambda kernel, handle: 1000)
        monkeypatch.setattr(ctypes, "get_last_error", lambda: 5, raising=False)
        monkeypatch.setattr(ctypes, "WinDLL", lambda *a, **kw: types.SimpleNamespace(NtQuerySystemInformation=query), raising=False)
        return lane.stop_tree_windows(types.SimpleNamespace(pid=100, kill=lambda: None))

    monkeypatch.setattr(lane, "KILL_WAIT", 0.3)
    assert left(500) == []      # older than its supposed parent: a reused id
    assert left(2000) == [4]      # may be the holder's child: still reported
    assert left(500, status=-1) == [4]      # no start time to be had: still reported


def test_disk_check_refuses_resolved_secret_pipe_and_endless_line(tmp_path, monkeypatch):
    seen = {}

    # A name only looks_secret refuses, reached through another spelling of it.
    (tmp_path / "held.txt").write_text("hidden\n", encoding="utf-8")
    monkeypatch.setattr(packet, "looks_secret", lambda name: name == "held.txt")
    if os.name == "nt":
        typed = "held.txt."  # Windows drops the last dot; a link may need extra rights
    else:
        typed = "notes.txt"
        os.symlink(tmp_path / "held.txt", tmp_path / typed)
    seen["secret"] = lane.disk_lines(str(tmp_path), typed, [1])

    # A line longer than the limit is refused when needed, and passed over when not.
    monkeypatch.setattr(lane, "LINE_MAX", 10, raising=False)
    (tmp_path / "long.txt").write_text("a" * 55 + "\n2\n3\n4\n5\nsix\n", encoding="utf-8")
    seen["long"] = lane.disk_lines(str(tmp_path), "long.txt", [1])
    seen["after long"] = lane.disk_lines(str(tmp_path), "long.txt", [6])

    # A pipe that takes the file's place after is_file has said yes.
    pipe = tmp_path / "build.log"
    real_is_file, real_open = Path.is_file, os.open
    monkeypatch.setattr(Path, "is_file", lambda self, **k: self.name == "build.log" or real_is_file(self, **k))
    if hasattr(os, "mkfifo"):
        os.mkfifo(pipe)
    else:  # no named pipe in a folder here: the open gives the handle of a real, unnamed one
        pipe.write_text("x\n", encoding="utf-8")
        r, w = os.pipe()
        os.close(w)
        monkeypatch.setattr(os, "open", lambda f, *a, **k: r if str(f).endswith("build.log") else real_open(f, *a, **k))
    seen["pipe"] = "still waiting"

    def read_pipe():
        seen["pipe"] = lane.disk_lines(str(tmp_path), "build.log", [1])

    thread = threading.Thread(target=read_pipe, daemon=True)
    thread.start()
    thread.join(10)

    assert seen == {
        "secret": (None, "refused: outside the root, or a secret"),
        "long": ({1: None, 2: "2", 3: "3", 4: "4"}, None),        # only findings whose window holds line 1 are refused
        "after long": ({3: "3", 4: "4", 5: "5", 6: "six"}, None),
        "pipe": (None, "the file is not on disk"),
    }


def test_nul_path_row_is_not_confirmed(tmp_path, capsys):
    root, lane_dir = tmp_path / "root", tmp_path / "lane"
    root.mkdir()
    lane_dir.mkdir()
    (root / "ok.py").write_text("hello world\n", encoding="utf-8")
    (lane_dir / "LANE.json").write_text(json.dumps({"root": str(root), "state": "open"}), encoding="utf-8")
    findings = tmp_path / "findings.tsv"
    findings.write_bytes(b"a\x00b.py\t3\twords\nok.py\t1\thello world\n")
    # No LIVE.json, so every row is checked from disk. Before the fix this call raised ValueError.
    code = lane.main(["check", str(lane_dir), str(findings), "--out", str(tmp_path / "out.tsv")])
    out = json.loads(capsys.readouterr().out)
    assert code == lane.EXIT_NOT_CONFIRMED
    assert out["findings"] == 2
    bad, good = out["results"]
    assert bad["verdict"] == "NOT CONFIRMED" and bad["note"]
    assert good["path"] == "ok.py" and good["verdict"] == "CONFIRMED"


def test_form_feed_keeps_one_row(tmp_path):
    findings = tmp_path / "findings.tsv"
    body = "# a comment\r\ngnu.c\t120\tfoo\x0cbar\r\n\r\nx.py\t3\tone\u2028two\n"
    findings.write_bytes(body.encode("utf-8"))
    rows = lane.read_findings(findings)
    assert rows == [("gnu.c", 120, "foo\x0cbar"), ("x.py", 3, "one\u2028two")]


def test_check_leaves_a_silent_or_foreign_holder(tmp_path, monkeypatch, capsys):
    root, other, folder = tmp_path / "root", tmp_path / "other", tmp_path / "lane"
    root.mkdir()
    other.mkdir()
    (folder / "index").mkdir(parents=True)
    for name in ("a.txt", "b.txt"):
        (root / name).write_text("alpha\n", encoding="utf-8")
    (folder / "LANE.json").write_text(json.dumps({"root": str(root), "state": "open", "held": True}), encoding="utf-8")
    findings = tmp_path / "findings.tsv"
    n = lane.ASK_AT_ONCE

    def check(rows, live_root, answer):
        calls = []

        def fake(lane_dir, path, payload, at=False):
            calls.append(path)                        # list.append is safe between threads
            return answer(path, payload)
        monkeypatch.setattr(lane, "ask_holder", fake)
        (folder / "index" / "LIVE.json").write_text(json.dumps({"root": str(live_root), "port": 1, "token": "TEST_ONLY_A"}),
                                                    encoding="utf-8")
        findings.write_text(rows, encoding="utf-8")
        lane.main(["check", str(folder), str(findings), "--out", str(tmp_path / "out.tsv")])
        return calls, json.loads(capsys.readouterr().out)["results"]

    yes = {"confirmed": True, "found": True, "on_that_exact_line": True}

    # Silent: one batch and one status call, then the disk. Before the fix all 40 findings were asked.
    calls, got = check("a.txt\t1\talpha\n" * 40, root, lambda path, payload: None)
    assert calls == ["/confirm"] * n + ["/status"]
    assert [(r["how"], r["verdict"]) for r in got] == [("disk", "CONFIRMED")] * 40

    # It fails a whole batch but still gives its status (refusals, or a short busy spell): it is asked again.
    def refuses_b(path, payload):
        return None if payload.get("path") == "b.txt" else yes
    calls, got = check("b.txt\t1\talpha\n" * n + "a.txt\t1\talpha\n" * 12, root, refuses_b)
    assert [r["how"] for r in got] == ["disk"] * n + ["holder"] * 12
    assert calls.count("/confirm") == n + 12 and calls.count("/status") == 1

    # A holder over another root would confirm words this root does not have: it is not asked.
    calls, got = check("a.txt\t1\tbeta\n", other, lambda path, payload: yes)
    assert calls == []
    assert [(r["how"], r["verdict"]) for r in got] == [("disk", "NOT CONFIRMED")]


def test_stale_live_note_named(tmp_path, monkeypatch, capsys):
    root = tmp_path / "root"
    root.mkdir()
    box = tmp_path / "lane"
    (box / "index").mkdir(parents=True)
    (box / "count-open").mkdir()
    (box / "count-open" / "files.tsv").write_text("", encoding="utf-8")
    # This test's own pid stands for a dead holder's pid that now belongs to another, living process.
    note = box / "index" / "LIVE.json"
    note.write_text(json.dumps({"pid": os.getpid(), "root": str(root), "opening": OPENING}), encoding="utf-8")
    info = {"root": str(root), "state": "open", "held": True, "holder_pid": os.getpid(), "opened": "x", "note": ""}
    (box / "LANE.json").write_text(json.dumps(own(info)), encoding="utf-8")
    monkeypatch.setattr(lane, "ask_holder", lambda *a: None)     # nothing answers /stop
    monkeypatch.setattr(lane, "walk", lambda r: {})
    monkeypatch.setattr(lane, "STOP_WAIT", 0)
    code = lane.main(["close", str(box)])
    out = json.loads(capsys.readouterr().out)
    assert code == lane.EXIT_FAILED
    assert out["error"].startswith("holder has not stopped yet; lane remains open")
    assert str(note) in out["error"], "the user is never told that LIVE.json may be stale"
    assert json.loads((box / "LANE.json").read_text(encoding="utf-8"))["state"] == "open"


def test_close_after_lost_stop_reply(tmp_path, monkeypatch, capsys):
    root, lane_dir = tmp_path / "root", tmp_path / "lane"
    root.mkdir()
    (lane_dir / "index").mkdir(parents=True)
    (lane_dir / "count-open").mkdir()
    (lane_dir / "count-open" / "files.tsv").write_text("", encoding="utf-8")
    note = lane_dir / "index" / "LIVE.json"
    note.write_text(json.dumps({"root": str(root), "pid": 4322, "opening": OPENING}), encoding="utf-8")
    info = {"root": str(root), "lane": str(lane_dir), "opened": "2026-01-01 00:00:00", "note": "", "state": "open",
            "held": True, "holder_pid": 4321, "closed": None}
    (lane_dir / "LANE.json").write_text(json.dumps(own(info)), encoding="utf-8")

    def stop_without_reply(lane_path, path, payload, *_):
        # The holder takes /stop, removes LIVE.json and exits, but its reply never arrives.
        assert path == "/stop"
        note.unlink()
        return None

    monkeypatch.setattr(lane, "ask_holder", stop_without_reply)
    monkeypatch.setattr(lane, "has_ended", lambda pid, seen: True)
    monkeypatch.setattr(lane, "wait_for_keeper", lambda *args, **kw: True)
    monkeypatch.setattr(lane, "walk", lambda r: {})

    code = lane.main(["close", str(lane_dir)])
    out = json.loads(capsys.readouterr().out)

    assert "left LIVE.json behind" not in out.get("error", "")
    assert code == lane.EXIT_OK
    assert out["state"] == "closed" and out["holder_stopped"] is True
    assert json.loads((lane_dir / "LANE.json").read_text(encoding="utf-8"))["state"] == "closed"


def test_close_when_keeper_cannot_be_seen(tmp_path, monkeypatch, capsys):
    root, folder = tmp_path / "root", tmp_path / "lane"
    root.mkdir()
    (folder / "index").mkdir(parents=True)
    info = {"root": str(root), "lane": str(folder), "opened": "2026-01-01 00:00:00", "note": "", "state": "open",
            "held": True, "holder_pid": 4321, "closed": None}
    (folder / "LANE.json").write_text(json.dumps(own(info)), encoding="utf-8")
    lane.live_note(folder).write_text(json.dumps({"root": str(root), "pid": 4321, "opening": OPENING}), encoding="utf-8")

    def stop(lane_dir, path, payload, *_):
        # the holder answers /stop and removes its LIVE.json on the way out
        assert path == "/stop"
        lane.live_note(lane_dir).unlink()
        return {"stopping": True}

    def no_changes(lane_dir, info, refresh=True):
        return {"counts": {"added": 0, "changed": 0, "deleted": 0}, "added": [], "changed": [], "deleted": []}

    monkeypatch.setattr(lane, "ask_holder", stop)
    monkeypatch.setattr(lane, "changes", no_changes)
    # Windows does not let this login look at the keeper: neither gone nor still there
    monkeypatch.setattr(lane, "wait_for_keeper", lambda pid, seen=None, wait=5000: None)

    code = lane.main(["close", str(folder)])
    out = json.loads(capsys.readouterr().out)

    assert code == lane.EXIT_FAILED, out                 # not taken to have ended: the lane stays open, to be closed when it is known
    assert "cannot be seen" in out["error"] and "--holder-ended" in out["error"]
    assert out["holder_stopped"] is None
    assert json.loads((folder / "LANE.json").read_text(encoding="utf-8"))["state"] == "open"

    code = lane.main(["close", str(folder), "--holder-ended"])      # the user has looked, and says it has ended
    out = json.loads(capsys.readouterr().out)
    assert code == lane.EXIT_OK, out
    assert out["state"] == "closed"
    assert out["holder_stopped"] is None
    saved = json.loads((folder / "LANE.json").read_text(encoding="utf-8"))
    assert saved["state"] == "closed"
    assert saved["holder_stopped"] is None


def test_close_reports_lane_json_write_failure(tmp_path, monkeypatch, capsys):
    root = tmp_path / "root"
    root.mkdir()
    folder = tmp_path / "lane"
    (folder / "count-open").mkdir(parents=True)
    (folder / "count-open" / "files.tsv").write_text("", encoding="utf-8")
    info = {"root": str(root), "lane": str(folder), "opened": "2026-01-01 00:00:00", "note": "", "state": "open",
            "held": False, "holder_pid": None}
    (folder / "LANE.json").write_text(json.dumps(own(info)), encoding="utf-8")
    monkeypatch.setattr(lane, "walk", lambda r: {})

    def refuse(lane_dir, new_info):
        raise PermissionError(13, "in use by another process")      # no file name: the tool has to give it

    monkeypatch.setattr(lane, "write_lane", refuse)
    code = lane.main(["close", str(folder)])      # the current code lets the PermissionError out here
    out = json.loads(capsys.readouterr().out)
    assert code == lane.EXIT_FAILED
    assert "LANE.json" in out["error"]
    assert out["page"] == str(folder / "CLOSE.md")
    assert "holder_stopped" in out
    assert (folder / "CLOSE.md").is_file()
    assert json.loads((folder / "LANE.json").read_text(encoding="utf-8"))["state"] == "open"


WINDOWS = os.name == "nt"


def run(*argv):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        code = lane.main([str(a) for a in argv])
    return code, json.loads(out.getvalue())


def own_notice(lane_dir, **more):
    """LIVE.json of the lane's own holder, as status, check and changed judge one: its root, its open's word, a port and
    a token. For tests whose holder is faked: only this holder is asked."""
    info = json.loads((Path(lane_dir) / "LANE.json").read_text(encoding="utf-8"))
    note = Path(lane_dir) / "index" / "LIVE.json"
    note.parent.mkdir(exist_ok=True)
    note.write_text(json.dumps({"root": info["root"], "opening": info.get("opening"), "port": 1, "token": "TEST_ONLY_A"} | more),
                    encoding="utf-8")


def sleeper(seconds=60):
    return subprocess.Popen([sys.executable, "-I", "-c", f"import time; time.sleep({seconds})"], stdin=subprocess.DEVNULL)


OPENING = "0123456789abcdef"                          # a hand-written lane's word for its open, and so its holder's


def own(info):
    """A hand-written LANE.json as this version writes one: opened here, by this login, with a word for the open."""
    return {**info, "opening": OPENING, "opened_on": dict(zip(("key", "kind", "host"), lane.machine_key()))}


ENDED = []                                            # kept to the end of the run: see ended_pid


def ended_pid():
    proc = sleeper(0)
    proc.wait()
    ENDED.append(proc)                                # Windows gives an id out again once the last handle on it closes
    return proc.pid


class Base(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(scratch.cleanup)
        self.base = Path(scratch.name)
        self.root, self.lane, self.no_model = self.base / "root", self.base / "lane", self.base / "no model"
        self.root.mkdir()
        self.no_model.mkdir()
        (self.root / "a.py").write_text("x = 1\ny = 2\n", encoding="utf-8")
        self.note, self.page = self.lane / "index" / "LIVE.json", self.lane / "CLOSE.md"

    def open(self):
        return run("open", self.root, self.lane, "--model", self.no_model)

    def held(self, keeper, note=None):
        """An open lane that says a holder with this process id holds it, with this text in LIVE.json."""
        self.assertEqual(self.open()[0], 0)
        self.note.parent.mkdir(exist_ok=True)
        info = json.loads((self.lane / "LANE.json").read_text(encoding="utf-8"))
        if isinstance(note, dict) and "opening" not in note:
            note = {**note, "opening": info.get("opening")}       # this open's own holder: it publishes the lane's word for the open
        if note is not None:
            self.note.write_text(note if isinstance(note, str) else json.dumps(note), encoding="utf-8")
        lane.write_lane(self.lane, info | {"held": True, "holder_pid": keeper})

    def child(self):
        proc = sleeper()
        self.addCleanup(proc.wait)
        self.addCleanup(proc.kill)
        return proc

    def state(self):
        return json.loads((self.lane / "LANE.json").read_text(encoding="utf-8"))["state"]

    def findings(self, *rows):
        p = self.base / "findings.tsv"
        p.write_text("\n".join(rows) + "\n", encoding="utf-8")
        return p


class Close(Base):
    def test_a_page_that_cannot_be_written_is_reported(self):
        self.open()
        for page in (self.base / "no such folder" / "CLOSE.md", self.base):
            code, out = run("close", self.lane, "--page", page)
            self.assertEqual(code, lane.EXIT_FAILED)
            self.assertIn("closing page", out["error"])
            self.assertEqual(self.state(), "open")
        self.assertEqual(run("close", self.lane)[0], 0)

    def test_a_foreign_holder_is_refused_before_the_walk_and_the_page(self):
        self.held(ended_pid(), {"root": str(self.base)})
        mine = self.base / "mine.md"
        mine.write_text("mine", encoding="utf-8")
        with patch.object(lane, "walk", side_effect=lane.walk) as walk:
            code, _ = run("close", self.lane, "--page", mine)
        self.assertEqual(code, lane.EXIT_STATE)
        self.assertEqual(mine.read_text(encoding="utf-8"), "mine")
        self.assertEqual(walk.call_count, 0)

    def test_a_damaged_notice_is_reported(self):
        self.held(ended_pid())
        for text in ("", '{"root": ', "[]"):
            with self.subTest(text=text):
                self.note.write_text(text, encoding="utf-8")
                code, out = run("close", self.lane)
                self.assertEqual(code, lane.EXIT_FAILED)
                self.assertIn("LIVE.json", out["error"])
        self.note.write_text('{"root": 5}', encoding="utf-8")
        self.assertEqual(run("close", self.lane)[0], lane.EXIT_STATE)
        self.assertFalse(self.page.exists())

    def dead_holder(self):
        """A held lane whose holder and keeper have ended and left the notice: written after the open, as a holder's is."""
        self.held(ended_pid(), {"root": str(self.root), "pid": ended_pid(), "port": 9, "token": "t"})

    def test_a_dead_holder_is_seen_at_once_and_its_notice_is_cleared(self):
        self.dead_holder()
        with patch.object(lane, "ask_holder", return_value=None), patch.object(lane, "STOP_WAIT", 3):
            t = time.monotonic()
            code, out = run("close", self.lane)
        self.assertLess(time.monotonic() - t, 2)
        self.assertEqual((code, out["state"], out["holder_stopped"]), (0, "closed", True))
        self.assertFalse(self.note.exists())

    def test_a_dead_holders_notice_that_cannot_be_removed_is_named(self):
        self.dead_holder()
        real = Path.unlink

        def unlink(path, *args, **kwargs):
            if path.name == "LIVE.json":
                raise PermissionError(13, "in use")
            return real(path, *args, **kwargs)

        with patch.object(lane, "ask_holder", return_value=None), patch.object(Path, "unlink", unlink):
            code, out = run("close", self.lane)
        self.assertEqual(code, lane.EXIT_FAILED)
        self.assertIn("already ended", out["error"])
        self.assertIn("LIVE.json", out["error"])
        self.assertEqual(self.state(), "open")

    def test_a_notice_written_by_a_new_holder_meanwhile_is_never_removed(self):
        self.dead_holder()
        fresh = self.child()

        def ask(*args):                               # another chat starts a holder while this close is running
            self.note.write_text(json.dumps({"root": str(self.root), "pid": fresh.pid}), encoding="utf-8")

        with patch.object(lane, "ask_holder", side_effect=ask), patch.object(lane, "STOP_WAIT", 0.2):
            code, _ = run("close", self.lane)
        self.assertEqual(code, lane.EXIT_FAILED)
        self.assertEqual(json.loads(self.note.read_text(encoding="utf-8"))["pid"], fresh.pid)

    def test_a_silent_holder_that_still_runs_is_not_called_ended(self):
        proc = self.child()
        for keeper, holder in ((proc.pid, ended_pid()), (ended_pid(), proc.pid)):
            with self.subTest(keeper=keeper):
                self.held(keeper, {"root": str(self.root), "pid": holder})
                with patch.object(lane, "ask_holder", return_value=None), patch.object(lane, "STOP_WAIT", 0.2):
                    code, out = run("close", self.lane)
                self.assertEqual(code, lane.EXIT_FAILED)
                self.assertIn("has not stopped yet", out["error"])
                self.note.unlink()
                (self.lane / "LANE.json").unlink()

    @unittest.skipUnless(WINDOWS, "only Windows can wait for another process")
    def test_a_second_close_still_looks_for_the_process(self):
        proc = self.child()
        self.held(proc.pid)
        self.assertEqual(run("close", self.lane)[0], lane.EXIT_FAILED)
        self.assertEqual(self.state(), "open")
        proc.kill()
        proc.wait()
        code, out = run("close", self.lane)
        self.assertEqual((code, out["holder_stopped"]), (0, True))

    @unittest.skipUnless(WINDOWS, "only Windows can wait for another process")
    def test_a_reused_process_id_does_not_keep_the_lane_open(self):
        proc = self.child()

        def answer(_lane, path, _payload, *_):
            self.note.unlink()
            return {"stopping": True}
        self.held(proc.pid, {"root": str(self.root)})
        os.utime(self.lane / "LANE.json", (time.time() - 3600,) * 2)     # the holder ran an hour ago, the process is new
        with patch.object(lane, "ask_holder", answer):
            code, out = run("close", self.lane)
        self.assertEqual((code, out.get("holder_stopped")), (0, True))

    def test_the_page_stays_short_with_many_long_verdicts(self):
        self.open()
        for i in range(lane.PAGE_LIST + 5):
            p = self.root / f"job{i:03d}" / "VERIFY-REPORT.md"
            p.parent.mkdir()
            p.write_text("PASS " + "z" * 5000 + "\n", encoding="utf-8")
        code, out = run("close", self.lane)
        self.assertEqual(code, 0)
        self.assertEqual(len(out["verdicts"]), lane.PAGE_LIST + 5)       # the output keeps them all, whole
        self.assertEqual(len(out["verdicts"][0]["first_line"]), 5005)
        page = self.page.read_text(encoding="utf-8")
        self.assertEqual(sum(": PASS" in line for line in page.splitlines()), lane.PAGE_LIST)
        self.assertIn("and 5 more (the output of this close", page)
        self.assertLess(max(map(len, page.splitlines())), 400)


class Open(Base):
    def failed_write(self, exc):
        proc = self.child()

        def start(root, folder, *_):
            self.note.parent.mkdir(exist_ok=True)
            self.note.write_text(json.dumps({"pid": proc.pid, "opening": _[-1]}), encoding="utf-8")     # the open's word comes last
            return proc, None
        done = types.SimpleNamespace(returncode=0, stdout="", stderr="")
        real = subprocess.run
        with patch.object(lane, "missing", return_value=([], "model")), patch.object(lane, "start_holder", start), \
                patch.object(lane, "write_lane", side_effect=exc), \
                patch.object(lane.subprocess, "run", lambda cmd, **k: done if "index.py" in cmd[2] else real(cmd, **k)), \
                patch.object(lane, "stop_tree", side_effect=lambda p: (p.kill(), p.wait(), [])[2]):
            try:
                return proc, self.open()
            except BaseException as raised:
                return proc, raised

    def test_a_lane_that_cannot_be_recorded_leaves_no_holder(self):
        proc, result = self.failed_write(OSError("disk full"))
        self.assertIsNotNone(proc.poll(), "the holder still runs")
        self.assertFalse(self.note.exists())
        self.assertEqual(result[0], lane.EXIT_FAILED)
        self.assertIn("disk full", result[1]["error"])

    def test_an_interrupt_while_recording_leaves_no_holder(self):
        proc, result = self.failed_write(KeyboardInterrupt())
        self.assertIsNotNone(proc.poll(), "the holder still runs")
        self.assertIsInstance(result, KeyboardInterrupt)

    @unittest.skipUnless(WINDOWS, "elsewhere a reader does not block a replace")
    def test_a_reader_of_lane_json_delays_the_write_only(self):
        self.open()
        fh = open(self.lane / "LANE.json", encoding="utf-8")
        threading.Timer(0.3, fh.close).start()
        lane.write_lane(self.lane, {"root": str(self.root), "state": "closed"})
        self.assertEqual(self.state(), "closed")

    def test_a_second_open_during_the_first_is_refused(self):
        real, second = subprocess.run, []

        def during(cmd, **k):
            if not second:
                second.append(None)
                second[0] = self.open()
            return real(cmd, **k)
        with patch.object(lane.subprocess, "run", during):
            self.assertEqual(self.open()[0], 0)
        self.assertEqual(second[0][0], lane.EXIT_STATE)
        self.assertEqual(run("close", self.lane)[0], 0)
        self.assertEqual(self.open()[0], 0)           # the lock file left behind stops nothing

    def test_a_damaged_lane_json_is_reported(self):
        self.lane.mkdir()
        f = self.findings("a.py\t1\tx = 1")
        for body in (b"", b'{"root": ', b"[]", b"{}", b"\xff\xfe\x00"):
            (self.lane / "LANE.json").write_bytes(body)
            for argv in (["open", self.root, self.lane], ["changed", self.lane], ["check", self.lane, f],
                         ["status", self.lane], ["close", self.lane]):
                with self.subTest(body=body, command=argv[0]):
                    code, out = run(*argv)
                    self.assertEqual(code, lane.EXIT_NO_LANE)
                    self.assertIn("LANE.json", out["error"])
            self.assertEqual((self.lane / "LANE.json").read_bytes(), body)

    def test_a_lane_json_saved_by_notepad_is_read(self):
        self.open()
        p = self.lane / "LANE.json"
        p.write_bytes(b"\xef\xbb\xbf" + p.read_bytes())
        self.assertEqual(run("changed", self.lane)[0], 0)


class Check(Base):
    def setUp(self):
        super().setUp()
        self.open()

    def test_a_file_named_with_a_hash_is_checked(self):
        (self.root / "#todo.md").write_text("some words\n", encoding="utf-8")
        f = self.findings("# path\tline\tquote", "# a.py\t1\tnot a row", "#note", "a.py\t1\tx = 1", "#todo.md\t1\tother words")
        code, out = run("check", self.lane, f)
        self.assertEqual((code, out["findings"], out["confirmed"]), (lane.EXIT_NOT_CONFIRMED, 2, 1))
        self.assertEqual(run("compare", f, self.findings_b("a.py\t1\tx = 1"))[0], lane.EXIT_DIFFER)
        self.assertEqual(run("compare", out["out"], out["out"])[1]["counts"]["agree"], 2)

    def findings_b(self, *rows):
        p = self.base / "b.tsv"
        p.write_text("\n".join(rows) + "\n", encoding="utf-8")
        return p

    def test_a_link_to_a_secret_is_refused(self):
        (self.root / ".env").write_text("API_KEY=abc\n", encoding="utf-8")
        try:
            os.symlink(self.root / ".env", self.root / "notes.txt")
        except OSError:
            self.skipTest("this login may not make links")
        out = lane.confirm_on_disk(self.root, "notes.txt", 1, "API_KEY=abc")
        self.assertFalse(out["confirmed"])
        self.assertIn("secret", out["note"])

    @unittest.skipUnless(WINDOWS, "a junction is a Windows link")
    def test_a_junction_to_a_secret_folder_is_refused(self):
        import _winapi
        (self.root / ".ssh").mkdir()
        (self.root / ".ssh" / "config").write_text("KEY abc\n", encoding="utf-8")
        _winapi.CreateJunction(str(self.root / ".ssh"), str(self.root / "notes"))
        out = lane.confirm_on_disk(self.root, "notes/config", 1, "KEY abc")
        self.assertFalse(out["confirmed"])
        self.assertIn("secret", out["note"])

    @unittest.skipUnless(WINDOWS, "only Windows drops a trailing dot")
    def test_a_trailing_dot_does_not_hide_a_secret(self):
        (self.root / "server.pem").write_text("KEY abc\n", encoding="utf-8")
        (self.root / ".ssh").mkdir()
        (self.root / ".ssh" / "config").write_text("KEY abc\n", encoding="utf-8")
        for rel in ("server.pem.", "server.pem ", ".ssh./config"):
            out = lane.confirm_on_disk(self.root, rel, 1, "KEY abc")
            self.assertFalse(out["confirmed"], rel)

    def test_two_checks_in_one_second_keep_two_files(self):
        f = self.findings("a.py\t1\tx = 1")
        with patch.object(lane.time, "strftime", return_value="20260101-000000"):
            first, second = run("check", self.lane, f)[1]["out"], run("check", self.lane, f)[1]["out"]
        self.assertNotEqual(first, second)
        self.assertEqual(Path(first).name, "check-20260101-000000.tsv")
        self.assertEqual(Path(first).read_bytes(), Path(second).read_bytes())

    def test_an_output_file_that_cannot_be_written_keeps_the_results(self):
        code, out = run("check", self.lane, self.findings("a.py\t1\tx = 1"), "--out", self.base / "none" / "c.tsv")
        self.assertEqual(code, lane.EXIT_FAILED)
        self.assertEqual(out["results"][0]["verdict"], "CONFIRMED")

    def test_a_damaged_notice_falls_back_to_disk(self):
        self.note.parent.mkdir()
        for text in ("", "[]", "{}", '{"port": "x y", "token": "t"}'):
            with self.subTest(text=text):
                self.note.write_text(text, encoding="utf-8")
                code, out = run("check", self.lane, self.findings("a.py\t1\tx = 1"))
                self.assertEqual((code, out["results"][0]["how"]), (0, "disk"))
                self.assertEqual(run("status", self.lane)[1]["live"], False)

    def test_each_file_is_read_once(self):
        (self.root / "b.py").write_text("".join(f"line {n} here\n" for n in range(1, 301)), encoding="utf-8")
        f = self.findings(*(f"b.py\t{n}\tline {n} here" for n in range(300, 0, -3)), "b.py\t10\tline 20 here", "a.py\t2\ty = 2")
        opened, real = [], open

        def counted(p, *a, **k):
            opened.append(Path(p).name)
            return real(p, *a, **k)
        with patch.object(lane, "open", counted, create=True):
            code, out = run("check", self.lane, f)
        self.assertEqual(code, lane.EXIT_NOT_CONFIRMED)
        self.assertEqual([r["verdict"] for r in out["results"]], ["CONFIRMED"] * 100 + ["NOT CONFIRMED", "CONFIRMED"])
        self.assertEqual((opened.count("b.py"), opened.count("a.py")), (1, 1))

    def test_the_holder_is_asked_several_at_once_and_the_order_stays(self):
        own_notice(self.lane)
        turn, first_in, second_in, first_out = threading.Lock(), threading.Event(), threading.Event(), threading.Event()
        calls, waits = [], []

        def answer(_lane, _path, body, _at=False):
            with turn:
                calls.append(body["line"])
                mine = len(calls)
            # The first two calls swap stdout as the bridge's own redirects do, and leave in the order they came.
            # That order leaves stdout on the first one's buffer: only the tool's outer redirect puts it back.
            if mine == 1:
                with contextlib.redirect_stdout(io.StringIO()):
                    first_in.set()
                    waits.append(second_in.wait(10))  # passes only when two calls overlap
                first_out.set()
            elif mine == 2:
                waits.append(first_in.wait(10))
                with contextlib.redirect_stdout(io.StringIO()):
                    second_in.set()
                    waits.append(first_out.wait(10))
            return {"confirmed": body["line"] % 2 == 0, "found": True, "on_that_exact_line": False, "note": str(body["line"])}
        with patch.object(lane, "ask_holder", answer), contextlib.redirect_stdout(io.StringIO()) as mine:
            lane.main(["check", str(self.lane), str(self.findings(*(f"a.py\t{n}\tq" for n in range(1, 41))))])
            left = sys.stdout                         # read here: leaving this redirect would put stdout back whatever the tool did
        self.assertEqual(waits, [True, True, True])
        self.assertIs(left, mine)
        self.assertEqual([r["note"] for r in json.loads(mine.getvalue())["results"]], [str(n) for n in range(1, 41)])


class FakeKernel:
    """keep (10) has a child (20) that ends before it can be opened. Later Windows gives 20 to a stranger, whose child
    is 30. Process 40 is a true child of 20, started while 20 ran. A handle here is the process id."""
    def __init__(self, now):
        self.born = {10: now - 1000, 40: now - 500, 30: now + 600_000_000}
        self.rows, self.i, self.ended = [(20, 10), (30, 20), (40, 20)], 0, []

    def CreateToolhelp32Snapshot(self, *_):
        return 99

    def Process32FirstW(self, _, ref):
        self.i = 0
        return self.Process32NextW(_, ref)

    def Process32NextW(self, _, ref):
        if self.i == len(self.rows):
            return 0
        ref._obj.pid, ref._obj.parent = self.rows[self.i]
        self.i += 1
        return 1

    def OpenProcess(self, _access, _inherit, pid):
        if pid in self.born:
            return pid
        ctypes.set_last_error(87)
        return None

    def TerminateProcess(self, handle, _):
        self.ended.append(handle)

    def WaitForSingleObject(self, handle, _):
        return 0 if handle in self.ended else 258

    def CloseHandle(self, _):
        return 1


@unittest.skipUnless(WINDOWS, "the Windows way to end a process tree")
class StopTree(unittest.TestCase):
    def test_a_stranger_with_a_reused_parent_id_is_left_alone(self):
        class Record(ctypes.Structure):
            _fields_ = [("size", ctypes.c_ulong), ("pid", ctypes.c_ulong), ("parent", ctypes.c_ulong)]
        k = FakeKernel(time.time_ns() // 100 + 116_444_736_000_000_000)

        def times(handle, first, *_):
            first._obj.dwHighDateTime, first._obj.dwLowDateTime = k.born[handle] >> 32, k.born[handle] & 0xFFFFFFFF
            return 1
        k.GetProcessTimes = times
        with patch.object(lane, "windows_kernel", return_value=(k, Record)):
            left = lane.stop_tree_windows(types.SimpleNamespace(pid=10))
        self.assertEqual((sorted(set(k.ended)), left), ([10, 40], []))


class NotFaults(Base):                                # the walk leaves out every name with a line break
    def test_a_name_with_a_line_break_reaches_neither_list_nor_page(self):
        try:
            (self.root / "notes\u2028v2.txt").write_text("x", encoding="utf-8")
        except OSError:
            self.skipTest("this drive does not take the name")
        self.open()
        self.assertEqual(run("changed", self.lane)[1]["counts"], {"added": 0, "changed": 0, "deleted": 0})
        self.assertEqual(list(lane.walk(self.root)), ["a.py"])


def test_help_has_posix_example(capsys):
    with pytest.raises(SystemExit) as exc:
        lane.main(["--help"])
    assert exc.value.code == 0
    text = capsys.readouterr().out
    posix = [s.strip() for s in text.splitlines() if s.strip().startswith("python3 lane.py ")]
    assert posix, "the help has no example a Linux or macOS user can run as written"
    assert any(s.startswith("python3 lane.py open ") for s in posix)
    assert all("C:/" not in s for s in posix), "a POSIX example must not use a drive-letter path"
    assert 'python lane.py open "C:/work/project"' in text, "the Windows examples stay"


def test_lane_owned_by_another_login(tmp_path, monkeypatch, capsys):
    root, mine, fresh = tmp_path / "root", tmp_path / "lane", tmp_path / "theirs" / "new"
    root.mkdir()
    (root / "a.txt").write_text("hello\n", encoding="utf-8")
    (mine / "count-open").mkdir(parents=True)
    (mine / "count-open" / "files.tsv").write_text("", encoding="utf-8")
    notes = mine / "LANE.json"
    notes.write_text(json.dumps({"root": str(root), "state": "open", "held": False}), encoding="utf-8")
    before = notes.read_bytes()
    real_write, real_mkdir = Path.write_text, Path.mkdir

    # What POSIX does when the lane (755) and its files (644) belong to the first login.
    def denied(path):
        raise PermissionError(13, "Permission denied", str(path))

    def fake_open(file, *args, **kw):
        return denied(file) if Path(file).name == "open.lock" else builtins.open(file, *args, **kw)

    def fake_write(self, *args, **kw):
        return denied(self) if self.name.startswith("LANE.json.") and self.name.endswith(".tmp") else real_write(self, *args, **kw)

    def fake_mkdir(self, *args, **kw):
        return denied(self) if self == fresh else real_mkdir(self, *args, **kw)

    monkeypatch.setattr(lane, "open", fake_open, raising=False)
    monkeypatch.setattr(Path, "write_text", fake_write)
    monkeypatch.setattr(Path, "mkdir", fake_mkdir)

    def run(*argv):
        code = lane.main([str(a) for a in argv])
        return code, json.loads(capsys.readouterr().out)

    # close, with a page this login can write
    code, out = run("close", mine, "--page", tmp_path / "page.md")
    assert code == lane.EXIT_FAILED
    assert "may belong to another login" in out["error"]   # its open.lock is refused, before anything is written
    assert notes.read_bytes() == before
    assert not (tmp_path / "page.md").exists()

    # open: the lock file is refused, then the lane folder itself
    for folder, name in ((mine, "open.lock"), (fresh, "new")):
        code, out = run("open", root, folder, "--model", tmp_path / "no-model")
        assert code == lane.EXIT_FAILED
        assert "Permission denied" in out["error"] and name in out["error"]
        assert out["lane"] == str(folder)
    assert notes.read_bytes() == before
    assert not fresh.exists()


class Keep:
    """Stands in for `holder.py keep`, already killed and collected."""
    pid = 4242

    def poll(self):
        return -9


def test_zombie_group_counts_as_stopped(tmp_path, monkeypatch):
    # A fake Linux /proc: the group 4242 holds only zombies that nothing collects; process 1 is alive in its own group.
    proc_dir = tmp_path / "proc"
    stats = {1: "1 (sleep) S 0 1 1 0 -1 4194560", 4243: "4243 (python3) Z 1 4242 4242 0 -1 4228300",
             4244: "4244 (a b) c) Z 1 4242 4242 0 -1 4228300"}
    for pid, stat in stats.items():
        (proc_dir / str(pid)).mkdir(parents=True)
        (proc_dir / str(pid) / "stat").write_text(stat + "\n", encoding="utf-8")
    (proc_dir / "self").mkdir()
    note = tmp_path / "LIVE.json"
    note.write_text(json.dumps({"pid": 4243, "opening": OPENING}), encoding="utf-8")
    live_stat = os.path.join(str(proc_dir), "4245")
    kills = []
    with monkeypatch.context() as m:
        m.setattr(lane, "PROC", str(proc_dir), raising=False)
        m.setattr(lane, "KILL_WAIT", 0.3)
        m.setattr(lane, "live_note", lambda _lane: note)
        m.setattr(signal, "SIGKILL", 9, raising=False)
        # As Linux does while a group still holds a zombie: the signal goes on succeeding.
        m.setattr(os, "killpg", lambda group, sig: kills.append(group), raising=False)
        m.setattr(os, "kill", lambda pid, sig: None)
        m.setattr(os, "name", "posix")
        left = lane.stop_tree(Keep())
        lane.drop_dead_note(str(tmp_path), opening=OPENING)
        # One member still running: the group is not stopped, as before.
        os.mkdir(live_stat)
        with open(os.path.join(live_stat, "stat"), "w", encoding="utf-8") as fh:
            fh.write("4245 (python3) R 1 4242 4242 0 -1 4194304\n")
        still = lane.stop_tree(Keep())
    assert kills and set(kills) == {4242}
    assert left == [], "a group of zombies only was reported as not confirmed stopped"
    assert not note.exists(), "LIVE.json naming a zombie holder was left to refuse the next open"
    assert still == [4242]


class Reached(Exception):
    """open_lane got past the root check."""


def test_reopen_same_root_other_case(tmp_path, monkeypatch, capsys):
    root = tmp_path / "proj"
    root.mkdir()
    other = tmp_path / "PROJ"                      # the same folder on a volume that ignores case
    if not other.is_dir():
        pytest.skip("this volume tells letter case apart, so PROJ is another folder")
    lane_dir = tmp_path / "lane"
    lane_dir.mkdir()
    (lane_dir / "LANE.json").write_text(json.dumps({"root": str(root), "state": "closed"}), encoding="utf-8")

    def resolve(self, strict=False):
        # macOS: resolve() keeps the case as typed, and paths compare case-sensitively
        return PurePosixPath(Path(os.path.abspath(self)).as_posix())

    def stop(*args):
        raise Reached

    with monkeypatch.context() as m:
        m.setattr(Path, "resolve", resolve)
        m.setattr(lane, "lane_prefix", stop)       # the first step after the root check
        try:
            code = lane.open_lane(None, other, lane_dir)
        except Reached:
            code = None
    out = capsys.readouterr().out
    assert code is None, f"reopen of the same folder was refused with exit {code}: {out}"


def test_named_pipe_is_not_opened(tmp_path, monkeypatch):
    """A named pipe inside ROOT must be refused before open(), which would block for ever waiting for a writer.
    Windows has no FIFOs, so one is simulated: a path that exists but is not a regular file (is_file() is False,
    as it is for a FIFO on Linux and macOS), and every open of it is counted instead of being left to hang."""
    root = tmp_path / "root"
    (root / "run").mkdir(parents=True)
    (root / "run" / "ctl").write_text("x\n", encoding="utf-8")
    (root / "run" / "real.txt").write_text("x\n", encoding="utf-8")

    real_is_file = Path.is_file

    def fake_is_file(self, *args, **kwargs):
        if self.name == "ctl":
            return False
        return real_is_file(self, *args, **kwargs)

    opened = []

    def fake_open(file, *args, **kwargs):
        if Path(file).name == "ctl":
            opened.append(str(file))
        return builtins.open(file, *args, **kwargs)

    monkeypatch.setattr(Path, "is_file", fake_is_file)
    monkeypatch.setattr(lane, "open", fake_open, raising=False)

    got, why = lane.disk_lines(str(root), "run/ctl", [1])
    assert opened == [], "disk_lines opened a path that is not a regular file; on a named pipe this blocks for ever"
    assert got is None
    assert why

    out = lane.confirm_on_disk(str(root), "run/ctl", 1, "x")
    assert out["confirmed"] is False
    assert opened == []

    got, why = lane.disk_lines(str(root), "run/real.txt", [1])
    assert why is None and got == {1: "x"}


class Stand:
    """A module as lane.py alone sees it: pathlib and pytest keep the real one."""
    def __init__(self, real, **own):
        self.__dict__.update(own, real=real)

    def __getattr__(self, name):
        return getattr(self.real, name)


def test_posix_close_waits_for_keeper(tmp_path, monkeypatch, capsys):
    root, home, stat = tmp_path / "root", tmp_path / "lane", tmp_path / "proc" / "4242" / "stat"
    for folder in (root, home / "index", home / "count-open", stat.parent):
        folder.mkdir(parents=True)
    (home / "count-open" / "files.tsv").write_text("", encoding="utf-8")
    note, now = home / "index" / "LIVE.json", {"clock": 0.0}

    def kill(pid, sig):
        assert (pid, sig) == (4242, 0)
        if now["error"]:
            raise now["error"]

    def waitpid(pid, flags):
        if not now["child"]:
            raise ChildProcessError()
        now.update(child=False, error=ProcessLookupError())
        return pid, 0

    def case(error=None, state="S", age="02:00:00", child=False):
        now.update(error=error, age=age, child=child)
        stat.write_text(f"4242 (python3) {state} 1 4242 4242", encoding="utf-8")
        info = {"root": str(root), "state": "open", "held": True, "holder_pid": 4242}
        (home / "LANE.json").write_text(json.dumps(own(info)), encoding="utf-8")
        os.utime(home / "LANE.json", (time.time() - 3600,) * 2)
        note.write_text(json.dumps({"root": str(root), "pid": 4243, "opening": OPENING}), encoding="utf-8")

    def close():
        code = lane.main(["close", str(home)])
        return code, json.loads(capsys.readouterr().out).get("holder_stopped")

    with monkeypatch.context() as m:
        m.setattr(lane, "PROC", str(tmp_path / "proc"))
        m.setattr(lane, "ask_holder", lambda *a: note.unlink() or {})
        m.setattr(lane, "os", Stand(os, name="posix", kill=kill, waitpid=waitpid, WNOHANG=1))
        m.setattr(lane, "time", Stand(time, monotonic=lambda: now["clock"], sleep=lambda s: now.update(clock=now["clock"] + s)))
        m.setattr(lane, "subprocess", Stand(subprocess, run=lambda *a, **k: SimpleNamespace(stdout=now["age"])))
        case()
        assert close() == (7, None), "a holder that still runs was reported as stopped"
        assert not note.exists() and close() == (7, None), "a second close skipped the wait"
        now["error"] = ProcessLookupError()
        assert close() == (0, True)
        case(error=PermissionError())
        assert close() == (7, None)
        for ended in ({"state": "Z"}, {"child": True}, {"age": "00:05"}, {"age": "00:05", "error": PermissionError()}):
            case(**ended)
            assert close() == (0, True), ended
    if os.name != "nt":                               # a real process, where there is a real POSIX system
        with subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"]) as real:
            lingering = lane.wait_for_keeper(real.pid, None, 100)
            real.kill()
            assert (lingering, lane.wait_for_keeper(real.pid)) == (False, True)


def test_reused_pid_counts_as_ended(tmp_path, monkeypatch):
    seen = tmp_path / "LIVE.json"
    seen.write_text("{}", encoding="utf-8")
    hour_ago = time.time() - 3600
    os.utime(seen, (hour_ago, hour_ago))          # the holder wrote its notice an hour ago, then died
    age = {"etime": "00:05"}
    calls = []

    def fake_kill(pid, sig):
        raise PermissionError(1, "Operation not permitted")      # the id now belongs to another user's daemon

    def fake_run(cmd, *args, **kw):
        calls.append(cmd)
        return types.SimpleNamespace(stdout=f"   {age['etime']}\n", stderr="", returncode=0)

    with monkeypatch.context() as m:              # act as Linux or macOS only for these calls
        m.setattr(lane.os, "name", "posix")
        m.setattr(lane.os, "kill", fake_kill, raising=False)
        m.setattr(lane.subprocess, "run", fake_run)
        young = lane.has_ended(4242, seen)        # started 5 s ago: after the notice, so only a reused id
        age["etime"] = "2-03:04:05"
        old = lane.has_ended(4242, seen)          # started two days ago: before the notice, may be the holder
        age["etime"] = ""
        unknown = lane.has_ended(4242, seen)      # ps names no such process: not known, so not ended

    assert young is True, "a process younger than LIVE.json only has the holder's old id"
    assert old is False
    assert unknown is False
    assert calls and calls[0][0] == "ps" and "4242" in calls[0]


def old_write_text(self, data, encoding=None, errors=None):
    """Path.write_text as it was before Python 3.10: no newline keyword."""
    with self.open("w", encoding=encoding, errors=errors) as fh:
        return fh.write(data)


def test_close_without_newline_keyword(tmp_path, monkeypatch, capsys):
    root, folder = tmp_path / "root", tmp_path / "lane"
    root.mkdir()
    (folder / "count-open").mkdir(parents=True)
    with open(folder / "count-open" / "files.tsv", "w", encoding="utf-8") as fh:
        fh.write("")
    info = {"root": str(root), "state": "open", "held": False, "opened": "2026-01-01 00:00:00", "note": "a run"}
    with open(folder / "LANE.json", "w", encoding="utf-8") as fh:
        fh.write(json.dumps(info))
    monkeypatch.setattr(lane, "walk", lambda r: {"a.txt": (1, 1)})
    monkeypatch.setattr(Path, "write_text", old_write_text)      # the Python 3.8 and 3.9 signature

    code = lane.main(["close", str(folder)])

    out = json.loads(capsys.readouterr().out)
    assert code == 0
    assert out["state"] == "closed"
    body = (folder / "CLOSE.md").read_bytes()
    assert b"- a.txt" in body
    assert b"\r" not in body
    with open(folder / "LANE.json", encoding="utf-8") as fh:
        assert json.load(fh)["state"] == "closed"


def run_lane(*argv):
    """Run lane.py in this process: (exit code, the one JSON object it printed)."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = lane.main([str(a) for a in argv])
    text = out.getvalue()
    try:
        return code, json.loads(text)
    except ValueError:
        return code, text


def write(path, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8", newline="\n")


OWN = {"bridge", "count", "meaning_packet", "packet"}      # lane.py's neighbours that need the standard library only


def outside_imports(source):
    """The modules this source imports that are neither the standard library nor in OWN, in order. Read from the
    syntax, so `from x import y`, `import a, x` and import_module("x") are seen and a comment is not."""
    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            found.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            found.append(node.module or ".")                # a relative import is not the standard library either
        elif (isinstance(node, ast.Call) and getattr(node.func, "attr", getattr(node.func, "id", "")) in ("import_module", "__import__")
              and node.args):
            found.append(node.args[0].value if isinstance(node.args[0], ast.Constant) else "a computed name")
    tops = [str(name).split(".")[0] for name in found]
    return [top for top in tops if top not in sys.stdlib_module_names and top not in OWN]


def touch_later(path):
    """Move a file's modified time on by a minute, so a change of time alone is seen whatever the clock grain."""
    st = path.stat()
    os.utime(path, ns=(st.st_atime_ns, st.st_mtime_ns + 60_000_000_000))


class LaneBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.root, self.lane, self.no_model = base / "the root", base / "the lane", base / "no model"
        self.no_model.mkdir()
        write(self.root / "src" / "app.py", "def go():\n    return 'here'\n\n# the end\n")
        write(self.root / "data" / "settings.json", '{"a": 1}\n')
        write(self.root / "notes.md", "first\nsecond\n")
        (self.root / "bin").mkdir()
        (self.root / "bin" / "blob.bin").write_bytes(b"\x00\x01\x02")

    def tearDown(self):
        self.tmp.cleanup()

    def open(self, lane_dir=None, *more):
        return run_lane("open", self.root, lane_dir or self.lane, "--model", self.no_model, "--note", "a test run", *more)


class OpenTests(LaneBase):
    def test_open_writes_the_snapshot_and_lane_json(self):
        code, out = self.open()
        self.assertEqual(code, 0, out)
        self.assertTrue((self.lane / "count-open" / "files.tsv").is_file())
        listed = (self.lane / "count-open" / "files.tsv").read_text(encoding="utf-8")
        for rel in ("src/app.py", "data/settings.json", "bin/blob.bin"):
            self.assertIn(rel, listed)
        info = json.loads((self.lane / "LANE.json").read_text(encoding="utf-8"))
        self.assertEqual(info["state"], "open")
        self.assertFalse(info["held"])
        self.assertEqual(info["note"], "a test run")
        self.assertEqual(Path(info["root"]), self.root.resolve())
        self.assertTrue(info["opened"])
        self.assertTrue(info["why_not_held"])                 # it says what is missing
        self.assertEqual(out["state"], "open")
        self.assertFalse(out["held"])

    def test_a_second_open_is_refused(self):
        self.assertEqual(self.open()[0], 0)
        code, out = self.open()
        self.assertEqual(code, lane.EXIT_STATE)
        self.assertNotEqual(code, 0)
        self.assertIn("open", out["error"])

    def test_a_root_that_is_not_a_folder_is_bad_usage(self):
        code, out = run_lane("open", self.root / "nothing here", self.lane, "--model", self.no_model)
        self.assertEqual(code, lane.EXIT_USAGE)
        self.assertFalse((self.lane / "LANE.json").exists())

    def test_help_has_examples(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            with self.assertRaises(SystemExit) as stop:
                lane.main(["--help"])
        self.assertEqual(stop.exception.code, 0)
        self.assertIn("lane.py open", out.getvalue())
        self.assertIn("lane.py close", out.getvalue())


class ChangedTests(LaneBase):
    def test_changed_sees_added_changed_and_deleted_of_any_kind(self):
        self.open()
        write(self.root / "src" / "new.py", "x = 1\n")
        write(self.root / "data" / "added.json", "[]\n")
        write(self.root / "data" / "settings.json", '{"a": 2, "b": 3}\n')     # a new size
        touch_later(self.root / "notes.md")                                  # the same size, a new time
        (self.root / "bin" / "blob.bin").unlink()
        code, out = run_lane("changed", self.lane)
        self.assertEqual(code, 0, out)
        self.assertEqual(sorted(out["added"]), ["data/added.json", "src/new.py"])
        self.assertEqual(sorted(out["changed"]), ["data/settings.json", "notes.md"])
        self.assertEqual(out["deleted"], ["bin/blob.bin"])
        self.assertEqual(out["counts"], {"added": 2, "changed": 2, "deleted": 1})

    def test_nothing_changed_gives_empty_lists(self):
        self.open()
        code, out = run_lane("changed", self.lane)
        self.assertEqual(code, 0)
        self.assertEqual(out["counts"], {"added": 0, "changed": 0, "deleted": 0})

    def test_changed_leaves_the_lane_folder_out(self):
        inside = self.root / "lane here"
        self.assertEqual(self.open(inside)[0], 0)
        listed = (inside / "count-open" / "files.tsv").read_text(encoding="utf-8")
        self.assertNotIn("lane here/", listed)
        write(inside / "extra.json", "{}\n")                                 # the lane writes its own files
        write(self.root / "real.txt", "a real change\n")
        code, out = run_lane("changed", inside)
        self.assertEqual(code, 0, out)
        self.assertEqual(out["added"], ["real.txt"])
        self.assertEqual(out["changed"], [])
        self.assertEqual(out["deleted"], [])

    def test_a_folder_that_is_not_a_lane(self):
        code, out = run_lane("changed", self.root)
        self.assertEqual(code, lane.EXIT_NO_LANE)


class CheckTests(LaneBase):
    def test_plain_substring_is_not_enough_for_a_number(self):
        write(self.root/"n.py", "LIVE_WAIT = 300\nv = 30.5\n")
        for quote in ("LIVE_WAIT = 30","v = 30","", "WAIT"):
            self.assertFalse(lane.confirm_on_disk(self.root,"n.py",1,quote)["confirmed"])
        self.assertTrue(lane.confirm_on_disk(self.root,"n.py",1,"LIVE_WAIT = 300")["on_that_exact_line"])

    def findings(self, rows, name="findings.tsv"):
        p = Path(self.tmp.name) / name
        p.write_text("".join("\t".join(map(str, r)) + "\n" for r in rows), encoding="utf-8")
        return p

    def test_check_confirms_a_true_finding_and_rejects_a_false_one_from_disk(self):
        self.open()
        f = self.findings([("src/app.py", 2, '"return \'here\'"'), ("src/app.py", 2, "return 'there'"),
                           ("data/settings.json", 1, '"a": 1'), ("src/app.py", 1, "the end"), ("../outside.txt", 1, "x")])
        write(Path(self.tmp.name) / "outside.txt", "x\n")     # it is there and has the words: only the refusal says no
        out_file = Path(self.tmp.name) / "checked.tsv"
        code, out = run_lane("check", self.lane, f, "--out", out_file)
        self.assertEqual(code, lane.EXIT_NOT_CONFIRMED, out)
        verdicts = [(r["path"], r["verdict"], r["on_that_exact_line"]) for r in out["results"]]
        self.assertEqual(verdicts, [("src/app.py", "CONFIRMED", True), ("src/app.py", "NOT CONFIRMED", False),
                                    ("data/settings.json", "CONFIRMED", True), ("src/app.py", "CONFIRMED", False),
                                    ("../outside.txt", "NOT CONFIRMED", False)])
        self.assertTrue(all(r["how"] == "disk" for r in out["results"][:4]))
        self.assertIn("refused", out["results"][4]["note"])
        rows = [line.split("\t") for line in out_file.read_text(encoding="utf-8").splitlines() if not line.startswith("#")]
        self.assertEqual(len(rows), 5)
        self.assertEqual(rows[0][:4], ["src/app.py", "2", "CONFIRMED", "yes"])
        self.assertEqual(rows[1][:4], ["src/app.py", "2", "NOT CONFIRMED", "no"])

    def test_all_confirmed_exits_0(self):
        self.open()
        code, out = run_lane("check", self.lane, self.findings([("notes.md", 2, "second")]), "--out", Path(self.tmp.name) / "c.tsv")
        self.assertEqual(code, 0, out)
        self.assertEqual(out["confirmed"], 1)

    def test_check_goes_through_the_holder_when_it_is_live(self):
        self.open()
        asked, tokens = [], []

        class StandIn(BaseHTTPRequestHandler):
            def do_POST(self):
                asked.append((self.path, json.loads(self.rfile.read(int(self.headers["Content-Length"])))))
                tokens.append(self.headers["X-Token"])
                body = json.dumps({"confirmed": True, "on_that_exact_line": True, "found": True, "note": "held"}).encode()
                self.send_response(200)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *a):
                pass

        server = HTTPServer(("127.0.0.1", 0), StandIn)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            (self.lane / "index").mkdir(exist_ok=True)
            own_notice(self.lane, port=server.server_port, token="t")
            code, out = run_lane("check", self.lane, self.findings([("src/app.py", 9, "only the stand-in says so")]),
                            "--out", Path(self.tmp.name) / "c.tsv")
        finally:
            server.shutdown()
            server.server_close()
        self.assertEqual(code, 0, out)
        self.assertEqual(asked, [("/confirm", {"path": "src/app.py", "line": 9, "quote": "only the stand-in says so"})])
        self.assertEqual(tokens, ["t"])                       # the real holder refuses a request without LIVE.json's token
        self.assertEqual(out["results"][0]["how"], "holder")


class CompareTests(LaneBase):
    def rows(self, name, rows):
        p = Path(self.tmp.name) / name
        p.write_text("# lane check\n" + "".join("\t".join(r) + "\n" for r in rows), encoding="utf-8")
        return p

    def test_two_that_agree(self):
        a = self.rows("a.tsv", [("x.py", "3", "CONFIRMED", "yes", "q", "disk")])
        b = self.rows("b.tsv", [("x.py", "3", "CONFIRMED", "yes", "q", "holder")])
        code, out = run_lane("compare", a, b)
        self.assertEqual(code, 0, out)
        self.assertEqual(out["counts"], {"agree": 1, "differ": 0, "only_a": 0, "only_b": 0})

    def test_two_that_differ(self):
        a = self.rows("a.tsv", [("x.py", "3", "CONFIRMED", "yes", "q", "disk"), ("y.py", "1", "CONFIRMED", "yes", "q", "disk")])
        b = self.rows("b.tsv", [("x.py", "3", "NOT CONFIRMED", "no", "q", "disk"), ("z.py", "2", "CONFIRMED", "no", "q", "disk")])
        code, out = run_lane("compare", a, b)
        self.assertEqual(code, lane.EXIT_DIFFER)
        self.assertNotEqual(code, 0)
        self.assertEqual(out["counts"], {"agree": 0, "differ": 1, "only_a": 1, "only_b": 1})
        self.assertEqual(out["differ"][0]["path"], "x.py")

    def test_two_findings_files(self):
        a = self.rows("a.tsv", [("x.py", "3", "some words")])
        b = self.rows("b.tsv", [("x.py", "3", '"some   words"')])
        code, out = run_lane("compare", a, b)
        self.assertEqual(code, 0, out)
        self.assertEqual(out["counts"], {"agree": 1, "differ": 0, "only_a": 0, "only_b": 0})   # matched, not passed over


class CloseTests(LaneBase):
    def test_close_writes_the_page_and_sets_the_state(self):
        self.open()
        write(self.root / "VERIFY-REPORT.md", "PASS: 7 of 7 findings confirmed\n\nmore detail\n")
        write(self.root / "data" / "settings.json", '{"a": 22}\n')
        (self.root / "bin" / "blob.bin").unlink()
        before = sorted(p.relative_to(self.root).as_posix() for p in self.root.rglob("*"))
        code, out = run_lane("close", self.lane)
        self.assertEqual(code, 0, out)
        page = (self.lane / "CLOSE.md").read_text(encoding="utf-8")
        self.assertIn("a test run", page)
        self.assertIn("Added (1)", page)
        self.assertIn("Changed (1)", page)
        self.assertIn("Deleted (1)", page)
        self.assertIn("VERIFY-REPORT.md", page)
        self.assertIn("PASS: 7 of 7 findings confirmed", page)
        self.assertIn("bin/blob.bin", page)
        info = json.loads((self.lane / "LANE.json").read_text(encoding="utf-8"))
        self.assertEqual(info["state"], "closed")
        self.assertTrue(info["closed"])
        self.assertEqual(before, sorted(p.relative_to(self.root).as_posix() for p in self.root.rglob("*")))   # nothing moved
        self.assertEqual(run_lane("close", self.lane)[0], lane.EXIT_STATE)                                          # closed once only
        self.assertEqual(run_lane("status", self.lane)[1]["state"], "closed")

    def test_long_lists_are_cut_at_200(self):
        self.open()
        for i in range(205):
            write(self.root / "many" / f"f{i:03d}.txt", "x\n")
        page_file = Path(self.tmp.name) / "page.md"
        code, out = run_lane("close", self.lane, "--page", page_file)
        self.assertEqual(code, 0, out)
        page = page_file.read_text(encoding="utf-8")
        self.assertIn("Added (205)", page)
        self.assertIn("and 5 more", page)
        self.assertNotIn("many/f204.txt", page)

    def test_a_closed_lane_can_be_opened_again(self):
        self.open()
        run_lane("close", self.lane)
        self.assertEqual(self.open()[0], 0)


class StatusTests(LaneBase):
    def test_status_of_an_open_lane(self):
        self.open()
        code, out = run_lane("status", self.lane)
        self.assertEqual(code, 0)
        self.assertEqual(out["state"], "open")
        self.assertFalse(out["held"])
        self.assertFalse(out["live"])
        self.assertTrue(out["since"])


class NoNamesTests(unittest.TestCase):
    def test_lane_py_names_no_person_or_home(self):
        text = (SCRIPTS / "lane.py").read_text(encoding="utf-8")
        for bad in ("Outlook Claude", "C:/Users", "C:\\Users", "/home/"):
            self.assertNotIn(bad, text)

    def test_lane_py_uses_the_standard_library_only(self):
        self.assertEqual(outside_imports((SCRIPTS / "lane.py").read_text(encoding="utf-8")), [])


def run_close(*argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = lane.main([str(a) for a in argv])
    return code, json.loads(out.getvalue())


class CloseRefreshTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.root, self.lane, no_model = base / "root", base / "lane", base / "no model"
        (self.root / "src").mkdir(parents=True)
        (self.root / "src" / "app.py").write_text("x = 1\n", encoding="utf-8")
        no_model.mkdir()
        code, _ = run_close("open", self.root, self.lane, "--model", no_model)
        self.assertEqual(code, 0)
        self.asked = []
        self.patch = mock.patch.object(lane, "ask_holder", lambda ln, path, payload, at=False: self.asked.append(path))
        self.patch.start()

    def tearDown(self):
        self.patch.stop()
        self.tmp.cleanup()

    def test_close_does_not_ask_for_a_refresh(self):
        code, out = run_close("close", self.lane)
        self.assertEqual(code, 0, out)
        self.assertNotIn("/refresh", self.asked)

    def test_changed_still_asks_for_a_refresh(self):
        own_notice(self.lane)
        code, out = run_close("changed", self.lane)
        self.assertEqual(code, 0, out)
        self.assertIn("/refresh", self.asked)
        self.assertIn("holder_refresh", out)


HOLDER = '''
import json, os, subprocess, sys, time
from pathlib import Path
here, index = Path(__file__).parent, Path(sys.argv[3])
mode = (here / "mode").read_text()
if sys.argv[1] == "keep":
    cmd = [sys.executable, "-u", __file__, "start", *sys.argv[2:]]
    if mode == "keeper dies":
        subprocess.Popen(cmd)
        while not (here / "beat").exists():
            time.sleep(0.05)
        sys.exit(9)
    sys.exit(subprocess.run(cmd).returncode)
(here / "pid").write_text(str(os.getpid()))         # before the first beat: where `beat` is, this is whole
end = time.monotonic() + 60
while time.monotonic() < end and not (here / "quit").exists():
    with open(here / "beat", "a") as f:
        f.write(".")
    time.sleep(0.1)
'''


def ended(pid, wait):
    """True when that process has gone, at once or within `wait` seconds. Asked of the system, not of lane.py."""
    if os.name == "nt":
        import ctypes
        k = ctypes.WinDLL("kernel32", use_last_error=True)
        k.OpenProcess.restype = ctypes.c_void_p               # a handle is a pointer: an int would cut it short
        k.WaitForSingleObject.argtypes, k.CloseHandle.argtypes = [ctypes.c_void_p, ctypes.c_uint32], [ctypes.c_void_p]
        handle = k.OpenProcess(0x00100000, False, pid)        # SYNCHRONIZE: enough to wait, not to end it
        if not handle:
            if ctypes.get_last_error() != 87:                 # ERROR_INVALID_PARAMETER: no process has this id
                raise ctypes.WinError(ctypes.get_last_error())
            return True
        try:
            return k.WaitForSingleObject(handle, int(wait * 1000)) == 0
        finally:
            k.CloseHandle(handle)
    end = time.monotonic() + wait
    while True:
        try:
            os.kill(pid, 0)                                   # signal 0 sends nothing, it only asks
        except ProcessLookupError:
            return True
        except OSError:
            pass
        if time.monotonic() >= end:
            return False
        time.sleep(0.02)


class FailedOpen(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(scratch.cleanup)
        base = Path(scratch.name)
        self.root, self.lane, self.here = base / "root", base / "lane", base / "scripts"
        self.root.mkdir()
        shutil.copytree(SCRIPTS, self.here, ignore=shutil.ignore_patterns("__pycache__"))
        (self.root / "a.py").write_text("x = 1\n", encoding="utf-8")
        (self.here / "index.py").write_text("", encoding="utf-8")
        (self.here / "holder.py").write_text(HOLDER, encoding="utf-8")
        self.beat, self.note = self.here / "beat", self.lane / "index" / "LIVE.json"
        self.addCleanup(self.end_stand_in)

    def end_stand_in(self):
        (self.here / "quit").touch()
        self.running(10)                                      # it looks for `quit` ten times a second

    def running(self, wait=0):
        """Whether the stand-in holder is still there after `wait` seconds; it returns as soon as it has gone."""
        if not self.beat.exists():
            return False
        return not ended(int((self.here / "pid").read_text()), wait)

    def last_moment(self):
        """The clock of a holder that goes live just as the wait runs out: its notice appears with the very reading
        that says the time is up, so no earlier look can have seen it. Never at the first reading, which sets the end."""
        self.readings += 1
        if self.readings == 1 or not self.beat.exists():
            return time.monotonic()
        self.note.parent.mkdir(exist_ok=True)
        info = json.loads((self.lane / "LANE.json").read_text(encoding="utf-8"))     # this open's own root and word
        self.note.write_text(json.dumps({"pid": int((self.here / "pid").read_text()), "root": info["root"],
                                         "opening": info["opening"]}), encoding="utf-8")
        return time.monotonic() + 10_000

    def clock(self):
        """The wait runs out as soon as the holder is known to run, however slow the machine is."""
        return time.monotonic() + (10_000 if self.beat.exists() else 0)

    def open(self, mode="never live", sleep=time.sleep, clock=None):
        (self.here / "mode").write_text(mode)
        shim = types.SimpleNamespace(monotonic=clock or self.clock, sleep=sleep, strftime=time.strftime, perf_counter=time.perf_counter)
        with patch.object(lane, "HERE", self.here), patch.object(lane, "time", shim), \
                patch.object(lane, "missing", return_value=([], "model")):
            return self.run_lane("open", self.root, self.lane)

    def run_lane(self, *argv):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = lane.main([str(a) for a in argv])
        return code, json.loads(out.getvalue())

    def assert_stopped(self):
        self.assertTrue(self.beat.exists(), "the stand-in holder never ran")
        self.assertFalse(self.running(2), "the holder is still running after open returned")

    def test_a_timeout_stops_the_holder_and_the_status_is_true(self):
        code, out = self.open()
        self.assertEqual(code, 0)
        self.assert_stopped()
        self.assertFalse(out["held"])
        _, status = self.run_lane("status", self.lane)
        self.assertFalse(status["held"])
        self.assertFalse(status["live"])
        self.assertIn("the holder was stopped", status["why_not_held"])

    @unittest.skipUnless(os.name == "nt", "a Windows venv puts a launcher process above each Python")
    def test_a_timeout_stops_the_holder_under_a_venv_launcher(self):
        venv = self.here / "venv"
        subprocess.run([sys.executable, "-m", "venv", "--without-pip", str(venv)], check=True, stdin=subprocess.DEVNULL)
        with patch.object(lane.sys, "executable", str(venv / "Scripts" / "python.exe")):
            self.open()
        self.assert_stopped()

    def test_a_dead_keeper_leaves_no_holder(self):
        _, out = self.open("keeper dies", clock=time.monotonic)
        self.assertIn("ended with code 9", out["why_not_held"])
        self.assert_stopped()

    def test_an_interrupted_open_leaves_no_holder(self):
        def sleep(seconds):
            if self.beat.exists() and not interrupted:
                interrupted.append(1)
                raise KeyboardInterrupt
            time.sleep(seconds)
        interrupted = []
        with self.assertRaises(KeyboardInterrupt):
            self.open(sleep=sleep, clock=time.monotonic)
        self.assert_stopped()

    def test_a_holder_live_at_the_last_moment_is_kept(self):
        self.readings = 0
        _, out = self.open(clock=self.last_moment)
        self.assertGreater(self.readings, 1)
        self.assertTrue(out["held"], out["why_not_held"])
        self.assertTrue(self.running())

    def test_a_stopped_holder_leaves_no_notice(self):
        real = lane.stop_tree

        def late(proc):                                   # this open's own holder writes its notice as it is stopped
            word = json.loads((self.lane / "LANE.json").read_text(encoding="utf-8"))["opening"]
            self.note.parent.mkdir(exist_ok=True)
            self.note.write_text(json.dumps({"pid": proc.pid, "opening": word}), encoding="utf-8")
            return real(proc)
        with patch.object(lane, "stop_tree", late):
            _, out = self.open()
        self.assertFalse(out["held"])
        self.assertFalse(self.note.exists())

    def test_a_notice_of_another_running_holder_stays(self):
        real = lane.stop_tree

        def other(proc):
            self.note.parent.mkdir(exist_ok=True)
            self.note.write_text(json.dumps({"pid": os.getpid()}), encoding="utf-8")
            return real(proc)
        with patch.object(lane, "stop_tree", other):
            self.open()
        self.assertTrue(self.note.exists())

    def test_an_unconfirmed_stop_is_not_called_stopped(self):
        with patch.object(lane, "stop_tree", return_value=[4242]):
            _, out = self.open()
        self.assertNotIn("was stopped", out["why_not_held"])
        self.assertIn("4242", out["why_not_held"])


class Handoff(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.path = Path(scratch.name)

    def compare(self, a, b):
        first, second = self.path / "a.tsv", self.path / "b.tsv"
        first.write_text(a, encoding="utf-8")
        second.write_text(b, encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            return lane.main(["compare", str(first), str(second)])

    def test_compare_keeps_different_quotes_distinct(self):
        a = "app.py\t8\tCONFIRMED\tyes\treturn value\tdisk\n"
        b = "app.py\t8\tCONFIRMED\tyes\treturn other\tholder\n"
        self.assertEqual(self.compare(a, b), lane.EXIT_DIFFER)
        self.assertEqual(self.compare(a, a.replace("disk", "holder")), 0)

    def test_duplicate_locations_cannot_mask_a_disagreement(self):
        first = "app.py\t8\ttrue\napp.py\t8\tfalse\n"
        last = "app.py\t8\tfalse\n"
        self.assertNotEqual(self.compare(first, last), 0)
        self.assertEqual(self.compare(first, first), 0)

    def test_empty_and_invalid_finding_are_not_evidence(self):
        for body in ("", "# heading\n", "app.py\t0\tfoo", "app.py\t1\t   "):
            with self.subTest(body=body):
                target = self.path / "empty.tsv"
                target.write_text(body, encoding="utf-8")
                with self.assertRaises(ValueError):
                    lane.read_findings(target)

    @unittest.skipUnless(os.name == "nt", "Windows prevents removing open files")
    def test_successful_close_releases_the_log(self):
        project = self.path / "root"
        project.mkdir()
        folder = self.path / "lane"
        marker = folder / "index/LIVE.json"
        marker.parent.mkdir(parents=True)
        marker.write_text(json.dumps({"root": str(project), "opening": OPENING}), encoding="utf-8")
        release = self.path / "release"
        # The stand-in holds the log until it is released, then for 0.2 s more: a wait that returns at once is seen.
        script = "import os, sys, time\nwhile not os.path.exists(sys.argv[1]):\n    time.sleep(0.02)\ntime.sleep(0.2)"
        with (folder / "holder.log").open("a") as log:
            proc = subprocess.Popen([sys.executable, "-I", "-B", "-c", script, str(release)], stdout=log, stderr=log)
        real = lane.wait_for_keeper

        def waited(*args, **kw):                        # released only once close waits: it ends because close waited
            release.touch()
            return real(*args, **kw)
        try:
            lane.write_lane(folder, own({"root": str(project), "state": "open", "opened": "now", "held": True,
                                         "holder_pid": proc.pid}))
            def answer(_folder, endpoint, data, *_):
                if endpoint == "/stop":
                    marker.unlink()
                    return {"stopping": True}
                return {}
            empty = {"added": [], "changed": [], "deleted": [],
                     "counts": {"added": 0, "changed": 0, "deleted": 0}}
            with patch.object(lane, "ask_holder", side_effect=answer), patch.object(lane, "changes", return_value=empty), \
                    patch.object(lane, "wait_for_keeper", waited):
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(lane.main(["close", str(folder)]), 0)
            self.assertIsNotNone(proc.poll())
            (folder / "holder.log").unlink()
        finally:
            release.touch()
            proc.wait(timeout=10)


# Stands in for holder.py keep: never live, and ends by itself if a test fails.
KEEPER = ("import os, sys, time\n"
          "end = time.time() + 90\n"
          "while time.time() < end and not os.path.exists(sys.argv[1]):\n"
          "    time.sleep(0.1)\n")


OPENER = ("import importlib, sys\n"
          "sys.path.insert(0, sys.argv[1])\n"
          "import conftest\n"
          "t = importlib.import_module(sys.argv[2])\n"
          "t.fake(sys.argv[5])\n"
          "sys.exit(t.lane.main(['open', sys.argv[3], sys.argv[4]]))\n")


def fake(stop, put=setattr, started=None):
    """No model and no index build; the holder is KEEPER. started: gets each holder process."""
    def run(cmd, **kw):
        if any(str(c).endswith("index.py") for c in cmd):
            return subprocess.CompletedProcess(cmd, 0)
        return subprocess.run(cmd, **kw)

    def popen(cmd, **kw):
        proc = subprocess.Popen([sys.executable, "-c", KEEPER, str(stop)], **kw)
        if started is not None:
            started.append(proc)
        return proc
    put(lane, "missing", lambda model: ([], "model"))
    put(lane, "subprocess", SimpleNamespace(**{**vars(subprocess), "run": run, "Popen": popen}))


def state(folder):
    info = lane.read_lane(folder)
    return info and info.get("state")


def folders(tmp_path):
    root, folder = tmp_path / "root", tmp_path / "lane"
    root.mkdir()
    folder.mkdir()
    (root / "a.txt").write_text("some words\n", encoding="utf-8")
    return root, folder


def test_killed_open_can_be_seen_and_closed(tmp_path, capsys):
    root, folder = folders(tmp_path)
    stop = tmp_path / "stop"
    here = Path(__file__).resolve()
    opener = subprocess.Popen([sys.executable, "-c", OPENER, str(here.parent), here.stem, str(root), str(folder), str(stop)],
                              stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        end = time.monotonic() + 60
        while not (folder / "holder.log").exists() and opener.poll() is None and time.monotonic() < end:
            time.sleep(0.05)
        end = time.monotonic() + 10
        while state(folder) is None and time.monotonic() < end:
            time.sleep(0.05)
        assert state(folder) == "opening"
        pid = lane.read_lane(folder)["holder_pid"]

        capsys.readouterr()
        assert lane.main(["status", str(folder)]) == 0
        assert json.loads(capsys.readouterr().out)["state"] == "opening"
        assert lane.main(["close", str(folder)]) == 3
        assert "still running" in json.loads(capsys.readouterr().out)["error"]
        assert state(folder) == "opening"
        assert not lane.has_ended(pid, None)

        opener.kill()
        opener.wait()
        end = time.monotonic() + 10
        while time.monotonic() < end:
            with lane.opening(folder) as mine:
                if mine:
                    break
            time.sleep(0.05)
        assert not lane.has_ended(pid, None)

        assert lane.main(["open", str(root), str(folder)]) == 3
        assert "close it first" in json.loads(capsys.readouterr().out)["error"]
        assert lane.main(["close", str(folder)]) == 0
        assert json.loads(capsys.readouterr().out)["holder_stopped"] is True
        assert state(folder) == "closed"
        assert lane.wait_for_keeper(pid) is True
    finally:
        stop.write_text("", encoding="utf-8")
        if opener.poll() is None:
            opener.kill()
        opener.wait()


@pytest.mark.parametrize("before", [None, "closed"])
def test_interrupted_open_leaves_the_lane_as_it_was(tmp_path, monkeypatch, before):
    root, folder = folders(tmp_path)
    stop = tmp_path / "stop"
    if before:
        lane.write_lane(folder, {"root": str(root.resolve()), "state": before})
    holders = []
    fake(stop, monkeypatch.setattr, holders)
    seen, real_sleep = [], time.sleep

    def sleep(seconds):
        if not seen:
            seen.append(state(folder))
            raise KeyboardInterrupt
        real_sleep(seconds)
    monkeypatch.setattr(lane, "time", SimpleNamespace(**{**vars(time), "sleep": sleep}))
    try:
        with pytest.raises(KeyboardInterrupt):
            lane.main(["open", str(root), str(folder)])
        ended = [proc.poll() is not None for proc in holders]     # read before the stop file can end the holder
    finally:
        stop.write_text("", encoding="utf-8")
        for proc in holders:
            proc.wait(timeout=30)
    assert ended == [True]                    # no lane record names the holder, so open itself must have stopped it
    assert seen == ["opening"]
    assert state(folder) == before


def test_long_line_refuses_only_findings_near_it(tmp_path, monkeypatch, capsys):
    root, folder = folders(tmp_path)
    lines = [f"filler words {n}" for n in range(1, 21)]
    lines[9] = "x" * 200
    (root / "notes.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    lane.write_lane(folder, {"root": str(root.resolve()), "state": "open"})
    findings = tmp_path / "findings.tsv"
    findings.write_text("".join(f"notes.txt\t{n}\tfiller words {n}\n" for n in (1, 9, 20)), encoding="utf-8")
    monkeypatch.setattr(lane, "LINE_MAX", 50)
    assert lane.main(["check", str(folder), str(findings), "--out", str(tmp_path / "out.tsv")]) == 5
    results = json.loads(capsys.readouterr().out)["results"]
    assert [r["verdict"] for r in results] == ["CONFIRMED", "NOT CONFIRMED", "CONFIRMED"]
    assert results[1]["note"] == "refused: a line is too long to read"


BAD_NOTES = ['{"pid": 12', '[]', '{"pid": "x"}']


class FakeProc:
    pid = 4321
    returncode = 1

    def __init__(self, interrupt=False):
        self.interrupt = interrupt

    def poll(self):
        if self.interrupt:
            raise KeyboardInterrupt
        return self.returncode


def refuse_reads(monkeypatch, name, times):
    real, left = Path.read_text, [times]

    def read_text(self, *args, **kwargs):
        if self.name == name and left[0] > 0:
            left[0] -= 1
            raise PermissionError(13, 'in use')
        return real(self, *args, **kwargs)

    monkeypatch.setattr(Path, 'read_text', read_text)
    monkeypatch.setattr(lane.time, 'sleep', lambda seconds: None)


def make_folders(tmp_path):
    root, folder = tmp_path / 'root', tmp_path / 'lane'
    root.mkdir()
    (folder / 'index').mkdir(parents=True)
    return root, folder


def test_read_lane_retries_a_short_refusal(tmp_path, monkeypatch):
    (tmp_path / 'LANE.json').write_text(json.dumps({'root': 'r'}), encoding='utf-8')
    refuse_reads(monkeypatch, 'LANE.json', 2)
    assert lane.read_lane(tmp_path) == {'root': 'r'}


def test_read_live_retries_a_short_refusal(tmp_path, monkeypatch):
    (tmp_path / 'index').mkdir()
    lane.live_note(tmp_path).write_text(json.dumps({'pid': 5}), encoding='utf-8')
    refuse_reads(monkeypatch, 'LIVE.json', 2)
    assert lane.read_live(tmp_path) == {'pid': 5}


def test_a_lasting_refusal_is_still_reported(tmp_path, monkeypatch):
    (tmp_path / 'LANE.json').write_text(json.dumps({'root': 'r'}), encoding='utf-8')
    refuse_reads(monkeypatch, 'LANE.json', 10 ** 6)
    with pytest.raises(ValueError, match='not a lane'):
        lane.read_lane(tmp_path)


@pytest.mark.parametrize('text', BAD_NOTES)
@pytest.mark.parametrize('left', [[], [4321]])
@pytest.mark.parametrize('interrupt', [False, True])
def test_a_note_not_shown_to_be_this_opens_own_is_never_removed(tmp_path, monkeypatch, text, left, interrupt):
    """Broken JSON, a list, a record with no word: none names this open, so none is removed, whatever became of the
    tree. The reason for the failed start names the notice and says what to check."""
    root, folder = make_folders(tmp_path)
    note = lane.live_note(folder)

    def stop(proc):
        note.write_text(text, encoding='utf-8')
        return left

    monkeypatch.setattr(lane.subprocess, 'Popen', lambda *a, **k: FakeProc(interrupt))
    monkeypatch.setattr(lane, 'stop_tree', stop)
    if interrupt:
        with pytest.raises(KeyboardInterrupt):
            lane.start_holder(root, folder, 'model', 60, opening=OPENING)
    else:
        proc, why = lane.start_holder(root, folder, 'model', 60, opening=OPENING)
        assert proc is None
        assert str(note) in why and 'no holder is running' in why
    assert note.read_text(encoding='utf-8') == text


@pytest.mark.parametrize('word, mine', [(OPENING, True), ('feedfacefeedface', False), (None, False)])
@pytest.mark.parametrize('left', [[], [4321]])
@pytest.mark.parametrize('interrupt', [False, True])
def test_a_readable_note_goes_only_when_it_carries_this_opens_word(tmp_path, monkeypatch, word, mine, left, interrupt):
    """The clean-up after a start that failed judges a notice by the word of the open that started the holder: its own
    goes once the whole tree has ended, another open's and one with no word stay whatever became of the tree."""
    root, folder = make_folders(tmp_path)
    note = lane.live_note(folder)
    text = json.dumps({'pid': 'x', **({'opening': word} if word else {})})

    def stop(proc):
        note.write_text(text, encoding='utf-8')
        return left

    monkeypatch.setattr(lane.subprocess, 'Popen', lambda *a, **k: FakeProc(interrupt))
    monkeypatch.setattr(lane, 'stop_tree', stop)
    if interrupt:
        with pytest.raises(KeyboardInterrupt):
            lane.start_holder(root, folder, 'model', 60, opening=OPENING)
    else:
        proc, why = lane.start_holder(root, folder, 'model', 60, opening=OPENING)
        assert proc is None
        assert (str(note) in why) == (bool(left) or not mine)     # named only while it is still there
    assert note.exists() == (bool(left) or not mine)
    if note.exists():
        assert note.read_text(encoding='utf-8') == text


@pytest.mark.parametrize('text, stays', [('{"pid": 12', True), ('[]', True), ('{"pid": "x"}', True),
                                         ('{"pid": "x", "opening": "0101010101010101"}', False)])
def test_only_this_opens_own_note_goes_when_lane_json_cannot_be_written(tmp_path, monkeypatch, capsys, text, stays):
    root, folder = make_folders(tmp_path)
    note = lane.live_note(folder)
    monkeypatch.setattr(lane.os, 'urandom', lambda n: b'\x01' * n)       # this open's word: 0101010101010101

    def run(cmd, **kwargs):
        (folder / 'count-open').mkdir(exist_ok=True)
        (folder / 'count-open' / 'files.tsv').write_text('', encoding='utf-8')
        return subprocess.CompletedProcess(cmd, 0, '', '')

    def start(*args):
        note.write_text(text, encoding='utf-8')
        return FakeProc(), None

    def fail(*args):
        raise OSError('disk full')

    monkeypatch.setattr(lane.subprocess, 'run', run)
    monkeypatch.setattr(lane, 'missing', lambda model: ([], 'model'))
    monkeypatch.setattr(lane, 'start_holder', start)
    monkeypatch.setattr(lane, 'stop_tree', lambda proc: [])
    monkeypatch.setattr(lane, 'write_lane', fail)
    args = argparse.Namespace(model=None, every=60, reserve=False, gpu_idle=30, note='')
    assert lane.open_lane(args, root, folder) == lane.EXIT_FAILED
    error = json.loads(capsys.readouterr().out)['error']
    assert 'LANE.json could not be written' in error
    assert note.exists() == stays
    assert (str(note) in error) == stays                  # a notice that was left is named, with what to check
    if stays:
        assert note.read_text(encoding='utf-8') == text


@pytest.mark.parametrize('data', [
    codecs.BOM_UTF16_LE + 'PASS: all confirmed\r\nmore\r\n'.encode('utf-16-le'),
    codecs.BOM_UTF16_BE + 'PASS: all confirmed\r\nmore\r\n'.encode('utf-16-be'),
    codecs.BOM_UTF8 + b'PASS: all confirmed\r\nmore\r\n',
    b'\nPASS: all confirmed\nmore\n',
])
def test_verdict_is_read_in_the_encoding_it_was_written(tmp_path, data):
    (tmp_path / 'VERIFY-REPORT.md').write_bytes(data)
    assert lane.verdicts(tmp_path, ['VERIFY-REPORT.md']) == [('VERIFY-REPORT.md', 'PASS: all confirmed')]


def made_lane(tmp_path, root=None, rows=("3\t1\t0\ta.txt",)):
    """A lane written by hand, open and not held, so nothing is counted and no holder is asked."""
    root = root or tmp_path / "root"
    home = tmp_path / "lane"
    (home / "count-open").mkdir(parents=True)
    (home / "count-open" / "files.tsv").write_text("".join(r + "\n" for r in rows), encoding="utf-8")
    (home / "LANE.json").write_text(json.dumps({"root": str(root), "state": "open", "held": False, "opened": "then"}),
                                    encoding="utf-8")
    return root, home


def run_rewrite(capsys, *argv):
    code = lane.main([str(a) for a in argv])
    return code, json.loads(capsys.readouterr().out)


def test_another_writer_taking_the_old_shared_temp_name_does_not_break_this_write(tmp_path, monkeypatch):
    real = os.replace

    def replace(src, dst):
        # The other process's replace lands first: it moves away the temp file every writer used to share.
        (tmp_path / "LANE.json.tmp").unlink(missing_ok=True)
        return real(src, dst)
    monkeypatch.setattr(lane.os, "replace", replace)
    lane.write_lane(tmp_path, {"root": "r", "state": "open"})
    assert json.loads((tmp_path / "LANE.json").read_text(encoding="utf-8"))["state"] == "open"


def test_a_failed_write_leaves_no_temp_file(tmp_path, monkeypatch):
    def replace(src, dst):
        raise OSError(28, "No space left on device")
    monkeypatch.setattr(lane.os, "replace", replace)
    with pytest.raises(OSError):
        lane.write_lane(tmp_path, {"root": "r"})
    assert [p.name for p in tmp_path.iterdir()] == []


def test_a_rewrite_cut_short_leaves_the_snapshot_whole(tmp_path, monkeypatch):
    rows = "1\t1\t0\tkeep.txt\n1\t1\t0\tlane/LANE.json\n"
    (tmp_path / "files.tsv").write_text(rows, encoding="utf-8", newline="\n")

    def cut(file, mode="r", *args, **kw):
        fh = open(file, mode, *args, **kw)
        if "w" in mode:                               # the disk fills just after the file was emptied
            fh.close()
            raise OSError(28, "No space left on device")
        return fh
    monkeypatch.setattr(lane, "open", cut, raising=False)
    with pytest.raises(OSError):
        lane.drop_lane_rows(tmp_path, "lane")
    assert (tmp_path / "files.tsv").read_bytes() == rows.encode()
    assert [p.name for p in tmp_path.iterdir()] == ["files.tsv"]


def test_the_lane_rows_still_go(tmp_path):
    (tmp_path / "files.tsv").write_text("1\t1\t0\tkeep.txt\n1\t1\t0\tlane/LANE.json\n", encoding="utf-8", newline="\n")
    lane.drop_lane_rows(tmp_path, "lane")
    assert (tmp_path / "files.tsv").read_bytes() == b"1\t1\t0\tkeep.txt\n"
    assert [p.name for p in tmp_path.iterdir()] == ["files.tsv"]


class RewriteKeep:
    """A started `holder.py keep`, in the shape start_holder uses."""
    pid = 4242

    def __init__(self, codes):
        self.codes, self.returncode = list(codes), None

    def poll(self):
        if len(self.codes) > 1:
            self.returncode = self.codes.pop(0)
        else:
            self.returncode = self.codes[0]
        return self.returncode


@pytest.fixture
def holder(tmp_path, monkeypatch):
    """start_holder with no process started: Popen gives a Keep, and stop_tree only records what it was given."""
    (tmp_path / "index").mkdir()
    seen = types.SimpleNamespace(stopped=[], keep=None, lane=tmp_path)

    def popen(cmd, **kw):
        return seen.keep
    monkeypatch.setattr(lane.subprocess, "Popen", popen)
    monkeypatch.setattr(lane, "stop_tree", lambda proc: seen.stopped.append(proc) or [])
    return seen


def test_ctrl_c_just_after_the_holder_starts_still_stops_it(holder, monkeypatch):
    holder.keep = RewriteKeep([None])

    def interrupted():
        raise KeyboardInterrupt
    monkeypatch.setattr(lane, "time", types.SimpleNamespace(monotonic=interrupted, sleep=lambda s: None))
    with pytest.raises(KeyboardInterrupt):
        lane.start_holder("root", holder.lane, "model", 60)
    assert holder.stopped == [holder.keep], "the detached holder was left running, named nowhere"


def test_ctrl_c_while_the_holder_is_being_started_still_stops_it(holder, monkeypatch):
    holder.keep = RewriteKeep([None])

    def popen(cmd, **kw):
        signal.raise_signal(signal.SIGINT)            # the process is made, and its handle not yet given back
        for _ in range(100):                          # the interpreter has every chance to raise it here
            pass
        return holder.keep
    monkeypatch.setattr(lane.subprocess, "Popen", popen)
    with pytest.raises(KeyboardInterrupt):
        lane.start_holder("root", holder.lane, "model", 60)
    assert holder.stopped == [holder.keep], "the detached holder was left running, named nowhere"
    assert signal.getsignal(signal.SIGINT) is signal.default_int_handler


def test_a_note_left_by_a_holder_that_has_ended_is_not_success(holder):
    holder.keep = RewriteKeep([3])                           # keep failed at its start, and wrote the note on its way out
    lane.live_note(holder.lane).write_text(json.dumps({"pid": 1}), encoding="utf-8")
    proc, why = lane.start_holder("root", holder.lane, "model", 60)
    assert proc is None and "code 3" in why
    assert holder.stopped == [holder.keep]


def test_a_note_cut_short_is_not_success(holder, monkeypatch):
    holder.keep = RewriteKeep([None, None, 3])
    lane.live_note(holder.lane).write_text('{"pid": 1, "po', encoding="utf-8")
    monkeypatch.setattr(lane, "time", types.SimpleNamespace(monotonic=lambda: 0.0, sleep=lambda s: None))
    proc, why = lane.start_holder("root", holder.lane, "model", 60)
    assert proc is None and "code 3" in why


def test_a_whole_note_from_a_running_holder_is_success(holder, monkeypatch):
    holder.keep = RewriteKeep([None])
    lane.live_note(holder.lane).write_text(json.dumps({"pid": 1, "root": "root"}), encoding="utf-8")    # this open's root
    clock = iter(range(1000))                         # bounded here only: a miss gives up after LIVE_WAIT ticks, not minutes
    monkeypatch.setattr(lane, "time", types.SimpleNamespace(monotonic=lambda: float(next(clock)), sleep=lambda s: None))
    assert lane.start_holder("root", holder.lane, "model", 60) == (holder.keep, None)
    assert holder.stopped == []


def test_a_whole_note_that_names_no_root_is_not_success(holder, monkeypatch):
    holder.keep = RewriteKeep([None])
    lane.live_note(holder.lane).write_text(json.dumps({"pid": 1}), encoding="utf-8")
    clock = iter(range(1000))
    monkeypatch.setattr(lane, "time", types.SimpleNamespace(monotonic=lambda: float(next(clock)), sleep=lambda s: None))
    monkeypatch.setattr(lane, "drop_dead_note", lambda *a: None)
    proc, why = lane.start_holder("root", holder.lane, "model", 60)
    assert proc is None and why and holder.stopped == [holder.keep]


@pytest.fixture
def tree(tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    (root / "a.txt").write_text("one\n", encoding="utf-8")
    return root


def test_a_count_log_that_cannot_be_written_is_a_json_error(tree, monkeypatch, capsys):
    real = Path.write_text

    def write(self, *args, **kw):
        if self.name == "count.log":
            raise PermissionError(13, "Permission denied", str(self))
        return real(self, *args, **kw)
    monkeypatch.setattr(Path, "write_text", write)
    code, out = run_rewrite(capsys, "open", tree, tree / "lane")
    assert code == lane.EXIT_FAILED and "count.log" in out["error"]
    assert not (tree / "lane" / "LANE.json").exists()


def test_an_index_log_that_cannot_be_opened_is_a_json_error(tree, tmp_path, monkeypatch, capsys):
    def held(file, *args, **kw):
        if Path(file).name == "index.log":
            raise PermissionError(13, "Permission denied", str(file))
        return open(file, *args, **kw)
    monkeypatch.setattr(lane, "open", held, raising=False)
    monkeypatch.setattr(lane, "missing", lambda model: ([], "model"))
    monkeypatch.setattr(lane, "mean_suffix", lambda model: None)
    code, out = run_rewrite(capsys, "open", tree, tmp_path / "lane")
    assert code == lane.EXIT_FAILED and "index.log" in out["error"]
    assert not (tmp_path / "lane" / "LANE.json").exists()


def test_nothing_is_read_again_between_committing_the_lane_and_reporting_it(tree, monkeypatch, capsys):
    real, calls = lane.load_snapshot, []

    def once(folder):
        calls.append(folder)
        if len(calls) > 1:                            # count-open locked or touched since the first read
            raise PermissionError(13, "Permission denied", str(folder))
        return real(folder)
    monkeypatch.setattr(lane, "load_snapshot", once)
    code, out = run_rewrite(capsys, "open", tree, tree / "lane")
    assert (code, out["state"], out["files_at_open"]) == (lane.EXIT_OK, "open", 1)
    assert len(calls) == 1


def test_changed_refuses_a_root_that_is_gone(tmp_path, capsys):
    root, home = made_lane(tmp_path)                  # the root was never made: unplugged, renamed or offline
    code, out = run_rewrite(capsys, "changed", home, "--no-refresh")
    assert code == lane.EXIT_FAILED and str(root) in out["error"]
    assert "deleted" not in out and "counts" not in out


def test_close_of_a_root_that_is_gone_still_closes_and_lists_nothing_as_deleted(tmp_path, capsys):
    root, home = made_lane(tmp_path)                  # close is what stops the holder, so it is not refused
    code, out = run_rewrite(capsys, "close", home)
    assert code == lane.EXIT_FAILED and str(root) in out["error"]
    assert (out["state"], out["counts"]) == ("closed", None)
    page = (home / "CLOSE.md").read_text(encoding="utf-8")
    assert "Not compared" in page and "a.txt" not in page and "## Deleted" not in page
    assert json.loads((home / "LANE.json").read_text(encoding="utf-8"))["state"] == "closed"


def unlistable(monkeypatch, name):
    """Every folder of this name refuses to be listed, as one another login owns or a share that went offline does."""
    real = os.scandir

    def scandir(path="."):
        if os.path.basename(os.path.normpath(path)) == name:
            raise PermissionError(13, "Permission denied", str(path))
        return real(path)
    monkeypatch.setattr(lane.count.os, "scandir", scandir)


def test_changed_refuses_when_a_folder_of_the_snapshot_cannot_be_listed(tmp_path, monkeypatch, capsys):
    root, home = made_lane(tmp_path, rows=("3\t1\t0\ta.txt", "3\t1\t0\tsub/b.txt"))
    (root / "sub").mkdir(parents=True)
    (root / "sub" / "b.txt").write_text("two", encoding="utf-8")
    (root / "a.txt").write_text("one", encoding="utf-8")
    unlistable(monkeypatch, "sub")
    code, out = run_rewrite(capsys, "changed", home, "--no-refresh")
    assert code == lane.EXIT_FAILED and "cannot be read" in out["error"]
    assert "deleted" not in out and "counts" not in out
    code, out = run_rewrite(capsys, "close", home)
    assert code == lane.EXIT_FAILED and out["counts"] is None
    assert "b.txt" not in (home / "CLOSE.md").read_text(encoding="utf-8")


def test_changed_refuses_a_root_that_is_there_but_cannot_be_listed(tmp_path, monkeypatch, capsys):
    root, home = made_lane(tmp_path)                  # an unplugged drive can leave its mount folder behind
    root.mkdir()
    unlistable(monkeypatch, "root")
    code, out = run_rewrite(capsys, "changed", home, "--no-refresh")
    assert code == lane.EXIT_FAILED and str(root) in out["error"]
    assert "deleted" not in out


def test_a_folder_that_hides_no_file_of_the_snapshot_does_not_stop_the_lists(tmp_path, monkeypatch, capsys):
    root, home = made_lane(tmp_path)                  # unreadable at open too: the snapshot has nothing of it
    (root / "sub").mkdir(parents=True)
    (root / "a.txt").write_text("one!", encoding="utf-8")
    unlistable(monkeypatch, "sub")
    code, out = run_rewrite(capsys, "changed", home, "--no-refresh")
    assert (code, out["changed"], out["deleted"]) == (lane.EXIT_OK, ["a.txt"], [])


def test_a_deleted_file_is_listed_when_the_folder_that_cannot_be_read_is_another_one(tmp_path, monkeypatch, capsys):
    root, home = made_lane(tmp_path)                  # a.txt is gone, and sub never held a file of the snapshot
    (root / "sub").mkdir(parents=True)
    unlistable(monkeypatch, "sub")
    code, out = run_rewrite(capsys, "changed", home, "--no-refresh")
    assert (code, out.get("deleted")) == (lane.EXIT_OK, ["a.txt"])


def test_a_root_that_is_there_still_lists_what_was_deleted(tmp_path, capsys):
    root, home = made_lane(tmp_path)
    root.mkdir()
    code, out = run_rewrite(capsys, "changed", home, "--no-refresh")
    assert (code, out["deleted"]) == (lane.EXIT_OK, ["a.txt"])


def test_a_findings_row_whose_quote_holds_a_lone_cr_is_one_row(tmp_path):
    f = tmp_path / "f.tsv"
    f.write_bytes(b"a.txt\t1\tone\rtwo\r\nb.txt\t2\tq\r\n")
    assert [(r[0], r[1]) for r in lane.read_findings(f)] == [("a.txt", 1), ("b.txt", 2)]


def test_a_count_file_held_open_for_a_moment_does_not_end_the_open(tmp_path, monkeypatch):
    if os.name != "nt":
        pytest.skip("only Windows refuses to replace a file another program holds")
    (tmp_path / "files.tsv").write_text("3\t1\t0\ta.txt\n3\t1\t0\tlane/x\n", encoding="utf-8")
    real, calls = os.replace, []

    def replace(src, dst):
        calls.append(dst)
        if len(calls) == 1:
            raise PermissionError(13, "Access is denied")
        return real(src, dst)
    monkeypatch.setattr(lane.os, "replace", replace)
    lane.drop_lane_rows(tmp_path, "lane")
    assert "a.txt" in (tmp_path / "files.tsv").read_text(encoding="utf-8") and len(calls) == 2


def test_dot_and_empty_parts_of_a_path_are_dropped_and_dot_dot_is_kept(tmp_path):
    f = tmp_path / "f.tsv"
    f.write_text("./src/a.py\t1\tq\nsrc//a.py\t1\tq\nsrc/a.py/\t1\tq\n.\\src\\a.py\t1\tq\n../a.py\t1\tq\n/src/a.py\t1\tq\n", encoding="utf-8")
    assert [r[0] for r in lane.read_findings(f)] == ["src/a.py"] * 4 + ["../a.py", "/src/a.py"]


def test_a_true_quote_under_a_dotted_path_is_confirmed(tmp_path, capsys):
    root, home = made_lane(tmp_path)
    (root / "src").mkdir(parents=True)
    (root / "src" / "a.py").write_text("x = 1\n", encoding="utf-8")
    (tmp_path / "f.tsv").write_text("./src/a.py\t1\tx = 1\n../a.py\t1\tx = 1\n", encoding="utf-8")
    code, out = run_rewrite(capsys, "check", home, tmp_path / "f.tsv", "--out", tmp_path / "out.tsv")
    assert [(r["path"], r["verdict"]) for r in out["results"]] == [("src/a.py", "CONFIRMED"), ("../a.py", "NOT CONFIRMED")]
    assert out["results"][1]["note"].startswith("refused")


def test_compare_reads_the_path_the_same_way(tmp_path):
    f = tmp_path / "f.tsv"
    f.write_text("./src/a.py\t1\tq\n", encoding="utf-8")
    assert list(lane.read_rows(f)) == [("src/a.py", 1)]


def test_a_lone_cr_does_not_end_a_line(tmp_path):
    (tmp_path / "log.txt").write_bytes(b"10%\r20%\r30%\r40%\r50%\r60%\rdone: 7 files\r\nnext\n")
    got, why = lane.disk_lines(tmp_path, "log.txt", [1])
    assert why is None and sorted(got) == [1, 2]
    assert got[1].endswith("done: 7 files") and got[2] == "next"
    out = lane.confirm_on_disk(tmp_path, "log.txt", 1, "done: 7 files")
    assert (out["confirmed"], out["on_that_exact_line"]) == (True, True)


def test_a_file_that_is_there_but_fails_to_read_is_not_called_missing(tmp_path, monkeypatch):
    (tmp_path / "a.txt").write_text("one\n", encoding="utf-8")
    errors = [OSError(5, "Input/output error"), FileNotFoundError(2, "No such file or directory")]

    def failing(file, *args, **kw):
        raise errors.pop(0)
    monkeypatch.setattr(lane, "open", failing, raising=False)
    assert lane.disk_lines(tmp_path, "a.txt", [1]) == (None, "the file cannot be read: Input/output error")
    assert lane.disk_lines(tmp_path, "a.txt", [1]) == (None, "the file is not on disk")


def test_a_line_field_that_is_not_a_whole_number_names_its_row(tmp_path):
    f = tmp_path / "f.tsv"
    for field in ("12-14", "L12", "12.0"):
        f.write_text(f"a.py\t1\tq\na.py\t{field}\tq\n", encoding="utf-8")
        with pytest.raises(ValueError) as failure:
            lane.read_findings(f)
        assert "row 2" in str(failure.value) and repr(field) in str(failure.value)


def test_a_path_the_system_refuses_as_a_name_is_not_called_a_file_that_is_there(tmp_path, monkeypatch):
    (tmp_path / "a.txt").write_text("one\n", encoding="utf-8")
    errors = [OSError(errno.ENAMETOOLONG, "File name too long"), OSError(errno.EINVAL, "Invalid argument"),
              IsADirectoryError(errno.EISDIR, "Is a directory")]

    def failing(file, *args, **kw):
        raise errors.pop(0)
    monkeypatch.setattr(lane, "open", failing, raising=False)
    assert lane.disk_lines(tmp_path, "a.txt", [1]) == (None, "the path cannot be read")
    assert lane.disk_lines(tmp_path, "a.txt", [1]) == (None, "the path cannot be read")
    assert lane.disk_lines(tmp_path, "a.txt", [1]) == (None, "the file is not on disk")


def test_compare_names_the_row_too(tmp_path):
    f = tmp_path / "f.tsv"
    f.write_text("a.py\t1\tq\n\na.py\t12-14\tq\n", encoding="utf-8")
    with pytest.raises(ValueError) as failure:
        lane.read_rows(f)
    assert "row 3" in str(failure.value) and "'12-14'" in str(failure.value)


class ReusedId:
    """keep (10) started a child (20) that ends before it can be opened. Before that child, id 20 was a stranger's, and
    the stranger left its own child (30). Process 40 is a true child of 20. A handle here is the process id."""

    def __init__(self, now):
        second = 10_000_000
        self.born = {10: now - 9 * second, 30: now - 6 * second, 40: now - 2 * second}
        self.child_20_born = now - 3 * second
        self.rows, self.i, self.ended = [(20, 10), (30, 20), (40, 20)], 0, []

    def CreateToolhelp32Snapshot(self, *_):
        return 99

    def Process32FirstW(self, _, ref):
        self.i = 0
        return self.Process32NextW(_, ref)

    def Process32NextW(self, _, ref):
        if self.i == len(self.rows):
            return 0
        ref._obj.pid, ref._obj.parent = self.rows[self.i]
        self.i += 1
        return 1

    def OpenProcess(self, _access, _inherit, pid):
        if pid in self.born:
            return pid
        ctypes.set_last_error(87)
        return None

    def TerminateProcess(self, handle, _):
        self.ended.append(handle)

    def WaitForSingleObject(self, handle, _):
        return 0 if handle in self.ended else 258

    def CloseHandle(self, _):
        return 1


@pytest.mark.skipif(os.name != "nt", reason="the Windows way to end a process tree")
def test_a_strangers_child_older_than_the_ended_process_that_took_its_parents_id_is_not_ended(monkeypatch):
    class Record(ctypes.Structure):
        _fields_ = [("size", ctypes.c_ulong), ("pid", ctypes.c_ulong), ("parent", ctypes.c_ulong)]
    k = ReusedId(lane.file_time(time.time_ns()))
    monkeypatch.setattr(lane, "windows_kernel", lambda: (k, Record))
    monkeypatch.setattr(lane, "started_at", lambda kernel, handle: k.born[handle])
    monkeypatch.setattr(lane, "start_times", lambda: {10: k.born[10], 20: k.child_20_born, 30: k.born[30], 40: k.born[40]})
    left = lane.stop_tree_windows(types.SimpleNamespace(pid=10))
    assert 30 not in k.ended, "an unrelated process was ended"
    assert (sorted(set(k.ended)), left) == ([10, 40], [])


@pytest.mark.skipif(os.name != "nt", reason="the Windows way to end a process tree")
def test_without_the_start_time_the_true_children_of_an_ended_process_are_still_ended(monkeypatch):
    class Record(ctypes.Structure):
        _fields_ = [("size", ctypes.c_ulong), ("pid", ctypes.c_ulong), ("parent", ctypes.c_ulong)]
    k = ReusedId(lane.file_time(time.time_ns()))
    monkeypatch.setattr(lane, "windows_kernel", lambda: (k, Record))
    monkeypatch.setattr(lane, "started_at", lambda kernel, handle: k.born[handle])
    monkeypatch.setattr(lane, "start_times", lambda: {})
    assert lane.stop_tree_windows(types.SimpleNamespace(pid=10)) == [] and 40 in k.ended


class RowsBase(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(scratch.cleanup)
        self.base = Path(scratch.name)
        self.root, self.lane, self.no_model = self.base / "root", self.base / "lane", self.base / "no model"
        self.root.mkdir()
        self.no_model.mkdir()
        (self.root / "a.py").write_text("x = 1\ny = 2\n", encoding="utf-8")
        self.note, self.page = self.lane / "index" / "LIVE.json", self.lane / "CLOSE.md"

    def open(self):
        code, out = run("open", self.root, self.lane, "--model", self.no_model)
        self.assertEqual(code, 0, out)

    def held(self, keeper, note):
        """An open lane that says a holder with this process id holds it, with this object in LIVE.json."""
        self.open()
        self.note.parent.mkdir(exist_ok=True)
        info = json.loads((self.lane / "LANE.json").read_text(encoding="utf-8"))
        if isinstance(note, dict) and "opening" not in note:
            note = {**note, "opening": info.get("opening")}       # this open's own holder: it publishes the lane's word for the open
        self.note.write_text(json.dumps(note), encoding="utf-8")
        lane.write_lane(self.lane, info | {"held": True, "holder_pid": keeper})

    def state(self):
        return json.loads((self.lane / "LANE.json").read_text(encoding="utf-8"))["state"]

    def rows(self, name, data):
        p = self.base / name
        p.write_bytes(data)
        return p


class Compare(RowsBase):
    def test_a_lone_cr_in_a_quote_does_not_cut_the_row_in_two(self):
        a = self.rows("a.tsv", b"src/a.py\t3\tfirst half\rsecond half\n")
        b = self.rows("b.tsv", b"src/a.py\t3\tfirst half second half\n")
        code, out = run("compare", a, b)
        self.assertEqual(code, lane.EXIT_OK, out)
        self.assertTrue(out["agree_all"])

    def test_crlf_rows_still_read_as_before(self):
        a = self.rows("a.tsv", b"src/a.py\t3\twords here\r\nsrc/b.py\t4\tmore\r\n")
        b = self.rows("b.tsv", b"src/a.py\t3\twords here\nsrc/b.py\t4\tmore\n")
        code, out = run("compare", a, b)
        self.assertEqual(code, lane.EXIT_OK, out)
        self.assertEqual(out["counts"]["agree"], 2)

    def test_a_bad_row_is_named_with_its_file(self):
        good = self.rows("good.tsv", b"src/a.py\t3\tsome words\n")
        for row in ("src/a.py\t0\tsome words", "\t3\tsome words", "src/a.py\t3\t\"\"", "src/a.py\tthree\tsome words"):
            with self.subTest(row=row):
                bad = self.rows("bad.tsv", b"src/a.py\t3\tsome words\n" + row.encode() + b"\n")
                code, out = run("compare", good, bad)
                self.assertEqual(code, lane.EXIT_USAGE)
                self.assertIn(str(bad), out["error"])
                self.assertIn(repr(row), out["error"])
                self.assertNotIn(str(good), out["error"])


class Verdicts(RowsBase):
    def test_a_long_first_line_is_not_read_whole(self):
        self.open()
        (self.root / "VERIFY-REPORT.md").write_bytes(b"\n  \nPASS " + b"x" * 1_000_000)
        with patch.object(lane, "LINE_MAX", 4096):    # the real limit is too large to write a file for
            code, out = run("close", self.lane)
        self.assertEqual(code, 0, out)
        first = out["verdicts"][0]["first_line"]
        self.assertLessEqual(len(first), 4096)        # not the million characters of the line
        self.assertTrue(first.startswith("PASS xxx"))

    def test_the_first_line_with_words_is_still_the_verdict(self):
        (self.root / "VERIFY-REPORT.md").write_bytes(b"\xef\xbb\xbf\r\n \r\n  FAIL: two not confirmed  \r\nmore\r\n")
        (self.root / "sub").mkdir()
        (self.root / "sub" / "VERIFY-REPORT.md").write_text("PASS\nmore\n", encoding="utf-16")
        (self.root / "empty").mkdir()
        (self.root / "empty" / "VERIFY-REPORT.md").write_bytes(b"\n\n   \n")
        got = lane.verdicts(self.root, ["VERIFY-REPORT.md", "sub/VERIFY-REPORT.md", "empty/VERIFY-REPORT.md", "a.py"])
        self.assertEqual(got, [("VERIFY-REPORT.md", "FAIL: two not confirmed"), ("sub/VERIFY-REPORT.md", "PASS"),
                               ("empty/VERIFY-REPORT.md", "(empty)")])


class CloseOwnership(RowsBase):
    """Whose lane, and whose holder: close stops and clears only what it can show is this login's own, on this computer."""

    def dead(self, **more):
        """An open, held lane whose holder and keeper have both ended, with the holder's notice left behind."""
        self.held(ended_pid(), {})
        note = {"root": str(self.root), "pid": ended_pid(), "port": 9, "token": "old", "opening": self.lane_json().get("opening"), **more}
        self.note.write_text(json.dumps({k: v for k, v in note.items() if v is not None}), encoding="utf-8")
        return note

    def lane_json(self):
        return json.loads((self.lane / "LANE.json").read_text(encoding="utf-8"))

    def set_lane(self, **change):
        info = self.lane_json()
        for key, value in change.items():
            if value is None:
                info.pop(key, None)
            else:
                info[key] = value
        lane.write_lane(self.lane, info)

    def everything(self):
        """Every file under the test's folder with its bytes, the lock file apart: what a refused close may not change."""
        return {p.relative_to(self.base).as_posix(): p.read_bytes() for p in sorted(self.base.rglob("*"))
                if p.is_file() and p.name not in ("LIVE.lock", "open.lock")}

    def untouched(self, code_wanted, why):
        """Close, and check it was refused with nothing asked of a holder, nothing waited for, and no byte changed."""
        before = self.everything()
        with patch.object(lane, "ask_holder", return_value=None) as ask, patch.object(lane, "walk", side_effect=lane.walk) as walk, \
                patch.object(lane, "STOP_WAIT", 0.2), patch.object(lane, "wait_for_keeper", return_value=True) as waited, \
                patch.object(lane, "stop_tree", return_value=[]) as ended:
            code, out = run("close", self.lane)
        self.assertEqual(code, code_wanted, out)
        self.assertIn(why, out["error"])
        self.assertEqual((ask.call_count, walk.call_count, waited.call_count, ended.call_count), (0, 0, 0, 0))
        self.assertEqual(self.everything(), before)
        self.assertEqual(self.state(), before and self.lane_json()["state"])
        return out

    def kept(self, why):
        """Close a lane whose holder is silent and ended, and check the notice was kept, at once, with the lane still open."""
        was = self.note.read_bytes()
        with patch.object(lane, "ask_holder", return_value=None), patch.object(lane, "STOP_WAIT", 5):
            t = time.monotonic()
            code, out = run("close", self.lane)
        self.assertEqual(code, lane.EXIT_FAILED, out)
        self.assertLess(time.monotonic() - t, 4, "a holder known to have ended is not waited for")
        self.assertIn("lane remains open", out["error"])
        self.assertIn(why, out["error"])
        self.assertIn("LIVE.json", out["error"])
        self.assertEqual(self.note.read_bytes(), was)
        self.assertEqual(self.state(), "open")
        self.assertFalse(self.page.exists())
        return out

    def test_open_records_its_own_word_and_the_computer_and_login_it_ran_on(self):
        self.open()
        first = self.lane_json()
        self.assertRegex(first["opening"], r"^[0-9a-f]{16}$")
        self.assertRegex(first["opened_on"]["key"], r"^[0-9a-f]{32}$")
        self.assertIn(first["opened_on"]["kind"], ("machine-id", "name"))
        self.assertIsInstance(first["opened_on"]["host"], str)
        self.assertEqual(first["opened_on"]["key"], lane.machine_key()[0])
        self.assertEqual(run("close", self.lane)[0], 0)
        shutil.rmtree(self.lane)
        self.open()
        self.assertNotEqual(self.lane_json()["opening"], first["opening"])       # a word for each open, never one for the lane
        self.assertEqual(self.lane_json()["opened_on"], first["opened_on"])      # the same computer and login every time

    def test_the_holder_is_started_with_this_opens_word(self):
        seen = []

        class Started:
            pid = 1

            def poll(self):
                return None

        def popen(cmd, **kw):
            seen.append(cmd)
            raise OSError("not started: only the command is wanted here")

        with patch.object(lane.subprocess, "Popen", popen):
            try:
                lane.start_holder(self.root, self.base, "model", 60, opening="0123456789abcdef")
            except OSError:
                pass
        self.assertTrue(seen, "the holder's command was never built")
        at = seen[0].index("--opening")
        self.assertEqual(seen[0][at + 1], "0123456789abcdef")
        self.assertIn("keep", seen[0])

    def test_a_dead_holder_of_this_logins_own_lane_is_still_cleared(self):
        self.dead()
        if lane.machine_key()[1] != "machine-id":
            self.skipTest("this system gives no machine id and login id: such a lane's notice is never cleared for it")
        with patch.object(lane, "ask_holder", return_value=None) as ask, patch.object(lane, "STOP_WAIT", 5):
            code, out = run("close", self.lane)
        self.assertEqual((code, out.get("state"), out.get("holder_stopped")), (0, "closed", True), out)
        self.assertEqual(ask.call_args.args[3], (9, "old"))       # /stop went to the holder that was looked at, by its port and token
        self.assertFalse(self.note.exists())

    def test_stop_goes_to_the_holder_that_was_judged_and_to_no_other(self):
        self.dead(port=4321, token="judged")
        sent = []
        import bridge

        def call_at(port, token, path, payload):
            sent.append((port, token, path))
            self.note.write_text(json.dumps({"root": str(self.root), "pid": 1, "port": 9999, "token": "another"}), encoding="utf-8")
            raise OSError("no answer")

        def call(*a):
            sent.append(("the notice was read again", *a))
            raise OSError("no answer")

        with patch.object(bridge, "call_at", call_at), patch.object(bridge, "call", call), patch.object(lane, "STOP_WAIT", 0.2):
            run("close", self.lane)
        self.assertEqual(sent, [(4321, "judged", "/stop")])
        self.assertIsNone(lane.ask_holder(self.lane, "/stop", {}, None))          # a notice that names no holder: nothing is sent
        self.assertIsNone(lane.endpoint({"port": "x", "token": "t"}))
        self.assertIsNone(lane.endpoint({"port": 9}))
        self.assertEqual(lane.endpoint({"port": 9, "token": "t"}), (9, "t"))

    def test_a_notice_rewritten_while_it_is_judged_is_kept(self):
        alive = sleeper()
        self.addCleanup(alive.wait)
        self.addCleanup(alive.kill)
        for name, change in (("the same open's holder, started again", {"port": 10, "token": "new"}),
                             ("another process", {"pid": alive.pid, "port": 10, "token": "new"})):
            with self.subTest(newer=name):
                note = self.dead()
                newer = json.dumps({**note, **change})
                real, first = lane.has_ended, [True]

                def ended(pid, seen):                             # a holder writes its notice while the old one is judged
                    if first[0]:
                        first[0] = False
                        self.note.write_text(newer, encoding="utf-8")
                    return real(pid, seen)

                with patch.object(lane, "ask_holder", return_value=None), patch.object(lane, "has_ended", side_effect=ended), \
                        patch.object(lane, "STOP_WAIT", 0.2):
                    code, out = run("close", self.lane)
                self.assertEqual(code, lane.EXIT_FAILED, out)
                self.assertEqual(self.note.read_text(encoding="utf-8"), newer)     # the new notice is as its holder wrote it
                self.assertEqual(self.state(), "open")
                shutil.rmtree(self.lane)

    def test_a_lane_opened_on_another_computer_or_login_is_refused_before_anything(self):
        for with_note in (True, False):
            with self.subTest(notice=with_note):
                self.dead()
                if not with_note:
                    self.note.unlink()
                self.set_lane(opened_on={"key": "0" * 32, "kind": "machine-id", "host": "the-other-pc"})
                self.untouched(lane.EXIT_STATE, "the-other-pc")
                shutil.rmtree(self.lane)

    def test_one_path_on_two_computers_closes_only_where_it_was_opened(self):
        here, there = ("a" * 32, "machine-id", "pc-a"), ("b" * 32, "machine-id", "pc-b")
        with patch.object(lane, "machine_key", return_value=here, create=True):
            self.open()
        with patch.object(lane, "machine_key", return_value=there, create=True):
            code, out = run("close", self.lane)
        self.assertEqual(code, lane.EXIT_STATE, out)
        self.assertIn("pc-a", out["error"])
        self.assertEqual(self.state(), "open")
        with patch.object(lane, "machine_key", return_value=here, create=True):
            code, out = run("close", self.lane)
        self.assertEqual(code, lane.EXIT_OK, out)
        self.assertEqual(self.state(), "closed")

    def test_a_held_lane_of_an_earlier_version_is_not_stopped_and_says_what_to_do(self):
        for name, opening in (("its holder answers", None), ("a notice that carries a word", "feedfacefeedface")):
            with self.subTest(notice=name):
                self.dead(opening=opening)
                self.set_lane(opened_on=None, opening=None)       # as 1.13.2 and earlier wrote LANE.json
                out = self.untouched(lane.EXIT_STATE, "earlier version")
                self.assertIn("bridge.py", out["error"])
                self.assertIn("stop", out["error"])
                self.assertIn("--holder-ended", out["error"])     # a plain close is refused again once the notice has gone
                shutil.rmtree(self.lane)

    def test_a_holder_this_lanes_open_did_not_start_is_not_stopped(self):
        for name, opening in (("another open's word", "feedfacefeedface"), ("no word at all", None)):
            with self.subTest(notice=name):
                self.dead(opening=opening)
                self.untouched(lane.EXIT_STATE, "foreign holder")
                shutil.rmtree(self.lane)

    def test_a_lane_known_only_by_names_keeps_a_silent_holders_notice(self):
        self.dead()
        self.set_lane(opened_on={**self.lane_json()["opened_on"], "kind": "name"})
        self.kept("close again")

    def test_this_logins_own_lane_with_no_notice_is_closed_once_its_keeper_is_seen_to_have_ended(self):
        self.dead()
        self.note.unlink()                                        # its holder was stopped through the bridge, and took its notice away
        if lane.machine_key()[1] != "machine-id":
            self.skipTest("this system gives no machine id and login id: a process id shows nothing of such a lane")
        code, out = run("close", self.lane)
        self.assertEqual((code, out.get("state"), out.get("holder_stopped")), (lane.EXIT_OK, "closed", True), out)

    def test_a_cut_short_open_that_is_not_shown_to_be_this_logins_own_is_left_alone(self):
        for name, with_note in (("a keeper's process id only", False), ("a notice too", True)):
            with self.subTest(left=name):
                self.dead()
                if not with_note:
                    self.note.unlink()
                self.set_lane(state="opening", opened_on=None, opening=None)
                self.untouched(lane.EXIT_STATE, "earlier version" if with_note else "cut short")
                shutil.rmtree(self.lane)

    def test_a_record_of_where_it_was_opened_that_is_empty_or_damaged_counts_as_none(self):
        mine = lane.machine_key()[0]
        for name, record, why in (("empty", {}, "earlier version"), ("not a record", "this pc", "earlier version"),
                                  ("no key", {"kind": "machine-id", "host": "x"}, "earlier version"),
                                  ("this computer's key, a kind this version does not write", {"key": mine, "kind": "trust me", "host": "x"}, "earlier version"),
                                  ("another key, a kind this version does not write", {"key": "a" * 32, "kind": "trust me", "host": "pc-x"}, "pc-x")):
            with self.subTest(opened_on=name):
                self.dead()
                self.set_lane(opened_on=record)
                self.assertFalse(lane.is_own(self.lane_json()))
                self.untouched(lane.EXIT_STATE, why)              # no /stop is sent on a record that shows nothing
                shutil.rmtree(self.lane)

    def test_a_restarted_holder_of_the_same_open_is_this_lanes_own_and_is_stopped(self):
        self.dead(pid=None, port=4444, token="after the restart")           # keep started the worker again: a new token, the same word
        asked = []

        def stop(_lane, path, _payload, at):
            asked.append((path, at))
            self.note.unlink()
            return {"stopping": True}

        with patch.object(lane, "ask_holder", stop):
            code, out = run("close", self.lane)
        self.assertEqual((code, out.get("state")), (lane.EXIT_OK, "closed"), out)
        self.assertEqual(asked, [("/stop", (4444, "after the restart"))])

    def test_a_held_lane_with_no_notice_is_closed_only_on_proof_or_on_the_users_word(self):
        cases = (("an earlier version's lane", {"opened_on": None, "opening": None}, "earlier version", lane.EXIT_STATE),
                 ("a lane that names no holder process", {"holder_pid": None}, "names no holder process", lane.EXIT_STATE),
                 ("a lane known only by names", {"opened_on": "name"}, "machine id", lane.EXIT_STATE))
        for name, change, why, code_wanted in cases:
            with self.subTest(lane=name):
                self.dead()
                self.note.unlink()
                if change.get("opened_on") == "name":
                    change = {"opened_on": {**self.lane_json()["opened_on"], "kind": "name"}}
                info = self.lane_json() | change
                lane.write_lane(self.lane, {k: v for k, v in info.items() if v is not None} | ({"holder_pid": None} if "holder_pid" in change else {}))
                out = self.untouched(code_wanted, why)
                self.assertIn("--holder-ended", out["error"])
                self.assertEqual(self.state(), "open")                    # still open: it can be closed once the truth is known
                code, out = run("close", self.lane, "--holder-ended")
                self.assertEqual((code, out.get("state")), (lane.EXIT_OK, "closed"), out)
                self.assertIsNone(out["holder_stopped"])                  # the user's word, not something close saw
                shutil.rmtree(self.lane)

    def test_the_look_at_a_notice_and_its_removal_are_one_step_under_the_shared_lock(self):
        import bridge
        self.note.parent.mkdir(parents=True)
        old, newer = b'{"pid": 1, "token": "old"}', b'{"pid": 2, "token": "new"}'
        self.note.write_bytes(old)
        self.assertEqual(lane.clear_note(self.note, old), "")     # the notice that was judged: removed
        self.assertFalse(self.note.exists())
        self.assertEqual(lane.clear_note(self.note, old), "")     # already gone: its holder took it away itself
        self.note.write_bytes(newer)
        self.assertIn("wrote its notice", lane.clear_note(self.note, old))        # another is there now: kept
        self.assertEqual(self.note.read_bytes(), newer)
        with bridge.live_lock(self.note.parent) as mine:          # a holder is publishing just now
            self.assertIs(mine, True)
            with patch.object(bridge, "live_lock", lambda index, wait=0.1, real=bridge.live_lock: real(index, 0.1)):
                why = lane.clear_note(self.note, newer)
        self.assertIn("lock", why)
        self.assertEqual(self.note.read_bytes(), newer)
        self.assertEqual(lane.clear_note(self.note, newer), "")   # the lock is free again: the judged notice goes
        self.assertEqual(sorted(p.name for p in self.note.parent.iterdir()), ["LIVE.lock"])


    def test_the_users_word_never_comes_with_a_stop(self):
        for name, state in (("an open lane", "open"), ("a cut-short open", "opening")):
            with self.subTest(lane=name):
                self.dead()
                self.set_lane(state=state)
                before = self.everything()
                with patch.object(lane, "ask_holder", return_value={"stopping": True}) as ask, \
                        patch.object(lane, "stop_tree", return_value=[]) as ended, patch.object(lane, "STOP_WAIT", 0.2):
                    code, out = run("close", self.lane, "--holder-ended")
                self.assertEqual(code, lane.EXIT_STATE, out)
                self.assertIn("LIVE.json is there", out["error"])
                self.assertEqual((ask.call_count, ended.call_count), (0, 0))      # a word that the holder has ended stops nothing
                self.assertEqual(self.everything(), before)
                shutil.rmtree(self.lane)

    def test_a_cut_short_open_closed_on_the_users_word_ends_no_process(self):
        self.dead()
        self.note.unlink()
        self.set_lane(state="opening")
        with patch.object(lane, "ask_holder", return_value=None) as ask, patch.object(lane, "stop_tree", return_value=[]) as ended:
            code, out = run("close", self.lane, "--holder-ended")
        self.assertEqual((code, out.get("state")), (lane.EXIT_OK, "closed"), out)
        self.assertIsNone(out["holder_stopped"])
        self.assertEqual((ask.call_count, ended.call_count), (0, 0))

    def test_a_notice_that_appears_while_the_keeper_is_waited_for_keeps_the_lane_open(self):
        newer = json.dumps({"root": str(self.root), "pid": 1, "port": 10, "token": "new", "opening": "feedfacefeedface"})
        for name, with_note in (("the holder answered and took its notice away", True), ("no notice was left", False)):
            with self.subTest(close=name):
                self.dead()
                if not with_note:
                    self.note.unlink()

                def stop(_lane, _path, _payload, _at):
                    self.note.unlink()
                    return {"stopping": True}

                def waited(pid, seen=None, wait=5000):            # another holder starts on this index while the old keeper ends
                    self.note.write_text(newer, encoding="utf-8")
                    return True

                with patch.object(lane, "ask_holder", stop), patch.object(lane, "wait_for_keeper", waited):
                    code, out = run("close", self.lane)
                self.assertEqual(code, lane.EXIT_FAILED, out)
                self.assertIn("appeared while the lane was being closed", out["error"])
                self.assertEqual(self.note.read_text(encoding="utf-8"), newer)     # the new holder's notice is whole
                self.assertEqual(self.state(), "open")
                self.assertFalse(self.page.exists())
                shutil.rmtree(self.lane)

    def test_a_keeper_that_is_not_named_or_cannot_be_seen_is_not_taken_to_have_ended(self):
        for name, keeper, seen in (("the lane names no keeper", None, True), ("the keeper cannot be seen", "a process id", None)):
            with self.subTest(keeper=name):
                self.dead()
                if keeper is None:
                    lane.write_lane(self.lane, self.lane_json() | {"holder_pid": None})

                def stop(_lane, _path, _payload, _at):
                    self.note.unlink()
                    return {"stopping": True}

                with patch.object(lane, "ask_holder", stop), patch.object(lane, "wait_for_keeper", return_value=seen):
                    code, out = run("close", self.lane)
                self.assertEqual(code, lane.EXIT_FAILED, out)
                self.assertIn("not taken to have ended", out["error"])
                self.assertIn("--holder-ended", out["error"])
                self.assertEqual(self.state(), "open")
                with patch.object(lane, "wait_for_keeper", return_value=seen):
                    code, out = run("close", self.lane, "--holder-ended")       # the user has looked
                self.assertEqual((code, out.get("state")), (lane.EXIT_OK, "closed"), out)
                self.assertIsNone(out["holder_stopped"])
                shutil.rmtree(self.lane)

    def test_the_clean_up_after_a_cut_short_open_leaves_another_holders_notice(self):
        self.dead()
        mine = self.lane_json()["opening"]
        gone = json.loads(self.note.read_text(encoding="utf-8"))["pid"]
        for name, notice, stays in (("this open's own, its process ended", {"pid": gone, "opening": mine}, False),
                                    ("another open's word, its process ended", {"pid": gone, "opening": "feedfacefeedface"}, True),
                                    ("no word at all, its process ended", {"pid": gone}, True),
                                    ("this open's word, no process named, the tree not confirmed", {"opening": mine}, True)):
            with self.subTest(notice=name):
                self.note.write_text(json.dumps(notice), encoding="utf-8")
                lane.drop_dead_note(self.lane, False, mine)
                self.assertEqual(self.note.exists(), stays)
        self.note.write_text(json.dumps({"pid": gone, "opening": mine}), encoding="utf-8")
        lane.drop_dead_note(self.lane, True)                      # the caller knows no word for the open: nothing that reads is judged
        self.assertTrue(self.note.exists())
        for text in ('{"pid": 12', "[]", "not json at all", ""):  # nothing in these names an open: the tree's end shows nothing
            with self.subTest(unreadable=text):
                self.note.write_text(text, encoding="utf-8")
                lane.drop_dead_note(self.lane, True, mine)
                self.assertEqual(self.note.read_text(encoding="utf-8"), text)
        self.note.write_text(json.dumps({"opening": mine}), encoding="utf-8")
        lane.drop_dead_note(self.lane, True, mine)                # this open's word, and its whole tree confirmed ended: it goes
        self.assertFalse(self.note.exists())


class RowsClose(RowsBase):
    def test_the_lanes_own_holder_under_another_spelling_is_not_foreign(self):
        alias = str(self.base / "mapped drive" / "root")      # not there: resolve() cannot make it the root
        self.held(ended_pid(), {"root": alias})
        self.note.unlink()                            # the holder has gone; only the test of whose it was is left
        real = lane.same_folder
        one = {os.path.normcase(alias), os.path.normcase(str(self.root.resolve()))}

        def same(a, b):
            return {os.path.normcase(str(a)), os.path.normcase(str(b))} == one or real(a, b)

        mine = {"root": alias, "opening": json.loads((self.lane / "LANE.json").read_text(encoding="utf-8"))["opening"]}
        with patch.object(lane, "read_live", return_value=mine), patch.object(lane, "same_folder", same):
            code, out = run("close", self.lane)
        self.assertEqual(code, lane.EXIT_OK, out)
        self.assertEqual(self.state(), "closed")

    def test_a_holder_of_another_folder_is_still_foreign(self):
        self.held(None, {"root": str(self.base)})
        code, out = run("close", self.lane)
        self.assertEqual(code, lane.EXIT_STATE)
        self.assertIn("foreign holder", out["error"])
        self.assertEqual(self.state(), "open")

    def test_no_closing_page_while_the_holder_still_runs(self):
        proc = subprocess.Popen([sys.executable, "-I", "-c", "import time; time.sleep(60)"], stdin=subprocess.DEVNULL)
        self.addCleanup(proc.wait)
        self.addCleanup(proc.kill)
        self.held(proc.pid, {"root": str(self.root), "pid": proc.pid})
        earlier = (f"# Lane closed: an earlier close\n\n- Root: {self.root.resolve()}\n- Opened: 2026-01-01 00:00:00\n"
                   "- Closed: 2026-01-01 00:01:00\n- Held by the holder: yes\n")     # a page close may replace, so it gets that far
        for page, before in ((self.page, None), (self.base / "mine.md", earlier)):
            with self.subTest(page=page.name):
                if before is not None:
                    page.write_text(before, encoding="utf-8")
                with patch.object(lane, "ask_holder", return_value=None), patch.object(lane, "STOP_WAIT", 0.2), \
                        patch.object(lane, "wait_for_keeper", return_value=False):
                    code, out = run("close", self.lane, "--page", page)
                self.assertEqual(code, lane.EXIT_FAILED)
                self.assertIn("lane remains open", out["error"])
                self.assertEqual(self.state(), "open")
                self.assertEqual(page.read_text(encoding="utf-8") if page.exists() else None, before)
                self.assertEqual([p.name for p in page.parent.iterdir() if p.name.startswith(page.name + ".")], [])

    def test_the_page_is_there_once_the_lane_is_closed(self):
        self.open()
        code, out = run("close", self.lane)
        self.assertEqual(code, 0, out)
        self.assertTrue(self.page.read_text(encoding="utf-8").startswith("# Lane closed"))
        self.assertEqual([p.name for p in self.lane.iterdir() if p.name.startswith("CLOSE.md.")], [])

    def test_a_page_that_is_a_folder_is_refused_before_the_holder_is_asked(self):
        self.held(None, {"root": str(self.root)})
        with patch.object(lane, "ask_holder", return_value=None) as ask:
            code, out = run("close", self.lane, "--page", self.base)
        self.assertEqual(code, lane.EXIT_FAILED)
        self.assertIn("closing page", out["error"])
        self.assertEqual(ask.call_count, 0)

    def project(self):
        """Every file of the project with its bytes: what a close may never change."""
        return {p.relative_to(self.root).as_posix(): p.read_bytes() for p in sorted(self.root.rglob("*")) if p.is_file()}

    def refused(self, page, held=True):
        """Close with this page, and check it was refused before the holder was asked, with the lane still open."""
        if held:
            self.held(None, {"root": str(self.root)})
        else:
            self.open()
        before, others = self.project(), sorted(p.name for p in self.base.iterdir())
        with patch.object(lane, "ask_holder", return_value=None) as ask, patch.object(lane, "STOP_WAIT", 0.2), \
                patch.object(lane, "wait_for_keeper", return_value=False):     # were the page let through, the close would not hang
            code, out = run("close", self.lane, "--page", page)
        self.assertEqual(code, lane.EXIT_FAILED, out)
        self.assertIn("closing page", out["error"])
        self.assertIn("lane remains open", out["error"])
        self.assertEqual(ask.call_count, 0)                       # the holder was not stopped for a page that is refused
        self.assertEqual(self.state(), "open")
        self.assertEqual(self.project(), before)                  # no file of the project was written, added or removed
        self.assertEqual(sorted(p.name for p in self.base.iterdir()), others)     # and no draft or page was left beside it
        self.assertFalse(self.page.exists())
        return out

    def test_a_page_that_is_a_file_of_the_project_is_refused_and_left_alone(self):
        target = self.root / "a.py"
        was = target.read_bytes()
        out = self.refused(target)
        self.assertEqual(target.read_bytes(), was)
        self.assertIn("inside the project", out["error"])

    def test_a_new_page_inside_the_project_is_refused(self):
        for held in (True, False):
            with self.subTest(held=held):
                page = self.root / "docs" / "NEW-PAGE.md" if held else self.root / "NEW-PAGE.md"
                page.parent.mkdir(exist_ok=True)
                self.refused(page, held)
                self.assertFalse(page.exists())
                shutil.rmtree(self.lane)                          # a fresh lane for the next case

    def test_a_page_typed_another_way_is_still_inside_the_project(self):
        (self.base / "elsewhere").mkdir()
        was = (self.root / "a.py").read_bytes()
        self.refused(self.base / "elsewhere" / ".." / "root" / "a.py")
        self.assertEqual((self.root / "a.py").read_bytes(), was)

    def test_a_file_outside_the_project_that_is_no_closing_page_is_refused_and_left_alone(self):
        other = "# Lane closed: (no note)\n\n- Root: C:/another/project\n- Opened: 2026-01-01 00:00:00\n- Closed: 2026-01-01 00:01:00\n" \
                "- Held by the holder: no, by the count alone\n"
        for name, old in (("notes.txt", b"my own notes\n"), ("empty.md", b""),
                          ("titled.md", b"# Lane closed: notes\n\nmy own text under a title that looks like a page\n"),
                          ("another project.md", other.encode())):
            with self.subTest(page=name):
                page = self.base / name
                page.write_bytes(old)
                out = self.refused(page, held=name == "notes.txt")
                self.assertEqual(page.read_bytes(), old)
                self.assertIn("not an earlier closing page", out["error"])
                page.unlink()
                shutil.rmtree(self.lane)

    def test_the_page_of_an_earlier_close_of_this_project_is_replaced(self):
        page = self.base / "report.md"
        self.open()
        self.assertEqual(run("close", self.lane, "--page", page)[0], lane.EXIT_OK)
        first = page.read_bytes()
        self.assertTrue(first.startswith(b"# Lane closed: (no note)"))
        shutil.rmtree(self.lane)
        (self.root / "b.py").write_text("z = 3\n", encoding="utf-8")
        code, out = run("open", self.root, self.lane, "--model", self.no_model, "--note", "second run")
        self.assertEqual(code, 0, out)
        before = self.project()
        code, out = run("close", self.lane, "--page", page)
        self.assertEqual(code, lane.EXIT_OK, out)
        self.assertEqual(self.state(), "closed")
        self.assertTrue(page.read_text(encoding="utf-8").startswith("# Lane closed: second run"))
        self.assertEqual(self.project(), before)

    def test_an_earlier_page_with_a_note_of_many_lines_is_still_known_and_replaced(self):
        page, note = self.base / "report.md", "\n".join(f"line {i} of a long note" for i in range(1, 31))
        for run_no in (1, 2):
            with self.subTest(run=run_no):
                code, out = run("open", self.root, self.lane, "--model", self.no_model, "--note", note)
                self.assertEqual(code, 0, out)
                code, out = run("close", self.lane, "--page", page)
                self.assertEqual(code, lane.EXIT_OK, out)
                self.assertIn("line 30 of a long note", page.read_text(encoding="utf-8"))
                shutil.rmtree(self.lane)

    def test_a_link_at_the_pages_place_is_refused_wherever_it_leads(self):
        earlier = self.base / "earlier.md"                        # a real page of this project, outside it
        self.open()
        self.assertEqual(run("close", self.lane, "--page", earlier)[0], lane.EXIT_OK)
        shutil.rmtree(self.lane)
        was = earlier.read_bytes()
        inside, outside = self.root / "link.md", self.base / "link.md"
        made = []
        for link in (inside, outside):
            try:
                link.symlink_to(earlier)
                made.append(link)
            except OSError:                                       # this login may not make links: the look at the entry is stood in for
                pass
        out = self.refused(inside if inside in made else self.root / "would be a link.md", held=False)
        self.assertIn("inside the project", out["error"])         # judged by the folder the entry is in, not by where a link leads
        shutil.rmtree(self.lane)
        if outside in made:
            why = self.refused(outside, held=False)["error"]
        else:
            outside.write_bytes(was)                              # an ordinary file here; the answer about its kind is the link's
            self.assertEqual(lane.page_refusal(outside, str(self.root.resolve()), self.lane), "")      # as a file it is a page
            with patch.object(lane.stat, "S_ISREG", return_value=False):
                why = lane.page_refusal(outside, str(self.root.resolve()), self.lane)
        self.assertIn("a link or not an ordinary file", why)
        self.assertEqual(earlier.read_bytes(), was)

    def test_a_close_cut_short_after_its_page_was_placed_can_be_run_again(self):
        self.open()
        real = lane.write_lane

        def full_disk(folder, info):
            if info.get("state") == "closed":
                raise OSError("no space left")
            return real(folder, info)

        with patch.object(lane, "write_lane", full_disk):
            code, out = run("close", self.lane)
        self.assertEqual(code, lane.EXIT_FAILED)
        self.assertIn("Close again", out["error"])
        self.assertTrue(self.page.is_file())                      # its own page is already there
        code, out = run("close", self.lane)
        self.assertEqual(code, lane.EXIT_OK, out)
        self.assertEqual(self.state(), "closed")

    def test_a_file_named_like_the_draft_is_not_taken_for_the_draft(self):
        self.open()
        page = self.base / "report.md"
        squat = [self.base / f"report.md.{os.getpid()}.tmp", self.lane / f"CLOSE.md.{os.getpid()}.tmp"]
        for p in squat:
            p.write_bytes(b"not a draft: mine")
        code, out = run("close", self.lane, "--page", page)
        self.assertEqual(code, lane.EXIT_OK, out)
        self.assertTrue(page.read_text(encoding="utf-8").startswith("# Lane closed"))
        for p in squat:
            self.assertEqual(p.read_bytes(), b"not a draft: mine", p.name)
        self.assertEqual(sorted(p.name for p in self.base.iterdir() if p.name.startswith("report.md")),
                         ["report.md", squat[0].name])           # the page, the file that was there, and no draft

    def test_a_new_page_outside_the_project_and_the_default_page_still_close(self):
        self.open()
        new = self.base / "pages"
        new.mkdir()
        code, out = run("close", self.lane, "--page", new / "close.md")
        self.assertEqual(code, lane.EXIT_OK, out)
        self.assertTrue((new / "close.md").read_text(encoding="utf-8").startswith("# Lane closed"))
        shutil.rmtree(self.lane)
        self.open()
        code, out = run("close", self.lane)
        self.assertEqual(code, lane.EXIT_OK, out)
        self.assertTrue(self.page.read_text(encoding="utf-8").startswith("# Lane closed"))

    def test_a_lane_inside_the_project_keeps_its_own_page_and_no_other_file_of_the_project(self):
        self.lane = self.root / "lane inside"                     # a count-only lane: its CLOSE.md is under the root, and is its own
        self.page = self.lane / "CLOSE.md"
        was = (self.root / "a.py").read_bytes()
        self.open()
        code, out = run("close", self.lane, "--page", self.root / "a.py")
        self.assertEqual(code, lane.EXIT_FAILED, out)
        self.assertIn("inside the project", out["error"])
        self.assertEqual((self.root / "a.py").read_bytes(), was)
        self.assertEqual(self.state(), "open")
        code, out = run("close", self.lane, "--page", self.lane / "custom.md")     # under the project, and not the lane's own page
        self.assertEqual(code, lane.EXIT_FAILED, out)
        self.assertIn("inside the project", out["error"])
        self.assertFalse((self.lane / "custom.md").exists())
        self.assertEqual(self.state(), "open")
        code, out = run("close", self.lane)
        self.assertEqual(code, lane.EXIT_OK, out)
        self.assertTrue(self.page.read_text(encoding="utf-8").startswith("# Lane closed"))
        self.assertEqual((self.root / "a.py").read_bytes(), was)

    def stopping(self, meanwhile):
        """A held lane whose holder answers /stop, takes its notice away, and lets `meanwhile` happen before it has gone."""
        self.held(ended_pid(), {"root": str(self.root)})          # its keeper has a process id, which a later close can see has ended

        def stop(*_):
            meanwhile()
            self.note.unlink()
            return {}

        return patch.object(lane, "ask_holder", side_effect=stop), patch.object(lane, "wait_for_keeper", return_value=True)

    def test_a_file_that_appears_while_the_holder_stops_is_not_written_over(self):
        page = self.base / "report.md"
        asked, gone = self.stopping(lambda: page.write_bytes(b"written by someone else, just now\n"))
        before = self.project()
        with asked, gone:
            code, out = run("close", self.lane, "--page", page)
        self.assertEqual(code, lane.EXIT_FAILED, out)
        self.assertIn("could not be put in place", out["error"])
        self.assertIn("lane remains open", out["error"])
        self.assertIs(out["holder_stopped"], True)                # the holder did stop, and the answer says so
        self.assertEqual(page.read_bytes(), b"written by someone else, just now\n")
        self.assertEqual(self.state(), "open")
        self.assertEqual(self.project(), before)
        self.assertEqual([p.name for p in self.base.iterdir() if p.name.startswith("report.md.")], [])
        code, out = run("close", self.lane, "--page", self.base / "report 2.md")    # the lane can still be closed
        self.assertEqual(code, lane.EXIT_OK, out)
        self.assertEqual(self.state(), "closed")
        self.assertEqual(page.read_bytes(), b"written by someone else, just now\n")

    def test_an_earlier_page_that_changes_while_the_holder_stops_is_not_written_over(self):
        page = self.base / "report.md"
        self.open()
        self.assertEqual(run("close", self.lane, "--page", page)[0], lane.EXIT_OK)
        earlier = page.read_bytes()
        for name, later in (("notes", b"my notes now, not a page\n"), ("a page of this project", earlier + b"- a line added since\n")):
            with self.subTest(became=name):
                page.write_bytes(earlier)
                shutil.rmtree(self.lane)
                asked, gone = self.stopping(lambda later=later: page.write_bytes(later))
                with asked, gone:
                    code, out = run("close", self.lane, "--page", page)
                self.assertEqual(code, lane.EXIT_FAILED, out)
                self.assertIn("could not be put in place", out["error"])
                self.assertIs(out["holder_stopped"], True)
                self.assertEqual(page.read_bytes(), later)
                self.assertEqual(self.state(), "open")

    def test_a_new_page_is_never_placed_over_a_file(self):
        dest, draft = self.base / "page.md", self.base / "page.md.draft"
        for links in (True, False):                               # a volume with hard links, and one without
            with self.subTest(hard_links=links):
                dest.write_bytes(b"came first\n")
                draft.write_bytes(b"# Lane closed: x\n")
                denied = patch.object(lane.os, "link", side_effect=OSError(errno.EPERM, "no hard links here"))
                with (contextlib.nullcontext() if links else denied), self.assertRaises(FileExistsError):
                    lane.place_page(draft, dest, over=False)
                self.assertEqual(dest.read_bytes(), b"came first\n")
                dest.unlink()
                with (contextlib.nullcontext() if links else denied):
                    lane.place_page(draft, dest, over=False)
                self.assertEqual(dest.read_bytes(), b"# Lane closed: x\n")
                dest.unlink()
                draft.unlink(missing_ok=True)

    def test_a_name_utf8_cannot_hold_does_not_stop_the_close(self):
        self.open()
        name = "bad\udc80name.txt"                    # NTFS keeps an unpaired surrogate; Linux gives one for a stray byte
        try:
            (self.root / name).write_bytes(b"x")
        except (OSError, ValueError) as exc:
            self.skipTest(f"this disk does not take such a name: {exc}")
        code, out = run("close", self.lane)           # before the fix: UnicodeEncodeError, and an empty page
        self.assertEqual(code, 0, out)
        self.assertEqual(self.state(), "closed")
        self.assertIn("- bad\\udc80name.txt", self.page.read_text(encoding="utf-8"))


class CloseWaits(Base):
    """A close that gives up says which of its two waits ran out and how long that wait lasted. The first wait is for
    the holder's notice to go, the second for its keeper to end. Each is timed by itself."""

    PREFIX = "holder has not stopped yet; lane remains open"

    def lagging(self):
        """A held lane whose keeper is a real process that goes on after the holder has taken its notice away, and the
        /stop that such a holder answers."""
        keeper = subprocess.Popen([sys.executable, "-I", "-c", "import sys, time; sys.stdin.readline(); time.sleep(60)"],
                                  stdin=subprocess.PIPE)
        self.addCleanup(keeper.wait)
        self.addCleanup(keeper.kill)
        self.addCleanup(keeper.stdin.close)
        self.held(keeper.pid, {"root": str(self.root), "pid": keeper.pid, "port": 9, "token": "never-printed-token"})

        def stop(_lane, path, _payload, *_):
            self.assertEqual(path, "/stop")
            time.sleep(1.2)                           # the holder's answer takes its time: no part of either wait
            self.note.unlink()                        # it takes its notice away, and its keeper only starts to end
            keeper.stdin.write(b"stop\n")
            keeper.stdin.flush()
            return {"stopping": True}
        return keeper, stop

    def timed_out(self, out, wait, limit):
        self.assertTrue(out["error"].startswith(self.PREFIX), out)
        self.assertEqual((out.get("state"), out.get("wait"), out.get("wait_limit_seconds")), ("open", wait, limit), out)
        self.assertIsNone(out.get("holder_stopped"))              # as before: a holder that still runs is not reported on
        self.assertGreaterEqual(out["waited_seconds"], limit - 0.05)      # Windows ends a timed wait up to a clock tick early
        self.assertLess(out["waited_seconds"], limit + 1)         # that wait alone: not /stop's answer, not the other wait
        self.assertIn("status", out["error"])
        self.assertIn("only once the holder has gone", out["error"])
        self.assertNotIn("never-printed-token", json.dumps(out))
        self.assertEqual(self.state(), "open")
        self.assertFalse(self.page.exists())

    def test_a_keeper_that_outlives_its_wait_is_named_with_the_time_waited(self):
        keeper, stop = self.lagging()
        with patch.object(lane, "ask_holder", stop), patch.object(lane, "KEEPER_WAIT", 0.4, create=True):
            code, out = run("close", self.lane)
        self.assertEqual(code, lane.EXIT_FAILED, out)
        self.timed_out(out, "keeper", 0.4)
        self.assertIn(f"keeper (process {keeper.pid})", out["error"])
        self.assertIn("Its notice went", out["error"])
        self.assertFalse(self.note.exists())
        keeper.kill()
        keeper.wait()
        if lane.machine_key()[1] != "machine-id":
            self.skipTest("this system gives no machine id and login id: the retry needs the user's own word")
        code, out = run("close", self.lane)           # the retry, once the holder has gone
        self.assertEqual((code, out.get("state"), out.get("holder_stopped")), (lane.EXIT_OK, "closed", True), out)
        for field in ("wait", "waited_seconds", "wait_limit_seconds"):
            self.assertNotIn(field, out)              # a clean close has waited for nothing that ran out

    def test_a_notice_that_outlives_its_wait_is_named_with_the_time_waited(self):
        for name, answer in (("the holder answers /stop", {"stopping": True}), ("nothing answers /stop", None)):
            with self.subTest(stop=name):
                keeper = self.child()
                self.held(keeper.pid, {"root": str(self.root), "pid": keeper.pid, "port": 9, "token": "never-printed-token"})

                def stop(*_):
                    time.sleep(1.2)                   # /stop's own round trip is not counted in the wait
                    return answer

                with patch.object(lane, "ask_holder", stop), patch.object(lane, "STOP_WAIT", 0.4), \
                        patch.object(lane, "KEEPER_WAIT", 7, create=True):
                    code, out = run("close", self.lane)
                self.assertEqual(code, lane.EXIT_FAILED, out)
                self.timed_out(out, "notice", 0.4)
                self.assertIn(str(self.note), out["error"])
                self.assertNotIn("keeper (process", out["error"])     # the keeper was never waited for
                self.assertEqual("may be stale" in out["error"], answer is None)
                self.assertTrue(self.note.exists())
                shutil.rmtree(self.lane)

    def test_a_second_close_with_no_notice_says_it_was_absent_and_names_the_keeper_wait(self):
        if lane.machine_key()[1] != "machine-id":
            self.skipTest("this system gives no machine id and login id: such a lane is not waited for at all")
        keeper = self.child()
        self.held(keeper.pid)                         # no notice: an earlier close saw it go and gave up on the keeper
        with patch.object(lane, "KEEPER_WAIT", 0.4, create=True):
            code, out = run("close", self.lane)
        self.assertEqual(code, lane.EXIT_FAILED, out)
        self.timed_out(out, "keeper", 0.4)
        self.assertIn(f"keeper (process {keeper.pid})", out["error"])
        self.assertIn("No notice was there", out["error"])
        self.assertNotIn("Its notice went", out["error"])             # this close did not see one go

    def test_exit_7_with_the_lane_closed_carries_no_wait(self):
        self.assertEqual(self.open()[0], 0)
        with patch.object(lane, "root_gone", return_value="the project folder cannot be reached"):
            code, out = run("close", self.lane)
        self.assertEqual((code, out["state"]), (lane.EXIT_FAILED, "closed"), out)
        self.assertEqual(self.state(), "closed")
        self.assertIn("closed all the same", out["error"])
        self.assertIn("Do not close it again", out["error"])
        for field in ("wait", "waited_seconds", "wait_limit_seconds"):
            self.assertNotIn(field, out)

    def test_the_keeper_wait_is_five_seconds_and_is_what_close_passes_on(self):
        self.assertEqual(getattr(lane, "KEEPER_WAIT", None), 5)
        keeper = ended_pid()
        self.held(keeper, {"root": str(self.root), "pid": keeper, "port": 9, "token": "t"})
        asked = []

        def waited(pid, seen=None, wait=5000):
            asked.append(wait)
            return True

        def stop(*_):
            self.note.unlink()
            return {"stopping": True}

        with patch.object(lane, "ask_holder", stop), patch.object(lane, "wait_for_keeper", waited), \
                patch.object(lane, "KEEPER_WAIT", 1.5, create=True):
            code, out = run("close", self.lane)
        self.assertEqual((code, out.get("state")), (lane.EXIT_OK, "closed"), out)
        self.assertEqual(asked, [1500])


class CloseTakesTheLaneLock(Base):
    """An ordinary close holds the lane's open.lock from before it reads the lane to the end, as an open and the close of
    a cut-short open already did. So two closes, or a close and an open, cannot overlap, and a close never acts on an
    open that began after it did: it would mark the newer open closed and write over its record."""

    def setUp(self):
        super().setUp()
        self.said = []
        real_say = lane.say

        def say(obj, code=lane.EXIT_OK):                               # what each command answered, and in which thread
            self.said.append((threading.current_thread().name, code, obj))
            return real_say(obj, code)
        patch_say = patch.object(lane, "say", say)
        patch_say.start()
        self.addCleanup(patch_say.stop)

    def close(self, *more):
        with contextlib.redirect_stdout(io.StringIO()):                # the answer is read from self.said
            return lane.main(["close", str(self.lane), *map(str, more)])

    def record(self):
        return json.loads((self.lane / "LANE.json").read_text(encoding="utf-8"))

    def test_an_ordinary_close_still_closes_and_a_closed_lane_is_still_refused(self):
        self.assertEqual(self.open()[0], 0)
        self.assertEqual(self.close(), lane.EXIT_OK)
        self.assertEqual(self.state(), "closed")
        self.assertEqual(self.close(), lane.EXIT_STATE)

    def test_two_closes_at_once_close_the_lane_once(self):
        self.assertEqual(self.open()[0], 0)
        first = self.record()
        inside, go_on, codes = threading.Event(), threading.Event(), []
        real_changes = lane.changes

        def slow(*a, **k):
            if threading.current_thread().name == "A":
                inside.set()
                self.assertTrue(go_on.wait(15))
            return real_changes(*a, **k)

        with patch.object(lane, "changes", slow):
            a = threading.Thread(target=lambda: codes.append(self.close()), name="A")
            a.start()
            self.assertTrue(inside.wait(10))
            self.assertEqual(self.close(), lane.EXIT_STATE)            # B: refused while A holds the lane
            self.assertIn("another open or close", self.said[-1][2]["error"])
            self.assertEqual(self.record(), first)                     # B wrote nothing
            go_on.set()
            a.join(20)
        self.assertEqual(codes, [lane.EXIT_OK])
        self.assertEqual(self.state(), "closed")
        self.assertEqual(self.open()[0], 0)                            # a new open after the close is free to start
        self.assertNotEqual(self.record()["opening"], first["opening"])

    def test_an_open_cannot_start_while_a_close_is_running(self):
        self.assertEqual(self.open()[0], 0)
        self.assertEqual(self.close(), lane.EXIT_OK)
        inside, go_on, codes = threading.Event(), threading.Event(), []
        self.assertEqual(self.open()[0], 0)
        second = self.record()
        real_changes = lane.changes

        def slow(*a, **k):
            if threading.current_thread().name == "A":
                inside.set()
                self.assertTrue(go_on.wait(15))
            return real_changes(*a, **k)

        with patch.object(lane, "changes", slow):
            a = threading.Thread(target=lambda: codes.append(self.close()), name="A")
            a.start()
            self.assertTrue(inside.wait(10))
            with contextlib.redirect_stdout(io.StringIO()):
                code = lane.main(["open", str(self.root), str(self.lane), "--model", str(self.no_model)])
            self.assertEqual(code, lane.EXIT_STATE)
            go_on.set()
            a.join(20)
        self.assertEqual(codes, [lane.EXIT_OK])
        self.assertEqual(self.record()["opening"], second["opening"])

    def test_a_close_that_began_before_a_new_open_leaves_the_new_open_alone(self):
        """The close read the lane, then another chat closed it and opened it again before this close had the lock. What
        it read is gone: it refuses, and the new open, its record and its page place are left as they are."""
        self.assertEqual(self.open()[0], 0)
        real_opening, swapped = lane.opening, []

        @contextlib.contextmanager
        def late(folder):
            if not swapped:                                            # between this close's first look and its lock
                swapped.append(1)
                lane.write_lane(folder, self.record() | {"opening": "f" * 16, "opened": "later", "note": "the new open"})
            with real_opening(folder) as mine:
                yield mine

        with patch.object(lane, "opening", late):
            self.assertEqual(self.close(), lane.EXIT_STATE)
        self.assertIn("opened again", self.said[-1][2]["error"])
        self.assertEqual((self.record()["state"], self.record()["opening"], self.record()["note"]), ("open", "f" * 16, "the new open"))
        self.assertFalse(self.page.exists())

    def test_a_lane_from_another_computer_is_still_refused_first(self):
        self.assertEqual(self.open()[0], 0)
        lane.write_lane(self.lane, self.record() | {"opened_on": {"key": "0" * 32, "kind": "machine-id", "host": "the-other-pc"}})
        self.assertEqual(self.close(), lane.EXIT_STATE)
        self.assertIn("the-other-pc", self.said[-1][2]["error"])


class LaneLockThatCannotBeTaken(Base):
    """A lane's open.lock that cannot be taken at all (a drive or system without locks, or another error that is not
    another process holding it) is not taken as held: open and close refuse and change nothing. Only a lock that is
    held by another process is "still running"."""

    def fault(self):
        """Every attempt at the lock fails as a drive without locks makes it fail."""
        unsupported = OSError(errno.ENOTSUP, "locks are not supported here")
        if sys.platform == "win32":
            import msvcrt
            return patch.object(msvcrt, "locking", side_effect=unsupported)
        import fcntl
        return patch.object(fcntl, "flock", side_effect=unsupported)

    def test_close_refuses_before_it_looks_at_the_project(self):
        self.assertEqual(self.open()[0], 0)
        before = (self.lane / "LANE.json").read_bytes()
        looked = []
        with self.fault(), patch.object(lane, "changes", side_effect=lambda *a, **k: looked.append(1)):
            code, out = run("close", self.lane)
        self.assertEqual(code, lane.EXIT_FAILED, out)
        self.assertIn("could not be locked", out["error"])
        self.assertEqual(looked, [])                                   # refused before changes(), not after
        self.assertEqual((self.lane / "LANE.json").read_bytes(), before)
        self.assertFalse(self.page.exists())

    def test_open_refuses_and_writes_no_lane(self):
        with self.fault():
            code, out = self.open()
        self.assertEqual(code, lane.EXIT_FAILED, out)
        self.assertIn("could not be locked", out["error"])
        self.assertFalse((self.lane / "LANE.json").exists())

    def test_a_lock_held_by_another_is_still_told_apart(self):
        self.assertEqual(self.open()[0], 0)
        with lane.opening(self.lane) as mine:                          # another open or close has it
            self.assertIs(mine, True)
            code, out = run("close", self.lane)
        self.assertEqual(code, lane.EXIT_STATE, out)
        self.assertIn("another open or close", out["error"])


class StatusNamesItsOwnHolder(Base):
    """lane.py status reports a holder as this lane's only when its notice is for this lane's root and, for a lane that
    names its open, carries that open's word. It asks only that holder, at the port and token it judged, and only for
    /status. Any other notice is named in "notice" and nothing is sent to it."""

    def setUp(self):
        super().setUp()
        self.assertEqual(self.open()[0], 0)
        self.other = self.base / "other"
        self.other.mkdir()
        (self.other / "a.py").write_text("x = 2\n", encoding="utf-8")      # the same file name in another root
        info = json.loads((self.lane / "LANE.json").read_text(encoding="utf-8"))
        lane.write_lane(self.lane, info | {"held": True, "holder_pid": 1})
        self.word = info["opening"]
        self.note.parent.mkdir(exist_ok=True)
        self.asked = []

    def notice(self, **more):
        body = {"root": str(self.root), "opening": self.word, "port": 1111, "token": "TEST_ONLY_A", "pid": 111} | more
        self.note.write_text(json.dumps({k: v for k, v in body.items() if v is not None}), encoding="utf-8")

    def status(self, reply=None, switch=None):
        import bridge

        def post(port, token, path, payload):
            self.asked.append((port, path))
            if switch:
                self.note.write_text(json.dumps(switch), encoding="utf-8")
            if reply is ConnectionError:
                raise ConnectionError("fixture off")
            return 200, json.dumps(reply or {"live": True, "files": 1}).encode()

        with patch.object(bridge, "post", post):
            code, out = run("status", self.lane)
        self.assertEqual(code, lane.EXIT_OK)
        self.assertNotIn("TEST_ONLY", json.dumps(out))
        return out

    def test_its_own_holder_is_asked_and_live(self):
        self.notice()
        out = self.status()
        self.assertEqual((out["live"], out["notice"], self.asked), (True, "this lane's holder", [(1111, "/status")]))

    def test_a_holder_of_another_root_is_not_this_lanes(self):
        for name, more in (("another root", {"root": "OTHER", "opening": "b" * 16, "port": 2222}),
                           ("another root, same word", {"root": "OTHER", "port": 2222}),
                           ("another open of this root", {"opening": "b" * 16}),
                           ("no word", {"opening": None}),
                           ("no root", {"root": None})):
            with self.subTest(name):
                self.asked.clear()
                self.notice(**{k: (str(self.other) if v == "OTHER" else v) for k, v in more.items()})
                out = self.status()
                self.assertEqual((out["live"], self.asked), (False, []), out)
                self.assertNotEqual(out["notice"], "this lane's holder")
                self.assertEqual(out["root"], str(self.root.resolve()))     # open stores the resolved root

    def test_the_same_root_typed_another_way_is_still_its_own(self):
        self.notice(root=str(self.root) + os.sep + ".")
        self.assertEqual(self.status()["live"], True)

    def test_no_notice_an_unreadable_one_or_a_silent_holder_is_not_live(self):
        for name, write, reply, word in (("no notice", None, None, "no holder notice found"),
                                         ("unreadable", "{", None, "cannot be read"),
                                         ("silent", "own", ConnectionError, "this lane's holder")):
            with self.subTest(name):
                self.note.unlink(missing_ok=True)
                if write == "own":
                    self.notice()
                elif write:
                    self.note.write_text(write, encoding="utf-8")
                out = self.status(reply=reply)
                self.assertEqual(out["live"], False)
                self.assertIn(word, out["notice"])

    def test_a_notice_that_changes_during_the_request_does_not_change_whom_it_asked(self):
        self.notice()
        foreign = {"root": str(self.other), "opening": "b" * 16, "port": 2222, "token": "TEST_ONLY_B", "pid": 222}
        out = self.status(switch=foreign)
        self.assertEqual((out["live"], self.asked), (True, [(1111, "/status")]))

    def test_a_lane_of_an_earlier_version_is_judged_by_its_root(self):
        info = json.loads((self.lane / "LANE.json").read_text(encoding="utf-8"))
        lane.write_lane(self.lane, {k: v for k, v in info.items() if k not in ("opening", "opened_on")})
        self.notice(opening=None)
        out = self.status()
        self.assertEqual(out["live"], True)
        self.assertIn("earlier version", out["notice"])
        self.notice(opening=None, root=str(self.other))
        self.asked.clear()
        self.assertEqual((self.status()["live"], self.asked), (False, []))

class ReadersAskOnlyTheirOwnHolder(Base):
    """check and changed judge LIVE.json once, by status's rule, and ask only that holder, at the port and token
    judged, for every batch of check, its status fallback and the refresh of changed. Any other holder is asked
    nothing: check reads the disk and changed walks the root itself. --no-refresh asks nothing at all."""

    def setUp(self):
        super().setUp()
        self.assertEqual(self.open()[0], 0)
        self.other = self.base / "other"
        self.other.mkdir()
        (self.other / "a.py").write_text("x = 2\n", encoding="utf-8")      # the same file name in another root
        info = json.loads((self.lane / "LANE.json").read_text(encoding="utf-8"))
        lane.write_lane(self.lane, info | {"held": True, "holder_pid": 1})
        self.word, self.asked = info["opening"], []
        self.note.parent.mkdir(exist_ok=True)
        self.findings = self.base / "f.tsv"

    def notice(self, **more):
        body = {"root": str(self.root), "opening": self.word, "port": 1111, "token": "TEST_ONLY_A", "pid": 111} | more
        self.note.write_text(json.dumps({k: v for k, v in body.items() if v is not None}), encoding="utf-8")

    def ask(self, *argv, refuse_first=False, switch=None):
        """Run lane.py with every holder call recorded as (port, path). A holder confirms anything: only the lane's own
        may be believed. refuse_first: the first call is refused. switch: the notice written after the first call."""
        import bridge

        def post(port, token, path, payload):
            with lock:
                self.asked.append((port, path))
                first = len(self.asked) == 1
                if first and switch:
                    self.note.write_text(json.dumps(switch), encoding="utf-8")
            if first and refuse_first:
                return 403, b"refused"
            reply = {"/confirm": {"confirmed": True, "found": True, "on_that_exact_line": True},
                     "/refresh": {"changed_files": 1}}.get(path, {"live": True})
            return 200, json.dumps(reply).encode()
        lock = threading.Lock()
        self.asked.clear()
        with patch.object(bridge, "post", post):
            code, out = run(*argv)
        self.assertNotIn("TEST_ONLY", json.dumps(out))
        return code, out

    def check(self, rows="a.py\t1\tx = 2\n", **how):
        self.findings.write_text(rows, encoding="utf-8")
        return self.ask("check", self.lane, self.findings, "--out", self.base / "c.tsv", **how)[1]

    def changed(self, *flags, **how):
        return self.ask("changed", self.lane, *flags, **how)[1]

    def test_its_own_holder_is_asked(self):
        self.notice()
        out = self.check()
        self.assertEqual(([r["how"] for r in out["results"]], self.asked), (["holder"], [(1111, "/confirm")]))
        out = self.changed()
        self.assertEqual((out["holder_refresh"], self.asked), ({"changed_files": 1}, [(1111, "/refresh")]))

    def test_another_projects_holder_is_asked_nothing(self):
        for name, more in (("another root", {"root": "OTHER", "opening": "b" * 16, "port": 2222}),
                           ("another root, same word", {"root": "OTHER", "port": 2222}),
                           ("another open of this root", {"opening": "b" * 16}),
                           ("no word", {"opening": None}),
                           ("no root", {"root": None}),
                           ("no port or token", {"port": None, "token": None})):
            with self.subTest(name):
                self.notice(**{k: (str(self.other) if v == "OTHER" else v) for k, v in more.items()})
                out = self.check()
                print("PROOF_REACHED", flush=True)
                self.assertEqual(([(r["how"], r["verdict"]) for r in out["results"]], self.asked), ([("disk", "NOT CONFIRMED")], []))
                out = self.changed()
                self.assertEqual((out["holder_refresh"], self.asked, out["counts"]["added"]), (None, [], 0))

    def test_the_same_root_typed_another_way_is_its_own(self):
        self.notice(root=str(self.root) + os.sep + ".")
        self.assertEqual(self.check()["results"][0]["how"], "holder")

    def test_a_notice_that_changes_during_check_or_changed_does_not_change_whom_they_ask(self):
        foreign = {"root": str(self.other), "opening": "b" * 16, "port": 2222, "token": "TEST_ONLY_B", "pid": 222}
        n = lane.ASK_AT_ONCE
        for refuse in (False, True):
            with self.subTest(refuse_first=refuse):
                self.notice()
                self.check("a.py\t1\tx = 1\n" * (3 * n), refuse_first=refuse, switch=foreign)
                print("PROOF_REACHED", flush=True)
                self.assertEqual({port for port, _ in self.asked}, {1111})
                self.assertIn("/confirm", {path for _, path in self.asked})
                if refuse:
                    self.assertIn((1111, "/status"), self.asked)
        self.notice()
        self.changed(switch=foreign)
        self.assertEqual(self.asked, [(1111, "/refresh")])

    def test_a_lane_of_an_earlier_version_is_judged_by_its_root(self):
        info = json.loads((self.lane / "LANE.json").read_text(encoding="utf-8"))
        lane.write_lane(self.lane, {k: v for k, v in info.items() if k not in ("opening", "opened_on")})
        self.notice(opening=None)
        self.assertEqual(self.check()["results"][0]["how"], "holder")
        for more in ({"root": str(self.other)}, {"root": None}):
            self.notice(opening=None, **more)
            self.assertEqual((self.check()["results"][0]["how"], self.asked), ("disk", []))

    def test_no_refresh_asks_nothing(self):
        self.notice()
        self.assertEqual((self.changed("--no-refresh")["holder_refresh"], self.asked), (None, []))

class OpenWaitsForItsOwnHolder(unittest.TestCase):
    """start_holder takes its holder as live only when LIVE.json is this open's own, by status's rule: this root, the
    same folder however typed, and this open's word (an open with no word is judged by root alone). Any other notice
    is waited past within the same deadline. On expiry the holder is stopped and nothing else changes. No process is
    started: Popen, the clock and the clean-up are stand-ins."""

    def setUp(self):
        scratch = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(scratch.cleanup)
        self.base = Path(scratch.name)
        self.root, self.lane = self.base / "source", self.base / "lane"
        self.root.mkdir()
        (self.base / "same").mkdir()
        (self.lane / "index").mkdir(parents=True)

    def record(self, label, opening):
        good = {"root": str(self.root), "opening": opening, "port": 1, "token": "TEST_ONLY_A", "pid": 1}
        return {"match": good, "alternate": good | {"root": str(self.base / "same" / ".." / "source")},
                "elsewhere": good | {"root": str(self.base / "other")}, "stale": good | {"opening": "previous"},
                "no root": {k: v for k, v in good.items() if k != "root"},
                "no opening": {k: v for k, v in good.items() if k != "opening"}, "broken": "{", "missing": None}[label]

    def start(self, sequence, opening="mine"):
        seen, stopped = [], []

        def poll():                                   # each look at the holder writes the next notice
            label = sequence[min(len(seen), len(sequence) - 1)]
            seen.append(label)
            note, body = self.lane / "index" / "LIVE.json", self.record(label, opening)
            if body is not None:                      # poll gives None: the holder is still running
                note.write_text(body if isinstance(body, str) else json.dumps(body), encoding="utf-8")
        proc = types.SimpleNamespace(pid=123456, poll=poll, returncode=None)
        fakes = types.SimpleNamespace(Popen=lambda *a, **k: proc, DEVNULL=-3, STDOUT=-2, CREATE_NEW_PROCESS_GROUP=0, CREATE_NO_WINDOW=0)
        clock = types.SimpleNamespace(monotonic=lambda: len(seen) * 0.5, sleep=lambda s: None)
        with patch.object(lane, "subprocess", fakes), patch.object(lane, "time", clock), patch.object(lane, "LIVE_WAIT", 1.0), \
                patch.object(lane, "signal", types.SimpleNamespace(getsignal=lambda n: None, SIGINT=0, SIG_IGN=1)), \
                patch.object(lane, "child_env", dict), patch.object(lane, "stop_tree", lambda p: stopped.append(p is proc) or []), \
                patch.object(lane, "drop_dead_note", lambda *a: None), patch.object(lane, "ask_holder", None):
            got, why = lane.start_holder(self.root, self.lane, "fixture", 60, opening=opening)
        return got is proc, seen, stopped, why

    def test_its_own_notice_is_live_at_once(self):
        for sequence in (["match"], ["alternate"]):
            with self.subTest(sequence):
                self.assertEqual(self.start(sequence)[:3], (True, sequence, []))

    def test_another_notice_is_waited_past_until_its_own_comes(self):
        for first in ("broken", "stale", "elsewhere", "no root", "no opening", "missing"):
            with self.subTest(first):
                (self.lane / "index" / "LIVE.json").unlink(missing_ok=True)
                live, seen, stopped, _ = self.start([first, "match"])
                print("PROOF_REACHED", flush=True)
                self.assertEqual((live, seen, stopped), (True, [first, "match"], []))

    def test_only_other_notices_until_the_deadline_stop_the_holder_and_leave_the_notice(self):
        for only in ("stale", "elsewhere", "no root", "no opening", "missing", "broken"):
            with self.subTest(only):
                note = self.lane / "index" / "LIVE.json"
                note.unlink(missing_ok=True)
                live, _, stopped, why = self.start([only])
                print("PROOF_REACHED", flush=True)
                self.assertEqual((live, stopped, bool(why)), (False, [True], True))
                if only != "missing":
                    self.assertEqual(note.read_text(encoding="utf-8"), self.record(only, "mine") if only == "broken"
                                     else json.dumps(self.record(only, "mine")))

    def test_an_open_with_no_word_is_judged_by_root(self):
        self.assertEqual(self.start(["no opening"], opening="")[0], True)
        self.assertEqual(self.start(["elsewhere"], opening="")[0], False)



class FoundAfterTheReaders(Base):
    """Regressions found after R13: whose notice it is, and two refusal messages."""

    def test_this_lanes_own_root_is_its_own_when_the_disk_cannot_resolve_it(self):
        """A network blip makes resolve raise. The same text settles it; another spelling still falls back to the folder."""
        def down(self, *a, **k):
            raise OSError(1231, "network unreachable")
        word, root = "a" * 16, str(self.root)
        with patch.object(Path, "resolve", down):
            for held in (root, root + os.sep + "."):
                print("PROOF_REACHED", flush=True)
                self.assertEqual(lane.whose_notice({"root": held, "opening": word}, {"root": root, "opening": word}),
                                 (True, lane.OWN_HOLDER), held)

    def test_another_opens_notice_names_no_path_that_is_looked_up(self):
        asked = []
        real_resolve, real_stat = Path.resolve, os.stat

        def resolve(self, *a, **k):
            asked.append(str(self))
            return real_resolve(self, *a, **k)

        def stat(p, *a, **k):
            asked.append(str(p))
            return real_stat(p, *a, **k)
        with patch.object(Path, "resolve", resolve), patch.object(os, "stat", stat):
            own, _ = lane.whose_notice({"root": "//nohost.invalid/share", "opening": "b" * 16},
                                       {"root": str(self.root), "opening": "a" * 16})
        print("PROOF_REACHED", flush=True)
        self.assertEqual((own, [p for p in asked if "nohost" in p]), (False, []))

    def test_close_of_an_open_that_was_then_cut_short_says_the_lane_is_not_open(self):
        """Close reads the lane while an open has marked it opening; that open is cut short and puts the closed record
        back before close takes the lock. Nothing was opened again: the lane is closed."""
        self.assertEqual(self.open()[0], 0)
        self.assertEqual(run("close", self.lane)[0], lane.EXIT_OK)
        closed = json.loads((self.lane / "LANE.json").read_text(encoding="utf-8"))
        lane.write_lane(self.lane, closed | {"state": "opening", "opening": "c" * 16, "opened": "2099-01-01 00:00:00",
                                             "closed": None, "held": False, "holder_pid": None})
        real, done = lane.opening, []

        @contextlib.contextmanager
        def late(folder):
            if not done:
                done.append(1)
                lane.put_back(folder, closed)
            with real(folder) as mine:
                yield mine
        with patch.object(lane, "opening", late):
            code, out = run("close", self.lane)
        print("PROOF_REACHED", flush=True)
        self.assertEqual((code, "opened again" in out["error"], "not open" in out["error"]), (lane.EXIT_STATE, False, True))

    def test_an_open_that_saw_only_another_notice_says_so(self):
        case = OpenWaitsForItsOwnHolder("test_its_own_notice_is_live_at_once")
        case.setUp()
        self.addCleanup(case.doCleanups)
        live, _, _, why = case.start(["stale"])
        print("PROOF_REACHED", flush=True)
        self.assertEqual((live, "no LIVE.json after" in why, "not this open's" in why), (False, False, True), why)
