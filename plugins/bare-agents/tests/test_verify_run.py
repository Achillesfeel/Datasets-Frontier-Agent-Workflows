"""Tests for verify_run.py: the model and effort each worker asked for against what served it. Offline.

Every record here is made up in a temporary folder.
"""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import verify_run

PHASES = [("Discover", "claude-sonnet-5-5", "medium"), ("Review", "claude-sonnet-5-5", "medium"),
          ("Build", "claude-sonnet-5-5", "high"), ("Test", "claude-sonnet-5-5", "high"),
          ("Final review", "claude-opus-5-5", "medium")]
RULES = [x for r in ("Discover=sonnet:medium", "Review=sonnet:medium", "Build=sonnet:high", "Test=sonnet:high",
                     "Final review=opus:medium") for x in ("--require", r)]
HEADER = "| id | command | exit | output | sha256 | result |\n|---|---|---|---|---|---|\n"
SECRET_TEXT = "words from the worker"


@pytest.fixture
def run(capsys):
    def call(*argv):
        try:
            code = verify_run.main([str(a) for a in argv])
        except SystemExit as e:
            code = e.code
        got = capsys.readouterr()
        assert SECRET_TEXT not in got.out + got.err
        return code, got.out + got.err
    return call


def add(path, text, mode="w"):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, mode, encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def worker(folder, name, phase="Build", asked="sonnet", served=("claude-sonnet-5-5",), effort="high", **meta):
    """One worker's two files. asked, served or effort None leaves that record out."""
    record = {"workflowPhase": phase, "description": f"{phase}:{name}", **meta}
    if asked is not None:
        record["model"] = asked
    add(folder / f"agent-{name}.meta.json", json.dumps(record))
    lines = [{"type": "user", "message": {"content": SECRET_TEXT}}]
    for model in served or ():
        lines.append({"type": "assistant", "message": {"model": model, "content": SECRET_TEXT}})
        if effort is not None:
            lines[-1].update(effort=effort, perTurnEffort=effort)
    if served is not None:
        add(folder / f"agent-{name}.jsonl", "".join(json.dumps(x) + "\n" for x in lines) + "not json\n[1]\n")
    return folder


@pytest.fixture
def transcripts(tmp_path):
    def make(phases=PHASES, name="run"):
        folder = tmp_path / name
        folder.mkdir()
        for i, (phase, model, effort) in enumerate(phases):
            worker(folder, f"{i:03d}", phase, model.split("-")[1], (model,), effort)
        return folder
    return make


def journal(folder, *rows):
    add(folder / "journal.jsonl", "".join(json.dumps(r) + "\n" for r in ({"type": "launched"}, *rows)))


def started(agent, key):
    return {"type": "started", "agentId": agent, "key": key, "label": "a label", "phase": "Build"}


# --- the models, with the plan given as rules ---

def test_all_match(run, transcripts):
    code, out = run(transcripts(), *RULES)
    assert code == 0, out
    assert "RECEIPTS ALL MATCH" in out


def test_effort_mismatch_fails(run, transcripts):
    bad = list(PHASES)
    bad[2] = ("Build", "claude-sonnet-5-5", "medium")
    code, out = run(transcripts(bad), *RULES)
    assert code == 1 and "MISMATCH" in out and "RECEIPTS NOT ALL MATCH" in out


def test_a_model_other_than_the_rule_fails(run, transcripts):
    bad = list(PHASES)
    bad[4] = ("Final review", "claude-sonnet-5-5", "medium")
    code, out = run(transcripts(bad), *RULES)
    assert code == 1 and "MISMATCH" in out


def test_a_ruled_phase_with_no_worker_fails(run, transcripts):
    code, out = run(transcripts(PHASES[:4]), *RULES)
    assert code == 1 and "PHASES WITH NO WORKER ON RECORD" in out and "Final review" in out


def test_a_phase_without_a_rule_fails_once_rules_are_given(run, transcripts):
    code, out = run(transcripts(), *RULES[:8])
    assert code == 1 and "NO RULE FOR THIS PHASE" in out


def test_the_star_rule_covers_every_other_phase(run, transcripts):
    folder = transcripts()
    assert run(folder, "--require", "*=sonnet", "--require", "Final review=opus:medium")[0] == 0
    assert run(folder, "--require", "*=sonnet")[0] == 1


def test_a_rule_can_name_only_an_effort(run, tmp_path):
    folder = worker(tmp_path / "r", "a", effort="low")
    assert run(folder, "--require", "Build=:low")[0] == 0
    assert run(folder, "--require", "Build=:high")[0] == 1


@pytest.mark.parametrize("rule", ["Build", "Build=", "=sonnet", "Build=sonnet:fast", "Build=:", "Build=sonnet:"])
def test_a_rule_that_cannot_be_read_is_bad_usage(run, transcripts, rule):
    assert run(transcripts(), "--require", rule)[0] == 2


def test_a_provider_version_in_a_rule_is_not_an_effort():
    name = "us.anthropic.claude-sonnet-5-5-20260101-v1:0"
    assert verify_run.rule(f"Build={name}") == ("Build", name, "")
    assert verify_run.rule(f"Build={name}:high") == ("Build", name, "high")


def test_the_same_phase_twice_is_bad_usage(run, transcripts):
    assert run(transcripts(), "--require", "Build=sonnet", "--require", "Build=opus")[0] == 2


# --- the models, against what each worker asked for ---

def test_without_rules_each_worker_is_held_to_its_own_ask(run, transcripts):
    code, out = run(transcripts())
    assert code == 0 and "RECEIPTS ALL MATCH" in out
    assert "effort asked is on record for 0 of 5" in out


def test_a_model_substitute_fails_without_rules(run, tmp_path):
    code, out = run(worker(tmp_path / "r", "a", asked="claude-opus-5-5"))
    assert code == 1 and "MISMATCH" in out


def test_one_substituted_request_among_good_ones_fails(run, tmp_path):
    folder = worker(tmp_path / "r", "a", served=("claude-sonnet-5-5", "claude-sonnet-5-5", "claude-haiku-4-5"))
    code, out = run(folder)
    assert code == 1 and "claude-haiku-4-5 x1" in out


def test_one_request_at_another_effort_fails(run, tmp_path):
    folder = worker(tmp_path / "r", "a")
    add(folder / "agent-a.jsonl", json.dumps({"type": "assistant", "effort": "low",
                                              "message": {"model": "claude-sonnet-5-5"}}) + "\n", "a")
    code, out = run(folder, "--require", "Build=sonnet:high")
    assert code == 1 and "effort=high x1, low x1" in out


def test_an_effort_in_the_meta_file_is_checked(run, tmp_path):
    folder = worker(tmp_path / "r", "a", effort="high")
    meta = folder / "agent-a.meta.json"
    record = json.loads(meta.read_text(encoding="utf-8"))
    for asked, want in (("high", 0), ("low", 1)):
        meta.write_text(json.dumps({**record, "effort": asked}), encoding="utf-8")
        code, out = run(folder)
        assert code == want, out
        assert "not checked" not in out   # the effort was checked, so no line may say it was only shown


def test_a_served_effort_that_is_not_recorded_fails_only_when_one_was_asked(run, tmp_path):
    folder = worker(tmp_path / "r", "a", effort=None)
    assert run(folder)[0] == 0
    code, out = run(folder, "--require", "Build=sonnet:high")
    assert code == 1 and "RECEIPT MISSING" in out


@pytest.mark.parametrize("asked, served, same", [
    ("sonnet", "claude-sonnet-5-5", True),
    ("Sonnet", "us.anthropic.claude-sonnet-5-5-20260101-v1:0", True),
    ("sonnet[1m]", "claude-sonnet-5-5", True),
    ("claude-sonnet-5-5", "claude-sonnet-5-5-20260101", True),
    ("claude-sonnet-5-5[1m]", "claude-sonnet-5-5", True),
    ("sonnet", "claude-opus-5-5", False),
    ("claude-opus-5", "claude-opus-5-5", False),   # the asked name is the start of another model's name
    ("claude-opus-5-5", "claude-opus-5", False),
    ("", "claude-opus-5", False),
])
def test_model_names_are_compared_whole(asked, served, same):
    assert verify_run.same_model(asked, served) is same


def test_the_cli_own_message_is_not_a_served_model(run, tmp_path):
    folder = worker(tmp_path / "r", "a", served=("claude-sonnet-5-5", "<synthetic>"))
    code, out = run(folder)
    assert code == 0 and "1 CLI message" in out
    code, out = run(worker(tmp_path / "only", "a", served=("<synthetic>",)))
    assert code == 1 and "RECEIPT MISSING" in out


def test_a_model_nobody_named_is_marked_inherited(run, tmp_path):
    code, out = run(worker(tmp_path / "r", "a", asked="claude-sonnet-5-5", modelNotNamed=True))
    assert code == 0 and "inherited" in out


def test_no_ask_on_record_fails_unless_a_rule_says_what_to_expect(run, tmp_path):
    folder = worker(tmp_path / "r", "a", asked=None)
    code, out = run(folder)
    assert code == 1 and "NO MODEL ASKED ON RECORD" in out
    assert run(folder, "--require", "Build=sonnet:high")[0] == 0


# --- missing records ---

def test_no_receipts(run, tmp_path):
    code, out = run(tmp_path)
    assert code == 1 and "NO RECEIPTS" in out


def test_a_worker_with_no_transcript_fails(run, tmp_path):
    code, out = run(worker(tmp_path / "r", "a", served=None))
    assert code == 1 and "RECEIPT MISSING" in out


def test_a_transcript_with_no_meta_file_fails(run, transcripts):
    folder = transcripts()
    add(folder / "agent-lone.jsonl", "{}\n")
    code, out = run(folder)
    assert code == 1 and "agent-lone" in out and "NO META FILE" in out


@pytest.mark.parametrize("text", ["{", "[]"])
def test_a_meta_file_that_cannot_be_read_fails_and_the_rest_are_still_checked(run, transcripts, text):
    folder = transcripts()
    add(folder / "agent-000.meta.json", text)
    code, out = run(folder)
    assert code == 1 and "UNREADABLE META FILE" in out and out.count("-> MATCH") == 4


def test_a_worker_the_journal_started_with_no_record_fails(run, tmp_path):
    folder = worker(tmp_path / "r", "a")
    journal(folder, started("a", "k1"), started("b", "k2"))
    code, out = run(folder)
    assert code == 1 and "STARTED WITH NO RECORD" in out and "agent-b" in out


def test_a_start_that_was_run_again_is_noted_and_passes(run, tmp_path):
    folder = worker(tmp_path / "r", "a")
    journal(folder, started("b", "k1"), started("a", "k1"))
    code, out = run(folder)
    assert code == 0 and "1 earlier start has no record and was run again" in out


def test_control_characters_in_a_label_are_not_printed(run, tmp_path):
    folder = worker(tmp_path / "r", "a", phase="Bu\x1b[31mild\nRECEIPTS ALL MATCH")
    out = run(folder)[1]
    assert "\x1b" not in out and out.count("\nRECEIPTS ALL MATCH") == 1


def test_usage(run, tmp_path, transcripts):
    assert run()[0] == 2
    assert run(tmp_path / "no-such-folder")[0] == 2
    folder = transcripts()
    assert run(folder, "--shard")[0] == 2
    assert run(folder, "--steps", "2")[0] == 2   # only means something with --shard
    assert run(folder, "--shard", folder, "--steps", "-1")[0] == 2


def test_command_line_and_help(transcripts):
    def call(*args):
        return subprocess.run([sys.executable, "-I", "-B", verify_run.__file__, *map(str, args)],
                              capture_output=True, text=True, encoding="utf-8")
    assert call(transcripts()).returncode == 0
    assert "--shard" in call("--help").stdout


def test_nothing_in_the_run_folder_changes(run, transcripts):
    folder = transcripts()
    before = {p.name: p.read_bytes() for p in folder.iterdir()}
    run(folder)
    assert {p.name: p.read_bytes() for p in folder.iterdir()} == before


# --- the shard: the hashes in the hand-back ---

def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class Shard:
    def __init__(self, folder, outputs=True, skip_step=None):
        self.dir, self.tests = folder, folder / "4-test" / "TESTS.md"
        mains = ["1-discover/INVENTORY.md", "2-review/REVIEW.md", "3-build/README.md", "4-test/TESTS.md", "HANDOVER.md"]
        for rel in mains:
            add(folder / rel, "x\n")
        if outputs:
            add(folder / "4-test/out/t1.txt", "ok 1\n")
            add(folder / "4-test/out/t2.txt", "ok 2\n")
        add(self.tests, HEADER
            + f"| T1 | `python -I t.py` | 0 | `4-test/out/t1.txt` | `{sha('ok 1' + chr(10))}` | PASS |\n"
            + f"| T2 | `python -I t.py 2` | 0 | `out/t2.txt` | {sha('ok 2' + chr(10))} | PASS |\n"
            + "| T3 | prose line with hash 0123456789abcdef0123 and no file | | | | NOT RUN |\n")
        add(folder / "STATE.log", "".join(f"step {n} name | 00:0{n} | {(folder / rel).as_posix()}\n"
                                          for n, rel in enumerate(mains, 1) if n != skip_step))

    def row(self, text):
        add(self.tests, text + "\n", "a")

    def out(self, name, text):
        add(self.dir / "4-test" / name, text)


@pytest.fixture
def check(run, transcripts):
    folder = transcripts(name="transcripts")

    def call(shard, *args):
        return run(folder, "--shard", shard.dir, "--tests", "4-test/TESTS.md", *args)
    return call


@pytest.fixture
def shard(tmp_path):
    return Shard(tmp_path / "with space" / "shard")


def test_complete_shard_matches(check, shard):
    code, out = check(shard, "--steps", "5")
    assert code == 0, out
    assert "TEST RECEIPTS: 2 match, 0 mismatch, 0 missing, 0 short hash, 1 line" in out
    assert "SHARD ALL MATCH" in out


def test_tests_md_at_the_top_of_the_folder_is_the_default(run, transcripts, tmp_path):
    folder = transcripts()
    add(tmp_path / "s/out/a.txt", "a\n")
    add(tmp_path / "s/TESTS.md", HEADER + f"| T1 | `x` | 0 | `out/a.txt` | {sha('a' + chr(10))} | PASS |\n")
    assert run(folder, "--shard", tmp_path / "s")[0] == 0
    add(tmp_path / "s/out/a.txt", "b\n")
    code, out = run(folder, "--shard", tmp_path / "s")
    assert code == 1 and "MISMATCH" in out


def test_the_state_log_is_read_only_when_steps_are_given(check, tmp_path):
    s = Shard(tmp_path / "s", skip_step=4)
    assert check(s)[0] == 0
    code, out = check(s, "--steps", "5")
    assert code == 1 and "STEP 4: no line in STATE.log" in out


def test_no_state_log_fails_when_steps_are_given(run, transcripts, tmp_path):
    add(tmp_path / "s/TESTS.md", HEADER)
    code, out = run(transcripts(), "--shard", tmp_path / "s", "--steps", "1")
    assert code == 1 and "STATE.log MISSING" in out


def test_tampered_output_fails(check, shard):
    shard.out("out/t1.txt", "changed\n")
    code, out = check(shard)
    assert code == 1 and "MISMATCH" in out and "SHARD NOT ALL MATCH" in out


def test_missing_shard_folder(run, transcripts, tmp_path):
    code, out = run(transcripts(), "--shard", tmp_path / "none")
    assert code == 1 and "SHARD FOLDER MISSING" in out


def test_missing_tests_md_fails(run, transcripts, tmp_path):
    (tmp_path / "s").mkdir()
    code, out = run(transcripts(), "--shard", tmp_path / "s")
    assert code == 1 and "TESTS.md MISSING" in out


def two_files(shard, write_output=True):
    """A row naming a script and its output, each with its own hash. A hex folder name sits in a path too."""
    shard.out("tests/t9.py", "print('t9')\n")
    if write_output:
        shard.out("abcdef012345/t9.txt", "t9\n")
    shard.row(f"| T9 | `tests/t9.py` | `{sha('print(' + repr('t9') + ')' + chr(10))}` | 0 | "
              f"`4-test/abcdef012345/t9.txt` | `{sha('t9' + chr(10))}` | PASS |")


def test_two_files_one_line_both_good(check, shard):
    two_files(shard)
    code, out = check(shard)
    assert code == 0 and "TEST RECEIPTS: 3 match" in out


def test_one_good_file_does_not_cover_for_a_changed_one_on_its_line(check, shard):
    two_files(shard)
    shard.out("abcdef012345/t9.txt", "changed\n")
    code, out = check(shard)
    assert code == 1 and "MISMATCH  file(s) 4-test" in out and "t9.txt" in out


def test_one_of_two_outputs_missing_fails(check, shard):
    two_files(shard, write_output=False)
    code, out = check(shard)
    assert code == 1 and "MISSING" in out


def test_other_state_log_format_is_named_in_the_error(check, shard):
    add(shard.dir / "STATE.log", "Step 1 (done) - 1-discover/INVENTORY.md\n")
    code, out = check(shard, "--steps", "1")
    assert code == 1 and "expected: step 1 <name> | <time> | <path of main file>" in out


def test_missing_hashed_output_fails(check, tmp_path):
    code, out = check(Shard(tmp_path / "s", outputs=False))
    assert code == 1 and "MISSING" in out and "SHARD NOT ALL MATCH" in out


@pytest.mark.parametrize("length", [10, 12, 63])
def test_a_shortened_hash_fails_even_when_it_is_right(check, shard, length):
    shard.row(f"| T4 | `python t.py` | 0 | `out/t1.txt` | {sha('ok 1' + chr(10))[:length]} | PASS |")
    code, out = check(shard)
    assert code == 1 and "SHORT HASH" in out and "1 short hash" in out


def test_bare_path_after_words_is_checked(check, shard):
    shard.row(f"| T4 | run | 0 | see out/t3.txt | {sha('ok 3' + chr(10))} | PASS |")
    shard.out("out/t3.txt", "ok 3\n")
    assert check(shard)[0] == 0
    shard.out("out/t3.txt", "changed\n")
    code, out = check(shard)
    assert code == 1 and "MISMATCH" in out


def test_prose_line_with_hash_is_not_checkable(check, shard):
    code, out = check(shard)
    assert code == 0 and "1 line with a hash but no file named" in out


@pytest.mark.parametrize("tick", ["`", ""])
def test_an_absolute_path_with_a_space_is_read_whole(check, shard, tick):
    shard.out("out/t5.txt", "ok 5\n")
    path = (shard.dir / "4-test/out/t5.txt").as_posix()
    assert " " in path
    shard.row(f"| T5 | `python -I t.py 5` | 0 | {tick}{path}{tick} | {sha('ok 5' + chr(10))} | PASS |")
    code, out = check(shard)
    assert code == 0 and "TEST RECEIPTS: 3 match" in out
    shard.out("out/t5.txt", "changed\n")
    code, out = check(shard)
    assert code == 1 and "MISMATCH" in out


def test_short_hash_beside_full_hash_on_one_line_fails(check, shard):
    shard.row(f"| T6 | `python t.py` | 0 | `out/t1.txt` `{sha('ok 1' + chr(10))}`; "
              f"`out/t2.txt` `{sha('ok 2' + chr(10))[:10]}` | | PASS |")
    code, out = check(shard)
    assert code == 1 and "SHORT HASH" in out


def test_all_digit_short_hash_in_hash_column_fails(check, shard):
    shard.row("| T7 | `python t.py` | 0 | `out/t1.txt` | `1234567` | PASS |")
    code, out = check(shard)
    assert code == 1 and "SHORT HASH 1234567" in out


def test_commit_id_in_prose_is_not_a_short_hash(check, shard):
    shard.row("\nNot known whether `origin/main` (1a2b3c4d) is behind 5e6f7a8b; `notes.json` revision abc1234.\n"
              "| No. | Label | Evidence |\n|---|---|---|\n| 7 | CHANGED | HEAD 0123abc and `abc1234` are confirmed |")
    code, out = check(shard)
    assert code == 0 and "0 short hash" in out


def test_result_row_with_no_hash_fails(check, shard):
    shard.row("| T8 | `python t.py` | 0 | `out/t1.txt` | (not recorded) | PASS |")
    shard.row("| T9 | `python t.py` | 0 | `out/never-written.txt` | | FAIL |")
    shard.row("| T10 | `python t.py` | 0 | `out/t1.txt` | | Passed |")
    code, out = check(shard)
    assert code == 1 and "3 PASS or FAIL rows with no hash" in out


def test_tests_md_with_no_test_table_fails(check, shard):
    add(shard.tests, "| T4 | `out/t1.txt` | PASS |\n")
    code, out = check(shard)
    assert code == 1 and "NO TEST TABLE" in out


def test_state_log_main_file_outside_the_shard_fails(check, shard, tmp_path):
    add(tmp_path / "with space/shard-other/x.md", "x\n")   # a neighbour whose name starts the same
    add(shard.dir / "STATE.log", f"step 1 a | now | {(tmp_path / 'with space/shard-other/x.md').as_posix()}\n")
    code, out = check(shard, "--steps", "1")
    assert code == 1 and "OUTSIDE THE SHARD" in out


def test_relative_spaced_path_in_backticks_missing_fails(check, shard):
    shard.row(f"| T10 | `python t.py` | 0 | `out/my out.txt` | `{'ab' * 32}` | PASS |")
    code, out = check(shard)
    assert code == 1 and "MISSING  out/my out.txt" in out


def test_result_row_with_hash_and_no_output_file_fails(check, shard):
    shard.row(f"| T11 | `python t.py` | 0 | (see log) | {'ab' * 32} | PASS |")
    code, out = check(shard)
    assert code == 1 and "NO OUTPUT FILE" in out


def test_result_table_without_hash_column_fails(check, shard):
    shard.row("\n| id | command | result |\n|---|---|---|\n| T2 | `python u.py` | PASS |")
    code, out = check(shard)
    assert code == 1 and "NO HASH" in out


def test_output_outside_the_shard_fails_and_is_not_read(check, shard, tmp_path, monkeypatch):
    other = tmp_path / "outside.txt"
    add(other, "elsewhere\n")
    shard.row(f"| T14 | `python t.py` | 0 | `{other.as_posix()}` | {sha('elsewhere' + chr(10))} | PASS |")
    real, read = verify_run.sha256_of, []
    monkeypatch.setattr(verify_run, "sha256_of", lambda p: read.append(p) or real(p))
    code, out = check(shard)
    assert code == 1 and "OUTSIDE THE SHARD" in out
    assert not any("outside.txt" in str(p) for p in read)


def test_summary_table_with_verdicts_is_not_a_test_table(check, shard):
    shard.row("\n| Req | Verdict | Tests behind it |\n|---|---|---|\n| R1 | PASS | T1, T2 |\n"
              "\n| Req | Result for the build | Where it breaks |\n|---|---|---|\n| R2 | FAIL | T3 |")
    assert check(shard)[0] == 0


def test_an_upper_case_hash_matches(check, shard):
    shard.row(f"| T15 | `python t.py` | 0 | `out/t1.txt` | {sha('ok 1' + chr(10)).upper()} | PASS |")
    assert check(shard)[0] == 0


def test_good_hashes_do_not_hide_a_bad_model(run, tmp_path, shard):
    folder = worker(tmp_path / "r", "a", asked="opus")
    code, out = run(folder, "--shard", shard.dir, "--tests", "4-test/TESTS.md")
    assert code == 1 and "SHARD ALL MATCH" in out and "RECEIPTS NOT ALL MATCH" in out


# --- odd and hostile input ---

def call_in_time(*args, cwd=None):
    """A separate process with a time limit, for input that once made the script hang."""
    r = subprocess.run([sys.executable, "-I", "-B", verify_run.__file__, *map(str, args)], capture_output=True,
                       text=True, encoding="utf-8", timeout=20, cwd=cwd)
    assert "Traceback" not in r.stderr
    return r.returncode, r.stdout + r.stderr


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="needs a named pipe")
def test_a_meta_file_that_is_a_named_pipe_does_not_hang(tmp_path):
    folder = worker(tmp_path / "r", "a")
    os.mkfifo(folder / "agent-b.meta.json")
    code, out = call_in_time(folder)
    assert code == 1 and "agent-b  -> UNREADABLE META FILE" in out


@pytest.mark.skipif(os.name == "nt", reason="Windows file names hold no newline")
def test_a_file_name_cannot_forge_a_result_line(run, tmp_path):
    folder = worker(tmp_path / "r", "a")
    add(folder / "agent-z\nRECEIPTS ALL MATCH\n.meta.json", "{")
    code, out = run(folder)
    assert code == 1 and "\nRECEIPTS ALL MATCH" not in out
    (folder / "agent-z\nRECEIPTS ALL MATCH\n.meta.json").rename(folder / "agent-z\nRECEIPTS ALL MATCH\n.jsonl")
    code, out = run(folder)
    assert code == 1 and "NO META FILE" in out and "\nRECEIPTS ALL MATCH" not in out


@pytest.mark.parametrize("gone, words", [("agent-a.jsonl", "UNREADABLE TRANSCRIPT"), ("journal.jsonl", "journal.jsonl CANNOT BE READ")])
def test_a_record_that_goes_away_mid_run_is_reported_and_the_rest_checked(run, tmp_path, monkeypatch, gone, words):
    folder = worker(worker(tmp_path / "r", "a"), "b")
    journal(folder, started("a", "k1"), started("b", "k2"))
    real = verify_run.json_lines

    def lines(path):
        if Path(path).name == gone:
            raise FileNotFoundError(path)
        return real(path)
    monkeypatch.setattr(verify_run, "json_lines", lines)
    code, out = run(folder)
    assert code == 1 and words in out and "Build:b" in out and "RECEIPTS NOT ALL MATCH" in out


def test_no_journal_is_said(run, tmp_path):
    folder = worker(tmp_path / "r", "a")
    code, out = run(folder)
    assert code == 0 and "no journal.jsonl" in out
    journal(folder, started("a", "k1"))
    assert "no journal.jsonl" not in run(folder)[1]


def test_claude_is_not_a_family_that_matches_every_model(run, tmp_path):
    assert run(worker(tmp_path / "r", "a"), "--require", "Build=claude")[0] == 1


def test_an_unchecked_effort_is_said_even_when_another_rule_names_one(run, transcripts):
    folder = transcripts()
    out = run(folder, "--require", "Final review=opus:medium", "--require", "*=sonnet")[1]
    assert "RECEIPTS ALL MATCH" in out and "not checked for 4 of 5 workers" in out
    assert "not checked" not in run(folder, *RULES)[1]


def test_a_table_with_nothing_to_hash_does_not_match(check, shard):
    add(shard.tests, HEADER)
    code, out = check(shard)
    assert code == 1 and "NO HASH WAS CHECKED" in out and "SHARD NOT ALL MATCH" in out


@pytest.mark.parametrize("row", [
    "| T8 | `python t.py` | 0 | `out/t1.txt` | | PASS",             # no closing pipe
    "| T8 | `python t.py` | 0 | `out/t1.txt` | | \u2705 PASS |",
    "| T8 | it`s | 0 | out/t1.txt | | PASS |",                       # a backtick with no partner
])
def test_a_result_row_with_no_hash_fails_however_it_is_written(check, shard, row):
    shard.row(row)
    code, out = check(shard)
    assert code == 1 and "1 PASS or FAIL rows with no hash" in out


def test_an_escaped_pipe_does_not_move_the_columns(check, shard):
    shard.row("| T8 | a \\| b | 0 | `out/t1.txt` | see 1234567 | NOT RUN |")
    code, out = check(shard)
    assert code == 1 and "SHORT HASH 1234567" in out


def test_a_very_long_line_of_dashes_does_not_hang(transcripts, shard):
    shard.row("-" * 20000 + "x")
    assert call_in_time(transcripts(), "--shard", shard.dir, "--tests", "4-test/TESTS.md")[0] == 0


def test_an_empty_shard_name_is_not_the_current_folder(transcripts, shard):
    add(shard.dir / "TESTS.md", shard.tests.read_text(encoding="utf-8"))
    code, out = call_in_time(transcripts(), "--shard", "", cwd=shard.dir)
    assert code == 1 and "SHARD FOLDER MISSING" in out


def test_a_link_out_of_the_shard_is_not_read(check, shard, tmp_path):
    add(tmp_path / "outside.txt", "elsewhere\n")
    try:
        (shard.dir / "4-test/out/link.txt").symlink_to(tmp_path / "outside.txt")
    except OSError:
        pytest.skip("no right to make a link here")
    shard.row(f"| T14 | `x` | 0 | `out/link.txt` | {sha('elsewhere' + chr(10))} | PASS |")
    code, out = check(shard)
    assert code == 1 and "OUTSIDE THE SHARD" in out


def test_a_test_record_that_cannot_be_opened_is_reported(check, shard, monkeypatch):
    def refuse(path, *args, **kwargs):
        raise PermissionError("made-up refusal")
    monkeypatch.setattr(verify_run, "read_lines", refuse, raising=False)
    code, out = check(shard, "--steps", "1")
    assert code == 1 and "STATE.log CANNOT BE READ" in out and "TESTS.md CANNOT BE READ" in out


def test_one_request_with_no_effort_on_record_fails_when_one_was_asked(run, tmp_path):
    folder = worker(tmp_path / "r", "a")
    add(folder / "agent-a.jsonl", json.dumps({"type": "assistant", "message": {"model": "claude-sonnet-5-5"}}) + "\n", "a")
    assert run(folder)[0] == 0
    code, out = run(folder, "--require", "Build=sonnet:high")
    assert code == 1 and "RECEIPT MISSING" in out


def test_a_test_record_saved_with_a_byte_order_mark_is_read(run, transcripts, tmp_path):
    add(tmp_path / "s/out/a.txt", "a\n")
    add(tmp_path / "s/TESTS.md", "\ufeff" + HEADER + f"| T1 | `x` | 0 | `out/a.txt` | {sha('a' + chr(10))} | PASS |\n")
    code, out = run(transcripts(), "--shard", tmp_path / "s")
    assert code == 0, out
