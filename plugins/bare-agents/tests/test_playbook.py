"""Tests for playbook.py. Offline: no model is called and nothing is launched."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

import playbook

SKILL = Path(__file__).resolve().parents[1] / "skills/datasets-frontier-bare-agents"
SCRIPT = SKILL / "scripts/playbook.py"
SEED = SKILL / "references/playbook-seed.md"
GUIDE = SKILL / "references/playbook.md"


def receipt(n, ok=True, cost=0.01, run="20261231T000000Z-aaaaaaaa", model="claude-haiku-4-5", **more):
    """One row the way run_oneshot.py writes it to results.jsonl today."""
    row = {"packet": f"/work/packets/p{n}.md", "answer": f"/work/answers/p{n}.md", "ok": ok, "model_ids": [model] if model else [],
           "cost_usd": cost, "cost_known": cost is not None, "permission_denials": [], "prompt_bytes": 4000,
           "seconds": 10.0 + n, "input_tokens": 1500 + n * 10, "output_tokens": 300 + n, "turns": 1, "stop": "end_turn",
           "run_id": run, "packet_path": f"/work/packets/p{n}.md", "answer_name": f"p{n}.md"}
    if not ok:
        row["error"] = "empty answer"
    return row | more


def write_results(folder, rows, name="results.jsonl"):
    path = folder / name
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    return path


@pytest.fixture
def work(tmp_path, monkeypatch):
    """A folder that is in no checkout and not in the plugin, whatever holds the temp folder on this machine."""
    monkeypatch.setattr(playbook, "inside", lambda path: None)
    return tmp_path


def run(*argv):
    return playbook.main([str(a) for a in argv])


def add(work, rows, *more, note="first wave"):
    results = write_results(work, rows)
    return run("add", "--file", work / "PLAYBOOK.md", "--from-results", results, "--note", note, "--date", "2026-12-31", *more)


def entries(work):
    return playbook.read_entries(work / "PLAYBOOK.md")[0]


# add


def test_add_writes_one_dated_line_from_the_receipts(work, capsys):
    rows = [receipt(1), receipt(2), receipt(3, ok=False, cost=0.002)]
    assert add(work, rows) == 0
    text = (work / "PLAYBOOK.md").read_text(encoding="utf-8")
    lines = [line for line in text.splitlines() if line.startswith("- ")]
    assert lines == ["- 2026-12-31 | kind=oneshot | model=claude-haiku-4-5 | agents=3 | answered=2 | failed=1 | "
                     "cost_usd=0.022000 | costed=3 | seconds=36.0 | median_in=1520 | median_out=302 | "
                     "run=20261231T000000Z-aaaaaaaa | note: first wave"]
    assert text.startswith("# Playbook\n")
    assert lines[0] in capsys.readouterr().out


def test_add_appends_and_keeps_what_is_there(work):
    book = work / "PLAYBOOK.md"
    book.write_text("# Mine\n\nA line I wrote by hand.\n- no date here", encoding="utf-8")   # no final newline
    assert add(work, [receipt(1)]) == 0
    text = book.read_text(encoding="utf-8")
    assert text.startswith("# Mine\n\nA line I wrote by hand.\n- no date here\n- 2026-12-31 | ")
    assert text.endswith("\n") and text.count("# Playbook") == 0


def test_add_takes_the_latest_run_of_a_file_that_holds_several(work):
    rows = [receipt(1, run="old"), receipt(2, run="old"), receipt(3, run="new", cost=0.5)]
    assert add(work, rows) == 0
    (entry,) = entries(work)
    assert (entry["agents"], entry["cost_usd"], entry["run"]) == (1, 0.5, "new")


def test_add_takes_a_named_run_or_every_row(work):
    rows = [receipt(1, run="old"), receipt(2, run="old"), receipt(3, run="new")]
    assert add(work, rows, "--run-id", "old") == 0
    assert entries(work)[0]["agents"] == 2
    other = work / "other"
    other.mkdir()
    results = write_results(other, rows)
    assert run("add", "--file", other / "P.md", "--from-results", results, "--note", "all", "--all-runs") == 0
    (entry,) = playbook.read_entries(other / "P.md")[0]
    assert entry["agents"] == 3 and entry["run"] == "old+new"


def test_add_refuses_a_run_id_the_file_does_not_hold(work, capsys):
    assert add(work, [receipt(1)], "--run-id", "nope") == 2
    assert "nope" in capsys.readouterr().err and not (work / "PLAYBOOK.md").exists()


def test_add_refuses_the_same_run_twice(work, capsys):
    assert add(work, [receipt(1)]) == 0
    assert add(work, [receipt(1)]) == 2
    assert "already" in capsys.readouterr().err
    assert len(entries(work)) == 1


def test_an_unknown_cost_is_not_counted_as_nothing(work, capsys):
    assert add(work, [receipt(1, cost=0.25), receipt(2, cost=None)]) == 0
    (entry,) = entries(work)
    assert (entry["cost_usd"], entry["costed"], entry["agents"]) == (0.25, 1, 2)
    assert "1 of 2 agent(s) reported no cost" in capsys.readouterr().err


def test_a_packet_that_was_never_sent_is_not_an_agent(work):
    unsent = receipt(2, ok=False, cost=0, model=None, error="not sent: packet is UTF-16; save it as UTF-8")
    for key in ("seconds", "input_tokens", "output_tokens"):
        del unsent[key]
    unstarted = receipt(3, ok=False, cost=0, model=None, error="not started: usage limit")
    assert add(work, [receipt(1, cost=0.1), unsent, unstarted]) == 0
    (entry,) = entries(work)
    assert (entry["agents"], entry["answered"], entry["failed"], entry["costed"]) == (1, 1, 0, 1)
    assert entry["not_sent"] == 2


@pytest.mark.parametrize("launcher, error", [
    ("run_oneshot.py", "not sent: packet is UTF-16; save it as UTF-8"),
    ("run_oneshot.py", "not sent: empty prompt or packet"),
    ("run_oneshot.py", "cannot read the packet: no such file"),
    ("run_oneshot.py", "not started: usage limit"),
    ("run_tool_worker.py", "not sent: empty prompt"),
    ("run_tool_worker.py", "not sent: the folder could not be made ready for a new result: denied"),
    ("run_tool_worker.py", "could not start the worker: no such folder"),
])
def test_every_error_of_a_row_that_reached_no_model_is_kept_out_of_the_agents(work, capsys, launcher, error):
    assert '"' + error.split(":")[0] + ":" in (SKILL / "scripts" / launcher).read_text(encoding="utf-8")   # still what it writes
    unsent = [{"folder": f"/work/{n}", "ok": False, "cost_usd": 0, "cost_known": True, "error": error} for n in "bcd"]
    assert add(work, [{"folder": "/work/a", "ok": True, "cost_usd": 1, "model_ids": ["haiku"]}, *unsent]) == 0
    (entry,) = entries(work)
    assert (entry["agents"], entry["costed"], entry["failed"], entry["not_sent"]) == (1, 1, 0, 3)
    capsys.readouterr()
    assert run("estimate", "--file", work / "PLAYBOOK.md", "--model", "haiku", "--agents", "10") == 0
    assert "US$10.00" in capsys.readouterr().out


def test_every_zero_cost_error_the_launchers_write_is_known():
    """Finds the error text beside each known cost of 0 in the launchers, so a new one cannot be missed."""
    import re
    seen = set()
    for name in ("run_oneshot.py", "run_tool_worker.py"):
        text = (SKILL / "scripts" / name).read_text(encoding="utf-8")
        for zero in re.finditer(r'"cost_usd": 0, "cost_known": True', text):
            near = text[max(0, zero.start() - 160):zero.end() + 160]
            found = re.findall(r'"error": (?:f?"([^":]+):|(cannot_fit)\()', near)
            assert found, near
            seen |= {a or "not sent" for a, _ in found}
    assert {"not sent", "not started", "could not start the worker", "cannot read the packet"} <= seen
    assert all(s.startswith(playbook.NEVER_RAN) for s in seen), seen


@pytest.mark.parametrize("cost", [-1, float("inf"), float("nan"), True, "0.5"])
def test_a_receipt_cost_that_is_no_amount_is_unknown(work, cost):
    assert add(work, [receipt(1, cost=0.25), receipt(2, cost=cost)]) == 0
    (entry,) = entries(work)
    assert (entry["cost_usd"], entry["costed"], entry["agents"]) == (0.25, 1, 2)


def test_all_runs_is_refused_when_one_of_them_is_already_there(work, capsys):
    rows = [receipt(1, run="old"), receipt(2, run="new")]
    assert add(work, rows) == 0
    assert add(work, rows, "--all-runs") == 2
    assert "run new is already" in capsys.readouterr().err
    assert add(work, rows, "--run-id", "old") == 0
    assert [e["run"] for e in entries(work)] == ["new", "old"]


def test_one_run_is_refused_when_an_entry_of_several_holds_it(work):
    rows = [receipt(1, run="old"), receipt(2, run="new")]
    assert add(work, rows, "--all-runs") == 0
    assert add(work, rows) == 2 and len(entries(work)) == 1


def test_a_second_add_with_no_run_id_is_warned_about(work, capsys):
    rows = [{"folder": "/work/a", "ok": True, "cost_usd": 1, "model_ids": ["haiku"]}]
    assert add(work, rows) == 0
    assert capsys.readouterr().err == ""
    assert add(work, rows) == 0
    assert "no run ID" in capsys.readouterr().err
    assert add(work, [rows[0] | {"cost_usd": 2}]) == 0
    assert capsys.readouterr().err == ""


@pytest.mark.parametrize("encoding", ["utf-16", "utf-16-le", "cp1252"])
def test_a_playbook_that_is_not_utf_8_is_refused_and_left_alone(work, capsys, encoding):
    path = work / "PLAYBOOK.md"
    path.write_bytes((HAIKU_A + " caf\u00e9\n").encode(encoding))
    before = path.read_bytes()
    assert add(work, [receipt(1)]) == 2
    assert add(work, [{"folder": "/work/a", "ok": True, "cost_usd": 1}]) == 2     # no run ID to look up
    assert run("list", "--file", path) == 2
    assert run("estimate", "--file", path, "--model", "haiku", "--agents", "1") == 2
    assert capsys.readouterr().err.count("save it as UTF-8") == 4
    assert path.read_bytes() == before


def test_a_folder_is_not_a_playbook(work, capsys):
    results = write_results(work, [receipt(1)])
    assert run("add", "--file", work, "--from-results", results, "--note", "x") == 2
    assert "is a folder: name the Playbook file" in capsys.readouterr().err


def test_a_named_run_and_every_run_cannot_go_together(work, capsys):
    with pytest.raises(SystemExit) as stopped:
        add(work, [receipt(1)], "--run-id", "a", "--all-runs")
    assert stopped.value.code == 2 and "cannot go together" in capsys.readouterr().err


def test_a_swapped_model_is_named_beside_the_first(work):
    assert add(work, [receipt(1), receipt(2, model="claude-sonnet-4-5")]) == 0
    assert entries(work)[0]["model"] == "claude-haiku-4-5+claude-sonnet-4-5"


def test_model_can_be_given_when_no_receipt_names_one(work):
    assert add(work, [receipt(1, model=None)], "--model", "haiku") == 0
    assert entries(work)[0]["model"] == "haiku"
    other = work / "o"
    other.mkdir()
    results = write_results(other, [receipt(1, model=None)])
    assert run("add", "--file", other / "P.md", "--from-results", results, "--note", "x") == 0
    assert playbook.read_entries(other / "P.md")[0][0]["model"] == "unknown"


def test_a_doer_summary_file_is_read_too(work):
    rows = [{"folder": "/work/a", "ok": True, "turns": 20, "cost_usd": 0.4, "cost_known": True, "model_ids": ["claude-sonnet-4-5"]},
            {"folder": "/work/b", "ok": False, "turns": 100, "cost_usd": 0.9, "cost_known": True, "error": "worker stopped",
             "model_ids": ["claude-sonnet-4-5"]}]
    assert add(work, rows) == 0
    (entry,) = entries(work)
    assert (entry["kind"], entry["agents"], entry["answered"], entry["failed"]) == ("doer", 2, 1, 1)
    assert entry["cost_usd"] == pytest.approx(1.3)
    assert "seconds" not in entry and "median_in" not in entry and "run" not in entry


def test_the_note_stays_on_one_line(work):
    assert add(work, [receipt(1)], note="two\nlines | and a bar\tand a tab \x07") == 0
    text = (work / "PLAYBOOK.md").read_text(encoding="utf-8")
    assert text.count("\n- ") == 1 and text.endswith("note: two lines | and a bar and a tab\n")
    assert entries(work)[0]["note"] == "two lines | and a bar and a tab"


def test_words_outside_ascii_survive(work):
    assert add(work, [receipt(1)], note="café review, 東京") == 0
    assert entries(work)[0]["note"] == "café review, 東京"
    assert "café review, 東京".encode("utf-8") in (work / "PLAYBOOK.md").read_bytes()


def test_torn_and_foreign_lines_in_the_results_are_skipped_and_said(work, capsys):
    results = work / "results.jsonl"
    results.write_text(json.dumps(receipt(1)) + "\n[1, 2]\n{\"ok\": tr\n\n" + json.dumps(receipt(2)) + "\n", encoding="utf-8")
    assert run("add", "--file", work / "PLAYBOOK.md", "--from-results", results, "--note", "x") == 0
    assert entries(work)[0]["agents"] == 2
    assert "2 line(s)" in capsys.readouterr().err


@pytest.mark.parametrize("content", ["", "not json\n"])
def test_results_with_no_receipt_are_an_error(work, content, capsys):
    results = work / "results.jsonl"
    results.write_text(content, encoding="utf-8")
    assert run("add", "--file", work / "PLAYBOOK.md", "--from-results", results, "--note", "x") == 2
    assert "no receipt" in capsys.readouterr().err and not (work / "PLAYBOOK.md").exists()


def test_missing_results_or_folder_is_an_error_not_a_traceback(work, capsys):
    assert run("add", "--file", work / "PLAYBOOK.md", "--from-results", work / "none.jsonl", "--note", "x") == 2
    results = write_results(work, [receipt(1)])
    assert run("add", "--file", work / "no/such/PLAYBOOK.md", "--from-results", results, "--note", "x") == 2
    assert "playbook:" in capsys.readouterr().err


def test_an_empty_note_and_a_bad_date_are_usage_errors(work):
    results = write_results(work, [receipt(1)])
    for extra in (["--note", "  "], ["--note", "x", "--date", "31/12/2026"], ["--note", "x", "--date", "2026-02-30"]):
        with pytest.raises(SystemExit) as stopped:
            run("add", "--file", work / "PLAYBOOK.md", "--from-results", results, *extra)
        assert stopped.value.code == 2


def test_the_date_defaults_to_today(work):
    results = write_results(work, [receipt(1)])
    assert run("add", "--file", work / "PLAYBOOK.md", "--from-results", results, "--note", "x") == 0
    assert entries(work)[0]["date"] == playbook.today()


# where the file may live


def test_a_file_inside_a_checkout_is_refused(tmp_path, capsys):
    repo = tmp_path / "repo"
    (repo / ".git").mkdir(parents=True)
    (repo / "docs").mkdir()
    results = write_results(tmp_path, [receipt(1)])
    assert playbook.inside(repo / "docs/PLAYBOOK.md") is not None
    assert run("add", "--file", repo / "docs/PLAYBOOK.md", "--from-results", results, "--note", "x") == 2
    assert "--allow-inside" in capsys.readouterr().err and not (repo / "docs/PLAYBOOK.md").exists()
    assert run("add", "--file", repo / "docs/PLAYBOOK.md", "--from-results", results, "--note", "x", "--allow-inside") == 0
    assert (repo / "docs/PLAYBOOK.md").exists()


def test_a_worktree_or_submodule_counts_as_a_checkout(tmp_path):
    tree = tmp_path / "tree"
    tree.mkdir()
    (tree / ".git").write_text("gitdir: elsewhere\n", encoding="utf-8")
    assert playbook.inside(tree / "PLAYBOOK.md") is not None


def test_a_file_inside_the_plugin_is_refused(tmp_path, capsys):
    target = SKILL / "references/PLAYBOOK-test-never-written.md"
    assert playbook.inside(target) is not None
    results = write_results(tmp_path, [receipt(1)])
    assert run("add", "--file", target, "--from-results", results, "--note", "x") == 2
    assert not target.exists()


def test_a_plugin_copy_with_no_git_folder_is_still_refused(tmp_path, monkeypatch):
    plugin = tmp_path / "cache/bare-agents"
    (plugin / ".claude-plugin").mkdir(parents=True)
    scripts = plugin / "skills/datasets-frontier-bare-agents/scripts"
    scripts.mkdir(parents=True)
    monkeypatch.setattr(playbook, "__file__", str(scripts / "playbook.py"))
    assert "plugin" in playbook.inside(plugin / "PLAYBOOK.md")
    assert playbook.inside(tmp_path / "cache/PLAYBOOK.md") is None or "plugin" not in playbook.inside(tmp_path / "cache/PLAYBOOK.md")


def test_reading_is_allowed_anywhere(capsys):
    assert run("list", "--file", SEED) == 0
    assert "kind=doer" in capsys.readouterr().out


# list


def book(work, *lines):
    path = work / "PLAYBOOK.md"
    path.write_text("# Playbook\n\n" + "".join(line + "\n" for line in lines), encoding="utf-8")
    return path


HAIKU_A = "- 2026-12-01 | kind=oneshot | model=claude-haiku-4-5 | agents=10 | answered=10 | failed=0 | cost_usd=0.100000 | costed=10 | note: a"
HAIKU_B = "- 2026-12-02 | kind=oneshot | model=claude-haiku-4-5 | agents=20 | answered=19 | failed=1 | cost_usd=0.600000 | costed=20 | note: b"
SONNET = "- 2026-12-03 | kind=doer | model=claude-sonnet-4-5 | agents=4 | answered=4 | failed=0 | cost_usd=2.000000 | costed=4 | note: c"
NO_COST = "- 2026-12-04 | kind=oneshot | model=claude-haiku-4-5 | agents=5 | answered=5 | failed=0 | costed=0 | note: d"


def test_list_prints_entries_in_file_order(work, capsys):
    path = book(work, HAIKU_A, "A sentence that is not an entry.", "- a bullet that is not an entry", SONNET)
    assert run("list", "--file", path) == 0
    got = capsys.readouterr()
    assert got.out.splitlines() == [HAIKU_A, SONNET] and got.err == ""


def test_list_filters_by_model_kind_and_last(work, capsys):
    path = book(work, HAIKU_A, HAIKU_B, SONNET, NO_COST)
    assert run("list", "--file", path, "--model", "HAIKU", "--last", "2") == 0
    assert capsys.readouterr().out.splitlines() == [HAIKU_B, NO_COST]
    assert run("list", "--file", path, "--kind", "doer") == 0
    assert capsys.readouterr().out.splitlines() == [SONNET]
    assert run("list", "--file", path, "--model", "opus") == 0
    got = capsys.readouterr()
    assert got.out == "" and "no entries" in got.err


def test_list_as_json(work, capsys):
    path = book(work, HAIKU_A)
    assert run("list", "--file", path, "--json") == 0
    (entry,) = json.loads(capsys.readouterr().out)
    assert entry == {"date": "2026-12-01", "kind": "oneshot", "model": "claude-haiku-4-5", "agents": 10, "answered": 10,
                     "failed": 0, "cost_usd": 0.1, "costed": 10, "note": "a"}


def test_a_dated_line_that_cannot_be_read_is_said_not_hidden(work, capsys):
    path = book(work, HAIKU_A, "- 2026-12-09 | agents=many | note: broken", "- 2026-13-40 | model=x | note: no such day")
    assert run("list", "--file", path) == 0
    got = capsys.readouterr()
    assert got.out.splitlines() == [HAIKU_A]
    assert "2 dated line(s)" in got.err and "line 4" in got.err


@pytest.mark.parametrize("slip", [
    "agents=4 | cost_usd=4 | costed=40", "agents=-4", "agents=4 | costed=-1", "cost_usd=-1", "cost_usd=inf", "cost_usd=nan",
    "seconds=-1", "seconds=inf"])
def test_an_entry_with_an_impossible_number_is_named_and_left_out(work, capsys, slip):
    path = book(work, f"- 2026-12-01 | model=haiku | {slip} | note: a")
    assert run("list", "--file", path) == 0
    got = capsys.readouterr()
    assert got.out == "" and "1 dated line(s)" in got.err and "line 3" in got.err


def test_an_entry_a_formatter_moved_or_gave_another_bullet_still_reads(work, capsys):
    path = book(work, " " + HAIKU_A, "*" + HAIKU_A[1:], "- " + HAIKU_A[1:], "\t+" + HAIKU_A[1:], "* 2026-12-09 | agents=many")
    assert run("list", "--file", path, "--json") == 0
    got = capsys.readouterr()
    found = json.loads(got.out)
    assert len(found) == 4 and all(e == found[0] and e["agents"] == 10 for e in found)
    assert "1 dated line(s)" in got.err and "line 7" in got.err


def test_a_missing_file_is_an_error_for_list_and_estimate(work, capsys):
    assert run("list", "--file", work / "none.md") == 2
    assert run("estimate", "--file", work / "none.md", "--model", "haiku", "--agents", "3") == 2
    assert "none.md" in capsys.readouterr().err


def test_a_file_with_a_byte_order_mark_and_crlf_reads(work, capsys):
    path = work / "PLAYBOOK.md"
    path.write_bytes(b"\xef\xbb\xbf" + (HAIKU_A + "\r\n" + SONNET + "\r\n").encode("utf-8"))
    assert run("list", "--file", path) == 0
    assert capsys.readouterr().out.splitlines() == [HAIKU_A, SONNET]


def test_last_must_be_above_zero(work):
    path = book(work, HAIKU_A)
    with pytest.raises(SystemExit) as stopped:
        run("list", "--file", path, "--last", "0")
    assert stopped.value.code == 2


# estimate


def test_estimate_quotes_a_range_from_past_entries(work, capsys):
    path = book(work, HAIKU_A, HAIKU_B, SONNET, NO_COST)     # haiku: 0.01 and 0.03 an agent
    assert run("estimate", "--file", path, "--model", "haiku", "--agents", "50") == 0
    out = capsys.readouterr().out
    assert "US$0.50 to US$1.50" in out and "2 entries" in out and "50 agents" in out
    assert "not a cap" in out
    assert "Left out: 1 without a reported cost." in out
    assert "Behind it: 30 of 30 past agents reported a cost; 1 failed." in out and "WARNING" not in out


def test_estimate_warns_when_past_agents_reported_no_cost(work, capsys):
    path = book(work, "- 2026-12-01 | kind=oneshot | model=haiku | agents=40 | answered=1 | failed=39 | cost_usd=0.01 | costed=1 | note: a")
    assert run("estimate", "--file", path, "--model", "haiku", "--agents", "1000") == 0
    out = capsys.readouterr().out
    assert "Behind it: 1 of 40 past agents reported a cost; 39 failed." in out and "WARNING: 39 reported no cost" in out
    assert run("estimate", "--file", path, "--model", "haiku", "--agents", "1000", "--json") == 0
    got = json.loads(capsys.readouterr().out)
    assert (got["past_agents"], got["past_costed"], got["past_failed"]) == (40, 1, 39)


def test_estimate_leaves_out_a_run_that_cost_nothing(work, capsys):
    refused = "- 2026-12-01 | kind=oneshot | model=haiku | agents=4 | answered=0 | failed=4 | cost_usd=0 | costed=4 | note: a"
    path = book(work, refused)
    assert run("estimate", "--file", path, "--model", "haiku", "--agents", "400") == 1
    out = capsys.readouterr().out
    assert "1 with a cost of 0" in out and "US$" not in out
    path = book(work, refused, HAIKU_A)
    assert run("estimate", "--file", path, "--model", "haiku", "--agents", "400") == 0
    out = capsys.readouterr().out
    assert "US$4.00, from 1 entry" in out and "Left out: 1 with a cost of 0." in out


def test_estimate_names_the_entries_that_mix_models(work, capsys):
    path = book(work, HAIKU_A, "- 2026-12-01 | kind=oneshot | model=haiku+opus | agents=4 | cost_usd=4 | costed=4 | note: a")
    assert run("estimate", "--file", path, "--model", "haiku", "--agents", "4") == 0
    assert "WARNING: 1 of the entries used mixed models (haiku+opus)" in capsys.readouterr().out
    assert run("estimate", "--file", path, "--model", "haiku", "--agents", "4", "--json") == 0
    assert json.loads(capsys.readouterr().out)["mixed_models"] == ["haiku+opus"]
    assert run("estimate", "--file", path, "--model", "haiku+opus", "--agents", "4") == 0     # asked for by name
    assert "mixed models" not in capsys.readouterr().out


def test_estimate_as_json(work, capsys):
    path = book(work, HAIKU_A, HAIKU_B, SONNET, NO_COST)
    assert run("estimate", "--file", path, "--model", "haiku", "--agents", "50", "--json") == 0
    got = json.loads(capsys.readouterr().out)
    assert got["entries"] == 2 and got["agents"] == 50 and got["model"] == "haiku"
    assert (got["low_usd"], got["high_usd"]) == (pytest.approx(0.5), pytest.approx(1.5))
    assert got["median_usd"] == pytest.approx(1.0)
    assert got["per_agent_low_usd"] == pytest.approx(0.01) and got["per_agent_high_usd"] == pytest.approx(0.03)


def test_estimate_with_one_entry_gives_one_figure(work, capsys):
    path = book(work, SONNET)
    assert run("estimate", "--file", path, "--model", "sonnet", "--agents", "1") == 0
    out = capsys.readouterr().out
    assert "US$0.50" in out and " to " not in out.split("from")[0] and "1 entry" in out and "1 agent:" in out


def test_estimate_says_when_there_is_nothing_to_go_on(work, capsys):
    path = book(work, HAIKU_A, NO_COST)
    assert run("estimate", "--file", path, "--model", "opus", "--agents", "5") == 1
    assert "no entries" in capsys.readouterr().out
    assert run("estimate", "--file", path, "--model", "opus", "--agents", "5", "--json") == 1
    got = json.loads(capsys.readouterr().out)
    assert got["entries"] == 0 and got["low_usd"] is None


def test_estimate_leaves_out_entries_without_a_cost(work, capsys):
    path = book(work, NO_COST)
    assert run("estimate", "--file", path, "--model", "haiku", "--agents", "5") == 1
    assert "1 without a reported cost" in capsys.readouterr().out


def test_estimate_divides_by_the_agents_that_reported_a_cost(work, capsys):
    half = "- 2026-12-05 | kind=oneshot | model=claude-haiku-4-5 | agents=10 | answered=10 | failed=0 | cost_usd=0.500000 | costed=5 | note: e"
    path = book(work, half)
    assert run("estimate", "--file", path, "--model", "haiku", "--agents", "10", "--json") == 0
    assert json.loads(capsys.readouterr().out)["low_usd"] == pytest.approx(1.0)


def test_estimate_can_keep_to_one_kind(work, capsys):
    doer = "- 2026-12-06 | kind=doer | model=claude-haiku-4-5 | agents=2 | answered=2 | failed=0 | cost_usd=4.000000 | costed=2 | note: f"
    path = book(work, HAIKU_A, doer)
    assert run("estimate", "--file", path, "--model", "haiku", "--agents", "10", "--kind", "oneshot", "--json") == 0
    got = json.loads(capsys.readouterr().out)
    assert got["entries"] == 1 and got["high_usd"] == pytest.approx(0.1)
    assert run("estimate", "--file", path, "--model", "haiku", "--agents", "10") == 0
    assert "kinds differ" in capsys.readouterr().out


def test_agents_must_be_above_zero(work):
    path = book(work, HAIKU_A)
    with pytest.raises(SystemExit) as stopped:
        run("estimate", "--file", path, "--model", "haiku", "--agents", "0")
    assert stopped.value.code == 2


def test_a_round_trip_from_receipts_to_an_estimate(work, capsys):
    assert add(work, [receipt(n, cost=0.02) for n in range(4)]) == 0
    capsys.readouterr()
    assert run("estimate", "--file", work / "PLAYBOOK.md", "--model", "haiku", "--agents", "100") == 0
    assert "US$2.00" in capsys.readouterr().out


# the seed and the guide


def test_every_seed_entry_reads_and_is_labelled(capsys):
    found, bad = playbook.read_entries(SEED)
    assert len(found) >= 10 and bad == []
    for entry in found:
        assert entry["note"].startswith("as reported"), entry
        assert entry["kind"] in ("oneshot", "doer", "staged")
        assert "2026-11-27" <= entry["date"] <= "2026-12-03"


def test_the_seed_gives_an_estimate(capsys):
    assert run("estimate", "--file", SEED, "--model", "sonnet", "--agents", "19", "--kind", "doer") == 0
    assert "US$" in capsys.readouterr().out


def test_public_pages_hold_no_dash_and_no_bare_dollar_figure():
    for page in (SEED, GUIDE, SCRIPT):
        text = page.read_text(encoding="utf-8")
        assert "\u2014" not in text and "\u2013" not in text, page.name
    for page in (SEED, GUIDE):
        import re
        assert not re.search(r"(?<!US)\$\d", page.read_text(encoding="utf-8")), page.name


def test_the_guide_names_every_command_and_flag():
    text = GUIDE.read_text(encoding="utf-8")
    for word in ("playbook.py add", "playbook.py list", "playbook.py estimate", "--from-results", "--note", "--allow-inside",
                 "--run-id", "--all-runs", "--last", "--kind", "--json", "--date", "playbook-seed.md"):
        assert word in text, word


# as a program


def test_it_runs_isolated_and_writes_no_bytecode(tmp_path):
    results = write_results(tmp_path, [receipt(1)])
    cmd = [sys.executable, "-I", "-B", str(SCRIPT)]
    done = subprocess.run(cmd + ["add", "--file", str(tmp_path / "P.md"), "--from-results", str(results), "--note", "café",
                                 "--allow-inside"], capture_output=True, text=True, encoding="utf-8", timeout=60)
    assert done.returncode == 0, done.stderr
    done = subprocess.run(cmd + ["estimate", "--file", str(tmp_path / "P.md"), "--model", "haiku", "--agents", "3"],
                          capture_output=True, text=True, encoding="utf-8", timeout=60)
    assert done.returncode == 0 and "US$0.03" in done.stdout
    assert subprocess.run(cmd + ["--help"], capture_output=True, timeout=60).returncode == 0


def test_output_survives_a_console_that_cannot_show_the_note(tmp_path):
    (tmp_path / "P.md").write_text(HAIKU_A.replace("note: a", "note: 東京") + "\n", encoding="utf-8")
    done = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), "list", "--file", str(tmp_path / "P.md")],
                          capture_output=True, timeout=60, env={"PYTHONIOENCODING": "ascii", "PATH": "", "SYSTEMROOT": "C:\\Windows"})
    assert done.returncode == 0 and b"agents=10" in done.stdout
