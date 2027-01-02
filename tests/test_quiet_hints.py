"""A message brings code only when the code is what it is about. The messages are made up."""
import json
import subprocess
import sys

import pytest

from test_it_works import SCRIPTS, shop  # noqa: F401

CHAT = ("how far through the upload is it now", "pop those in the other folder", "sorry wrong window but keep going with the pictures please", "my line got slowed down overnight from the huge amount of data I was moving",
        "can the picture files go on the shared drive", "keep what we have and we can spend weeks polishing it", "yes do that")
CODE = {"where is the spending limit checked": "money.py", "which part makes the lantern flicker": "lantern.js", "make the lantern flame flicker slower": "lantern.js", "late_fee is wrong on day one": "fees.py",
        "what does fees.py do with a weekend": "fees.py", "how are the heading colours paired with the background": "palette.py"}


@pytest.fixture
def studio(shop):  # noqa: F811
    words = "upload folder window picture data shared line moving huge overnight slowed amount drive weeks polishing spend pictures files".split()
    for i, w in enumerate(words * 2):                               # each of the chat's words stands somewhere, a long way from the others
        (shop.root / f"part{i}.js").write_text(f"// {w} number {i}\nexport const part{i} = {i}\n" + "\n" * 9 + f"// {words[(i + 5) % len(words)]}\n")
    (shop.root / "money.py").write_text("def over(spent, limit):\n    # checked before each job\n    return spent >= limit\n")
    (shop.root / "lantern.js").write_text("// the lantern: a flame with a slow flicker\nexport function lanternFlicker(t) { return Math.sin(t) }\n")
    (shop.root / "fees.py").write_text("def late_fee(days):\n    return days * 2\n")
    (shop.root / "palette.py").write_text("# heading colours, each paired with the background it can be read on\nPAIRS = {'ink': 'paper'}\n")
    (shop.root / "docs/plan").mkdir(parents=True)
    (shop.root / "docs/plan/asked.md").write_text("What people said:\n" + "\n".join(f"- {m}" for m in CHAT))

    def hook(said, chat=None, scripts=SCRIPTS["hook"]):
        r = subprocess.run([sys.executable, str(scripts), "message"], input=json.dumps({"cwd": str(shop.root), "prompt": said, **({"session_id": chat} if chat else {})}), env=shop.env, capture_output=True, text=True, encoding="utf-8")
        assert r.returncode == 0 and not r.stderr
        return json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"] if r.stdout.strip() else ""
    shop("lane", "open", shop.root)
    hook.shop = shop
    return hook


def test_talk_brings_nothing_and_a_question_about_the_code_still_does(studio):
    assert {m: studio(m) for m in CHAT} == dict.fromkeys(CHAT, "")
    for said, where in CODE.items():
        assert f"== {where}:1\n" in studio(said), said


@pytest.mark.parametrize("said, where", [("why does lanternFlicker return negatives", "lantern.js"), ("lanternFlicker is wrong", "lantern.js"), ("is openGate used", "gate.js"), ("what does GateKeeper do", "gate.js")])
def test_a_camel_case_name_is_found(studio, said, where):
    (studio.shop.root / "gate.js").write_text("export class GateKeeper {}\nconst openGate = () => new GateKeeper()\n")
    assert f"== {where}:1\n" in studio(said)


def test_a_brand_name_or_a_web_address_is_not_a_name_from_the_code(studio):
    (studio.shop.root / "links.py").write_text("# the GitHub page is https://github.com/me/shop\nLINKS = ['github.com', 'YouTube', 'GitHub: the code']\n")
    for said in ("thanks, I put it on GitHub already", "it is up on YouTube now", "have a look at github.com when you can", "GitHub is down again"):
        assert studio(said) == "", said
    assert "links.py" in studio("where is the GitHub page link")                # and it still counts as a word


def test_a_plan_that_repeats_the_message_is_not_its_answer_unless_asked_for(studio):
    assert "docs/plan/asked.md" in studio("where does the plan mention the wrong window and the pictures")


def test_a_chat_is_given_a_place_once(studio):
    said = "where is the spending limit checked"
    assert "money.py" in studio(said, "one") and studio(said, "one") == "" and "money.py" in studio(said, "two")
    assert "lantern.js" in studio("make the lantern flame flicker slower", "one")           # another place is still told
    files = list((studio.shop.tmp / ".frontier/told").iterdir())
    assert len(files) == 2 and not any("one" in f.name or "lantern" in f.read_text().splitlines()[0] for f in files)


def test_the_strength_comes_with_each_place_and_the_hook_keeps_to_it(studio, monkeypatch):
    monkeypatch.setenv("HOME", str(studio.shop.tmp))
    monkeypatch.setenv("USERPROFILE", str(studio.shop.tmp))
    monkeypatch.syspath_prepend(str(SCRIPTS["lane"].parent))
    import hook
    import lane
    root, said = studio.shop.root, "where is the spending limit checked"
    near = lane.post(root, near=said, least=0.0)["near"]
    assert near[0][0] == "money.py" and near[0][3] >= hook.ENOUGH and [x[3] for x in near] == sorted((x[3] for x in near), reverse=True)
    weak = lane.post(root, near="my line got slowed overnight by a huge amount of data and a storm", least=0.0)["near"]
    assert all(x[3] < hook.ENOUGH for x in weak)
    monkeypatch.setattr(hook.lane, "post", lambda *_, **__: {"near": [["fees.py", 1, "def late_fee(days):", hook.ENOUGH - 0.01]]})
    assert hook.message({"cwd": str(root), "prompt": said}) == ""
    monkeypatch.setattr(hook.lane, "post", lambda *_, **__: {"near": [["fees.py", 1, "def late_fee(days):", hook.ENOUGH]]})
    assert "fees.py:1" in hook.message({"cwd": str(root), "prompt": said})


def test_two_versions_can_share_one_held_project(studio, monkeypatch):
    monkeypatch.setenv("HOME", str(studio.shop.tmp))
    monkeypatch.setenv("USERPROFILE", str(studio.shop.tmp))
    monkeypatch.syspath_prepend(str(SCRIPTS["lane"].parent))
    import hook
    import lane
    assert [len(x) for x in lane.post(studio.shop.root, near="late_fee is wrong on day one")] == [3]        # what an earlier hook asks, and can read
    sent, held = [], []
    monkeypatch.setattr(hook.lane, "post", lambda root, **b: sent.append(b) or [["fees.py", 1, "def late_fee(days):"]])        # what an earlier holder answers
    monkeypatch.setattr(hook, "hold", held.append)
    assert hook.message({"cwd": str(studio.shop.root), "prompt": "late_fee is wrong on day one"}) == ""
    assert sent[-1]["stop"] and len(held) == 1
