"""What a worker is given, and what is left of it after a stop. Nothing here starts claude."""
import json
import os
import subprocess
import sys
import time
import types

import pytest

import bare
import flow_io
import run_tool_worker as tw

# Starts a child at once, as a quick check or worker may, records its pid and then waits to be stopped.
PARENT = r"""
import subprocess, sys, time
child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"],
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
open(sys.argv[1], "w").write(str(child.pid))
time.sleep(30)
"""


def late(real):
    """The job object made a moment late, as on a busy PC."""
    def make(pid):
        time.sleep(1.5)
        return real(pid)
    return make


def survived(pidfile):
    """True when the recorded child still runs; it is stopped here either way."""
    pid = int(pidfile.read_text())
    time.sleep(0.5)
    listing = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True).stdout
    alive = str(pid) in listing.split()
    if alive:
        os.kill(pid, 9)
    return alive


@pytest.mark.skipif(os.name != "nt", reason="Windows job objects")
def test_a_worker_child_started_at_once_stops_with_the_worker(tmp_path, monkeypatch):
    monkeypatch.setattr(bare, "_windows_job", late(bare._windows_job))
    pidfile = tmp_path / "pid"
    with pytest.raises(subprocess.TimeoutExpired):
        bare.run_tree([sys.executable, "-c", PARENT, str(pidfile)], cwd=tmp_path, env=dict(os.environ), timeout=5)
    assert not survived(pidfile), "the child outlived the timed-out worker"


@pytest.mark.skipif(os.name != "nt", reason="Windows job objects")
def test_a_check_child_started_at_once_stops_with_the_check(tmp_path, monkeypatch):
    monkeypatch.setattr(flow_io, "job_object", late(flow_io.job_object))
    pidfile = tmp_path / "pid"
    job = types.SimpleNamespace(root=tmp_path, output=tmp_path / "out", witness=None, timeout=5,
                                check=[sys.executable, "-c", PARENT, str(pidfile)], share_check_output=False)
    assert flow_io.build(job, "a", {"x.txt": b"x\n"}) == {"check_exit": "timeout"}
    assert not survived(pidfile), "the child outlived the timed-out check"


@pytest.mark.parametrize("name", ["ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"])
def test_an_api_credential_passed_to_workers_is_said_aloud(monkeypatch, capsys, name):
    monkeypatch.setattr(bare, "_WARNED", set())
    for held in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX",
                 "CLAUDE_CODE_USE_FOUNDRY"):
        monkeypatch.delenv(held, raising=False)
    assert name not in bare.worker_env() and "billed" not in capsys.readouterr().err
    monkeypatch.setenv(name, "not-a-real-value")
    assert bare.worker_env()[name] == "not-a-real-value"   # still passed: an API budget depends on it
    err = capsys.readouterr().err
    assert name in err and "billed" in err and "not-a-real-value" not in err


def test_the_users_deny_rules_reach_the_workers(tmp_path):
    deny = ["Bash(sudo *)", "Bash(*runas*)"]
    path = tmp_path / "settings.json"
    path.write_text(json.dumps({"permissions": {"deny": deny, "allow": ["Bash"], "defaultMode": "auto"}}), "utf-8")
    out = tw.write_worker_settings([], None, tw.guard_deny(path))
    try:
        assert json.loads(out.read_text("utf-8")) == {"permissions": {"deny": deny}}   # nothing that widens
    finally:
        out.unlink()


@pytest.mark.parametrize("data", ["not json", "[]", '{"permissions": []}', '{"permissions": {"deny": "Bash"}}'])
def test_unreadable_deny_rules_are_said_aloud(tmp_path, monkeypatch, capsys, data):
    monkeypatch.setattr(bare, "_WARNED", set())
    path = tmp_path / "settings.json"
    path.write_text(data, "utf-8")
    assert tw.guard_deny(path) == []
    assert "deny rules" in capsys.readouterr().err


@pytest.mark.skipif(os.name != "nt", reason="only Windows starts a check suspended")
def test_a_check_that_cannot_be_resumed_leaves_its_name_free(tmp_path, monkeypatch):
    def refuse(process):
        raise OSError("could not resume")
    job = types.SimpleNamespace(root=tmp_path, output=tmp_path / "out", witness=None, timeout=20,
                                check=[sys.executable, "-c", "pass"], share_check_output=False)
    with monkeypatch.context() as m:
        m.setattr(flow_io, "resume_process", refuse)
        with pytest.raises(OSError, match="could not resume"):
            flow_io.build(job, "a", {"x.txt": b"x\n"})
    assert flow_io.build(job, "a", {"x.txt": b"x\n"}) == {"check_exit": 0}
