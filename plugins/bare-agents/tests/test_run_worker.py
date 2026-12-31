"""Offline tests for run_worker.py, the reader launcher: answer parsing, contract checks, citation bounds, the
load check, resuming, per-packet tasks, receipts and exit codes. No model is called: where a worker process is
needed, a small Python stand-in plays the Claude CLI."""
import hashlib
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

import run_worker as rw

SCRIPT = Path(rw.__file__)
PACKET = {"slices": [{"file": "a.py", "start_line": 10, "end_line": 20}]}
MARKDOWN = "# Packet\n\nFILE src/a.py\n10  def f():\n11      return 1\n"


def good(**over):
    obj = {"status": "complete", "answer": "x", "evidence": [], "proposed_edits": [],
           "missing_context": [], "uncertainties": []}
    obj.update(over)
    return obj


# ---- the old tests, kept ----

def test_valid_answer_passes():
    assert rw.validate(good(evidence=[{"claim": "c", "file": "a.py", "start_line": 12, "end_line": 15}]), PACKET) == []


def test_citation_outside_packet_is_a_warning_not_a_rejection():
    warns = []
    errs = rw.validate(good(evidence=[{"claim": "c", "file": "a.py", "start_line": 18, "end_line": 25}]), PACKET, warns)
    assert errs == [] and any("not inside any packet slice" in w for w in warns)


def test_citation_to_other_file_is_a_warning_not_a_rejection():
    warns = []
    errs = rw.validate(good(proposed_edits=[{"file": "b.py", "start_line": 12, "end_line": 12,
                                             "replacement": "", "rationale": ""}]), PACKET, warns)
    assert errs == [] and any("proposed_edits cites b.py" in w for w in warns)


def test_unreadable_answer_is_still_rejected():
    assert rw.validate(None, PACKET, []) == ["worker reply is not a single JSON object"]


def test_missing_field_and_bad_status_fail():
    obj = good(status="done")
    del obj["uncertainties"]
    errs = rw.validate(obj, PACKET)
    assert any("missing field 'uncertainties'" in e for e in errs)
    assert any("status must be one of" in e for e in errs)


def test_prose_reply_is_rejected():
    warnings = []
    assert rw.parse_worker_json('Here you go: {"status": "complete"}', warnings) is None
    assert rw.validate(None, PACKET) == ["worker reply is not a single JSON object"]


def test_fenced_json_is_accepted_with_warning():
    warnings = []
    obj = rw.parse_worker_json('```json\n{"status": "complete"}\n```', warnings)
    assert obj == {"status": "complete"}
    assert warnings and "code fence" in warnings[0]


def test_worker_command_is_stripped():
    cmd = rw.worker_cmd("haiku")
    for flag in ("--system-prompt", "--disable-slash-commands", "--strict-mcp-config", "--setting-sources"):
        assert flag in cmd
    assert cmd[cmd.index("--tools") + 1] == ""
    assert cmd[cmd.index("--model") + 1] == "haiku"
    assert cmd[cmd.index("--setting-sources") + 1] == ""
    assert cmd[cmd.index("--mcp-config") + 1] == '{"mcpServers":{}}'
    assert cmd[cmd.index("--max-turns") + 1] == "1"


def test_worker_is_bare_and_budget_flag_passes():
    cmd = rw.worker_cmd("haiku", 0.05)
    assert cmd[cmd.index("--system-prompt") + 1] == rw.SYSTEM_PROMPT
    assert cmd[cmd.index("--max-budget-usd") + 1] == "0.05"
    assert "--max-budget-usd" not in rw.worker_cmd("haiku")


def test_limit_messages_are_recognised():
    for text in ("Claude usage limit reached", "429 Too Many Requests", "rate_limit_error"):
        assert rw.LIMIT_PATTERN.search(text)
    assert not rw.LIMIT_PATTERN.search("worker timed out")


def test_model_specific_limit_message_is_recognised():
    # The exact reply a worker got when the account's Fable allowance ran out.
    msg = "You've hit your Fable limit · resets Dec 2, 3pm (UTC). Switch to another model to continue."
    assert rw.LIMIT_PATTERN.search(msg)


def test_worker_model_must_be_chosen():
    for ok in ("haiku", "sonnet", "opus", "fable", "claude-opus-5-5", "claude-haiku-5-5"):
        assert rw.check_model(ok) == ok
    for bad in ("", "gpt-5", "best", "opusplan", "sonnet[1m]"):
        with pytest.raises(ValueError):
            rw.check_model(bad)


def _run_main(monkeypatch, capsys, *args, claude="/usr/bin/claude"):
    # main() refuses to start when `claude` is not on PATH. No test here starts a real worker, so the CLI is stood
    # in for: these tests must not pass only on a machine that has Claude Code installed.
    monkeypatch.setattr(rw.shutil, "which", lambda name, *a, **k: claude if name == "claude" else None)
    monkeypatch.setattr(sys, "argv", ["run_worker.py", *args])
    try:
        code = rw.main()
    except SystemExit as e:
        code = e.code
    return code, capsys.readouterr().err


def _probe_ok(tokens=1500, cost=0.001):
    return lambda model, timeout, effort=None, max_budget=None: {"input_tokens": tokens, "cost_usd": cost}


def test_run_needs_model_and_worker_count(monkeypatch, capsys, tmp_path):
    (tmp_path / "a.json").write_text("{}")
    base = ["--task", "t", "--packets-dir", str(tmp_path)]
    code, err = _run_main(monkeypatch, capsys, *base, "--jobs", "2")
    assert code == 2 and "--model" in err
    code, err = _run_main(monkeypatch, capsys, *base, "--model", "haiku")
    assert code == 2 and "--jobs" in err


def test_no_worker_starts_without_the_claude_cli(monkeypatch, capsys, tmp_path):
    (tmp_path / "a.json").write_text("{}")
    monkeypatch.setattr(rw, "probe_overhead", lambda *a, **k: (_ for _ in ()).throw(AssertionError("probe ran")))
    code, err = _run_main(monkeypatch, capsys, "--task", "t", "--packets-dir", str(tmp_path),
                          "--model", "haiku", "--jobs", "1", claude=None)
    assert code == 5 and "claude CLI is not on PATH" in err


def _fake_result(path, ok=True, **more):
    return {"task": "t", "packet": str(path), "model": "haiku", "worker": None,
            "validation": {"ok": ok, "errors": [] if ok else ["bad"], "warnings": []},
            "usage": {"input_tokens": 1800, "cost_usd": 0.001}, **more}


def test_no_worker_starts_when_probe_overhead_is_too_high(monkeypatch, capsys, tmp_path):
    (tmp_path / "a.json").write_text("{}")
    started = []
    monkeypatch.setattr(rw, "probe_overhead", _probe_ok(41000, 0.01))
    monkeypatch.setattr(rw, "run_one", lambda *a, **k: started.append(a) or _fake_result(a[1]))
    code, err = _run_main(monkeypatch, capsys, "--task", "t", "--packets-dir", str(tmp_path),
                          "--model", "haiku", "--jobs", "2")
    assert code == 12 and not started and "41000" in err


def test_workers_start_when_probe_overhead_is_small(monkeypatch, capsys, tmp_path):
    for n in "ab":
        (tmp_path / f"{n}.json").write_text("{}")
    started = []
    monkeypatch.setattr(rw, "probe_overhead", _probe_ok())
    monkeypatch.setattr(rw, "run_one", lambda *a, **k: started.append(a) or _fake_result(a[1]))
    code, err = _run_main(monkeypatch, capsys, "--task", "t", "--packets-dir", str(tmp_path),
                          "--model", "haiku", "--jobs", "1")
    assert code == 0 and len(started) == 2 and "1500" in err


def test_total_budget_options_stay_gone_and_effort_is_optional(monkeypatch, capsys, tmp_path):
    (tmp_path / "a.json").write_text("{}")
    base = ["--task", "t", "--packets-dir", str(tmp_path), "--model", "haiku", "--jobs", "1"]
    for extra in (["--output-token-budget", "1000"], ["--total-budget-usd", "1"], ["--effort", "huge"]):
        code, err = _run_main(monkeypatch, capsys, *base, *extra)
        assert code == 2 and ("unrecognized" in err or "invalid choice" in err)
    assert "--effort" not in rw.worker_cmd("opus")
    cmd = rw.worker_cmd("opus", None, "medium")
    assert cmd[cmd.index("--effort") + 1] == "medium"


def test_input_over_the_estimate_is_a_warning_not_a_rejection(monkeypatch, tmp_path):
    pkt = tmp_path / "p.json"
    pkt.write_text(json.dumps({"slices": [{"file": "a.py", "start_line": 10, "end_line": 20, "text": "x"}],
                               "budget": {"used_estimated_tokens": 10}}))
    reply = json.dumps({"type": "result", "subtype": "success", "result": json.dumps(good()),
                        "usage": {"input_tokens": 90000, "output_tokens": 5}, "total_cost_usd": 0.01})
    monkeypatch.setattr(rw.bare, "run_tree", lambda *a, **k: subprocess.CompletedProcess(a[0], 0, reply, ""))
    r = rw.run_one("t", pkt, "haiku", None, 30)
    assert r["validation"]["ok"] and any("context leak?" in w for w in r["validation"]["warnings"])
    assert r["usage"] == {"input_tokens": 90000, "output_tokens": 5, "cost_usd": 0.01}


def test_any_packet_that_is_not_a_slice_packet_exits_4(monkeypatch, capsys, tmp_path):
    packets = tmp_path / "packets"
    packets.mkdir()
    for n in "ab":
        (packets / f"{n}.json").write_text("[]")
    monkeypatch.setattr(rw, "probe_overhead", _probe_ok(cost=0))
    code, err = _run_main(monkeypatch, capsys, "--task", "t", "--packets-dir", str(packets), "--model", "haiku",
                          "--jobs", "1", "--out", str(tmp_path / "r.jsonl"))
    assert code == 4, err   # was 10 with two bad packets; 4 only when there was one


# A stand-in for claude: counts each start in a file named by the last argument and replies with a
# usage-limit error, as the CLI does when the account's allowance runs out.
LIMIT_CHILD = r"""
import json, sys
sys.stdin.read()
with open(sys.argv[-1], "a", encoding="utf-8") as f:
    f.write("started\n")
print(json.dumps({"type": "result", "subtype": "success", "is_error": True,
                  "result": "You've hit your usage limit", "usage": {"input_tokens": 1500}}))
"""


def _stand_in(monkeypatch, child, *args):
    monkeypatch.setattr(rw, "worker_cmd", lambda *a, **k: [sys.executable, "-I", "-B", "-c", child, *map(str, args)])


def test_a_usage_limit_stops_further_reader_starts(monkeypatch, capsys, tmp_path):
    packets = tmp_path / "packets"
    packets.mkdir()
    for n in "abcd":
        (packets / f"{n}.json").write_text(json.dumps({"slices": []}))
    starts = tmp_path / "starts.txt"
    monkeypatch.setattr(rw, "probe_overhead", _probe_ok(cost=0))
    _stand_in(monkeypatch, LIMIT_CHILD, starts)
    code, err = _run_main(monkeypatch, capsys, "--task", "t", "--packets-dir", str(packets),
                          "--model", "haiku", "--jobs", "1", "--out", str(tmp_path / "r.jsonl"))
    assert starts.read_text().count("started") == 1, "workers kept starting after the usage limit"
    assert code == 11 and "3 not started" in err
    row = json.loads((tmp_path / "r.jsonl").read_text(encoding="utf-8"))
    assert row["limit_hit"] is True and row["validation"]["ok"] is False


# ---- what was adapted to today's launcher core ----

# A stand-in that answers as the CLI does today, in stream-json: one assistant event and one result event. It keeps
# the prompt it was sent in the file named by its last argument.
STREAM_CHILD = r"""
import json, sys
prompt = sys.stdin.read()
with open(sys.argv[-1], "w", encoding="utf-8", newline="\n") as f:
    f.write(prompt)
answer = json.dumps({"status": "complete", "answer": "caf\u00e9", "evidence":
                     [{"claim": "c", "file": sys.argv[-2], "start_line": 10, "end_line": 11}],
                     "proposed_edits": [], "missing_context": [], "uncertainties": []}, ensure_ascii=False)
out = sys.stdout
out.reconfigure(encoding="utf-8")
print(json.dumps({"type": "system", "subtype": "init"}))
print(json.dumps({"type": "assistant", "message": {"model": "claude-haiku-5-5", "stop_reason": "end_turn",
                  "content": [{"type": "text", "text": answer}]}}))
print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "result": answer, "num_turns": 1,
                  "usage": {"input_tokens": 100, "cache_read_input_tokens": 1500, "output_tokens": 40},
                  "total_cost_usd": 0.002, "permission_denials": []}))
"""


def test_markdown_packet_runs_through_a_real_child_and_carries_a_receipt(monkeypatch, tmp_path):
    pkt = tmp_path / "p.md"
    pkt.write_text(MARKDOWN, encoding="utf-8")
    seen = tmp_path / "prompt.txt"
    _stand_in(monkeypatch, STREAM_CHILD, "src/a.py", seen)
    r = rw.run_one("Explain f", pkt, "haiku", None, 60)
    assert r["validation"] == {"ok": True, "errors": [], "warnings": []}
    assert r["worker"]["answer"] == "café"
    assert r["usage"] == {"input_tokens": 1600, "output_tokens": 40, "cost_usd": 0.002}
    # the receipt, as run_oneshot.py writes it
    assert r["model_ids"] == ["claude-haiku-5-5"] and r["cost_usd"] == 0.002 and r["cost_known"] is True
    assert r["permission_denials"] == [] and r["stop"] == "end_turn" and r["turns"] == 1 and r["seconds"] >= 0
    sent = seen.read_text(encoding="utf-8")
    assert sent.startswith("TASK:\nExplain f\n\n") and rw.CONTRACT in sent and sent.endswith(MARKDOWN)
    assert r["prompt_bytes"] == len(sent.encode("utf-8"))


def test_markdown_citation_the_packet_does_not_name_is_a_warning(monkeypatch, tmp_path):
    pkt = tmp_path / "p.md"
    pkt.write_text(MARKDOWN, encoding="utf-8")
    _stand_in(monkeypatch, STREAM_CHILD, "src/other.py", tmp_path / "prompt.txt")
    r = rw.run_one("t", pkt, "haiku", None, 60)
    assert r["validation"]["ok"] and any("src/other.py, which the packet does not name" in w
                                         for w in r["validation"]["warnings"])


def test_blank_or_unreadable_packets_are_input_errors(tmp_path, monkeypatch):
    monkeypatch.setattr(rw.bare, "run_tree", lambda *a, **k: pytest.fail("a worker started"))
    blank = tmp_path / "blank.md"
    blank.write_text(" \n", encoding="utf-8")
    not_utf8 = tmp_path / "latin.md"
    not_utf8.write_bytes(b"caf\xe9 \xff\xfe")
    for path in (blank, not_utf8, tmp_path / "gone.md", tmp_path / "gone.json"):
        r = rw.run_one("t", path, "haiku", None, 5)
        assert r["input_error"] is True and r["validation"]["errors"][0].startswith("invalid packet: ")
        assert r["cost_usd"] == 0 and r["cost_known"] is True


def test_malformed_slices_do_not_crash_the_citation_check():
    warns = []
    packet = {"slices": [{"file": "a.py"}, "junk", {"file": "a.py", "start_line": "x", "end_line": 3}]}
    assert rw.validate(good(evidence=[{"claim": "c", "file": "a.py", "start_line": 1, "end_line": 2}]), packet, warns) == []
    assert len(warns) == 1


def test_packets_dir_takes_json_and_markdown_and_appends_each_packet_task(monkeypatch, capsys, tmp_path):
    packets = tmp_path / "packets"
    packets.mkdir()
    (packets / "a.json").write_text(json.dumps(PACKET))
    (packets / "b.md").write_text(MARKDOWN, encoding="utf-8")
    (packets / "b.task").write_text("\ufeffOnly look at f.\n", encoding="utf-8")
    (packets / "notes.txt").write_text("not a packet")
    calls = []
    monkeypatch.setattr(rw, "probe_overhead", _probe_ok())
    monkeypatch.setattr(rw, "run_one", lambda task, p, *a, **k: calls.append((p.name, task)) or _fake_result(p))
    code, err = _run_main(monkeypatch, capsys, "--task", "Shared", "--packets-dir", str(packets),
                          "--model", "haiku", "--jobs", "2")
    assert code == 0 and "plan: 2 packet(s), model haiku, 2 at a time" in err
    assert sorted(calls) == [("a.json", "Shared"), ("b.md", "Shared\n\nPACKET TASK:\nOnly look at f.")]


def test_results_go_to_stdout_without_out_and_to_the_file_with_it(monkeypatch, capsys, tmp_path):
    pkt = tmp_path / "p.md"
    pkt.write_text(MARKDOWN, encoding="utf-8")
    monkeypatch.setattr(rw, "probe_overhead", _probe_ok())
    monkeypatch.setattr(rw, "run_one", lambda task, p, *a, **k: _fake_result(p))
    monkeypatch.setattr(rw.shutil, "which", lambda name, *a, **k: "/usr/bin/claude")
    assert rw.main(["--task", "t", "--packet", str(pkt), "--model", "haiku"]) == 0
    assert json.loads(capsys.readouterr().out)["packet"] == str(pkt)
    out = tmp_path / "r.jsonl"
    assert rw.main(["--task", "t", "--packet", str(pkt), "--model", "haiku", "--out", str(out)]) == 0
    assert capsys.readouterr().out == "" and json.loads(out.read_text(encoding="utf-8"))["packet"] == str(pkt)


def test_out_that_exists_needs_resume_and_resume_skips_what_is_done(monkeypatch, capsys, tmp_path):
    packets = tmp_path / "packets"
    packets.mkdir()
    for n in "abc":
        (packets / f"{n}.md").write_text(MARKDOWN, encoding="utf-8")
    out = tmp_path / "r.jsonl"
    rows = [_fake_result(packets / "a.md"),                              # valid: done
            _fake_result(packets / "b.md", ok=False, limit_hit=True),    # stopped by a limit: runs again
            _fake_result(packets / "c.md", ok=False)]                    # answered badly: done, as before
    out.write_text("".join(json.dumps(r) + "\n" for r in rows) + "not json\n[1]\n", encoding="utf-8")
    calls = []
    monkeypatch.setattr(rw, "probe_overhead", _probe_ok())
    monkeypatch.setattr(rw, "run_one", lambda task, p, *a, **k: calls.append(p.name) or _fake_result(p))
    base = ["--task", "t", "--packets-dir", str(packets), "--model", "haiku", "--jobs", "1", "--out", str(out)]
    code, err = _run_main(monkeypatch, capsys, *base)
    assert code == 5 and "pass --resume" in err and not calls
    code, err = _run_main(monkeypatch, capsys, *base, "--resume")
    assert code == 0 and calls == ["b.md"]
    assert len(out.read_text(encoding="utf-8").splitlines()) == 6   # appended, nothing rewritten


def test_resume_with_nothing_left_starts_nothing(monkeypatch, capsys, tmp_path):
    pkt = tmp_path / "p.md"
    pkt.write_text(MARKDOWN, encoding="utf-8")
    out = tmp_path / "r.jsonl"
    out.write_text(json.dumps(_fake_result(pkt)) + "\n", encoding="utf-8")
    monkeypatch.setattr(rw, "probe_overhead", lambda *a, **k: pytest.fail("the probe ran with nothing to do"))
    code, err = _run_main(monkeypatch, capsys, "--task", "t", "--packet", str(pkt), "--model", "haiku",
                          "--out", str(out), "--resume")
    assert code == 0 and "nothing to run" in err


def test_more_than_ten_packets_need_the_exact_count(monkeypatch, capsys, tmp_path):
    for n in range(11):
        (tmp_path / f"p{n:02}.md").write_text(MARKDOWN, encoding="utf-8")
    calls = []
    monkeypatch.setattr(rw, "probe_overhead", _probe_ok())
    monkeypatch.setattr(rw, "run_one", lambda task, p, *a, **k: calls.append(p) or _fake_result(p))
    base = ["--task", "t", "--packets-dir", str(tmp_path), "--model", "haiku", "--jobs", "4"]
    for extra in ([], ["--confirm-count", "10"]):
        code, err = _run_main(monkeypatch, capsys, *base, *extra)
        assert code == 5 and "--confirm-count 11" in err and not calls
    code, err = _run_main(monkeypatch, capsys, *base, "--confirm-count", "11")
    assert code == 0 and len(calls) == 11


def test_usage_errors_exit_2(monkeypatch, capsys, tmp_path):
    (tmp_path / "a.md").write_text(MARKDOWN, encoding="utf-8")
    base = ["--task", "t", "--packets-dir", str(tmp_path), "--model", "haiku"]
    for extra, said in ((["--jobs", "17"], "--jobs must be between 1 and 16"), (["--jobs", "0"], "--jobs"),
                        (["--jobs", "1", "--timeout", "0"], "--timeout"),
                        (["--jobs", "1", "--max-budget-usd", "0"], "--max-budget-usd"),
                        (["--jobs", "1", "--max-budget-usd", "nan"], "--max-budget-usd"),
                        (["--jobs", "1", "--resume"], "--resume needs --out")):
        code, err = _run_main(monkeypatch, capsys, *base, *extra)
        assert code == 2 and said in err, (extra, err)
    code, err = _run_main(monkeypatch, capsys, "--task", "t", "--packets-dir", str(tmp_path), "--model", "gpt-5", "--jobs", "1")
    assert code == 2 and "choose a worker model" in err


def test_empty_packets_dir_exits_4(monkeypatch, capsys, tmp_path):
    code, err = _run_main(monkeypatch, capsys, "--task", "t", "--packets-dir", str(tmp_path), "--model", "haiku", "--jobs", "1")
    assert code == 4 and "no *.json or *.md packets" in err


def test_probe_limit_exits_11_and_probe_failure_exits_12(monkeypatch, capsys, tmp_path):
    pkt = tmp_path / "p.md"
    pkt.write_text(MARKDOWN, encoding="utf-8")
    monkeypatch.setattr(rw, "run_one", lambda *a, **k: pytest.fail("a worker started"))
    base = ["--task", "t", "--packet", str(pkt), "--model", "haiku"]
    monkeypatch.setattr(rw, "probe_overhead", lambda *a, **k: {"error": "probe worker ended with an error: limit", "limit_hit": True})
    assert _run_main(monkeypatch, capsys, *base)[0] == 11
    monkeypatch.setattr(rw, "probe_overhead", lambda *a, **k: {"error": "probe worker failed (exit 1): boom", "limit_hit": False})
    code, err = _run_main(monkeypatch, capsys, *base)
    assert code == 12 and "no worker started: probe worker failed (exit 1): boom" in err


def test_invalid_reply_exits_10_and_keeps_its_row(monkeypatch, capsys, tmp_path):
    pkt = tmp_path / "p.md"
    pkt.write_text(MARKDOWN, encoding="utf-8")
    monkeypatch.setattr(rw, "probe_overhead", _probe_ok())
    monkeypatch.setattr(rw, "run_one", lambda task, p, *a, **k: _fake_result(p, ok=False))
    out = tmp_path / "r.jsonl"
    code, err = _run_main(monkeypatch, capsys, "--task", "t", "--packet", str(pkt), "--model", "haiku", "--out", str(out))
    assert code == 10 and "0/1 valid" in err and len(out.read_text(encoding="utf-8").splitlines()) == 1


def test_per_worker_budget_reaches_workers_and_the_probe_never_gets_more_than_its_own(monkeypatch, capsys, tmp_path):
    pkt = tmp_path / "p.md"
    pkt.write_text(MARKDOWN, encoding="utf-8")
    seen = {}
    monkeypatch.setattr(rw, "probe_overhead", lambda model, timeout, effort=None, max_budget=None:
                        seen.update(probe=max_budget) or {"input_tokens": 1500, "cost_usd": 0})
    monkeypatch.setattr(rw, "run_one", lambda task, p, model, max_input, timeout, max_budget=None, effort=None:
                        seen.update(worker=max_budget, effort=effort) or _fake_result(p))
    code, _ = _run_main(monkeypatch, capsys, "--task", "t", "--packet", str(pkt), "--model", "haiku",
                        "--max-budget-usd", "0.5", "--effort", "low")
    assert code == 0 and seen == {"probe": 0.5, "worker": 0.5, "effort": "low"}
    cmds = []
    monkeypatch.undo()
    monkeypatch.setattr(rw.bare, "probe", lambda cmd, **k: cmds.append(cmd) or {"input_tokens": 1})
    rw.probe_overhead("haiku", 5, None, 0.5)
    rw.probe_overhead("haiku", 5, None, 0.01)
    rw.probe_overhead("haiku", 5)
    assert [c[c.index("--max-budget-usd") + 1] for c in cmds] == ["0.05", "0.01", "0.05"]


def _events(*events):
    return "\n".join(json.dumps(e) for e in events) + "\n"


def _assistant(model, text, stop="end_turn"):
    return {"type": "assistant", "message": {"model": model, "stop_reason": stop, "content": [{"type": "text", "text": text}]}}


def _result(text, **more):
    return {"type": "result", "subtype": "success", "is_error": False, "result": text,
            "usage": {"input_tokens": 1600, "output_tokens": 5}, "total_cost_usd": 0.01, **more}


def _one(monkeypatch, tmp_path, stdout, code=0, stderr=""):
    pkt = tmp_path / "p.md"
    pkt.write_text(MARKDOWN, encoding="utf-8")
    monkeypatch.setattr(rw.bare, "run_tree", lambda *a, **k: subprocess.CompletedProcess(a[0], code, stdout, stderr))
    return rw.run_one("t", pkt, "haiku", None, 30)


def test_a_swapped_model_is_kept_but_not_valid(monkeypatch, tmp_path):
    text = json.dumps(good())
    swap = {"type": "system", "subtype": "model_refusal_fallback", "original_model": "claude-haiku-5-5",
            "fallback_model": "claude-sonnet-5", "api_refusal_category": "safeguards"}
    r = _one(monkeypatch, tmp_path, _events(swap, _assistant("claude-sonnet-5", text), _result(text)))
    assert r["worker"] == good() and r["validation"]["ok"] is False
    assert r["model_swap"] == [{"from": "claude-haiku-5-5", "to": "claude-sonnet-5", "why": "safeguards"}]
    assert "answered by a model that was not asked for" in r["validation"]["errors"][0]
    two = _one(monkeypatch, tmp_path, _events(_assistant("claude-haiku-5-5", ""), _assistant("claude-opus-5-5", text), _result(text)))
    assert two["validation"]["ok"] is False and two["model_swap"][0]["to"] == "claude-opus-5-5"


def test_a_cut_off_answer_is_not_valid(monkeypatch, tmp_path):
    text = json.dumps(good())
    r = _one(monkeypatch, tmp_path, _events(_assistant("claude-haiku-5-5", text, stop="max_tokens"), _result(text)))
    assert r["validation"]["ok"] is False and "incomplete answer (max_tokens" in r["validation"]["errors"][0]
    r = _one(monkeypatch, tmp_path, _events(_assistant("claude-haiku-5-5", text), _result(text)), code=3)
    assert r["validation"]["ok"] is False and "exit 3" in r["validation"]["errors"][0]


def test_the_clis_own_message_is_not_an_answer(monkeypatch, tmp_path):
    text = json.dumps(good())
    r = _one(monkeypatch, tmp_path, _events(_assistant("<synthetic>", text), _result(text)))
    assert r["validation"]["ok"] is False and r["worker"] is None
    assert "not a model's answer" in r["validation"]["errors"][0]


def test_process_failures_and_limits_are_told_apart(monkeypatch, tmp_path):
    r = _one(monkeypatch, tmp_path, "", code=1, stderr="spawn failed")
    assert r["validation"]["errors"] == ["worker process failed (exit 1): spawn failed"] and "limit_hit" not in r
    r = _one(monkeypatch, tmp_path, "", code=1, stderr="429 Too Many Requests")
    assert r["limit_hit"] is True
    # a limit phrase inside a good answer is not a limit
    text = json.dumps(good(answer="the code handles a usage limit"))
    r = _one(monkeypatch, tmp_path, _events(_assistant("claude-haiku-5-5", text), _result(text)))
    assert r["validation"]["ok"] is True and "limit_hit" not in r
    error = {"type": "result", "subtype": "error_max_budget_usd", "is_error": True, "usage": {"input_tokens": 9}, "total_cost_usd": 0.5}
    r = _one(monkeypatch, tmp_path, _events(error))
    assert r["validation"]["ok"] is False and "error_max_budget_usd" in r["validation"]["errors"][0] and "limit_hit" not in r
    assert r["cost_usd"] == 0.5


def test_a_timeout_or_a_missing_cli_is_an_error_row(monkeypatch, tmp_path):
    pkt = tmp_path / "p.md"
    pkt.write_text(MARKDOWN, encoding="utf-8")

    def slow(cmd, **k):
        raise subprocess.TimeoutExpired(cmd, k["timeout"])

    monkeypatch.setattr(rw.bare, "run_tree", slow)
    r = rw.run_one("t", pkt, "haiku", None, 7)
    assert r["validation"]["errors"] == ["worker timed out after 7s"] and r["cost_known"] is False

    def gone(cmd, **k):
        raise FileNotFoundError("claude")

    monkeypatch.setattr(rw.bare, "run_tree", gone)
    r = rw.run_one("t", pkt, "haiku", None, 7)
    assert r["validation"]["errors"][0].startswith("cannot run claude: ")


def test_a_hung_child_is_stopped_at_the_timeout(monkeypatch, tmp_path):
    pkt = tmp_path / "p.md"
    pkt.write_text(MARKDOWN, encoding="utf-8")
    _stand_in(monkeypatch, "import sys, time\nsys.stdin.read()\ntime.sleep(60)\n")
    monkeypatch.setattr(rw.bare, "DRAIN_SECONDS", 2)
    r = rw.run_one("t", pkt, "haiku", None, 1)
    assert r["validation"]["errors"] == ["worker timed out after 1s"]
    assert not rw.bare.LIVE_TREES


def test_the_probe_reads_todays_stream_output(monkeypatch, tmp_path):
    sent = {}

    def fake_run_tree(cmd, **k):
        sent.update(cmd=cmd, **k)
        return subprocess.CompletedProcess(cmd, 0, _events(_assistant("claude-haiku-5-5", "{}"), _result("{}")), "")

    monkeypatch.setattr(rw.bare, "run_tree", fake_run_tree)
    monkeypatch.setattr(rw, "PASS_ENV", ["RUN_WORKER_TEST_NAME"])
    monkeypatch.setenv("RUN_WORKER_TEST_NAME", "kept")
    monkeypatch.setenv("RUN_WORKER_TEST_OTHER", "dropped")
    check = rw.probe_overhead("haiku", 30, "low")
    assert check["input_tokens"] == 1600 and check["model_ids"] == ["claude-haiku-5-5"]
    assert sent["input"] == "Reply with {}" and sent["cmd"][sent["cmd"].index("--effort") + 1] == "low"
    assert sent["env"]["RUN_WORKER_TEST_NAME"] == "kept" and "RUN_WORKER_TEST_OTHER" not in sent["env"]
    assert sent["env"]["BARE_AGENTS_WORKER"] == "1"


def test_pass_env_names_reach_the_workers(monkeypatch, capsys, tmp_path):
    pkt = tmp_path / "p.md"
    pkt.write_text(MARKDOWN, encoding="utf-8")
    monkeypatch.setattr(rw, "probe_overhead", _probe_ok())
    monkeypatch.setattr(rw, "run_one", lambda task, p, *a, **k: _fake_result(p))
    monkeypatch.setenv("RUN_WORKER_TEST_NAME", "kept")
    code, _ = _run_main(monkeypatch, capsys, "--task", "t", "--packet", str(pkt), "--model", "haiku",
                        "--pass-env", "RUN_WORKER_TEST_NAME")
    assert code == 0 and rw.worker_env()["RUN_WORKER_TEST_NAME"] == "kept"
    monkeypatch.setattr(rw, "PASS_ENV", [])
    assert "RUN_WORKER_TEST_NAME" not in rw.worker_env()


def test_help_runs_in_an_isolated_child_and_names_every_flag():
    proc = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), "--help"], capture_output=True, text=True,
                          encoding="utf-8", timeout=60)
    assert proc.returncode == 0, proc.stderr
    for flag in ("--task", "--packet", "--packets-dir", "--model", "--effort", "--jobs", "--max-input-tokens",
                 "--max-overhead-tokens", "--max-budget-usd", "--confirm-count", "--timeout", "--out", "--resume", "--pass-env"):
        assert flag in proc.stdout, flag


# ---- the whole script as its own process, with a stand-in `claude` on PATH ----

# Logs each start (kind, arguments, environment names, prompt digest) to its own file, waits, then answers.
CLAUDE = r"""
import hashlib, json, os, sys, time
prompt = sys.stdin.buffer.read()
probe = prompt == b"Reply with {}"
log = os.path.join(os.environ["ANTHROPIC_T_LOG"], f"{time.time_ns()}-{os.getpid()}")
with open(log + ".part", "w", encoding="utf-8") as f:
    json.dump({"probe": probe, "argv": sys.argv[1:], "env": sorted(os.environ), "sha": hashlib.sha256(prompt).hexdigest()}, f)
os.replace(log + ".part", log + ".json")
if not probe:
    time.sleep(float(os.environ.get("ANTHROPIC_T_SLEEP", "0")))
answer = json.dumps({"status": "complete", "answer": "x", "evidence": [], "proposed_edits": [], "missing_context": [],
                     "uncertainties": []})
model = os.environ.get("ANTHROPIC_T_MODEL" if not probe else "ANTHROPIC_T_PROBE_MODEL", "claude-haiku-5-5")
print(json.dumps({"type": "assistant", "message": {"model": model, "stop_reason": "end_turn",
                  "content": [{"type": "text", "text": answer}]}}))
print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "result": answer, "num_turns": 1,
                  "usage": {"input_tokens": 1600, "output_tokens": 4}, "total_cost_usd": 0.01}))
"""


class Bench:
    """Three packets, a work folder and a stand-in claude that keeps a log of what it was started with."""

    def __init__(self, root):
        self.root, self.log, self.out = root, root / "log", root / "r.jsonl"
        for folder in ("bin", "log", "p"):
            (root / folder).mkdir()
        (root / "claude.py").write_text(CLAUDE, encoding="utf-8")
        shim = root / "bin" / "claude"
        shim.write_text(f'#!/bin/sh\nexec "{sys.executable}" -I -B "{root / "claude.py"}" "$@"\n', encoding="utf-8")
        shim.chmod(0o755)
        for n in "abc":
            (root / "p" / f"{n}.md").write_text(MARKDOWN, encoding="utf-8")

    def start(self, *args, folder=True, **env):
        what = ["--packets-dir", "p", "--jobs", "2"] if folder else ["--packet", "p/a.md"]
        base = {k: v for k, v in os.environ.items() if not k.startswith("ANTHROPIC_")}
        return subprocess.Popen([sys.executable, "-I", "-B", str(SCRIPT), "--task", "t", "--model", "haiku", *what, *args],
                                cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8",
                                env={**base, "PATH": f"{self.root / 'bin'}{os.pathsep}{base['PATH']}",
                                     "ANTHROPIC_T_LOG": str(self.log), **env})

    def run(self, *args, **more):
        proc = self.start(*args, **more)
        out, err = proc.communicate(timeout=60)
        return proc.returncode, out, err

    def starts(self, probe=False):
        found = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(self.log.glob("*.json"))]
        return [s for s in found if s["probe"] is probe]

    def wait_for(self, workers):
        end = time.monotonic() + 30
        while len(self.starts()) < workers:
            assert time.monotonic() < end, "the workers did not start"
            time.sleep(0.05)

    def rows(self):
        return [json.loads(line) for line in self.out.read_text(encoding="utf-8").splitlines()]


@pytest.fixture
def bench(tmp_path):
    if os.name == "nt":
        pytest.skip("the stand-in claude is a shell script")
    return Bench(tmp_path)


def test_the_real_commands_carry_the_cap_and_a_filtered_environment(bench):
    code, out, err = bench.run("--max-budget-usd", "0.5", "--effort", "low", folder=False, SOME_SECRET="s", CLAUDECODE="1")
    assert code == 0, err
    (probe,), (worker,) = bench.starts(probe=True), bench.starts()
    for started, cap in ((probe, "0.05"), (worker, "0.5")):
        argv = started["argv"]
        assert argv[argv.index("--max-budget-usd") + 1] == cap and argv[argv.index("--model") + 1] == "haiku"
        assert argv[argv.index("--effort") + 1] == "low" and argv[argv.index("--tools") + 1] == ""
        assert "BARE_AGENTS_WORKER" in started["env"] and not {"SOME_SECRET", "CLAUDECODE"} & set(started["env"])
    row = json.loads(out)
    assert row["prompt_sha256"] == worker["sha"] != hashlib.sha256(b"").hexdigest()
    assert "at most $0.5 a worker and $0.55 in all with the load check" in err
    assert "reported cost $0.0200" in err and "cost is unknown" not in err   # the load check and one worker


def test_the_plan_says_when_a_worker_has_no_cap(bench):
    code, _, err = bench.run(folder=False)
    assert code == 0 and "NO spending cap per worker (--max-budget-usd not set)" in err
    assert "--max-budget-usd" not in bench.starts()[0]["argv"]


def test_the_timeout_and_token_flags_are_used_and_an_unknown_cost_is_said(bench):
    began = time.monotonic()
    code, _, err = bench.run("--timeout", "2", "--out", "r.jsonl", folder=False, ANTHROPIC_T_SLEEP="40")
    assert code == 10 and time.monotonic() - began < 30
    assert bench.rows()[0]["validation"]["errors"] == ["worker timed out after 2s"] and "interrupted" not in bench.rows()[0]
    assert "reported cost $0.0100, plus 1 worker(s) whose cost is unknown" in err
    code, out, _ = bench.run("--max-input-tokens", "100", folder=False)
    assert code == 0 and "over the 100 estimated" in json.loads(out)["validation"]["warnings"][0]
    before = len(bench.starts())
    code, _, err = bench.run("--max-overhead-tokens", "1599", folder=False)
    assert code == 12 and "over the 1599 limit" in err and len(bench.starts()) == before


@pytest.mark.parametrize("name", ["SIGTERM", "SIGINT"])
def test_an_interrupted_run_stops_its_workers_and_resume_asks_again(bench, name):
    proc = bench.start("--out", "r.jsonl", ANTHROPIC_T_SLEEP="40")
    bench.wait_for(2)
    began = time.monotonic()
    proc.send_signal(getattr(signal, name))
    _, err = proc.communicate(timeout=60)
    assert proc.returncode != 0 and time.monotonic() - began < 20, "the launcher waited for its workers"
    assert len(bench.starts()) == 2, err
    assert [r["interrupted"] for r in bench.rows()] == [True, True]
    code, _, err = bench.run("--out", "r.jsonl", "--resume")
    assert code == 0 and "plan: 3 packet(s)" in err and "3/3 valid" in err
    assert {r["packet"] for r in bench.rows() if r["validation"]["ok"]} == {"p/a.md", "p/b.md", "p/c.md"}
    assert "nothing to run" in bench.run("--out", "r.jsonl", "--resume")[2]


def test_no_worker_starts_once_the_launcher_is_stopping(monkeypatch, capsys, tmp_path):
    (tmp_path / "p.md").write_text(MARKDOWN, encoding="utf-8")
    monkeypatch.setattr(rw, "probe_overhead", _probe_ok())
    monkeypatch.setattr(rw, "run_one", lambda *a, **k: pytest.fail("a worker started"))
    monkeypatch.setattr(rw.bare, "STOPPING", rw.bare.threading.Event())
    rw.bare.STOPPING.set()
    code, err = _run_main(monkeypatch, capsys, "--task", "t", "--packet", str(tmp_path / "p.md"), "--model", "haiku")
    assert code == 11 and "stopped early (interrupted), 1 not started" in err


def test_an_answer_that_came_in_before_the_stop_is_kept(monkeypatch, tmp_path):
    monkeypatch.setattr(rw.bare, "STOPPING", rw.bare.threading.Event())
    rw.bare.STOPPING.set()
    text = json.dumps(good())
    r = _one(monkeypatch, tmp_path, _events(_assistant("claude-haiku-5-5", text), _result(text)))
    assert r["validation"]["ok"] is True and "interrupted" not in r


def test_another_model_than_the_one_asked_for_is_caught(bench):
    code, out, err = bench.run(folder=False, ANTHROPIC_T_MODEL="claude-opus-5-5")
    row = json.loads(out)
    assert code == 10 and row["validation"]["ok"] is False and row["worker"]["answer"] == "x", err
    assert row["model_swap"] == [{"from": "haiku", "to": "claude-opus-5-5", "why": "not recorded"}]
    before = len(bench.starts())
    code, _, err = bench.run(folder=False, ANTHROPIC_T_PROBE_MODEL="claude-opus-5-5")
    assert code == 12 and "answered by claude-opus-5-5, and --model asked for haiku" in err
    assert len(bench.starts()) == before


def test_model_ids_are_compared_in_every_form_they_come_in(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_DEFAULT_HAIKU_MODEL", raising=False)
    for asked, came in (("haiku", "claude-haiku-5-5"), ("haiku", "us.anthropic.claude-haiku-5-5-20260101-v1:0"),
                        ("claude-haiku-5-5", "claude-haiku-5-5-20260101"), ("claude-haiku-5-5-20260101", "claude-haiku-5-5"),
                        ("us.anthropic.claude-haiku-5-5-20260101-v1:0", "claude-haiku-5-5"),
                        ("claude-haiku-5-5@20260101", "claude-haiku-5-5-20260101"), ("claude-3-5-haiku-latest", "claude-3-5-haiku-20241022")):
        assert rw.unasked_model(asked, [came]) is None, (asked, came)
    for asked, came in (("haiku", "claude-opus-5-5"), ("claude-opus-5-5", "claude-opus-5-6"), ("claude-opus-5", "claude-opus-5-5")):
        assert rw.unasked_model(asked, [came]) == came
    assert rw.unasked_model("haiku", []) is None
    assert rw.unasked_model("haiku", ["claude-haiku-5-5", "claude-opus-5-5"]) == "claude-opus-5-5"
    monkeypatch.setenv("ANTHROPIC_DEFAULT_HAIKU_MODEL", "my-small-deployment")   # the user's own name for haiku
    assert rw.unasked_model("haiku", ["my-small-deployment"]) is None
    assert rw.unasked_model("haiku", ["claude-opus-5-5"]) == "claude-opus-5-5"


def test_a_helper_model_in_the_probes_usage_table_is_no_mismatch(monkeypatch):
    said = _events(_assistant("claude-opus-5-5", "{}"), _result("{}", modelUsage={"claude-opus-5-5": {}, "claude-haiku-5-5": {}}))
    monkeypatch.setattr(rw.bare, "run_tree", lambda cmd, **k: subprocess.CompletedProcess(cmd, 0, said, ""))
    assert "error" not in rw.probe_overhead("opus", 30)


def test_an_unreadable_task_file_is_one_bad_row(bench):
    (bench.root / "p" / "b.task").write_bytes(b"\xff\xfe")
    code, _, err = bench.run("--out", "r.jsonl")
    assert code == 4 and "2/3 valid" in err and "Traceback" not in err and len(bench.starts()) == 2
    bad = next(r for r in bench.rows() if r["packet"] == "p/b.md")
    assert bad["input_error"] is True and bad["cost_usd"] == 0 and "invalid task file for p/b.md" in bad["validation"]["errors"][0]
    (bench.root / "p" / "b.task").write_text("Now readable", encoding="utf-8")
    code, _, err = bench.run("--out", "r.jsonl", "--resume")
    assert code == 0 and "plan: 1 packet(s)" in err


def test_wrong_field_types_are_errors():
    errs = rw.validate(good(answer=None, evidence="none", proposed_edits=None, missing_context=7, uncertainties={}), PACKET)
    assert errs == ["answer must be a string, got NoneType", "evidence must be a list, got str",
                    "proposed_edits must be a list, got NoneType", "missing_context must be a list, got int",
                    "uncertainties must be a list, got dict"]


def test_a_half_written_last_line_does_not_swallow_the_next_result(bench):
    bench.out.write_text('{"task": "t", "packet": "p/a', encoding="utf-8")
    assert bench.run("--out", "r.jsonl", "--resume", folder=False)[0] == 0
    first, second = bench.out.read_text(encoding="utf-8").splitlines()
    assert first == '{"task": "t", "packet": "p/a' and json.loads(second)["validation"]["ok"] is True
    assert "nothing to run" in bench.run("--out", "r.jsonl", "--resume", folder=False)[2]


def test_a_second_run_on_the_same_results_file_starts_nothing(bench):
    first = bench.start("--out", "r.jsonl", "--resume", ANTHROPIC_T_SLEEP="3")
    bench.wait_for(1)
    code, _, err = bench.run("--out", "r.jsonl", "--resume")
    assert code == 5 and "another run is writing to r.jsonl" in err
    first.communicate(timeout=60)
    assert first.returncode == 0 and len(bench.starts()) == 3 and len(bench.starts(probe=True)) == 1


def test_a_results_file_that_cannot_be_written_stops_the_run_before_the_load_check(bench):
    code, _, err = bench.run("--out", "nodir/r.jsonl", folder=False)
    assert code == 5 and "cannot write nodir/r.jsonl" in err and not bench.starts(probe=True)


def test_an_empty_results_file_from_a_failed_start_needs_no_resume(bench):
    assert bench.run("--out", "r.jsonl", "--max-overhead-tokens", "5", folder=False)[0] == 12
    assert bench.run("--out", "r.jsonl", folder=False)[0] == 0 and len(bench.rows()) == 1
    assert bench.run("--out", "r.jsonl", folder=False)[0] == 5


def test_resume_runs_a_packet_again_for_another_task_or_model(monkeypatch, capsys, tmp_path):
    pkt, out = tmp_path / "p.md", tmp_path / "r.jsonl"
    pkt.write_text(MARKDOWN, encoding="utf-8")
    calls = []
    monkeypatch.setattr(rw, "probe_overhead", _probe_ok())
    monkeypatch.setattr(rw, "run_one", lambda task, p, model, *a, **k: calls.append((task, model)) or
                        {**_fake_result(p), "task": task, "model": model})
    out.write_text('{"packet": ["x"]}\n' + json.dumps(_fake_result(pkt)) + "\n", encoding="utf-8")   # a list is no packet name
    base = ["--packet", str(pkt), "--out", str(out), "--resume"]
    for task, model in (("other", "haiku"), ("t", "opus")):
        code, err = _run_main(monkeypatch, capsys, "--task", task, "--model", model, *base)
        assert code == 0 and calls[-1] == (task, model) and "1 packet(s) have a result in" in err
    code, err = _run_main(monkeypatch, capsys, "--task", "t", "--model", "haiku", *base)
    assert code == 0 and "nothing to run" in err and len(calls) == 2
    pkt.with_suffix(".task").write_text("And this", encoding="utf-8")
    code, err = _run_main(monkeypatch, capsys, "--task", "t", "--model", "haiku", *base)
    assert code == 0 and calls[-1] == ("t\n\nPACKET TASK:\nAnd this", "haiku")


def test_resume_wants_the_count_of_the_packets_still_to_run(monkeypatch, capsys, tmp_path):
    for n in range(12):
        (tmp_path / f"p{n:02}.md").write_text(MARKDOWN, encoding="utf-8")
    out = tmp_path / "r.jsonl"
    out.write_text(json.dumps(_fake_result(tmp_path / "p00.md")) + "\n", encoding="utf-8")
    monkeypatch.setattr(rw, "probe_overhead", _probe_ok())
    monkeypatch.setattr(rw, "run_one", lambda task, p, *a, **k: _fake_result(p))
    base = ["--task", "t", "--packets-dir", str(tmp_path), "--model", "haiku", "--jobs", "4", "--out", str(out), "--resume"]
    code, err = _run_main(monkeypatch, capsys, *base, "--confirm-count", "12")
    assert code == 5 and "--confirm-count 11" in err
    assert _run_main(monkeypatch, capsys, *base, "--confirm-count", "11")[0] == 0
    guide = SCRIPT.parents[1] / "references" / "reader-workers.md"
    assert "the number still to run, not the number in the folder" in guide.read_text(encoding="utf-8")
