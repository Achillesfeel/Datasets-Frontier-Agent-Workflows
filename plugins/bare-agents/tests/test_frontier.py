"""Tests for frontier.py, the one front door. Offline: the Claude CLI is a stub on PATH and Prefetch is the real one
beside this plugin in a checkout, so the tests that need it are skipped where the plugin was copied out alone."""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

import bare
import frontier

PLUGIN = Path(__file__).resolve().parents[1]
SKILL = PLUGIN / "skills/datasets-frontier-bare-agents"
SCRIPTS = SKILL / "scripts"
PREFETCH = PLUGIN.parent / "prefetch"
TOOLS = PREFETCH / "skills/datasets-frontier-prefetch/scripts"
needs_prefetch = pytest.mark.skipif(not (TOOLS / "packet.py").is_file(), reason="Prefetch is not beside this plugin")

# Answers every prompt that is not the load check. In "needs" mode it asks for `unrelated` until its packet holds it.
STUB = r'''
import json, os, sys
home = os.path.dirname(os.path.abspath(__file__))
prompt = sys.stdin.buffer.read().decode("utf-8")
with open(os.path.join(home, "calls.jsonl"), "a", encoding="utf-8") as f:
    f.write(json.dumps({"argv": sys.argv[1:], "prompt": prompt}) + "\n")
mode = open(os.path.join(home, "mode.txt"), encoding="utf-8").read().strip()
good = "ITEM | shop.py:4 | return x + tax(x) | finding | - | adds the tax"
result, error = "OK", False
if "Context packet" in prompt:
    result = "The total adds the tax.\n" + good
    if mode == "badquote":
        result = "ITEM | shop.py:4 | words that are nowhere | finding | - | made up"
    if mode == "prose":
        result = "It adds the tax. No lines are cited."
    if mode in ("contract", "needs"):
        done = mode == "contract" or "def unrelated" in prompt
        result = json.dumps({"status": "complete" if done else "needs_context", "answer": "adds the tax" if done else "",
            "evidence": [{"claim": "c", "file": "shop.py", "start_line": 4, "end_line": 4}] if done else [],
            "proposed_edits": [], "uncertainties": [],
            "missing_context": [] if done else [{"symbol_or_range": "unrelated", "reason": "not in the packet"}]})
    if mode == "fail" and "tax.py" in prompt.split("The code the brief names")[1][:40]:
        result, error = "the agent broke", True
print(json.dumps({"type": "result", "is_error": error, "subtype": "success", "result": result, "num_turns": 1,
                  "total_cost_usd": 0.01, "usage": {"input_tokens": 700, "output_tokens": 9}}))
'''


class Desk:
    """A small project, a job folder outside it and a stub `claude`."""

    def __init__(self, tmp):
        self.tmp, self.job, self.root, self.bin = tmp, tmp / "job", tmp / "proj", tmp / "bin"
        self.bin.mkdir()
        (self.root / "tests").mkdir(parents=True)
        (self.root / "shop.py").write_text("from tax import tax\n\ndef total(x):\n    return x + tax(x)\n", encoding="utf-8")
        (self.root / "tax.py").write_text("def tax(x):\n    return x // 10\n", encoding="utf-8")
        (self.root / "other.py").write_text("def unrelated(x):\n    return 1\n", encoding="utf-8")
        (self.bin / "stub.py").write_text(STUB, encoding="utf-8")
        if os.name == "nt":
            (self.bin / "claude.cmd").write_text(f'@echo off\n"{sys.executable}" "{self.bin / "stub.py"}" %*\n', encoding="utf-8")
        else:
            shim = self.bin / "claude"
            shim.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{self.bin / "stub.py"}" "$@"\n', encoding="utf-8")
            shim.chmod(0o755)
        self.mode("plain")
        self.env = {k: v for k, v in os.environ.items() if k != "FRONTIER_PREFETCH"}
        self.env.update(PATH=str(self.bin) + os.pathsep + os.environ["PATH"], CLAUDE_CONFIG_DIR=str(tmp / "login"),
                        PYTHONDONTWRITEBYTECODE="1")

    def mode(self, name):
        (self.bin / "mode.txt").write_text(name, encoding="utf-8")

    def calls(self):
        log = self.bin / "calls.jsonl"
        return [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines()] if log.exists() else []

    def run(self, *args, script=SCRIPTS / "frontier.py", **env):
        r = subprocess.run([sys.executable, "-I", "-B", str(script), *map(str, args)], env={**self.env, **env}, cwd=self.tmp,
                           stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90)
        r.all = r.stdout + r.stderr
        assert "Traceback" not in r.all, r.all
        return r

    def ok(self, *args, code=0, **kw):
        r = self.run(*args, **kw)
        assert r.returncode == code, (args, r.returncode, r.all)
        return r

    def new(self, *files, goal="Say what total() returns."):
        self.ok("job", "new", self.job, "--root", self.root, "--goal", goal, *(["--file", *files] if files else []))

    def planned(self, *files, extra=()):
        self.new(*(files or ["shop.py"]))
        self.ok("job", "pack", self.job)
        self.ok("job", "plan", self.job, "--model", "haiku", "--budget-usd", "0.20", *extra)

    def launch(self, cap="5", code=0):
        return self.ok("job", "launch", self.job, "--cap-usd", cap, "--execute", code=code)

    def record(self):
        return json.loads((self.job / "job.json").read_text(encoding="utf-8"))

    def status(self):
        return self.ok("job", "status", self.job).stdout

    def line(self, stage):
        """The status line of one stage."""
        return next(x for x in self.status().splitlines() if x.split()[:1] == [stage])

    def next(self):
        """What status says to do next: the words after `Next:` up to the end."""
        return self.status().split("\nNext: ")[1]


@pytest.fixture
def desk(tmp_path):
    return Desk(tmp_path)


# ---- one command ----------------------------------------------------------------------------------------------------

def commands_in(folder):
    return {p.name for p in folder.glob("*.py") if re.search(r"^if __name__ == .__main__.", p.read_text(encoding="utf-8"), re.M)}


def test_every_command_line_script_has_a_verb_and_every_verb_has_its_script():
    table = {plugin: {t.script for t in frontier.TOOLS if t.plugin == plugin} for plugin in ("prefetch", "bare-agents")}
    here = {"bare-agents": SCRIPTS} | ({"prefetch": TOOLS} if TOOLS.is_dir() else {})
    for plugin, folder in here.items():
        assert commands_in(folder) - table[plugin] - {"frontier.py"} == set(), "a script with no verb"
        missing = {s for s in table[plugin] if not (folder / s).is_file()}
        assert missing <= frontier.ARRIVING, "a verb with no script"
    verbs = [t.verb for t in frontier.TOOLS]
    assert len(set(verbs)) == len(verbs) and not set(verbs) & {"list", "help", "doctor", "job"}
    assert {t.group for t in frontier.TOOLS} <= set(frontier.GROUPS)


def test_list_groups_the_verbs_and_marks_the_ones_that_spend(desk):
    out = desk.ok("list").stdout
    lines = {x.split()[0]: x for x in out.splitlines() if x.startswith("  ")}
    assert set(lines) >= {t.verb for t in frontier.TOOLS}
    assert {v for v, x in lines.items() if " PAID " in x} >= {"read", "work", "chain", "patch"}
    assert " PAID " not in lines["packet"]
    assert [g for g in frontier.GROUPS if re.search(rf"^{g}\b", out, re.M)] == list(frontier.GROUPS)
    assert desk.ok().stdout == out      # no arguments prints the list too


@needs_prefetch
def test_help_shows_the_scripts_own_help(desk):
    assert "--missing-from" in desk.ok("help", "packet").stdout
    assert "estimate" in desk.ok("help", "playbook").stdout
    assert "launch" in desk.ok("help", "job").stdout


def test_an_unknown_verb_is_refused_with_the_near_ones(desk):
    r = desk.ok("playbok", code=2)
    assert "playbook" in r.stderr


def fake_prefetch(folder, version="9.9.9", body=None):
    """A Prefetch made of a packet.py that prints its arguments as JSON and exits with the first."""
    scripts = folder / "skills/datasets-frontier-prefetch/scripts"
    scripts.mkdir(parents=True)
    (scripts / "packet.py").write_text(body or "import json, sys\nprint(json.dumps([__file__, *sys.argv[1:]]))\n"
                                       "sys.exit(int(sys.argv[1]) if sys.argv[1:] else 0)\n", encoding="utf-8")
    (folder / ".claude-plugin").mkdir()
    (folder / ".claude-plugin/plugin.json").write_text(json.dumps({"version": version}), encoding="utf-8")
    return scripts


def test_arguments_pass_through_untouched_and_the_exit_code_comes_back(desk):
    fake_prefetch(desk.tmp / "pre")
    odd = ["7", "", "a b", "--prefetch", "x", "--", "-h", "*", 'say "hi"', "back\\slash\\", "naïve \u2603", "--help"]
    r = desk.run("--prefetch", desk.tmp / "pre", "packet", *odd)
    assert (r.returncode, json.loads(r.stdout)[1:]) == (7, odd)


def test_standard_input_reaches_the_script(desk):
    fake_prefetch(desk.tmp / "pre", body="import sys\nprint(sys.stdin.read().upper())\n")
    r = subprocess.run([sys.executable, "-I", "-B", str(SCRIPTS / "frontier.py"), "--prefetch", str(desk.tmp / "pre"), "packet"],
                       input="hello", capture_output=True, text=True, timeout=60)
    assert r.stdout.strip() == "HELLO"


def test_a_missing_script_says_which_plugin_holds_it(desk):
    fake_prefetch(desk.tmp / "pre")
    r = desk.ok("--prefetch", desk.tmp / "pre", "count", code=3)
    assert "count.py" in r.stderr and "Prefetch" in r.stderr and "9.9.9" in r.stderr


@pytest.mark.skipif(os.name == "nt", reason="sends a POSIX signal")
@pytest.mark.parametrize("sent, whole_group, code", [("SIGINT", True, 41), ("SIGTERM", False, 143)])
def test_a_stop_reaches_the_script_and_frontier_waits_for_its_clean_up(desk, sent, whole_group, code):
    import signal
    fake_prefetch(desk.tmp / "pre", body=(
        "import sys, time\n"
        "try:\n    print('up', flush=True)\n    time.sleep(30)\n"
        "except KeyboardInterrupt:\n    time.sleep(0.5)\n    print('cleaned', flush=True)\n    sys.exit(41)\n"))
    p = subprocess.Popen([sys.executable, "-I", "-B", str(SCRIPTS / "frontier.py"), "--prefetch", str(desk.tmp / "pre"), "packet"],
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
    assert p.stdout.readline() == "up\n"
    began = time.monotonic()
    (os.killpg if whole_group else os.kill)(p.pid, getattr(signal, sent))
    out, err = p.communicate(timeout=20)
    assert p.returncode == code and time.monotonic() - began < 10, err
    assert ("cleaned" in out) is whole_group and "Traceback" not in err


# ---- finding Prefetch -----------------------------------------------------------------------------------------------

def copied(folder):
    """Bare Agents' scripts, copied to FOLDER as a plugin."""
    skill = folder / "skills/datasets-frontier-bare-agents"
    shutil.copytree(SCRIPTS, skill / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
    return skill / "scripts/frontier.py"


def used(desk, *args, script, **env):
    return json.loads(desk.ok(*args, "packet", script=script, **env).stdout)[0]


def test_prefetch_is_found_in_the_stated_order(desk):
    door = copied(desk.tmp / "plugins/bare-agents")
    flag, env, beside = (fake_prefetch(desk.tmp / p) for p in ("flag", "env", "plugins/prefetch"))
    assert Path(used(desk, script=door)).parent == beside
    assert Path(used(desk, script=door, FRONTIER_PREFETCH=str(desk.tmp / "env"))).parent == env
    for spelling in (desk.tmp / "flag", flag.parent, flag):       # the plugin, its skill folder or its scripts folder
        assert Path(used(desk, "--prefetch", spelling, script=door, FRONTIER_PREFETCH=str(desk.tmp / "env"))).parent == flag
    out = desk.run("doctor", script=door, FRONTIER_PREFETCH=str(desk.tmp / "env")).stdout
    assert "FRONTIER_PREFETCH" in out and str(env) in out and "9.9.9" in out


def test_a_named_prefetch_that_is_not_one_is_refused_and_not_searched_past(desk):
    door = copied(desk.tmp / "plugins/bare-agents")
    fake_prefetch(desk.tmp / "plugins/prefetch")
    assert "--prefetch" in desk.ok("--prefetch", desk.tmp, "packet", script=door, code=3).stderr
    assert "FRONTIER_PREFETCH" in desk.ok("packet", script=door, code=3, FRONTIER_PREFETCH=str(desk.tmp)).stderr


def test_an_installed_prefetch_is_found_and_two_versions_are_an_error(desk):
    market = desk.tmp / "cache/market"
    door = copied(market / "datasets-frontier-bare-agents/2.9.0")
    assert "Prefetch was not found" in desk.ok("packet", script=door, code=3).stderr
    first = fake_prefetch(market / "datasets-frontier-prefetch/1.16.0", "1.16.0")
    assert Path(used(desk, script=door)).parent == first
    fake_prefetch(market / "datasets-frontier-prefetch/1.17.0", "1.17.0")
    err = desk.ok("packet", script=door, code=3).stderr
    assert "1.16.0" in err and "1.17.0" in err and "--prefetch" in err
    # Claude Code marks a version it has replaced. The one left is not a guess.
    (market / "datasets-frontier-prefetch/1.16.0/.orphaned_at").write_text("1", encoding="utf-8")
    assert "1.17.0" in used(desk, script=door)


def test_skill_folders_side_by_side_are_found(desk):
    skills = desk.tmp / "skills"
    copied(desk.tmp)                                              # skills/datasets-frontier-bare-agents
    scripts = skills / "datasets-frontier-prefetch/scripts"
    scripts.mkdir(parents=True)
    (scripts / "packet.py").write_text("import json, sys\nprint(json.dumps([__file__]))\n", encoding="utf-8")
    assert Path(used(desk, script=skills / "datasets-frontier-bare-agents/scripts/frontier.py")).parent == scripts


# ---- doctor ---------------------------------------------------------------------------------------------------------

@needs_prefetch
def test_doctor_passes_in_a_checkout_and_starts_neither_claude_nor_gh(desk):
    out = desk.ok("doctor").stdout
    assert str(TOOLS) in out and "beside this plugin" in out
    assert json.loads((PREFETCH / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))["version"] in out
    assert re.search(r"^claude +\S", out, re.M) and re.search(r"^gh +\S", out, re.M)
    assert desk.calls() == []


def test_doctor_fails_when_a_script_or_prefetch_is_missing(desk):
    fake_prefetch(desk.tmp / "pre")
    out = desk.ok("--prefetch", desk.tmp / "pre", "doctor", code=1).stdout
    assert "MISSING" in out and "count.py" in out
    door = copied(desk.tmp / "alone")
    assert "Prefetch was not found" in desk.ok("doctor", script=door, code=1).stdout


# ---- one job --------------------------------------------------------------------------------------------------------

@needs_prefetch
def test_a_job_runs_from_new_to_learn(desk):
    desk.new("shop.py", "tax.py:1-2")
    made = desk.record()
    assert made["goal"] == "Say what total() returns." and made["root"] == str(desk.root.resolve())
    assert made["prefetch"]["scripts"] == str(TOOLS) and made["prefetch"]["version"]
    assert "job pack" in desk.next()

    (desk.tmp / "cmds.json").write_text(json.dumps([{"name": "py", "argv": [sys.executable, "-c", "print('staged words')"]}]))
    desk.ok("job", "stage", desk.job, "--commands", desk.tmp / "cmds.json")
    desk.ok("job", "pack", desk.job)
    packets = sorted(p.name for p in (desk.job / "packets").iterdir())
    assert packets == ["01-shop-py.md", "02-tax-py-1-2.md"]
    assert all("staged words" in (desk.job / "packets" / n).read_text(encoding="utf-8") for n in packets)
    assert "job plan" in desk.next()

    desk.ok("job", "plan", desk.job, "--model", "haiku", "--budget-usd", "0.20", "--jobs", "2")
    plan = desk.record()["stages"]["plan"]
    assert plan["plan"]["ceiling_usd"] == 0.45 and plan["plan"]["packet_names"] == packets
    assert plan["inputs"]["packets/01-shop-py.md"] == hashlib.sha256((desk.job / "packets/01-shop-py.md").read_bytes()).hexdigest()
    assert desk.calls() == []                                     # everything so far was free
    assert "job launch" in desk.next() and "APPROVED_USD" in desk.next() and "0.45" in desk.next()

    desk.launch("0.45")
    assert len(desk.calls()) == 3                                 # the load check and two readers
    assert "Say what total() returns." in desk.calls()[1]["prompt"]
    assert "job check" in desk.next()

    checked = desk.ok("job", "check", desk.job).stdout
    if (SCRIPTS / "rows_check.py").is_file():
        assert "confirmed 1" in checked
    else:
        assert "not checked" in checked
    assert "passed" not in checked
    assert "US$0.03" in desk.status()

    assert "job learn" in desk.next()
    book = desk.tmp / "PLAYBOOK.md"
    desk.ok("job", "learn", desk.job, "--playbook", book)
    assert "answered=2" in book.read_text(encoding="utf-8")
    assert "already" in desk.ok("job", "learn", desk.job, "--playbook", book).stdout
    assert book.read_text(encoding="utf-8").count("answered=") == 1
    assert "Applying a result" in desk.next()

    done = desk.record()["stages"]
    for name in ("stage", "pack", "plan", "launch", "check", "learn"):
        s = done[name]
        assert s["state"] == "done" and s["exit"] == 0 and s["started"].endswith("Z") and s["commands"], name
        assert s["inputs"] and all(re.fullmatch("[0-9a-f]{40,64}", v) for v in s["inputs"].values() if v), name
    assert sorted(p.name for p in desk.root.rglob("*") if p.is_file()) == ["other.py", "shop.py", "tax.py"]


@needs_prefetch
def test_a_reader_that_asks_for_more_gets_one_wider_packet_and_only_that_is_paid_for(desk):
    desk.mode("needs")
    desk.planned(extra=["--contract"])
    desk.launch()
    r = desk.ok("job", "check", desk.job, code=1)
    assert "unrelated" in r.stdout and "job widen" in r.stdout
    assert "job widen" in desk.next()
    desk.ok("job", "widen", desk.job)
    wider = desk.job / "packets/01-shop-py-wider.md"
    assert "def unrelated" in wider.read_text(encoding="utf-8")
    assert "stale" in desk.line("plan") and "job plan" in desk.next() and "done" in desk.line("widen")
    desk.ok("job", "plan", desk.job)                              # the model, budget and contract are remembered
    assert desk.record()["stages"]["plan"]["plan"]["ceiling_usd"] == 0.25
    before = len(desk.calls())
    desk.launch("0.25")
    assert len(desk.calls()) - before == 2                        # the load check and the wider packet alone
    out = desk.ok("job", "check", desk.job).stdout
    assert "answered by 01-shop-py-wider" in out and "1 of 1 cited line ranges exist" in out and "not checked" in out
    assert "nothing asked for more" in desk.ok("job", "widen", desk.job).stdout


@needs_prefetch
def test_a_wider_packet_is_given_once_and_never_for_a_packet_brought_in(desk):
    desk.mode("needs")
    desk.new("shop.py")
    (desk.tmp / "mine.md").write_text("Context packet of my own\nThe code the brief names\n    1  x = 1\n", encoding="utf-8")
    desk.ok("job", "add-packet", desk.job, desk.tmp / "mine.md")
    desk.ok("job", "plan", desk.job, "--model", "haiku", "--contract")
    desk.launch()
    desk.ok("job", "check", desk.job, code=1)
    r = desk.ok("job", "widen", desk.job, code=1)
    assert "mine" in r.all and "brought in" in r.all


@needs_prefetch
def test_every_refusal_of_launch_comes_before_a_call(desk):
    desk.new("shop.py")
    go = ["job", "launch", desk.job, "--cap-usd", "5", "--execute"]
    assert "no plan" in desk.ok(*go, code=3).stderr
    desk.ok("job", "pack", desk.job)
    assert "no plan" in desk.ok(*go, code=3).stderr
    desk.ok("job", "plan", desk.job, "--model", "haiku", "--budget-usd", "0.20")
    assert "--execute" in desk.ok("job", "launch", desk.job, "--cap-usd", "5", code=3).stderr
    assert "--cap-usd" in desk.ok("job", "launch", desk.job, "--execute", code=3).stderr
    assert "0.25" in desk.ok("job", "launch", desk.job, "--cap-usd", "0.24", "--execute", code=3).stderr
    for bad in ("nan", "inf", "-1", "0"):
        desk.ok("job", "launch", desk.job, f"--cap-usd={bad}", "--execute", code=2)

    def after(path, text):
        old = path.read_bytes()
        path.write_text(text, encoding="utf-8")
        err = desk.ok(*go, code=3).stderr
        path.write_bytes(old)
        return err
    packet = desk.job / "packets/01-shop-py.md"
    assert "01-shop-py.md changed" in after(packet, "Context packet, another one")
    assert "prompt.md changed" in after(desk.job / "prompt.md", "Do something else")
    assert "steps.md changed" in after(desk.job / "steps.md", "Do something else")
    assert "extra.md is new" in (lambda p: (p.write_text("x"), desk.ok(*go, code=3).stderr, p.unlink())[1])(desk.job / "packets/extra.md")
    assert "shop.py changed" in after(desk.root / "shop.py", "def total(x):\n    return 0\n")
    record = desk.record()
    record["stages"]["plan"]["plan"]["ceiling_usd"] = 0.01
    assert "plan changed" in after(desk.job / "job.json", json.dumps(record))
    record = desk.record()
    record["stages"]["plan"]["options"]["model"] = "opus"
    assert "plan changed" in after(desk.job / "job.json", json.dumps(record))
    assert desk.calls() == [] and "launch" not in desk.record()["stages"]
    desk.launch("0.25")


@needs_prefetch
def test_a_changed_input_makes_its_stage_and_the_later_ones_stale(desk):
    desk.planned()
    desk.launch()
    (desk.root / "shop.py").write_text("def total(x):\n    return 0\n", encoding="utf-8")
    assert "stale" in desk.line("pack") and "shop.py changed" in desk.line("pack")
    assert "stale" in desk.line("plan") and "stale" in desk.line("launch")
    assert "job pack" in desk.next()
    old = (desk.job / "packets/01-shop-py.md").read_bytes()
    desk.ok("job", "pack", desk.job)
    assert any(p.read_bytes() == old for p in (desk.job / "kept").iterdir())       # nothing is thrown away
    assert list((desk.job / "answers").glob("*.answer.md"))
    assert "done" in desk.line("pack") and "stale" in desk.line("plan")


@needs_prefetch
def test_packing_again_with_nothing_changed_keeps_the_paid_answers(desk):
    desk.planned()
    desk.launch()
    time.sleep(0.01)
    packet = desk.job / "packets/01-shop-py.md"
    text = packet.read_text(encoding="utf-8")
    old = re.sub(r"Copied at \S+ \S+", "Copied at 2001-01-01 00:00", text)
    packet.write_text(old, encoding="utf-8")
    desk.ok("job", "pack", desk.job)
    assert packet.read_text(encoding="utf-8") == old


@needs_prefetch
def test_a_pack_that_failed_after_its_source_changed_is_not_launched_from_the_old_packets(desk):
    desk.planned()
    (desk.root / "shop.py").rename(desk.root / "gone.py")
    assert desk.run("job", "pack", desk.job).returncode == 1
    err = desk.ok("job", "launch", desk.job, "--cap-usd", "5", "--execute", code=3).stderr
    assert "pack did not finish" in err and desk.calls() == []
    assert "job pack" in desk.next()


@needs_prefetch
def test_a_wider_packet_goes_when_the_packet_it_came_from_changes(desk):
    desk.mode("needs")
    desk.planned(extra=["--contract"])
    desk.launch()
    desk.ok("job", "check", desk.job, code=1)
    desk.ok("job", "widen", desk.job)
    desk.ok("job", "pack", desk.job)                              # nothing changed: it stays
    assert (desk.job / "packets/01-shop-py-wider.md").is_file()
    (desk.root / "shop.py").write_text("def total(x):\n    return 0\n", encoding="utf-8")
    desk.ok("job", "pack", desk.job)
    assert [p.name for p in (desk.job / "packets").iterdir()] == ["01-shop-py.md"]
    assert any("wider" in p.name for p in (desk.job / "kept").iterdir())


@needs_prefetch
def test_a_plan_that_failed_leaves_the_last_good_options(desk):
    desk.planned()
    assert desk.run("job", "plan", desk.job, "--jobs", "99").returncode == 2
    assert "FAILED" in desk.line("plan") and "job plan" in desk.next()
    desk.ok("job", "plan", desk.job)
    assert desk.record()["stages"]["plan"]["options"]["jobs"] == 1


@needs_prefetch
def test_staged_commands_that_fail_are_evidence_and_a_bad_list_is_a_failed_stage(desk):
    desk.new("shop.py")
    assert "--commands" in desk.ok("job", "stage", desk.job, code=3).stderr
    cmds = desk.tmp / "c.json"
    cmds.write_text(json.dumps([{"name": "t", "argv": [sys.executable, "-c", "print('1 failed'); raise SystemExit(1)"]}]))
    desk.ok("job", "stage", desk.job, "--commands", cmds, code=1)
    assert "done" in desk.line("stage") and "exit 1" in desk.line("stage")
    desk.ok("job", "pack", desk.job)
    assert "1 failed" in (desk.job / "packets/01-shop-py.md").read_text(encoding="utf-8")
    cmds.write_text("not json")
    desk.ok("job", "stage", desk.job, "--commands", cmds, code=2)
    assert "FAILED" in desk.line("stage") and "stale" in desk.line("pack")


@needs_prefetch
def test_a_failed_stage_is_recorded_and_can_run_again(desk):
    desk.new("shop.py")
    away = desk.root / "gone.py"
    (desk.root / "shop.py").rename(away)
    r = desk.run("job", "pack", desk.job)
    assert r.returncode == 1 and "FAILED" in desk.line("pack") and "job pack" in desk.next()
    assert not list((desk.job / "packets").glob("*"))
    away.rename(desk.root / "shop.py")
    desk.ok("job", "pack", desk.job)
    assert "done" in desk.line("pack")
    assert [x["state"] for x in desk.record()["log"] if x["stage"] == "pack"] == ["failed", "done"]


@needs_prefetch
def test_a_failed_reader_is_listed_and_the_next_launch_pays_only_for_it(desk):
    desk.mode("fail")
    desk.planned("shop.py", "tax.py")
    desk.launch(code=10)
    assert "FAILED" in desk.line("launch")
    r = desk.ok("job", "check", desk.job, code=1)
    assert "02-tax-py" in r.stdout and "the agent broke" in r.stdout and "job launch" in r.stdout
    assert "job launch" in desk.next()
    desk.mode("plain")
    before = len(desk.calls())
    desk.launch()
    assert len(desk.calls()) - before == 2
    desk.ok("job", "check", desk.job)
    book = desk.tmp / "P.md"
    desk.ok("job", "learn", desk.job, "--playbook", book)
    assert book.read_text(encoding="utf-8").count("answered=") == 2                # one line a run


@needs_prefetch
def test_check_never_calls_an_unquoted_or_altered_answer_checked(desk):
    desk.mode("prose")
    desk.planned()
    desk.launch()
    out = desk.ok("job", "check", desk.job).stdout
    assert "not checked" in out and "passed" not in out and "confirmed" not in out
    answer = next((desk.job / "answers").glob("*.answer.md"))
    answer.write_text("edited", encoding="utf-8")
    assert "stale" in desk.line("check")
    out = desk.ok("job", "check", desk.job, code=1).stdout
    assert "not the one its receipt names" in out


@needs_prefetch
@pytest.mark.skipif(not (SCRIPTS / "rows_check.py").is_file(), reason="rows_check.py has not arrived")
def test_a_quote_that_is_not_in_the_file_is_listed(desk):
    desk.mode("badquote")
    desk.planned()
    desk.launch()
    out = desk.ok("job", "check", desk.job, code=1).stdout
    assert "rejected 1" in out


@needs_prefetch
def test_a_second_process_on_one_job_is_refused_and_status_still_answers(desk):
    desk.new("shop.py")
    with bare.only_run(desk.job) as mine:
        assert mine
        assert "another frontier" in desk.ok("job", "pack", desk.job, code=3).stderr
        assert "not run" in desk.line("pack")
    desk.ok("job", "pack", desk.job)


@needs_prefetch
def test_a_stage_cut_off_by_a_crash_reads_as_interrupted(desk):
    desk.new("shop.py")
    record = desk.record()
    record["stages"]["pack"] = {"state": "running", "started": "2026-01-01T00:00:00Z"}
    (desk.job / "job.json").write_text(json.dumps(record), encoding="utf-8")
    with bare.only_run(desk.job):
        assert "running" in desk.line("pack")
    assert "interrupted" in desk.line("pack") and "job pack" in desk.next()


@needs_prefetch
def test_where_a_job_may_live(desk):
    make = ["--root", desk.root, "--goal", "g"]
    (desk.tmp / "clone/.git").mkdir(parents=True)
    assert "Git checkout" in desk.ok("job", "new", desk.tmp / "clone/deep/job", *make, code=3).stderr
    assert not (desk.tmp / "clone/deep").exists()
    assert "inside the project" in desk.ok("job", "new", desk.root / "job", *make, code=3).stderr
    (desk.tmp / "full").mkdir()
    (desk.tmp / "full/x").write_text("x")
    assert "not empty" in desk.ok("job", "new", desk.tmp / "full", *make, code=3).stderr
    assert "no file" in desk.ok("job", "new", desk.job, *make, "--file", "nope.py", code=3).stderr
    assert "outside" in desk.ok("job", "new", desk.job, *make, "--file", "../full/x", code=3).stderr
    assert not desk.job.exists()
    assert "job.json" in desk.ok("job", "status", desk.tmp, code=3).stderr
    desk.new("shop.py")
    assert "not empty" in desk.ok("job", "new", desk.job, *make, code=3).stderr


@needs_prefetch
def test_a_job_keeps_the_prefetch_it_was_made_with(desk):
    shutil.copytree(TOOLS.parent, desk.tmp / "mine", ignore=shutil.ignore_patterns("__pycache__", "evals"))
    desk.ok("--prefetch", desk.tmp / "mine", "job", "new", desk.job, "--root", desk.root, "--goal", "g", "--file", "shop.py")
    desk.ok("job", "pack", desk.job)
    done = desk.record()
    assert Path(done["prefetch"]["scripts"]) == desk.tmp / "mine/scripts"
    assert str(desk.tmp / "mine") in done["stages"]["pack"]["commands"][0][3]
    shutil.rmtree(desk.tmp / "mine")                              # an upgrade replaced it: say so and look again
    r = desk.ok("job", "pack", desk.job)
    assert "is gone" in r.stderr and Path(desk.record()["prefetch"]["scripts"]) == TOOLS


@needs_prefetch
def test_a_job_with_no_file_searches_for_its_goal(desk):
    desk.new(goal="Where does tax(x) get worked out?")
    desk.ok("job", "pack", desk.job)
    assert [p.name for p in (desk.job / "packets").iterdir()] == ["01-goal.md"]


def test_the_guide_is_the_one_system_page():
    page = (SKILL / "references/one-system.md").read_text(encoding="utf-8")
    for word in ("job new", "job stage", "job pack", "job add-packet", "job plan", "job launch", "job check", "job widen",
                 "job learn", "job status", "doctor", "FRONTIER_PREFETCH", "not automated"):
        assert word in page, word
    named = set(re.findall(r"^\| `([a-z-]+)` \|", page, re.M))
    assert named == {t.verb for t in frontier.TOOLS}, "the page's verb table and the script's differ"
    assert "\u2014" not in page and "\u2013" not in page
