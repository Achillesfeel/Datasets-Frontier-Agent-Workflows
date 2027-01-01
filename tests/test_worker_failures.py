"""Regression cases for stopped workers and unreadable run receipts."""
import argparse
import asyncio
import importlib.util
import io
import json
import os
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest


SCRIPTS = Path(__file__).resolve().parents[1] / "plugins/frontier-loadout/scripts"


def load(name, monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    spec = importlib.util.spec_from_file_location(f"loadout_{name}", SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


async def wait_for_file(path):
    while not path.is_file():
        await asyncio.sleep(.02)


def test_exited_worker_releases_inherited_pipe(tmp_path, monkeypatch):
    crew = load("crew", monkeypatch)
    child = """
from pathlib import Path
import time
Path("started").touch()
end = time.monotonic() + 15
while not Path("release").is_file() and time.monotonic() < end:
    time.sleep(.02)
Path("finished").touch()
"""
    flags = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}
    shim = (
        "import subprocess, sys; "
        f"subprocess.Popen([sys.executable, '-B', '-c', {child!r}], "
        f"stdin=subprocess.DEVNULL, close_fds=False, **{flags!r})"
    )

    async def exercise():
        worker = await asyncio.create_subprocess_exec(
            sys.executable, "-B", "-c", shim, cwd=tmp_path,
            stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE, **flags,
        )
        manager = crew.Crew.__new__(crew.Crew)
        manager.jobs, manager.all = set(), [worker]

        async def wait_for_worker_exit():
            while worker.returncode is None:
                await asyncio.sleep(.02)

        try:
            await asyncio.wait_for(wait_for_file(tmp_path / "started"), 5)
            await asyncio.wait_for(wait_for_worker_exit(), 5)
            assert worker.returncode == 0
            await manager.close()
            assert manager.all == []
            assert not (tmp_path / "finished").is_file()
        finally:
            (tmp_path / "release").touch()
            await asyncio.wait_for(wait_for_file(tmp_path / "finished"), 5)
            await asyncio.wait_for(worker.communicate(), 5)

    asyncio.run(exercise())


@pytest.mark.parametrize("receipt_fails", [False, True])
def test_trace_returns_terminal_status_after_streaming(tmp_path, monkeypatch, receipt_fails):
    trace = load("trace", monkeypatch)
    monkeypatch.setenv("FRONTIER_RUNS_DB", str(tmp_path if receipt_fails else tmp_path / "runs.db"))
    args = argparse.Namespace(questions=["Where is the answer?"], turns=0, tracers=1, sure=False)
    crew = SimpleNamespace(ask=AsyncMock(return_value="This is the answer"), spent=0.0, stats={})
    lane = SimpleNamespace(LOOK=lambda _: "source", map=lambda: "map", state="fixture lane")
    streamed = AsyncMock()

    text, code = asyncio.run(trace.answer(args, crew, lane, streamed))

    assert streamed.await_count == 1
    assert "This is the answer" in streamed.await_args.args[0]
    assert "1 of 1 answered" in text
    assert code == int(receipt_fails)
    assert ("receipt failed" in text) == receipt_fails
    assert (tmp_path / "runs.db").is_file() != receipt_fails


def test_trace_lost_terminal_status_does_not_warm_an_empty_request(tmp_path, monkeypatch):
    trace = load("trace", monkeypatch)
    monkeypatch.setattr(sys, "argv", ["trace.py", str(tmp_path), "Where is the answer?"])

    def dropped(body):
        body["questions"].pop()
        return None

    monkeypatch.setattr(trace, "call", dropped)
    monkeypatch.setattr(trace, "note", lambda: tmp_path / "note.json")
    monkeypatch.setattr(trace, "subprocess", SimpleNamespace(
        CREATE_NO_WINDOW=0, CREATE_NEW_PROCESS_GROUP=0,
        Popen=lambda *a, **kw: pytest.fail("Started another crew after all answers arrived"),
    ))
    with pytest.raises(SystemExit, match="answers arrived without a completion status"):
        trace.main()


@pytest.mark.parametrize("child_code", [0, 1])
def test_mcp_returns_child_error_and_preserves_its_text(tmp_path, monkeypatch, capsys, child_code):
    serve = load("serve", monkeypatch)
    message = "Receipt saved" if child_code == 0 else "send: receipt failed: unable to open database file"
    request = {"id": 1, "method": "tools/call", "params": {
        "name": "write", "arguments": {"what": "Fixture", "places": ["fees.py:1"], "project": str(tmp_path)},
    }}
    stdin, stdout = io.StringIO(json.dumps(request) + "\n"), io.StringIO()
    stdin.reconfigure = stdout.reconfigure = lambda **kwargs: None
    monkeypatch.setattr(serve, "sys", SimpleNamespace(argv=["serve.py"], stdin=stdin, stdout=stdout))
    monkeypatch.setattr(serve, "threading", SimpleNamespace(
        Thread=lambda *, target, args, daemon: SimpleNamespace(start=lambda: target(*args)),
    ))
    monkeypatch.setattr(serve, "run", lambda *a, **kw: (child_code, message))

    serve.main()

    response = json.loads(capsys.readouterr().out)["result"]
    assert response["isError"] is bool(child_code)
    assert response["content"][0]["text"] == message


def test_send_keeps_answer_and_receipt_if_worker_folder_is_locked(tmp_path, monkeypatch, capsys):
    send = load("send", monkeypatch)
    packets, out, db = tmp_path / "packets", tmp_path / "result", tmp_path / "runs.db"
    packets.mkdir()
    (packets / "sample.md").write_text("Fixture", encoding="utf-8")

    def locked():
        raise PermissionError("folder is still in use")

    crew = SimpleNamespace(
        ask=AsyncMock(return_value="This is the answer"), close=AsyncMock(),
        empty=SimpleNamespace(rmdir=locked), spent=0.0, stats={}, limit=[],
    )
    monkeypatch.setattr(send, "Crew", lambda *_: crew)
    monkeypatch.setenv("FRONTIER_RUNS_DB", str(db))
    args = argparse.Namespace(read=None, about=None, packets=packets, out=out, ask="Fixture", fill=1, model="haiku")

    assert asyncio.run(send.run(args)) == 0
    completed = capsys.readouterr()
    assert str(out) in completed.out
    assert "could not remove worker folder" in completed.err
    assert (out / "sample.md").read_text(encoding="utf-8") == "This is the answer\n"
    with closing(sqlite3.connect(db)) as receipt:
        assert receipt.execute("select script, ended from runs").fetchone() == ("send", "1 of 1 answered")


@pytest.mark.parametrize("name, output_name", [("loop", "RESULT.md"), ("build", "JOB.md")])
def test_completed_work_keeps_its_path_if_receipt_fails(tmp_path, monkeypatch, capsys, name, output_name):
    workflow = load(name, monkeypatch)
    out = tmp_path / "result"
    out.mkdir()
    (out / output_name).write_text("Saved result", encoding="utf-8")
    finished = SimpleNamespace(
        out=out, s={"ask": "Fixture", "seconds": 0, "usd": 0},
        t0=0, best=True, rounds=[], stopped=False, crew=SimpleNamespace(spent=0, stats={}),
        run=AsyncMock(return_value=0),
    )
    monkeypatch.setattr(workflow, name.capitalize(), lambda _: finished)
    monkeypatch.setattr(sys, "argv", [f"{name}.py", "Fixture", "--out", str(out)])
    monkeypatch.setenv("FRONTIER_RUNS_DB", str(tmp_path))

    assert workflow.main() == 1
    completed = capsys.readouterr()
    assert str(out) in completed.out
    assert f"{name}: receipt failed:" in completed.err
    assert (out / output_name).read_text(encoding="utf-8") == "Saved result"
