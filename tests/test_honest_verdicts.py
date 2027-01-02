"""Silence, doubt, a split vote or an old answer is never a pass. Every reply here is a stand-in, so it costs nothing."""
import argparse
import asyncio
import json
from types import SimpleNamespace

import pytest

from test_it_works import shop  # noqa: F401
from test_worker_failures import load

PASS, BACK = "BEST: 1\nPASS", "BEST: 1\nBACK\nthe total is wrong"
LONG = "I read all of it with care, line by line, and there is a great deal that could be said about work of this kind. " * 40


@pytest.mark.parametrize("said, is_", [
    ("PASS", "PASS"), ("**PASS**", "PASS"), ("  PASS.\r\nIt does what was asked.", "PASS"), ("It adds up.\n\nPASS", "PASS"), ("PASS\nPASS", "PASS"),
    ("PASS\nI cannot see anything missing.", "PASS"), ("PASS\nPeople can't tell the two apart, as asked.", "PASS"), ("BACK\nI cannot verify the sum, so prove it", "BACK"),
    ("BACK\nPASS the limit through to the sum", "BACK"),
    ("", ""), (None, ""), ("   \n\n", ""), (LONG, ""), ("It would pass.", ""), ("PASS or BACK", ""), ("PASS, BACK or CANNOT TELL", ""), ("PASS if the sum is right", ""), ("NOT PASS", ""),
    ("PASS: as far as I can see", ""), ("The total could not be verified.", ""), ("I have not verified the numbers.", ""),
    ("PASS\nBACK\nthe sum is wrong", ""), ("CANNOT TELL\nThe total could not be verified.", ""), ("PASS\nCANNOT TELL", ""), ("**CAN\u2019T TELL**\nPASS", ""),
])
def test_a_verdict_is_one_clear_word(monkeypatch, said, is_):
    assert load("crew", monkeypatch).verdict(said, "PASS", "BACK")[0] == is_


@pytest.fixture
def judging(tmp_path, monkeypatch):
    """Loop.judge with the judges' and the adversary's answers given: (did it pass, the loop, who was asked)."""
    module = load("loop", monkeypatch)

    def judge(judges, adversary, versions=1, checks=None):
        loop, asked = object.__new__(module.Loop), []
        waiting = {"fable": list(judges), "opus": list(adversary)}

        async def ask(tier, text, look=True):
            asked.append(tier)
            return waiting[tier].pop(0) if waiting[tier] else ""
        loop.a = argparse.Namespace(ask="add it up", root=None, check="check", shape=[1, 1, 1, judge.judges])
        loop.out, loop.t0, loop.rules, loop.lane, loop.baseline = tmp_path, 0, "", None, {}
        loop.crew, loop.settled, loop.rounds, loop.unclear, loop.ask = SimpleNamespace(spent=0, stats={}), [], [], "", ask
        tests = [(ok, "what the check said", [], None) for ok in checks or [True] * versions]
        return asyncio.run(loop.judge(1, "a sum", [f"version {k + 1}" for k in range(versions)], tests, True, [], [])), loop, asked
    judge.judges = 1
    return judge


def test_a_clear_pass_still_passes_and_asks_nobody_twice(judging, tmp_path):
    good, loop, asked = judging([PASS], ["TRUE\nit is what was asked"])
    assert good is True and not loop.unclear and asked == ["fable", "opus"]
    assert "Still open" not in (tmp_path / "RESULT.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("judges, adversary", [
    ([PASS], ["", ""]), ([PASS], ["I cannot verify this.", "CANNOT TELL\nthe numbers were not there"]), ([PASS], [LONG, LONG]), ([PASS], ["TRUE\nDRIFTED\nit does less", "TRUE or DRIFTED"]),
    (["", ""], ["TRUE"]), ([LONG, LONG], ["TRUE"]), (["BEST: 1\nPASS\nBACK\nno", "BEST: 1\nCANNOT TELL\nI could not verify it"], ["TRUE"]), (["BEST: 2\nPASS", "BEST: 2\nPASS"], ["TRUE"]),
])
def test_no_clear_word_is_cant_tell_and_the_reason_is_written_down(judging, tmp_path, judges, adversary):
    good, loop, asked = judging(judges, adversary)
    told = (tmp_path / "RESULT.md").read_text(encoding="utf-8")
    assert not good and loop.unclear and "Can't tell" in told and "version 1" in told
    assert ("Judge:" in told) == (judges != [PASS]) and ("Adversary:" in told) == (judges == [PASS])
    assert len(asked) == 3                                          # the unclear one once more, and no more than that


def test_one_that_answers_the_second_time_counts(judging):
    assert judging([PASS], ["", "TRUE"])[0] is True
    assert judging(["", PASS], ["TRUE"])[0] is True
    good, loop, _ = judging([PASS], ["", "DRIFTED\nit does less"])
    assert not good and not loop.unclear and "it does less" in loop.open


def test_a_clear_failure_is_a_failure_and_not_cant_tell(judging):
    for judges, adversary, why in (([BACK], ["TRUE"], "the total is wrong"), ([PASS], ["DRIFTED\nit does less"], "it does less"), ([BACK], [""], "the total is wrong"), (["", ""], ["DRIFTED\nit does less"], "it does less")):
        good, loop, _ = judging(judges, adversary)
        assert not good and not loop.unclear and why in loop.open
    good, loop, asked = judging([PASS], ["TRUE"], checks=[False])
    assert not good and not loop.unclear and "what the check said" in loop.open


def test_only_votes_for_the_chosen_version_count(judging):
    b, c = "BEST: 2\nPASS", "BEST: 3\nPASS"
    judging.judges = 2
    good, loop, asked = judging([b, c], ["TRUE"], versions=3)
    assert not good and loop.unclear and asked.count("fable") == 2      # both were clear, so nobody is asked again
    judging.judges = 3
    good, loop, _ = judging([b, b, c], ["TRUE"], versions=3)
    assert good and loop.best == "version 2"


def test_a_clear_back_with_a_reason_is_back_and_goes_to_repair(judging):
    a, b, c = "BEST: 1\nBACK\nthe total is wrong", "BEST: 2\nPASS", "BEST: 3\nPASS"
    for judges, said, versions in ((2, [PASS, BACK], 1), (3, [PASS, BACK, PASS], 1), (7, [a, a, a, b, b, c, c], 3), (3, [PASS, "", BACK], 1)):
        judging.judges = judges
        good, loop, asked = judging(said, ["TRUE"], versions=versions)
        assert not good and not loop.unclear and "the total is wrong" in loop.open, said
        assert asked.count("fable") == judges


def test_what_the_reviewers_wrote_is_kept(judging):
    _, loop, _ = judging(["BEST: 1\nPASS\nThe total could not be verified."], ["It is smaller than the ask.\nDRIFTED"])
    assert "The total could not be verified." in str(loop.rounds[-1]["said"]) and "It is smaller than the ask." in loop.open


def test_a_split_goes_round_again_and_not_to_cant_tell(shop):  # noqa: F811
    import sys
    stub = shop.tmp / "bin" / "stub.py"
    was = stub.read_text(encoding="utf-8")
    judge = next(x for x in was.splitlines() if "You are the last judge" in x)
    mark = str(shop.tmp / "judged")
    new = f"""    elif "You are the last judge" in ask:
        import os
        try: os.mkdir({mark!r}); text = "BEST: 1\\nBACK\\nsay why it is a fifth"
        except FileExistsError: text = 'BEST: 1\\nPASS'"""
    stub.write_text(was.replace(judge, new).replace('"5" if "Judge:" in ask else "7"', '"5"'), encoding="utf-8")
    out = shop("loop", "the tax is a fifth", "--root", shop.root, "--check", f'"{sys.executable}" check.py', "--shape", "2,1,1,2", "--out", shop.tmp / "out")
    assert "Passed after 2 round(s)" in out


@pytest.mark.parametrize("vote", ["PASS", "BEST: 9\nPASS", "BEST: 1 or 2\nPASS", "BEST: 1\nBEST: 2\nPASS", "BEST: none of them\nPASS\n1 more thing"])
def test_a_vote_that_does_not_say_which_version_is_thrown_out(judging, vote):
    good, loop, _ = judging([vote, vote], ["TRUE"], versions=2)
    assert not good and "0 of 1 gave a clear verdict" in loop.unclear
    if vote == "PASS":
        assert judging([vote], ["TRUE"], versions=1)[0]             # with one version there is nothing to mix up


def test_silent_judges_are_not_left_out_of_the_count(judging):
    judging.judges = 3
    good, loop, asked = judging([PASS, "", "", "", ""], ["TRUE"])
    assert not good and "1 of 3" in loop.unclear and asked.count("fable") == 5
    assert judging([PASS, PASS, ""], ["TRUE"])[2].count("fable") == 3                       # settled already, so nobody is paid to answer again


def test_cant_tell_keeps_the_work_and_starts_no_other_round(shop):  # noqa: F811
    import sys
    stub = shop.tmp / "bin" / "stub.py"
    was = stub.read_text(encoding="utf-8")
    assert "TRUE\\nit is what was asked" in was
    good = was.replace('"5" if "Judge:" in ask else "7"', '"5"')
    args = ["the tax is a fifth", "--root", shop.root, "--check", f'"{sys.executable}" check.py', "--shape", "2,1,1,1"]
    stub.write_text(good.replace("TRUE\\nit is what was asked", ""), encoding="utf-8")
    out = shop("loop", *args, "--out", shop.tmp / "out", code=5)
    assert "Can't tell after 1 round(s)" in out and "no clear verdict came out of it" in out
    assert "x // 5" in (shop.tmp / "out/files/tax.py").read_text() and "Can't tell" in (shop.tmp / "out/RESULT.md").read_text(encoding="utf-8")
    run = json.loads((shop.tmp / "out/run.json").read_text(encoding="utf-8"))
    assert run["code"] == 5 and run["workers"]["opus"]["workers"] == 2 and not run["stopped"]          # the adversary, twice. No crew went out
    assert "can't tell" in shop("db", "--runs")
    stub.write_text(good, encoding="utf-8")
    assert "Passed after 1 round(s)" in shop("loop", *args, "--out", shop.tmp / "out2")


@pytest.fixture
def building(tmp_path, monkeypatch):
    module = load("build", monkeypatch)
    build = module.Build(argparse.Namespace(go_on=None, out=str(tmp_path / "big"), ask="a sum", root=None, check=None, pieces=2, cap_usd=25))
    build.s["together"] = "one sum"
    return module, build


@pytest.mark.parametrize("said, broke, unclear", [
    (["HOLDS"], "", False), (["BROKEN\nit adds twice"], "it adds twice", False), (["", "HOLDS"], "", False), (["HOLDS\nBROKEN\nit adds twice", "BROKEN\nit adds twice"], "it adds twice", False),
    (["", ""], "", True), ([LONG, LONG], "", True), (["HOLDS\nBROKEN\nit adds twice"] * 2, "", True), (["CANNOT TELL\nI cannot verify the sum"] * 2, "", True),
])
def test_the_builders_attacker_has_to_say_one_thing(building, said, broke, unclear):
    _, build = building
    piece = {"id": "part", "what": "the sum", "brief": "add it up", "files": ["sum.txt"]}
    folder = build.out / "pieces" / "part"
    (folder / "files").mkdir(parents=True)
    (folder / "files" / "sum.txt").write_text("4")
    left = list(said)

    async def ask(*_):
        return left.pop(0)
    build.s["plan"] = [piece]
    asyncio.run(build.attack_all(SimpleNamespace(ask=ask), None, [piece], 5, "attack"))
    assert build.s["attacks"]["part"] == broke and not left
    assert (build.s["unseen"] == ["part"]) == unclear == ("can't tell for part" in build.s["steps"][-1])
    assert ("all 1 hold" in build.s["steps"][-1]) == (not broke and not unclear)


def test_a_piece_with_no_files_does_not_hold(building):
    _, build = building
    assert asyncio.run(build.attack(None, None, {"id": "part"}, build.out / "pieces" / "part"))


def test_a_saved_result_is_not_used_again_after_what_it_was_made_from_changed(building, monkeypatch, tmp_path):
    module, build = building
    runs, piece = [], tmp_path / "sum.txt"
    piece.write_text("2 + 2")

    async def start(*args, **_):
        out = module.Path(args[args.index("--out") + 1])
        runs.append(out.name)
        out.mkdir(parents=True)
        (out / "run.json").write_text(json.dumps(dict(code=0, stopped="", usd=0.01)), encoding="utf-8")

        async def wait():
            return 0
        return SimpleNamespace(wait=wait)
    monkeypatch.setattr(module.asyncio, "create_subprocess_exec", start)
    go = lambda ask="add", check="one": asyncio.run(build.loop(ask, build.out / "part", "--check", check, share=1, on={"sum.txt": piece}))  # noqa: E731
    go(), go()
    assert len(runs) == 1                                           # the same again is not paid for twice
    go(ask="take away")
    assert len(runs) == 2
    go(ask="take away", check="two")
    assert len(runs) == 3
    piece.write_text("2 + 3")
    go(ask="take away", check="two")
    assert len(runs) == 4
    build.now = {"rates.py": "another fingerprint"}
    go(ask="take away", check="two"), go(ask="take away", check="two")
    assert len(runs) == 5 and build.s["usd"] == 0.05                # and what was spent is still counted
    del build.s["made_from"]
    go(ask="take away", check="two")
    assert len(runs) == 6                                           # nothing says what it was made from


@pytest.mark.parametrize("brief, good", [
    (" " * 200, False), ("\n" * 200, False), ("x" * 200, False), ("to do " * 40, False), ("short", False),
    ("Write the total in total.txt as one whole number. With 2 and 3 in the list, the file says 5 and nothing else.", True),
])
def test_a_plan_is_not_full_because_it_is_long(building, tmp_path, brief, good):
    plan = tmp_path / "plan.json"
    plan.write_text(json.dumps({"together": "one sum", "pieces": [{"id": "part", "what": "the sum", "files": ["total.txt"], "brief": brief}]}), encoding="utf-8")
    if good:
        building[0].plan_ok(plan)
    else:
        with pytest.raises(AssertionError, match="full brief"):
            building[0].plan_ok(plan)


@pytest.mark.parametrize("code, word", [(0, "passed"), (1, "not passed"), (5, "can't tell")])
def test_one_piece_with_no_command_is_only_as_good_as_its_judge(shop, code, word):  # noqa: F811
    run = shop.tmp / "build"
    (run / "pieces/part/files").mkdir(parents=True)
    (run / "pieces/part/files/sum.txt").write_text("5\n")
    (run / "pieces/part/run.json").write_text(json.dumps(dict(code=code)))
    (run / "state.json").write_text(json.dumps(dict(ask="a sum", root=None, check=None, pieces=1, usd=0.0, paid={}, seconds=0.0, steps=["7 verify: nothing to check again"], made={"part": "passed"},
                                                    attacks={}, unseen=[], together="one sum", plan=[{"id": "part"}], attacked=True, patched=True, verified=True)))
    shop("build", "--go-on", run, code=int(code > 0))
    job = (run / "JOB.md").read_text(encoding="utf-8")
    assert (f"The whole is {word}: pieces/part/RESULT.md" in job) == (code > 0) and (run / "files/sum.txt").is_file()


@pytest.mark.parametrize("code", [1, 5])
def test_a_doubtful_piece_never_ends_as_finished(shop, code):  # noqa: F811
    """Its attacker found nothing and the command passes, and its own judge still did not pass it."""
    import sys
    run = shop.tmp / "build"
    for i, n in enumerate(("one", "two", "three")):
        (run / f"pieces/{n}/files").mkdir(parents=True)
        (run / f"pieces/{n}/files/{n}.txt").write_text(n)
        (run / f"pieces/{n}/run.json").write_text(json.dumps(dict(code=code if i == 1 else 0)))
    (run / "state.json").write_text(json.dumps(dict(ask="a sum", root=None, check=f'"{sys.executable}" -c "open(\'two.txt\')"', pieces=3, usd=0.0, paid={}, seconds=0.0, steps=["7 verify: nothing to check again"],
                                                    made=dict.fromkeys(("one", "two", "three"), "passed"), attacks={"two": ""}, unseen=[], together="one sum", plan=[{"id": n} for n in ("one", "two", "three")],
                                                    attacked=True, patched=True, verified=True)))
    assert "your command passes" in shop("build", "--go-on", run, code=1)
    left = (run / "JOB.md").read_text(encoding="utf-8").partition("# Still open")[2]
    assert f"two: {JUDGED[code]} by its own judge" in left and "one:" not in left and "Nothing that anyone found" not in left
    (run / "pieces/two/run.json").write_text(json.dumps(dict(code=0)))
    shop("build", "--go-on", run)
    assert "Nothing that anyone found" in (run / "JOB.md").read_text(encoding="utf-8")


JUDGED = {1: "not passed", 5: "can't tell"}


@pytest.mark.parametrize("when", ["before the pieces are joined", "while the command runs", "to a file the build makes", "never"])
def test_an_edit_during_a_first_run_is_seen(shop, when):  # noqa: F811
    import sys
    live = {"to a file the build makes": "one.txt"}.get(when, "tax.py")
    (shop.root / "one.txt").write_text("old")
    edit = f"open({str(shop.root / live)!r}, 'a').write('# mine' + chr(10))"
    stub = shop.tmp / "bin" / "stub.py"
    if when in ("before the pieces are joined", "to a file the build makes"):
        stub.write_text(stub.read_text(encoding="utf-8").replace('elif "Try to break it" in ask: text', f'elif "Try to break it" in ask: {edit}; text'), encoding="utf-8")
    (shop.tmp / "look.py").write_text("open('one.txt'); open('two.txt')\n" + (edit if when == "while the command runs" else ""))
    shop("build", "two small files", "--root", shop.root, "--check", f'"{sys.executable}" "{shop.tmp / "look.py"}"', "--out", shop.tmp / "big", code=int(when in ("while the command runs", "to a file the build makes")))
    done, _, left = (shop.tmp / "big/JOB.md").read_text(encoding="utf-8").partition("# Still open")
    assert (live in left) == (when in ("while the command runs", "to a file the build makes"))
    assert ("changed while this was made, and the command passed with it in: tax.py" in done) == (when == "before the pieces are joined")


def test_a_finished_build_says_when_the_project_has_moved_on(shop):  # noqa: F811
    run = shop.tmp / "build"
    (run / "pieces/part/files").mkdir(parents=True)
    (run / "pieces/part/files/sum.txt").write_text("5\n")
    import hashlib
    (run / "was.json").write_text(json.dumps({n: hashlib.sha256((shop.root / n).read_bytes()).hexdigest() for n in ("shop.py", "tax.py", "check.py")}))
    (run / "state.json").write_text(json.dumps(dict(ask="a sum", root=str(shop.root), check=None, pieces=1, usd=0.0, paid={}, seconds=0.0, steps=["7 verify: nothing to check again"], made={"part": "passed"}, made_from={},
                                                    attacks={}, unseen=[], together="one sum", plan=[{"id": "part"}], attacked=True, patched=True, verified=True)))
    shop("build", "--go-on", run)
    (shop.root / "sum.txt").write_text("5\n")
    shop("build", "--go-on", run)                                   # its own file put in is no surprise
    (shop.root / "tax.py").write_text("def tax(x):\n    return x // 3\n")
    shop("build", "--go-on", run, code=1)
    assert "The project changed after this was made, so check it again: tax.py" in (run / "JOB.md").read_text(encoding="utf-8")
