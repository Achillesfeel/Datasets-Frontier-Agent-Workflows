"""Tests for spend.py, on made-up transcripts and receipts. Offline: no model is called and nothing is launched."""
import datetime
import json
import os
import re

import pytest

import spend

SECRET = "made-up private sentence about a sample site"
CHAT_A, CHAT_B = "aaaa1111-0000-4000-8000-000000000001", "bbbb2222-0000-4000-8000-000000000002"
M = 1_000_000
FABLE, OPUS, SONNET, HAIKU = "claude-fable-5-2", "claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5"
TABLE = {"as_of": "2026-01-02", "source": "https://example.com/prices", "cache_write_5m_times_input": 1.25,
         "cache_write_1h_times_input": 2.0, "models": {
             FABLE: {"input": 8, "output": 40, "cache_read": 0.2}, OPUS: {"input": 4, "output": 20, "cache_read": 0.2},
             SONNET: {"input": 2, "output": 10, "cache_read": 0.1},
             HAIKU: {"input": 0.1, "output": 0.5, "cache_read": 0.01,
                     "long_prompt": {"over_tokens": 100_000, "input": 0.5, "output": 2.5, "cache_read": 0.05}}}}


@pytest.fixture
def run(capsys):
    def go(*argv):
        code = spend.main([str(a) for a in argv])
        got = capsys.readouterr()
        assert SECRET not in got.out + got.err
        return code, got.out, got.err
    return go


@pytest.fixture
def work(tmp_path, monkeypatch):
    monkeypatch.delenv("CLAUDE_CONFIG_DIR", raising=False)
    (tmp_path / "prices.json").write_text(json.dumps(TABLE), encoding="utf-8")
    return tmp_path


def lines(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join((r if isinstance(r, str) else json.dumps(r)) + "\n" for r in rows), encoding="utf-8")
    return path


def call(mid, model=FABLE, ts="2026-12-12T01:00:00.000Z", m5=0, h1=0, inp=0, read=0, out=0, split=True, **more):
    usage = {"input_tokens": inp, "cache_creation_input_tokens": m5 + h1, "cache_read_input_tokens": read, "output_tokens": out}
    if split:
        usage["cache_creation"] = {"ephemeral_5m_input_tokens": m5, "ephemeral_1h_input_tokens": h1}
    return {"type": "assistant", "timestamp": ts, "cwd": "/work/example", "message": {
        "id": mid, "model": model, "usage": usage | more, "content": [{"type": "text", "text": SECRET}]}}


def tokens(run, work, rows, *more):
    code, out, err = run("tokens", lines(work / "chat.jsonl", rows), "--prices", work / "prices.json", "--json", *more)
    assert code == 0, err
    return json.loads(out)


# tokens


def test_a_message_id_written_twice_counts_once_and_the_last_usage_wins(run, work):
    got = tokens(run, work, [call("m1", inp=10, m5=100, read=1000, out=5), "not json", call("m1", inp=10, m5=100, read=1000, out=50),
                             call("m2", inp=20, read=2000, out=7), call("n", model="<synthetic>", inp=99)])
    row = got["models"][FABLE]
    assert [row[k] for k in ("calls", *spend.TOKEN_KEYS)] == [2, 30, 100, 3000, 57]
    assert list(got["models"]) == [FABLE]


def test_since_drops_earlier_calls_and_takes_a_z(run, work):
    rows = [call("m1", inp=1), call("m2", ts="2026-12-12T05:00:00.000Z", inp=20)]
    assert tokens(run, work, rows, "--since", "2026-12-12T03:00:00Z")["models"][FABLE]["input_tokens"] == 20
    assert tokens(run, work, rows, "--since", "2026-12-12")["calls"] == 2


@pytest.mark.parametrize("since", ["yesterday", "", "2026-13-01"])
def test_a_bad_since_cannot_decide(run, work, since):
    path = lines(work / "chat.jsonl", [call("m1")])
    assert run("tokens", path, "--since", since)[0] == 2


@pytest.mark.parametrize("rows,cost", [
    ([call("a", m5=M)], 10.0),                                                          # 8 x 1.25
    ([call("a", h1=M)], 16.0),                                                          # 8 x 2
    ([call("a", OPUS, m5=M, h1=M, inp=M, read=M, out=M)], 37.2),                        # 4 + 20 + 0.2 + 5 + 8
    ([call("a", SONNET, m5=M, inp=M, read=M, out=M)], 14.6),
    ([call("a", HAIKU, m5=30_000, inp=40_000, read=30_000, out=30_000)], 0.02305),      # prompt of 100,000: not over
    ([call("a", HAIKU, m5=30_000, inp=40_000, read=30_001, out=30_000)], 0.11525005),   # one token over
    ([call("a", HAIKU, inp=60_000), call("b", HAIKU, inp=60_000)], 0.012),              # call by call, not on the sum
    ([call("a", OPUS + "-20261201", inp=M), call("b", OPUS + "[1m]", inp=M)], 8.0),
])
def test_exact_costs(run, work, rows, cost):
    got = tokens(run, work, rows)
    assert got["priced_low_usd"] == pytest.approx(cost) and got["priced_high_usd"] == pytest.approx(cost)
    assert got["unpriced_calls"] == 0


def test_a_call_with_no_cache_breakdown_gives_a_range_for_its_share(run, work):
    rows = [call("a", m5=M), call("b", m5=M, split=False)]
    got = tokens(run, work, rows)
    assert (got["priced_low_usd"], got["priced_high_usd"]) == (pytest.approx(20), pytest.approx(26))
    assert got["models"][FABLE]["calls_without_cache_split"] == 1
    out = run("tokens", work / "chat.jsonl", "--prices", work / "prices.json")[1]
    assert "US$20.00 to US$26.00" in out


def test_a_model_with_no_row_or_a_fast_call_is_never_shown_as_free(run, work):
    rows = [call("a", "claude-mystery-9", inp=3), call("b", inp=M), call("c", inp=M, speed="fast")]
    got = tokens(run, work, rows)
    assert got["unpriced_calls"] == 2 and got["priced_low_usd"] == pytest.approx(8)
    out = run("tokens", work / "chat.jsonl", "--prices", work / "prices.json")[1]
    assert "claude-mystery-9: calls 1, input 3" in out and "no price in the table for 1 call(s)" in out
    assert "leaving out 2 call(s) with no price" in out
    lines(work / "chat.jsonl", [call("a", "claude-mystery-9", inp=3)])
    assert "US$" not in run("tokens", work / "chat.jsonl", "--prices", work / "prices.json")[1]


def test_usage_that_is_not_a_number_does_not_crash(run, work):
    assert tokens(run, work, [call("a", inp="x", read=None, out=-5), call("b", inp=1)])["models"][FABLE]["input_tokens"] == 1


@pytest.fixture
def family(work, monkeypatch):
    """A chat, a fork that copies its call, and the fork's subagents, one of them in a workflow folder."""
    config = work / "config"
    parent = lines(config / "projects/-work-a" / f"{CHAT_A}.jsonl", [call("a", inp=M)])
    fork = lines(config / "projects/-work-b" / f"{CHAT_B}.jsonl", [call("a", inp=M), call("b", inp=M)])
    under = fork.with_suffix("") / "subagents"
    agent = lines(under / "agent-1.jsonl", [call("c", OPUS, inp=M)])
    deep = lines(under / "workflows/wf_1/agent-2.jsonl", [call("d", OPUS, inp=M), call("b", inp=M)])
    born = {str(p): n for n, p in enumerate((parent, fork, agent, deep))}
    monkeypatch.setattr(spend, "born", lambda p: born[str(p)])
    return config, parent, fork


def test_forks_and_subagents_count_each_call_once(run, work, family):
    config, parent, fork = family
    code, out, _ = run("tokens", "--all", "--config-dir", config, "--prices", work / "prices.json", "--json")
    got = json.loads(out)
    assert code == 0 and (got["transcripts"], got["calls"], got["copies_not_counted"]) == (4, 4, 2)
    assert got["priced_low_usd"] == pytest.approx(24)
    got = json.loads(run("tokens", fork, parent, fork, "--prices", work / "prices.json", "--json")[1])
    assert (got["transcripts"], got["calls"], got["copies_not_counted"], got["subagent_transcripts_left_out"]) == (2, 2, 1, 2)
    out = run("tokens", fork, "--prices", work / "prices.json")[1]
    assert "not counted: 2 subagent transcript(s)" in out
    assert json.loads(run("tokens", fork, "--subagents", "--prices", work / "prices.json", "--json")[1])["calls"] == 4


def test_the_config_folder_comes_from_the_environment_and_only_one_is_read(run, work, family, monkeypatch):
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(family[0]))
    assert run("tokens", "--all")[0] == 0
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(work / "nothing"))
    code, _, err = run("tokens", "--all")
    assert code == 2 and "no transcripts" in err


def test_a_file_last_written_before_since_is_not_opened(run, work, family, monkeypatch):
    config, parent, _ = family
    os.utime(parent, (1, 1))
    opened, real = [], spend.entries
    monkeypatch.setattr(spend, "entries", lambda p, holding: opened.append(p) or real(p, holding))
    assert run("tokens", "--all", "--config-dir", config, "--since", "2026-12-12T00:00:00Z")[0] == 0
    assert opened and parent not in opened


def test_a_transcript_that_goes_while_it_is_read_cannot_decide(run, work, family, monkeypatch):
    def gone(path):
        raise FileNotFoundError(2, "gone", str(path))
    monkeypatch.setattr(spend, "born", gone)
    assert run("tokens", "--all", "--config-dir", family[0])[0] == 2


def test_the_choice_of_transcripts_must_be_one(run, work, family):
    assert run("tokens")[0] == 2
    assert run("tokens", family[1], "--all")[0] == 2
    assert run("tokens", "--project", work, "--config-dir", family[0])[0] == 2


def test_a_transcript_that_is_not_there_cannot_decide(run, work):
    assert run("tokens", work / "none.jsonl")[0] == 2


# prices


def test_prices_are_always_dated_and_called_unchecked(run, work):
    path = lines(work / "chat.jsonl", [call("a", inp=M)])
    out = run("tokens", path, "--prices", work / "prices.json")[1]
    assert "Prices are dated 2026-01-02" in out and "may be out of date" in out and "https://example.com/prices" in out
    got = tokens(run, work, [call("a", inp=M)])
    assert got["prices_as_of"] == "2026-01-02" and got["prices_need_a_check"] is True


def test_the_shipped_table_loads_and_says_it_needs_a_check(run, work):
    table = spend.load_prices(spend.PRICES)
    assert table["status"].startswith("CHECK BEFORE USE") and re.fullmatch(r"\d{4}-\d{2}-\d{2}", table["as_of"])
    assert "Prices are dated" in run("tokens", lines(work / "chat.jsonl", [call("a", inp=M)]))[1]


@pytest.mark.parametrize("change", [{"as_of": None}, {"as_of": "today"}, {"models": []}, {"cache_write_5m_times_input": -1},
                                    {"models": {FABLE: {"input": 1, "output": "5", "cache_read": 0}}},
                                    {"models": {FABLE: {"input": 1, "output": 5, "cache_read": 0, "long_prompt": {}}}}])
def test_a_broken_price_table_is_refused(run, work, change):
    (work / "bad.json").write_text(json.dumps(TABLE | change), encoding="utf-8")
    code, out, err = run("tokens", lines(work / "chat.jsonl", [call("a")]), "--prices", work / "bad.json")
    assert code == 2 and "price table" in err and not out


# skills


def use(tool, n, cwd=None, **given):
    return {"type": "assistant", "cwd": cwd, "message": {"id": f"m{n}", "content": [
        {"type": "text", "text": SECRET}, {"type": "tool_use", "id": f"t{n}", "name": tool, "input": given}]}}


def result(n, error):
    return {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": f"t{n}", "is_error": error, "content": SECRET}]}}


@pytest.fixture
def worker(work):
    def make(name, rows):
        folder = work / name
        for rel in ("alpha/SKILL.md", "alpha/references/page.md", "alpha/references/other.md", "alpha/scripts/go.py",
                    "beta/SKILL.md", "alpha/tests/test_go.py"):
            lines(folder / ".claude/skills" / rel, ["x"])
        if rows is not None:
            lines(spend.project_folder(work / "config", str(folder)) / f"{CHAT_A}.jsonl", rows)
        return folder
    return make


def used(run, work, *folders):
    code, out, err = run("skills", *folders, "--config-dir", work / "config", "--json")
    assert code == 0, err
    return json.loads(out)


def test_read_run_and_loaded_files_are_counted(run, work, worker):
    folder = work / "w1"
    worker("w1", [use("Read", 1, file_path=str(folder / ".claude/skills/alpha/references/page.md")),
                  use("Bash", 2, command="cd x && python .claude/skills/alpha/scripts/go.py --fast"), result(2, True),
                  use("Skill", 3, skill="beta"), use("Skill", 4, skill="else:gamma")])
    got = used(run, work, folder)
    assert got["workers"][0]["files_used"] == ["alpha/references/page.md", "alpha/scripts/go.py", "beta/SKILL.md"]
    assert got["never_used"] == ["alpha/SKILL.md", "alpha/references/other.md"]     # the skill's tests are not a feature
    assert got["workers"][0]["other_skills_loaded"] == ["else:gamma"]
    assert got["skills"]["alpha"] == {"files": 4, "files_used": 2}
    out = run("skills", folder, "--config-dir", work / "config")[1]
    assert "used by 1 of 1: beta/SKILL.md" in out and "never used: alpha/SKILL.md" in out


def test_naming_a_file_is_not_reading_it(run, work, worker):
    folder = work / "w1"
    page = str(folder / ".claude/skills/alpha/references/page.md")
    worker("w1", [use("Write", 1, file_path=str(folder / "notes.md"), content="see " + page), use("Agent", 2, prompt=page),
                  use("Read", 3, file_path=page), result(3, True),                  # refused or failed
                  use("Bash", 4, command="cat .claude/skills/alpha/references/other.md.bak myalpha/references/other.md"),
                  use("Read", 5, file_path=str(work / "elsewhere/.claude/skills/alpha/SKILL.md"))])
    assert used(run, work, folder)["workers"][0]["files_used"] == []


def test_relative_and_windows_paths_and_subagents_are_seen(run, work, worker):
    folder = worker("w1", [use("Read", 1, cwd=str(work / "w1/.claude"), file_path="skills/alpha/SKILL.md"),
                           use("PowerShell", 2, command=r"python .claude\skills\alpha\scripts\go.py")])
    lines(spend.project_folder(work / "config", str(folder)) / CHAT_A / "subagents/agent-1.jsonl",
          [use("Grep", 9, cwd=str(folder), path=".claude/skills/alpha/references/page.md", pattern="x")])
    assert used(run, work, folder)["workers"][0]["files_used"] == ["alpha/SKILL.md", "alpha/references/page.md", "alpha/scripts/go.py"]


def test_a_worker_with_no_transcript_is_named_and_not_counted_as_using_nothing(run, work, worker):
    one = worker("w1", [use("Skill", 1, skill="beta")])
    two = worker("w2", None)
    got = used(run, work, one, two)
    assert len(got["workers"]) == 1 and got["no_transcript"] == [str(two.resolve())]
    assert got["workers_given_file"]["beta/SKILL.md"] == 1
    assert run("skills", two, "--config-dir", work / "config")[0] == 2


# ledger


def receipt(n=1, cost=0.25, run="20261231T020000Z-aaaaaaaa", **more):
    row = {"packet": f"/work/{SECRET}/p{n}.md", "ok": True, "model_ids": [HAIKU], "cost_usd": cost, "cost_known": cost is not None}
    return row | ({"run_id": run} if run else {}) | more


@pytest.fixture
def book(run, work):
    def add(rows, *more, name="results.jsonl"):
        return run("add", "--ledger", work / "ledger.jsonl", "--from-results", lines(work / name, rows), *more)
    add.path = work / "ledger.jsonl"
    add.rows = lambda: [json.loads(x) for x in add.path.read_text(encoding="utf-8").splitlines()]
    add.total = lambda *more: run("total", "--ledger", add.path, *more)
    return add


def test_add_only_appends_and_takes_each_receipt_once(book):
    assert book([receipt(1), receipt(2)])[0] == 0
    before = book.path.read_bytes()
    code, out, _ = book([receipt(1), receipt(2), receipt(3, 1.5)])
    assert code == 0 and "added 1 receipt(s), US$1.500000; 2 already" in out
    assert book.path.read_bytes().startswith(before)
    assert "spent US$2.000000" in book.total()[1]
    assert set(book.rows()[0]) == {"id", "day", "cost", "model", "run_id"}      # no packet name, folder or answer


def test_two_runs_that_look_the_same_can_be_told_apart(book):
    same = [receipt(run=None), receipt(run=None)]
    assert "added 2" in book(same)[1]                                          # the same line twice in a file is two runs
    out = book(same, name="later.jsonl")[1]
    assert "added 0" in out and "--label NAME" in out
    assert "added 2" in book(same, "--label", "second", name="later.jsonl")[1]


def test_the_day_is_the_runs_own_day_in_local_time(book):
    book([receipt(1)])
    want = datetime.datetime(2026, 12, 31, 2, tzinfo=datetime.timezone.utc).astimezone().date().isoformat()
    assert book.rows()[0]["day"] == want
    book([receipt(2)], "--date", "2026-01-05")
    assert book.rows()[1]["day"] == "2026-01-05"


def test_the_limit_refuses_when_reached_or_when_the_next_run_could_pass_it(book):
    book([receipt(1, 0.1), receipt(2, 0.2)])
    assert book.total("--limit", "1")[0] == 0
    assert book.total("--limit", "0.3")[0] == 2                                # reached is refused, as one more run would pass it
    assert book.total("--limit", "1", "--next", "0.7")[0] == 0
    code, _, err = book.total("--limit", "1", "--next", "0.71")
    assert code == 2 and "could pass the limit" in err
    for bad in (["--limit", "nan"], ["--limit", "-1"], ["--next", "1"]):
        with pytest.raises(SystemExit) as stop:
            book.total(*bad)
        assert stop.value.code == 2


def test_since_counts_from_the_day_and_a_line_with_no_day_counts(book):
    lines(book.path, [{"cost": 9.0, "day": "2026-11-01"}, {"cost": 0.25, "day": "2026-11-24"}, {"cost": 0.125}])
    assert "US$9.375000" in book.total()[1]
    assert "US$0.375000" in book.total("--since", "2026-11-24")[1]


@pytest.mark.parametrize("row", [receipt(1, None), receipt(1, 0.4, cost_known=False), receipt(1, -3.0), receipt(1, "0.1")])
def test_an_unknown_cost_stops_the_total_until_it_is_settled(book, run, row):
    code, out, _ = book([row, receipt(2)], "--date", "2026-11-01")
    held = book.rows()[0]
    assert code == 0 and held["unknown"] is True and held["cost"] is None and held["id"] in out
    code, out, err = book.total("--since", "2026-12-01")                       # whatever its day
    assert code == 2 and "unknown" in err
    settle = ["settle", "--ledger", book.path, "--id", held["id"][:8], "--cost"]
    assert run(*settle, "0.7")[0] == 0
    assert "US$0.950000" in book.total("--limit", "5")[1]
    assert "US$0.000000" in book.total("--since", "2026-12-01")[1]             # the money was spent on the run's day
    assert run(*settle, "0.7")[0] == 2                                         # once only
    assert "added 0" in book([row, receipt(2)], "--date", "2026-11-01")[1]
    assert book.total()[0] == 0


@pytest.mark.parametrize("bad", ['{"cost": -3.0}', '{"cost": 0.1', '{"day": "2026-12-31"}', '{"cost": 1, "day": "soon"}',
                                 '{"settles": "nobody", "cost": 1}', '{"cost": NaN}', '[]', '{"unknown": true, "cost": null}'])
def test_a_ledger_line_that_cannot_be_read_stops_everything(book, bad):
    lines(book.path, ['{"cost": 1}', bad])
    code, _, err = book.total()
    assert code == 2 and "line 2" in err
    before = book.path.read_bytes()
    assert book([receipt(1)])[0] == 2 and book.path.read_bytes() == before


def test_a_last_line_without_its_line_end_is_not_joined_to_the_next(book):
    book.path.write_text('{"cost": 1}', encoding="utf-8")
    book([receipt(1)])
    assert "US$1.250000" in book.total()[1]


def test_one_receipt_written_twice_by_two_adds_at_once_counts_once(book):
    book([receipt(1)])
    book.path.write_text(book.path.read_text(encoding="utf-8") * 2, encoding="utf-8")
    assert "US$0.250000" in book.total()[1]


@pytest.mark.parametrize("rows", [[], ["torn {"], [{"reported_usd": 1.0, "stage": "x"}], [receipt(1), "[]"]])
def test_a_file_that_is_not_receipts_adds_nothing(book, rows):
    assert book(rows)[0] == 2
    assert not book.path.exists()


def test_the_ledger_cannot_be_its_own_results_and_must_exist_for_a_total(book, run, work):
    results = lines(work / "results.jsonl", [receipt(1)])
    before = results.read_bytes()
    assert run("add", "--ledger", results, "--from-results", results)[0] == 2
    assert results.read_bytes() == before
    assert book.total("--limit", "5")[0] == 2


def test_help_and_no_command(capsys):
    for argv, code in ((["--help"], 0), ([], 2)):
        with pytest.raises(SystemExit) as stop:
            spend.main(argv)
        assert stop.value.code == code


# odd and hostile input


DEEP = "[" * 200_000 + "]" * 200_000


def test_one_hostile_transcript_line_does_not_stop_the_count(run, work):
    got = tokens(run, work, ['{"usage": ' + DEEP + "}", call("a", inp=10 ** 400), call("b", inp=M)])
    assert got["models"][FABLE]["input_tokens"] == M and got["priced_low_usd"] == pytest.approx(8)


def test_a_folder_named_as_a_transcript_is_refused(run, monkeypatch, work):
    monkeypatch.chdir(work)
    for name in (".", "/"):
        code, _, err = run("tokens", name)
        assert code == 2 and "cannot read a transcript" in err


@pytest.mark.parametrize("text", [DEEP, json.dumps(TABLE | {"cache_write_5m_times_input": 10 ** 400}), json.dumps(TABLE | {"as_of": "20260102"})],
                         ids=["deep", "huge", "undated"])
def test_a_hostile_price_table_is_refused(run, work, text):
    (work / "bad.json").write_text(text, encoding="utf-8")
    code, _, err = run("tokens", lines(work / "chat.jsonl", [call("a")]), "--prices", work / "bad.json")
    assert code == 2 and "price table" in err


def test_two_folders_stored_under_one_name_are_kept_apart(run, work, worker):
    page = ".claude/skills/alpha/SKILL.md"
    one = worker("job-1", [call("a", inp=1) | {"cwd": str(work / "job-1")}, use("Read", 1, cwd=str(work / "job-1"), file_path="none.md")])
    two = worker("job_1", None)
    store = spend.project_folder(work / "config", str(two))
    assert store == spend.project_folder(work / "config", str(one))
    lines(store / f"{CHAT_B}.jsonl", [call("b", inp=20) | {"cwd": str(two)}, use("Read", 2, cwd=str(two), file_path=page)])
    common = ("--config-dir", work / "config", "--prices", work / "prices.json")
    got = json.loads(run("tokens", "--project", one, "--json", *common)[1])
    assert got["models"][FABLE]["input_tokens"] == 1 and got["other_folder_transcripts_left_out"] == 1
    assert "1 transcript(s) of another folder" in run("tokens", "--project", one, *common)[1]
    got = json.loads(run("tokens", "--project", one, two, "--json", *common)[1])
    assert got["models"][FABLE]["input_tokens"] == 21 and got["other_folder_transcripts_left_out"] == 0
    assert [w["files_used"] for w in used(run, work, one, two)["workers"]] == [[], ["alpha/SKILL.md"]]


def test_a_folder_given_twice_is_one_worker(run, work, worker):
    folder = worker("w1", [use("Skill", 1, skill="beta")])
    got = used(run, work, folder, f"{folder}{os.sep}")
    assert len(got["workers"]) == 1 and got["workers_given_file"]["beta/SKILL.md"] == 1


@pytest.mark.parametrize("path", ["a\0b", "a\ud800b", "x" * 9000], ids=["null", "surrogate", "long"])
def test_a_path_no_system_can_hold_is_passed_over(run, work, worker, path):
    folder = worker("w1", [use("Read", 1, file_path=path), use("Skill", 2, skill="beta")])
    assert used(run, work, folder)["workers"][0]["files_used"] == ["beta/SKILL.md"]


def test_a_skill_that_is_a_link_to_a_folder_is_listed(run, work, worker):
    folder = work / "w1"
    worker("w1", [use("Read", 1, file_path=str(folder / ".claude/skills/linked/SKILL.md"))])
    lines(work / "shared/SKILL.md", ["x"])
    lines(work / "not-a-skill/private.md", ["x"])
    try:
        (folder / ".claude/skills/linked").symlink_to(work / "shared", target_is_directory=True)
        (folder / ".claude/skills/other").symlink_to(work / "not-a-skill", target_is_directory=True)
    except OSError:
        pytest.skip("this system does not let a test make a link")
    got = used(run, work, folder)
    assert got["workers"][0]["files_used"] == ["linked/SKILL.md"] and not any(f.startswith("other/") for f in got["workers_given_file"])


def test_a_label_added_later_does_not_charge_the_same_run_twice(book):
    book([receipt(1)])
    assert "added 0" in book([receipt(1)], "--label", "again")[1]
    assert "US$0.250000" in book.total()[1]


def test_a_cost_too_big_to_be_real_is_unknown(book):
    assert book([receipt(1, 10 ** 400)])[0] == 0
    assert book.rows()[0]["unknown"] is True and book.total()[0] == 2


def test_a_receipt_nested_too_deeply_adds_nothing(book):
    assert book([receipt(1), '{"cost_usd": 1, "x": ' + DEEP + "}"])[0] == 2
    assert not book.path.exists()


@pytest.mark.parametrize("bad", ['{"id": [1], "cost": 1}', '{"cost": 1' + "0" * 400 + "}", DEEP,
                                 '{"id": "b", "unknown": true, "settles": "a"}'],
                         ids=["id", "huge", "deep", "both"])
def test_a_hostile_ledger_line_stops_everything(book, bad):
    lines(book.path, ['{"id": "a", "unknown": true}', bad])
    for code, _, err in (book.total(), book([receipt(1)])):
        assert code == 2 and "line 2 is not a ledger line" in err


def test_an_empty_id_settles_nothing(book, run):
    book([receipt(1, None)])
    before = book.path.read_bytes()
    assert run("settle", "--ledger", book.path, "--id", "", "--cost", "0")[0] == 2
    assert book.path.read_bytes() == before


def test_the_start_of_an_id_must_fit_one_unknown_cost(book, run):
    lines(book.path, ['{"id": "ab1", "unknown": true}', '{"id": "ab2", "unknown": true}'])
    before = book.path.read_bytes()
    assert run("settle", "--ledger", book.path, "--id", "ab", "--cost", "1")[0] == 2 and book.path.read_bytes() == before
    assert run("settle", "--ledger", book.path, "--id", "ab2", "--cost", "1")[0] == 0


def test_a_price_table_with_a_byte_order_mark_and_an_odd_cache_breakdown_are_read(run, work):
    (work / "bom.json").write_text(json.dumps(TABLE), encoding="utf-8-sig")
    path = lines(work / "chat.jsonl", [call("a", inp=M, cache_creation=["odd"])])
    code, out, _ = run("tokens", path, "--prices", work / "bom.json")
    assert code == 0 and "US$8.00" in out
