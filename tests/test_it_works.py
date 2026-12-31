"""Does the system deliver? This runs the real commands on a small project, from a question to a patch.
Only the Claude command is a stand-in, so it costs nothing. Run: python -m pytest -q tests/test_it_works.py"""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts"))
import frontier  # noqa: E402

FRONT = ROOT / "plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/frontier.py"
CLAUDE = r'''
import json, os, sys
if "--input-format" in sys.argv:                        # a loaded worker of the engine: one line in, one line out, until it is stopped
    held = 0
    for line in sys.stdin:
        ask = json.loads(line)["message"]["content"]
        if ask == "/clear":
            held, text = 0, ""
        else:
            held += 1
            text = "2 1" if "Answer with the numbers only" in ask else "=== shop.py:4\nthe tax is added here\n=== nowhere.py:9\nmade up\n=== tax.py:2\nthe rate is a tenth"
            text = "=== shop.py:1\nthis worker was not wiped" if held > 1 else text
        print(json.dumps({"type": "result", "is_error": False, "result": text, "total_cost_usd": 0.001 if text else 0, "usage": {"input_tokens": 700, "output_tokens": 9}}), flush=True)
    sys.exit()
prompt, text = sys.stdin.buffer.read().decode("utf-8"), "OK"
if "# How to answer" in prompt:
    text = "ITEM | shop.py:4 | return x + tax(x) | adds the tax\nITEM | shop.py:4 | words that are nowhere | made up\nIt adds the tax."
elif "# What to write" in prompt:
    text = "It adds the tax (shop.py:4)." + (" Made up got in." if "made up" in prompt else "")
elif "# How to work" in prompt:
    p = os.path.join("tree", "tax.py")
    s = open(p, encoding="utf-8").read()
    open(p, "w", encoding="utf-8", newline="\n").write(s.replace("x // 10", "x // 5"))
    text = "Changed the rate."
elif "# What to judge" in prompt:
    text = "GOOD\nThe rate is right." if "+    return x // 5" in prompt else "BAD\nNo such change."
print(json.dumps({"type": "result", "is_error": False, "subtype": "success", "result": text, "num_turns": 1,
                  "total_cost_usd": 0.01, "usage": {"input_tokens": 700, "output_tokens": 9}}))
'''


@pytest.fixture
def shop(tmp_path):
    """run(verb, args...) in a small project with a stand-in claude first on PATH."""
    root, home = tmp_path / "my shop", tmp_path / "bin"
    root.mkdir()
    home.mkdir()
    for name, text in {"shop.py": "from tax import tax\n\ndef total(x):\n    return x + tax(x)\n", "tax.py": "def tax(x):\n    return x // 10\n",
                       "check.py": "from shop import total\nassert total(100) == 120, total(100)\n"}.items():
        (root / name).write_text(text, encoding="utf-8", newline="\n")
    (home / "stub.py").write_text(CLAUDE, encoding="utf-8")
    shim = home / ("claude.cmd" if os.name == "nt" else "claude")
    shim.write_text(f'@echo off\n"{sys.executable}" "{home / "stub.py"}" %*\n' if os.name == "nt" else f'#!/bin/sh\nexec "{sys.executable}" "{home / "stub.py"}" "$@"\n')
    shim.chmod(0o755)
    env = dict(os.environ, PATH=f"{home}{os.pathsep}{os.environ['PATH']}", CLAUDE_CONFIG_DIR=str(tmp_path / "login"), PYTHONDONTWRITEBYTECODE="1")

    def run(*args, code=0):
        r = subprocess.run([sys.executable, "-I", "-B", str(FRONT), *map(str, args)], cwd=root, env=env, stdin=subprocess.DEVNULL, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=120)
        assert r.returncode == code, r.stdout + r.stderr
        return r.stdout
    run.root, run.tmp = root, tmp_path
    return run


@pytest.mark.parametrize("tool", frontier.TOOLS, ids=lambda t: t.verb)
def test_every_tool_starts(tool):
    script = frontier.tool_path(tool, None)
    r = subprocess.run([sys.executable, "-I", "-B", str(script), "--help"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    assert "usage" in (r.stdout + r.stderr).lower() and "Traceback" not in r.stderr


def test_every_script_has_a_verb():
    """A rewrite that drops a tool, or adds one nobody can reach, fails here."""
    have = {p for folder in ("bare-agents", "prefetch") for p in ROOT.glob(f"plugins/{folder}/skills/*/scripts/*.py") if '__name__ == "__main__"' in p.read_text(encoding="utf-8")}
    assert {p.name for p in have - {frontier.tool_path(t, None) for t in frontier.TOOLS}} <= {"frontier.py", "embed.py"}
    assert len(frontier.TOOLS) >= 36


def test_a_question_gets_one_checked_answer(shop):
    out = shop("do", "what does total return?", "--root", shop.root, "--out", shop.tmp / "out")
    assert "It adds the tax (shop.py:4)." in out
    assert "Made up" not in out                      # a quote that is not in the file never reaches the writer
    assert (shop.tmp / "out/ANSWER.md").is_file()


def test_a_fix_is_a_tested_patch_and_the_project_is_untouched(shop):
    before = (shop.root / "tax.py").read_text()
    out = shop("do", "the tax is too low", "--root", shop.root, "--file", "tax.py", "--fix", "--check", f'"{sys.executable}" check.py', "--out", shop.tmp / "out")
    assert "The change: ready" in out and (shop.root / "tax.py").read_text() == before
    subprocess.run(["git", "init", "-q"], cwd=shop.root, check=True)
    subprocess.run(["git", "apply", str(shop.tmp / "out/CHANGE.patch")], cwd=shop.root, check=True)
    subprocess.run([sys.executable, "check.py"], cwd=shop.root, check=True)


def test_the_cap_holds(shop):
    shop("do", "what does total return?", "--root", shop.root, "--out", shop.tmp / "out", "--cap-usd", "0.05", code=4)


def test_staged_commands_packets_and_search(shop):
    (shop.tmp / "list.json").write_text(json.dumps([{"name": "check", "argv": [sys.executable, "-c", "print('ran it')"]}, {"name": "code", "files": ["shop.py"]}]))
    shop("stage", "run", "--commands", shop.tmp / "list.json", "--out", shop.tmp / "staged.md")
    assert "ran it" in (shop.tmp / "staged.md").read_text(encoding="utf-8")
    (shop.tmp / "danger.json").write_text(json.dumps([{"name": "no", "argv": ["git", "push"]}]))
    shop("stage", "run", "--commands", shop.tmp / "danger.json", "--out", shop.tmp / "no.md", code=2)
    (shop.tmp / "brief.md").write_text("shop.py:4\n")
    shop("packet", "--root", shop.root, "--brief", shop.tmp / "brief.md", "--out", shop.tmp / "p.md", "--for", "slice")
    packet = (shop.tmp / "p.md").read_text(encoding="utf-8")
    assert "return x + tax(x)" in packet and "return x // 10" in packet          # the line, and what it calls
    shop("chunks", "--root", shop.root, "--chunk-lines", "2", "--include", "*.py", "--out-dir", shop.tmp / "cut")
    assert len(list((shop.tmp / "cut").glob("*.md"))) >= 4
    shop("documents", shop.root, "--out", shop.tmp / "docs")
    assert "tax.py" in (shop.tmp / "docs/ids.tsv").read_text(encoding="utf-8")


def test_the_engine_takes_waves_from_drafts_to_a_pick(shop):
    home = ("--home", shop.tmp / "engine")
    try:
        out = shop("fire", "what matters here?", "--root", shop.root, "--shape", "3,2,1,1", "--slice", "2", "--wait", *home)
        assert out.index("the rate is a tenth") < out.index("the tax is added here")      # in the order the last model picked
        assert "made up" not in out                                                       # a place that is not there never gets through
        looped = shop("fire", "again", "--root", shop.root, "--shape", "1,1,1,1", "--slice", "2", "--loop", "0", "--wait", *home)
        assert "not wiped" not in looped and "wave(s)" in looped
        now = json.loads(shop("watch", "--json", *home))
        assert now["spent_usd"] > 0 and now["pools"]["haiku"]["busy"] == 0
    finally:
        shop("stop", *home)
