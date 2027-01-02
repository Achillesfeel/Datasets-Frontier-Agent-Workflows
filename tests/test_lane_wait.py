"""The lane's open wait includes holder publication and status requests."""
import json
import math
import socket
import subprocess
import sys
import threading
import time
from types import SimpleNamespace

import pytest
from test_it_works import SCRIPTS, shop


@pytest.fixture
def lane_module(monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPTS["lane"].parent))
    import lane

    return lane


def test_open_wait_returns_while_holder_is_starting(lane_module, monkeypatch, tmp_path, capsys):
    lane = lane_module
    elapsed, launches = 0.0, []

    def sleep(seconds):
        nonlocal elapsed
        elapsed += seconds

    def launch(*args, **kwargs):
        launches.append(args[0])
        return SimpleNamespace(poll=lambda: None)

    def read_status(*args, **kwargs):
        return {"files": 1} if launches and elapsed >= 0.5 else None

    clock = SimpleNamespace(time=lambda: elapsed, monotonic=lambda: elapsed, sleep=sleep)
    monkeypatch.setattr(lane, "time", clock)
    monkeypatch.setattr(lane, "home", lambda root: tmp_path / "holder")
    monkeypatch.setattr(lane, "post", read_status)
    monkeypatch.setattr(lane, "subprocess", SimpleNamespace(
        Popen=launch, DEVNULL=lane.subprocess.DEVNULL,
        CREATE_NO_WINDOW=getattr(lane.subprocess, "CREATE_NO_WINDOW", 0),
        CREATE_NEW_PROCESS_GROUP=getattr(lane.subprocess, "CREATE_NEW_PROCESS_GROUP", 0),
    ))
    monkeypatch.setattr(sys, "argv", ["lane.py", "open", str(tmp_path), "--wait", "0.1"])
    code = lane.main()

    assert math.isclose(elapsed, 0.1), f"waited {elapsed:.2f} seconds"
    assert code == 3
    assert json.loads(capsys.readouterr().out)["loading"] == "starting"
    assert len(launches) == 1 and "hold" in launches[0]


def test_open_wait_recovers_when_another_holder_wins_startup(lane_module, monkeypatch, tmp_path):
    lane = lane_module
    deadline = 4.25
    deadlines = []
    monkeypatch.setattr(lane, "time", SimpleNamespace(monotonic=lambda: 4.0))

    def read_status(root, *, deadline):
        deadlines.append(deadline)
        return None if len(deadlines) == 1 else {"files": 3}

    monkeypatch.setattr(lane, "home", lambda root: tmp_path / "holder")
    monkeypatch.setattr(lane, "post", read_status)
    monkeypatch.setattr(lane.subprocess, "Popen", lambda *args, **kwargs: SimpleNamespace(poll=lambda: 0))
    args = SimpleNamespace(project=tmp_path, wait=0.25, whole=False, model=None)

    assert lane.open_lane(args) == {"files": 3}
    assert deadlines == [deadline, deadline]


def test_wait_limits_an_unfinished_status_reply(lane_module, monkeypatch, tmp_path):
    lane = lane_module
    monkeypatch.setattr(lane, "home", lambda root: tmp_path)
    release, replied = threading.Event(), threading.Event()
    with socket.socket() as server:
        server.bind(("127.0.0.1", 0))
        server.listen()
        server.settimeout(3)
        (tmp_path / "live.json").write_text(json.dumps({
            "port": server.getsockname()[1], "key": "fixture",
        }), encoding="utf-8")

        def stall_reply():
            connection, _ = server.accept()
            with connection:
                connection.recv(4096)
                connection.sendall(b"HTTP/1.0 200 OK\r\n\r\n")
                replied.set()
                release.wait(3)

        holder = threading.Thread(target=stall_reply, daemon=True)
        holder.start()
        try:
            began = time.monotonic()
            result = lane.open_lane(SimpleNamespace(project=tmp_path, wait=0.25, whole=False))
            elapsed = time.monotonic() - began
        finally:
            release.set()
            holder.join(timeout=4)

    assert replied.is_set()
    assert elapsed < 1, f"waited {elapsed:.2f} seconds for an incomplete reply"
    assert result["loading"] == "waiting for holder response"


def test_zero_wait_starts_real_holder_in_background(shop):
    assert json.loads(shop("lane", "open", shop.root, "--wait", "0", code=3))["loading"] == "starting"
    lanes = shop.tmp / ".frontier" / "lanes"
    until = time.monotonic() + 10
    while not list(lanes.glob("*/live.json")):
        assert time.monotonic() < until, "the background holder did not publish its port"
        time.sleep(0.05)
    assert json.loads(shop("lane", "open", shop.root, "--wait", "20"))["files"] == 3
    assert "tax.py:2" in shop("lane", "find", shop.root, "x // 10")
    assert shop("lane", "close", shop.root).strip() == "closed"


def test_zero_wait_replaces_stale_registration_and_reuses_live_holder(shop, lane_module, monkeypatch):
    lane = lane_module
    monkeypatch.setenv("HOME", str(shop.tmp))
    monkeypatch.setenv("USERPROFILE", str(shop.tmp))
    live = lane.home(shop.root) / "live.json"
    live.parent.mkdir(parents=True)
    children = []

    def launch(*args, **kwargs):
        child = subprocess.Popen(*args, **kwargs)
        children.append(child)
        return child

    monkeypatch.setattr(lane, "subprocess", SimpleNamespace(
        Popen=launch, DEVNULL=subprocess.DEVNULL,
        CREATE_NO_WINDOW=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        CREATE_NEW_PROCESS_GROUP=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0),
    ))
    with socket.socket() as stale_port:
        # Keep the old address unlistening and reserved while a replacement starts.
        stale_port.bind(("127.0.0.1", 0))
        stale = {"port": stale_port.getsockname()[1], "key": "stale", "pid": 0}
        live.write_text(json.dumps(stale), encoding="utf-8")
        args = SimpleNamespace(project=shop.root, wait=0, whole=False, model=None)

        began = time.monotonic()
        assert lane.open_lane(args)["loading"]
        assert time.monotonic() - began < 1
        assert len(children) == 1, "zero wait did not start background recovery"
        until = time.monotonic() + 10
        while True:
            try:
                active = json.loads(live.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                active = stale
            if active != stale:
                break
            assert time.monotonic() < until, "the stale holder was not replaced"
            time.sleep(0.05)
        assert active["pid"] == children[0].pid

        assert json.loads(shop("lane", "open", shop.root, "--wait", "20"))["files"] == 3
        assert lane.open_lane(args)["loading"]
        assert len(children) == 2 and children[1].wait(timeout=10) == 0
        assert children[0].poll() is None
        assert json.loads(live.read_text(encoding="utf-8")) == active
        assert "tax.py:2" in shop("lane", "find", shop.root, "x // 10")
        assert shop("lane", "close", shop.root).strip() == "closed"
        assert children[0].wait(timeout=10) == 0
