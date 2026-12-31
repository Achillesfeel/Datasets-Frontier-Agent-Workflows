"""Tests for around.py, the --for slice and --for job packets. Offline."""
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

import packet

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/datasets-frontier-prefetch/scripts"


STORE = '''"""Keeps parcels."""
LIMIT = 5


def tidy(name):
    """Trim a name."""
    return name.strip().lower()


def add_parcel(shelf, name):
    """Put one parcel on the shelf."""
    clean = tidy(name)
    if len(shelf) >= LIMIT:
        raise ValueError("full")
    shelf.append(clean)
    return shelf


def unrelated():
    return "nothing to do with parcels"
'''


DESK = '''from store import add_parcel


def receive(shelf, label):
    # the desk calls it once for each label
    return add_parcel(shelf, label)
'''


FILES = {
    "store.py": STORE,
    "desk.py": DESK,
    "weather.py": "def rain():\n    return 0\n",
    "tests/test_store.py": "import store\n\n\ndef test_other():\n    assert store.LIMIT\n\n\ndef test_full():\n    assert store.add_parcel([], 'A') == ['a']\n",
    "README.md": "# Parcels\n\nIntro.\n\n`add_parcel` refuses a sixth parcel.\n",
    "docs/weather.md": "Rain is measured daily.\n",
    "CHANGELOG.md": "# Changelog\n\n## 2.0\n\n- Shelves hold five.\n",
}


DAY = 86400


def write(root, files):
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")


def commit(root, message, days_ago):
    when = f"{int(time.time()) - days_ago * DAY} +0000"
    env = {**os.environ, "GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
    who = ["-c", "user.name=Example", "-c", "user.email=dev@example.com", "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false"]
    if not (root / ".git").exists():
        subprocess.run(["git", "init", "-q", str(root)], check=True, env=env)
    subprocess.run(["git", "-C", str(root), *who, "add", "-A"], check=True, env=env)
    subprocess.run(["git", "-C", str(root), *who, "commit", "-q", "-m", message], check=True, env=env)


def project(tmp_path, brief, files=FILES):
    root = tmp_path / "repo"
    write(root, files)
    (tmp_path / "brief.md").write_text(brief, encoding="utf-8")
    return root


def fetch(tmp_path, capsys, *more):
    code = packet.main(["--root", str(tmp_path / "repo"), "--brief", str(tmp_path / "brief.md"), "--out", str(tmp_path / "PREFETCH.md"), *more])
    row = json.loads(capsys.readouterr().out)[0]
    text = (tmp_path / "PREFETCH.md").read_text(encoding="utf-8") if row["ok"] else ""
    return code, row, text


def section(text, title):
    """One section of a packet, without its heading, or an empty string."""
    found = text.split(f"\n## {title}", 1)
    return found[1].split("\n## ", 1)[0] if len(found) == 2 else ""


# ---- a slice: the code, who uses it, what it calls, its tests ----------------------------------------------------

def test_slice_shows_the_whole_function_who_uses_it_and_what_it_calls(tmp_path, capsys):
    project(tmp_path, "Allow six in store.py:13\n")
    code, row, text = fetch(tmp_path, capsys, "--for", "slice")
    assert code == 0
    named = section(text, "The code the brief names")
    assert "def add_parcel(shelf, name):" in named and "return shelf" in named
    assert "return add_parcel(shelf, label)" in section(text, "Who uses it")
    assert "the desk calls it once" in section(text, "Who uses it")      # a use with the lines around it, so it can be read
    assert "def tidy(name):" in section(text, "What it calls and reads")
    assert "weather" not in text
    assert row["uses"] == ["desk.py"]


def test_slice_puts_the_tests_that_call_the_function_first(tmp_path, capsys):
    many = {f"tests/test_a{i}.py": "import store\nassert store.LIMIT\n" for i in range(9)}
    project(tmp_path, "Allow six in store.py:13\n", {**FILES, **many})
    _, row, text = fetch(tmp_path, capsys, "--for", "slice")
    assert row["tests"][0] == "tests/test_store.py"
    tests = section(text, "Tests that already touch it")
    assert "def test_full():" in tests and "store.add_parcel([], 'A')" in tests


def test_slice_leaves_out_docs_and_history(tmp_path, capsys):
    root = project(tmp_path, "Allow six in store.py:13\n")
    commit(root, "Start", 3)
    _, _, text = fetch(tmp_path, capsys, "--for", "slice")
    assert "README.md" not in text and "Changelog" not in text and "## Recent history" not in text


def test_a_common_method_name_does_not_pull_in_unrelated_callers(tmp_path, capsys):
    files = {**FILES, "store.py": "def run():\n    return 1\n", "other.py": "def run():\n    return 2\n\n\nrun()\n", "uses.py": "import store\nstore.run()\n"}
    project(tmp_path, "Fix store.py:2\n", files)
    _, row, _ = fetch(tmp_path, capsys, "--for", "slice")
    assert row["uses"] == ["uses.py"]


def test_it_runs_as_the_guide_says_to_run_it(tmp_path):
    root = project(tmp_path, "The shelf says it is full too early.\n")
    env = {**os.environ, "PREFETCH_MODEL_DIR": str(tmp_path / "no-model")}
    done = subprocess.run([sys.executable, "-I", "-B", str(SCRIPTS / "packet.py"), "--root", str(root), "--brief", str(tmp_path / "brief.md"), "--for", "job"],
                          capture_output=True, encoding="utf-8", env=env)
    assert done.returncode == 0, done.stderr
    assert "def add_parcel" in (tmp_path / "PREFETCH.md").read_text(encoding="utf-8")


def test_without_for_the_packet_is_as_before(tmp_path, capsys):
    project(tmp_path, "Allow six in store.py:13\n")
    _, row, text = fetch(tmp_path, capsys)
    assert "## Who uses it" not in text and "uses" not in row


def test_the_same_code_in_another_file_is_shown(tmp_path, capsys):
    copy = "def add_box(shelf, name):\n    if len(shelf) >= LIMIT:\n        raise ValueError(\"full\")\n    return shelf\n"
    project(tmp_path, "Allow six in store.py:14\n", {**FILES, "boxes.py": copy})
    _, _, text = fetch(tmp_path, capsys, "--for", "slice")
    twins = section(text, "The same code elsewhere")
    assert "`boxes.py`" in twins and "if len(shelf) >= LIMIT:" in twins and "weather" not in twins


def test_a_method_of_something_else_is_not_shown_as_what_it_calls(tmp_path, capsys):
    files = {**FILES, "cache.py": "class Cache:\n    def get(self, key):\n        return key\n\n    def fetch(self):\n        return 1\n",
             "look.py": "import cache\n\n\ndef find(table, k):\n    cache.fetch()\n    return table.get(k)\n"}
    project(tmp_path, "Fix look.py:6\n", files)
    _, row, _ = fetch(tmp_path, capsys, "--for", "slice")
    assert row["calls"] == ["cache.py:5 fetch"]


def test_a_file_that_uses_two_named_things_is_listed_once(tmp_path, capsys):
    files = {**FILES, "both.py": "import store, weather\n\nstore.add_parcel([], 'a')\nweather.rain()\n"}
    project(tmp_path, "Change store.py:13 and weather.py:2\n", files)
    _, _, text = fetch(tmp_path, capsys, "--for", "slice")
    used = section(text, "Who uses it")
    assert used.count("`both.py`") == 1 and "weather.rain()" in used and "store.add_parcel" in used


def test_a_line_that_is_common_everywhere_is_not_called_the_same_code(tmp_path, capsys):
    many = {f"m{i}.py": f"def f{i}():\n    return os.path.join(base, name)\n" for i in range(12)}
    project(tmp_path, "Fix m0.py:2\n", many)
    _, _, text = fetch(tmp_path, capsys, "--for", "slice")
    assert "The same code elsewhere" not in text


def test_a_test_script_in_any_language_counts_as_a_test(tmp_path, capsys):
    project(tmp_path, "Allow six in store.py:13\n", {**FILES, "tests/run.sh": "python store.py add_parcel\n"})
    _, row, _ = fetch(tmp_path, capsys, "--for", "slice")
    assert "tests/run.sh" in row["tests"] and "tests/run.sh" not in row["uses"]


def test_a_place_outside_any_function_still_shows_who_loads_the_file(tmp_path, capsys):
    project(tmp_path, "Fix the note at store.py:1\n")
    _, row, _ = fetch(tmp_path, capsys, "--for", "slice")
    assert row["uses"] == ["desk.py"]


# ---- a whole job: also docs, history and how changes are written up -----------------------------------------------

def test_job_adds_the_docs_that_mention_it_and_how_changes_are_written(tmp_path, capsys):
    root = project(tmp_path, "Allow six in store.py:13\n")
    commit(root, "feat: hold parcels\n\nWhy: people asked.", 3)
    _, row, text = fetch(tmp_path, capsys, "--for", "job")
    docs = section(text, "Docs that mention it")
    assert "refuses a sixth parcel" in docs and "Rain" not in docs
    style = section(text, "How changes are written up here")
    assert "- Shelves hold five." in style and "feat: hold parcels" in style and "dev@example.com" not in style
    assert row["docs"] == ["README.md"]


def history_project(tmp_path, touched, noise):
    """add_parcel changed `touched` days ago and only unrelated() changed `noise` days ago."""
    root = project(tmp_path, "Allow six in store.py:13\n", {**FILES, "store.py": STORE.replace("raise ValueError(\"full\")", "return None")})
    commit(root, "Start", 900)
    write(root, {"store.py": STORE})
    commit(root, "fix: refuse a sixth parcel", touched)
    write(root, {"store.py": STORE.replace("nothing to do", "still nothing to do")})
    commit(root, "chore: reword", noise)
    return root


def test_history_looks_two_weeks_back_first(tmp_path, capsys):
    history_project(tmp_path, 9, 2)
    _, row, text = fetch(tmp_path, capsys, "--for", "job")
    past = section(text, "Recent history of it")
    assert "fix: refuse a sixth parcel" in past and "+        raise ValueError" in past
    assert row["looked_back_days"] == 14 and "Start" not in past


def test_history_widens_when_the_last_two_weeks_did_not_touch_it(tmp_path, capsys):
    history_project(tmp_path, 40, 2)
    _, row, text = fetch(tmp_path, capsys, "--for", "job")
    past = section(text, "Recent history of it")
    assert row["looked_back_days"] == 60 and "fix: refuse a sixth parcel" in past
    assert "chore: reword" in past and "still nothing to do" not in past    # listed, but its lines are not about this code


def test_files_that_usually_change_with_it_are_named(tmp_path, capsys):
    root = project(tmp_path, "Allow six in store.py:13\n")
    commit(root, "Start", 90)
    for n in range(3):
        write(root, {"store.py": STORE.replace("LIMIT = 5", f"LIMIT = {n}"), "weather.py": f"def rain():\n    return {n + 1}\n"})
        commit(root, f"change {n}", 50 - n)
    write(root, {"store.py": STORE})
    commit(root, "alone", 5)
    _, _, text = fetch(tmp_path, capsys, "--for", "job")
    assert "`weather.py` (3 of 4)" in section(text, "Files that usually change with it")


def test_a_folder_without_git_says_so_and_still_gets_a_packet(tmp_path, capsys):
    project(tmp_path, "Allow six in store.py:13\n")
    code, row, text = fetch(tmp_path, capsys, "--for", "job")
    assert code == 0 and row["looked_back_days"] is None
    assert "no Git history could be read" in section(text, "Recent history of it")


def test_history_runs_nothing_the_repository_configures(tmp_path, capsys):
    root = history_project(tmp_path, 9, 2)
    mark = tmp_path / "ran"
    tool = f'"{Path(sys.executable).as_posix()}" -c "open(r\'{mark.as_posix()}\', \'w\')"'
    (root / ".gitattributes").write_text("*.py diff=evil\n", encoding="utf-8")
    for key in ("diff.external", "diff.evil.command", "diff.evil.textconv", "core.fsmonitor", "core.pager"):
        subprocess.run(["git", "-C", str(root), "config", key, tool], check=True)
    code, _, text = fetch(tmp_path, capsys, "--for", "job")
    assert code == 0 and "fix: refuse a sixth parcel" in text
    assert not mark.exists()


def test_history_carries_no_email_addresses(tmp_path, capsys):
    root = history_project(tmp_path, 9, 2)
    write(root, {"store.py": STORE.replace("LIMIT = 5", "LIMIT = 6").replace('"full"', '"it is full"')})
    commit(root, "fix: say it is full\n\nBecause people asked.\n\nCo-Authored-By: Someone <someone@example.com>\nReported by other@example.com", 1)
    _, _, text = fetch(tmp_path, capsys, "--for", "job")
    assert "Because people asked." in text and "@example.com" not in text


def test_history_is_the_projects_own_even_inside_a_git_hook(tmp_path, monkeypatch, capsys):
    history_project(tmp_path, 9, 2)
    other = tmp_path / "other"
    write(other, {"store.py": "nothing\n"})
    commit(other, "wrong repository", 1)
    monkeypatch.setenv("GIT_DIR", str(other / ".git"))
    monkeypatch.setenv("GIT_WORK_TREE", str(other))
    _, _, text = fetch(tmp_path, capsys, "--for", "job")
    assert "fix: refuse a sixth parcel" in text and "wrong repository" not in text


def test_a_decorated_function_is_shown_with_its_decorators(tmp_path, capsys):
    project(tmp_path, "Fix shop.py:7\n", {**FILES, "shop.py": "import functools\n\n\n@functools.cache\n@staticmethod\ndef price(name):\n    return len(name)\n"})
    _, _, text = fetch(tmp_path, capsys, "--for", "slice")
    assert "@functools.cache" in section(text, "The code the brief names")


def test_the_brief_is_not_one_of_the_projects_docs(tmp_path, capsys):
    root = project(tmp_path, "unused\n")
    write(root, {"jobs/brief.md": "`add_parcel` should take six. See store.py:13\n"})
    code = packet.main(["--root", str(root), "--brief", str(root / "jobs/brief.md"), "--out", str(tmp_path / "P.md"), "--for", "job"])
    row = json.loads(capsys.readouterr().out)[0]
    assert code == 0 and row["docs"] == ["README.md"]


# ---- size: a narrow packet and a wide one, and nothing missing in silence ------------------------------------------

def test_narrow_and_wide_come_from_one_run_and_the_narrow_one_lists_what_it_left_out(tmp_path, capsys):
    users = {f"user{i:02}.py": f"from store import add_parcel\n\n\ndef go{i}(s):\n    return add_parcel(s, '{'x' * 150}')\n" for i in range(30)}
    project(tmp_path, "Allow six in store.py:13\n", {**FILES, **users})
    _, row, text = fetch(tmp_path, capsys, "--for", "slice", "--max-bytes", "5000", "--wide-bytes", "30000")
    wide = Path(row["wide"]).read_text(encoding="utf-8")
    assert len(text.encode()) <= 5000 < len(wide.encode()) <= 30000
    assert "return shelf" in text                                           # the named code is never what gives way
    assert "## Not included" in text and "who uses it:" in text
    assert "go29" in wide
    assert "def tidy" in text and "test_full" in text                       # every section keeps its best item


MANY_USERS = {f"user{i:02}.py": f"from store import add_parcel\n\n\ndef go{i}(s):\n    return add_parcel(s, '{'x' * 150}')\n" for i in range(30)}


def test_no_wide_packet_when_nothing_was_left_out_and_its_own_old_one_goes(tmp_path, capsys):
    project(tmp_path, "Allow six in store.py:13\n", {**FILES, **MANY_USERS})
    _, row, _ = fetch(tmp_path, capsys, "--for", "slice", "--max-bytes", "5000", "--wide-bytes", "30000")
    old = Path(row["wide"])
    assert old.name == "PREFETCH.wide.md" and old.read_text(encoding="utf-8").split("\n")[1] == 'Wider packet of: "PREFETCH.md"'
    _, row, _ = fetch(tmp_path, capsys, "--for", "slice", "--max-bytes", "60000")          # now everything fits
    assert row["wide"] == "" and not old.exists() and "note" not in row


def test_a_packet_at_the_wide_name_that_is_not_this_packets_companion_is_kept(tmp_path, capsys):
    """A packet that only carries the generic first line may be another brief's own packet, written with --out
    NAME.wide.md. It is neither removed nor replaced; the row says so."""
    project(tmp_path, "Allow six in store.py:13\n", {**FILES, **MANY_USERS})
    other = tmp_path / "PREFETCH.wide.md"
    for needs_wide in (False, True):
        other.write_text(packet.MARKER + "\nanother brief's own packet\n", encoding="utf-8")
        more = ["--max-bytes", "5000", "--wide-bytes", "30000"] if needs_wide else ["--max-bytes", "60000"]
        code, row, _ = fetch(tmp_path, capsys, "--for", "slice", *more)
        assert code == 0 and row["ok"] and row["wide"] == ""
        assert other.read_text(encoding="utf-8") == packet.MARKER + "\nanother brief's own packet\n"
        assert str(other) in row["note"]


def test_a_brief_whose_out_is_another_briefs_wide_name_is_refused_in_one_batch(tmp_path, capsys):
    root = project(tmp_path, "unused\n", {**FILES, **MANY_USERS})
    for brief, text in (("one.md", "Allow six in store.py:13\n"), ("two.md", "Check desk.py:1\n")):
        (tmp_path / brief).write_text(text, encoding="utf-8")
    for first, second in (("a.wide.md", "a.md"), ("a.md", "a.wide.md")):
        rows = [{"root": str(root), "brief": str(tmp_path / "one.md"), "out": str(tmp_path / first), "for": "slice"},
                {"root": str(root), "brief": str(tmp_path / "two.md"), "out": str(tmp_path / second), "for": "slice"}]
        listing = tmp_path / "list.jsonl"
        listing.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
        with pytest.raises(SystemExit) as stop:
            packet.main(["--list-file", str(listing)])
        assert stop.value.code == 2
        assert "a.wide.md" in capsys.readouterr().err
        assert not (tmp_path / "a.md").exists() and not (tmp_path / "a.wide.md").exists()


def test_a_brief_written_to_a_wide_name_by_an_earlier_command_is_kept(tmp_path, capsys):
    root = project(tmp_path, "Check desk.py:1\n", {**FILES, **MANY_USERS})
    assert packet.main(["--root", str(root), "--brief", str(tmp_path / "brief.md"), "--out", str(tmp_path / "a.wide.md"), "--for", "slice"]) == 0
    capsys.readouterr()
    theirs = (tmp_path / "a.wide.md").read_bytes()
    (tmp_path / "brief.md").write_text("Allow six in store.py:13\n", encoding="utf-8")
    for more in (["--max-bytes", "60000"], ["--max-bytes", "5000", "--wide-bytes", "30000"]):
        code = packet.main(["--root", str(root), "--brief", str(tmp_path / "brief.md"), "--out", str(tmp_path / "a.md"), "--for", "slice", *more])
        row = json.loads(capsys.readouterr().out)[0]
        assert code == 0 and row["wide"] == "" and (tmp_path / "a.wide.md").read_bytes() == theirs


def test_a_file_that_is_not_a_packet_is_never_replaced_by_the_wide_one(tmp_path, capsys):
    project(tmp_path, "Allow six in store.py:13\n")
    mine = tmp_path / "PREFETCH.wide.md"
    mine.write_text("my notes\n", encoding="utf-8")
    code, row, _ = fetch(tmp_path, capsys, "--for", "slice")
    assert code == 1 and "not a packet" in row["error"] and mine.read_text(encoding="utf-8") == "my notes\n"


def test_a_secret_is_not_fetched_as_a_doc_or_a_user(tmp_path, capsys):
    project(tmp_path, "Allow six in store.py:13\n", {**FILES, "secrets/notes.md": "add_parcel hunter2\n", "credentials.py": "add_parcel('hunter2')\n"})
    _, _, text = fetch(tmp_path, capsys, "--for", "job")
    assert "hunter2" not in text


# ---- one wider packet from what a reader said was missing ----------------------------------------------------------

def answer(tmp_path, asked, status="needs_context"):
    (tmp_path / "answer.md").write_text(json.dumps({
        "status": status, "answer": "", "evidence": [], "proposed_edits": [], "uncertainties": [],
        "missing_context": [{"symbol_or_range": a, "reason": "to be sure"} for a in asked]}), encoding="utf-8")
    return str(tmp_path / "answer.md")


def test_what_a_reader_asked_for_is_added_to_the_next_packet(tmp_path, capsys):
    project(tmp_path, "Allow six in store.py:13\n")
    _, row, text = fetch(tmp_path, capsys, "--for", "slice", "--missing-from", answer(tmp_path, ["rain()", "docs/weather.md:1", "the `melt` function"]))
    named = section(text, "The code the brief names")
    assert "def add_parcel" in named and "def rain():" in named and "Rain is measured daily." in named
    assert "`melt`" in section(text, "Not found")                          # said plainly, so nobody asks a third time
    assert row["ok"]


def test_an_answer_that_asked_for_nothing_is_refused(tmp_path, capsys):
    project(tmp_path, "Allow six in store.py:13\n")
    code, row, _ = fetch(tmp_path, capsys, "--for", "slice", "--missing-from", answer(tmp_path, [], "complete"))
    assert code == 1 and "asked for nothing" in row["error"]


# ---- which answers may widen a packet: only a needs_context answer, and one its run accepted -----------------------

ASKS = {"status": "needs_context", "answer": "", "evidence": [], "proposed_edits": [], "uncertainties": [],
        "missing_context": [{"symbol_or_range": "rain()", "reason": "to be sure"}]}
STRICT = json.dumps(ASKS)
PROSE = "Here is what I found.\n" + STRICT + "\nThat is all."


def launched(folder, *rows, end="\n"):
    """results.jsonl as run_oneshot.py writes it: one JSON object a line, appended."""
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "results.jsonl").write_bytes(("\n".join(json.dumps(r) for r in rows) + end).encode("utf-8"))


def receipt(folder, name, text=None, ok=True, status="needs_context", run="r1", **more):
    """A row for NAME as run_oneshot.py --contract records it. With text, the answer is written and its bytes recorded."""
    folder.mkdir(parents=True, exist_ok=True)
    row = {"packet": "in/" + name.removesuffix(".answer.md") + ".md", "answer": "out/" + name, "ok": ok, "run_id": run,
           "packet_path": str(folder.parent / "in" / (name.removesuffix(".answer.md") + ".md")), "answer_name": name}
    if text is not None:
        data = text.encode("utf-8")
        (folder / name).write_bytes(data)
        row |= {"answer_bytes": len(data), "answer_sha256": hashlib.sha256(data).hexdigest()}
    if ok:
        row["contract"] = {"ok": True, "errors": [], "warnings": [], "status": status}
    return row | more


def recovery(folder, name, accepted=True, obj=None):
    """An answer of prose around one object, the object saved beside it, and the row of a run that did or did not
    accept it with --accept-embedded-json."""
    side = folder / name.replace(".answer.md", ".recovered.json")
    side.parent.mkdir(parents=True, exist_ok=True)
    side.write_text(json.dumps(obj if obj is not None else ASKS, indent=2) + "\n", encoding="utf-8")
    contract = {"ok": accepted, "errors": [] if accepted else ["answer is not a single JSON object"], "warnings": [],
                "status": "needs_context" if accepted else None, "recoverable": True, "recovered_file": "out/" + side.name}
    if accepted:
        contract["recovered"] = True
    row = receipt(folder, name, PROSE, ok=accepted) | {"contract": contract}
    return row if accepted else row | {"error": "answer is not a single JSON object"}


def widen(tmp_path, capsys, path):
    code, row, text = fetch(tmp_path, capsys, "--for", "slice", "--missing-from", str(path))
    return code, row, "def rain():" in section(text, "The code the brief names")


def refused(tmp_path, capsys, path, words):
    code, row, grew = widen(tmp_path, capsys, path)
    print("PROOF_REACHED", flush=True)
    assert (code, grew) == (1, False) and words in row.get("error", ""), row
    capsys.readouterr()                               # the marker, so that the next run's row is read alone


def test_a_strict_answer_a_person_gave_widens_whole_or_fenced(tmp_path, capsys):
    project(tmp_path, "Allow six in store.py:13\n")
    for text in (STRICT, "```json\n" + json.dumps(ASKS, indent=1) + "\n```\n", "\ufeff" + STRICT + "\r\n"):
        (tmp_path / "mine.md").write_text(text, encoding="utf-8", newline="")
        code, row, grew = widen(tmp_path, capsys, tmp_path / "mine.md")
        assert (code, grew) == (0, True), row


def test_an_answer_a_person_gave_must_be_a_whole_needs_context_contract(tmp_path, capsys):
    """Without a receipt nothing shows a run accepted it: prose around an object, another status and any shape the
    reader contract refuses are refused, each saying why."""
    project(tmp_path, "Allow six in store.py:13\n")
    bad = {"prose": (PROSE, "--accept-embedded-json"),
           "complete": (json.dumps(ASKS | {"status": "complete", "answer": "done"}), "asked for nothing"),
           "cannot_answer": (json.dumps(ASKS | {"status": "cannot_answer"}), "asked for nothing"),
           "asked nothing": (json.dumps(ASKS | {"missing_context": []}), "asked for nothing"),
           "no status": (json.dumps({k: v for k, v in ASKS.items() if k != "status"}), "status"),
           "no reason": (json.dumps(ASKS | {"missing_context": [{"symbol_or_range": "rain()"}]}), "reason"),
           "not finite": (STRICT[:-1] + ', "x": 1e999}', "not one JSON object"),
           "two keys": (STRICT[:-1] + ', "status": "needs_context"}', "not one JSON object"),
           "cut short": (STRICT[:-5], "not one JSON object"),
           "two objects": (STRICT + "\n" + STRICT, "not one JSON object"),
           "open fence": ("```json\n" + STRICT + "\n", "--accept-embedded-json"),     # Bare would recover it
           "prose with brackets": ("See [the notes] first.\n" + STRICT, "--accept-embedded-json"),
           "answer not text": (json.dumps(ASKS | {"answer": None}), "answer"),
           "lines backwards": (json.dumps(ASKS | {"evidence": [{"file": "store.py", "claim": "x", "start_line": 3, "end_line": 2}]}), "evidence"),
           "line a bool": (json.dumps(ASKS | {"evidence": [{"file": "store.py", "claim": "x", "start_line": True, "end_line": 2}]}), "evidence"),
           "edit without text": (json.dumps(ASKS | {"proposed_edits": [{"file": "store.py", "rationale": "x", "start_line": 1, "end_line": 1}]}), "replacement"),
           "blank uncertainty": (json.dumps(ASKS | {"uncertainties": [" "]}), "uncertainties"),
           "list as text": (json.dumps(ASKS | {"evidence": "none"}), "evidence")}
    for text, words in bad.values():
        (tmp_path / "mine.md").write_text(text, encoding="utf-8")
        refused(tmp_path, capsys, tmp_path / "mine.md", words)


def test_an_answer_its_run_accepted_widens_and_a_changed_or_failed_one_does_not(tmp_path, capsys):
    project(tmp_path, "Allow six in store.py:13\n")
    out = tmp_path / "out"
    launched(out, receipt(out, "batch.answer.md", STRICT))
    assert widen(tmp_path, capsys, out / "batch.answer.md")[::2] == (0, True)
    (out / "batch.answer.md").write_text(STRICT + " ", encoding="utf-8")                      # changed after its run
    refused(tmp_path, capsys, out / "batch.answer.md", "sha256")
    cases = {"bytes as text": ([receipt(out, "batch.answer.md", STRICT) | {"answer_bytes": str(len(STRICT))}], "answer_bytes"),
             "no run id": ([{k: v for k, v in receipt(out, "batch.answer.md", STRICT).items() if k != "run_id"}], "run_id"),
             "one run twice": ([receipt(out, "batch.answer.md", STRICT), receipt(out, "batch.answer.md", STRICT)], "two receipts"),
             "names disagree": ([receipt(out, "batch.answer.md", STRICT) | {"answer": "out/other.answer.md"}], "answer_name"),
             "no bytes recorded": ([{k: v for k, v in receipt(out, "batch.answer.md", STRICT).items() if k != "answer_sha256"}], "answer_sha256"),
             "complete": ([receipt(out, "batch.answer.md", STRICT, status="complete")], "asked for nothing"),
             "no contract": ([{k: v for k, v in receipt(out, "batch.answer.md", STRICT).items() if k != "contract"}], "--contract"),
             "later failure": ([receipt(out, "batch.answer.md", STRICT),
                                receipt(out, "batch.answer.md", ok=False, run="r2", error="not started: usage limit")], "not started"),
             "later legacy failure": ([{"packet": "in/batch.md", "answer": "out/batch.answer.md", "ok": True, "contract": {"ok": True, "status": "needs_context"}},
                                       {"packet": "in/batch.md", "ok": False, "error": "timed out"}], "timed out")}
    for rows, words in cases.values():
        launched(out, *rows)
        refused(tmp_path, capsys, out / "batch.answer.md", words)


def test_a_broken_log_or_a_run_artefact_never_falls_back_to_a_persons_answer(tmp_path, capsys):
    project(tmp_path, "Allow six in store.py:13\n")
    out = tmp_path / "out"
    good = receipt(out, "batch.answer.md", STRICT)
    (out / "mine.md").write_text(STRICT, encoding="utf-8")
    launched(out, receipt(out, "other.answer.md", STRICT))                                   # about another answer only
    assert widen(tmp_path, capsys, out / "mine.md")[::2] == (0, True)
    for log, words in ((json.dumps(good) + '\n{"packet": "in/x.md", "ok": tr\n', "results.jsonl line 2"),
                       (json.dumps(good), "torn"), (json.dumps(good) + '\n["not a row"]\n', "results.jsonl line 2")):
        (out / "results.jsonl").write_bytes(log.encode("utf-8"))
        for path in (out / "batch.answer.md", out / "mine.md"):
            refused(tmp_path, capsys, path, words)
    launched(out, good)
    (out / "0a1b2c.part").write_text(STRICT, encoding="utf-8")                                # set aside by a rerun
    refused(tmp_path, capsys, out / "0a1b2c.part", "run artefact")


def test_a_recovered_object_widens_only_while_the_last_run_of_its_answer_accepted_it(tmp_path, capsys):
    project(tmp_path, "Allow six in store.py:13\n")
    out = tmp_path / "out"
    answer_md, side = out / "batch.answer.md", out / "batch.recovered.json"
    launched(out, recovery(out, "batch.answer.md"))
    for path in (answer_md, side):
        assert widen(tmp_path, capsys, path)[::2] == (0, True)
    launched(out, recovery(out, "batch.answer.md", accepted=False))                            # recoverable, not accepted
    for path in (answer_md, side):
        refused(tmp_path, capsys, path, "failed")
    first = recovery(out, "batch.answer.md")
    launched(out, first, receipt(out, "batch.answer.md", STRICT, run="r2"))                     # a later plain run retires it
    side.write_text(json.dumps(ASKS) + "\n", encoding="utf-8")
    refused(tmp_path, capsys, side, "did not accept")
    assert widen(tmp_path, capsys, answer_md)[::2] == (0, True)
    launched(out, recovery(out, "batch.answer.md"), receipt(out, "batch.answer.md", ok=False, run="r2", error="limit"))
    for path in (answer_md, side):
        refused(tmp_path, capsys, path, "limit")
    (out / "results.jsonl").unlink()
    refused(tmp_path, capsys, side, "no run accepted")


def test_a_recovered_object_must_be_the_one_outer_object_of_its_answer_with_the_same_types(tmp_path, capsys):
    project(tmp_path, "Allow six in store.py:13\n")
    out = tmp_path / "out"
    inner = ASKS | {"missing_context": [{"symbol_or_range": "tidy()", "reason": "x"}]}
    outer = ASKS | {"confidence": 1, "detail": inner}
    for name, side in (("an object nested inside it", inner),
                       ("1.0 for 1", outer | {"confidence": 1.0}),
                       ("true for 1", outer | {"confidence": True})):
        row = recovery(out, "batch.answer.md", obj=side)
        text = "Prose first.\n" + json.dumps(outer) + "\nProse after."
        data = text.encode("utf-8")
        (out / "batch.answer.md").write_bytes(data)
        launched(out, row | {"answer_bytes": len(data), "answer_sha256": hashlib.sha256(data).hexdigest()})
        refused(tmp_path, capsys, out / "batch.recovered.json", "not the object")


def test_paths_a_run_wrote_relative_to_its_own_folder_are_matched_from_anywhere(tmp_path, capsys, monkeypatch):
    project(tmp_path, "Allow six in store.py:13\n")
    out = tmp_path / "out"
    launched(out, recovery(out, "batch.answer.md"))
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)
    for path in (out / "batch.answer.md", out / "batch.recovered.json"):
        assert widen(tmp_path, capsys, path)[::2] == (0, True)


def old_receipt(out, text, **more):
    """A row as Bare Agents 2.8.7 writes it: run_id and answer_bytes, but no digest and no answer_name."""
    data = text.encode("utf-8")
    (out / "batch.answer.md").write_bytes(data)
    return {"packet": "in/batch.md", "answer": "out/batch.answer.md", "ok": True, "answer_bytes": len(data), "run_id": "r1",
            "contract": {"ok": True, "errors": [], "warnings": [], "status": "needs_context"}} | more


def test_an_old_receipt_with_no_digest_widens_and_says_so(tmp_path, capsys):
    project(tmp_path, "Allow six in store.py:13\n")
    out = tmp_path / "out"
    out.mkdir()
    for text in (STRICT, "```json\n" + STRICT + "\n```\n"):
        launched(out, old_receipt(out, text))                                                  # Bare Agents 2.8.7
        code, _, grew = widen(tmp_path, capsys, out / "batch.answer.md")
        assert (code, grew) == (0, True)
        assert "no answer digest" in (tmp_path / "PREFETCH.md").read_text(encoding="utf-8")
    launched(out, {k: v for k, v in old_receipt(out, STRICT).items() if k not in ("answer_bytes", "run_id")})   # older
    assert widen(tmp_path, capsys, out / "batch.answer.md")[::2] == (0, True)
    for rows, words in (([old_receipt(out, STRICT)], None),
                        ([old_receipt(out, STRICT), old_receipt(out, STRICT)], "two receipts"),
                        ([old_receipt(out, STRICT), old_receipt(out, STRICT, run_id="r2", ok=False, error="max_tokens")], "max_tokens"),
                        ([old_receipt(out, STRICT, run_id="")], "run_id"),
                        ([old_receipt(out, STRICT, packet_path=str(out))], "answer_sha256")):
        launched(out, *rows)
        if words is None:                                                                      # changed after its run
            (out / "batch.answer.md").write_text(STRICT + " ", encoding="utf-8")
            words = "answer_bytes"
        refused(tmp_path, capsys, out / "batch.answer.md", words)


def test_another_spelling_of_a_runs_file_is_still_that_runs_file(tmp_path, capsys):
    """On a disk that ignores case, SMALL.ANSWER.MD is small.answer.md: its failed run and its rejected recovery still
    decide. On a disk that keeps case apart they are two files, and the other one is a person's answer."""
    project(tmp_path, "Allow six in store.py:13\n")
    out = tmp_path / "out"
    launched(out, receipt(out, "small.answer.md", STRICT))
    blind = (out / "SMALL.ANSWER.MD").exists()
    if not blind:
        (out / "SMALL.ANSWER.MD").write_text(STRICT, encoding="utf-8")
    assert widen(tmp_path, capsys, out / "SMALL.ANSWER.MD")[::2] == (0, True)                  # accepted, or a person's own
    launched(out, receipt(out, "small.answer.md", STRICT), receipt(out, "small.answer.md", ok=False, run="r2", error="max_tokens"))
    if blind:
        refused(tmp_path, capsys, out / "SMALL.ANSWER.MD", "max_tokens")
    else:
        assert widen(tmp_path, capsys, out / "SMALL.ANSWER.MD")[::2] == (0, True)
    launched(out, recovery(out, "small.answer.md", accepted=False))
    if blind:
        refused(tmp_path, capsys, out / "SMALL.RECOVERED.JSON", "failed")
    else:
        (out / "SMALL.RECOVERED.JSON").write_text(STRICT, encoding="utf-8")
        refused(tmp_path, capsys, out / "SMALL.RECOVERED.JSON", "no run accepted")         # any case of the suffix
    (out / "0A1B2C.PART").write_text(STRICT, encoding="utf-8")
    refused(tmp_path, capsys, out / "0A1B2C.PART", "run artefact")


def test_a_recovered_object_named_in_another_folder_is_not_the_one_beside_its_answer(tmp_path, capsys):
    project(tmp_path, "Allow six in store.py:13\n")
    out, other = tmp_path / "out", tmp_path / "other"
    other.mkdir()
    for answer, side, widens in (("out/batch.answer.md", str(other / "batch.recovered.json"), False),
                                 ("out/batch.answer.md", "other/batch.recovered.json", False),
                                 (str(out / "batch.answer.md"), "out/batch.recovered.json", False),
                                 (str(out / "batch.answer.md"), str(out / "batch.recovered.json"), True),
                                 (str(other / "batch.answer.md"), str(other / "batch.recovered.json"), False),
                                 ("out/batch.answer.md", "out/batch.recovered.json", True)):
        row = recovery(out, "batch.answer.md")
        launched(out, row | {"answer": answer, "contract": row["contract"] | {"recovered_file": side}})
        for path in (out / "batch.answer.md", out / "batch.recovered.json"):
            if widens:
                assert widen(tmp_path, capsys, path)[::2] == (0, True), (answer, side)
            else:
                refused(tmp_path, capsys, path, "not shown to be one pair")


def test_a_refused_answer_leaves_the_packet_as_it_was(tmp_path, capsys):
    project(tmp_path, "Allow six in store.py:13\n")
    assert fetch(tmp_path, capsys, "--for", "slice")[0] == 0
    before = (tmp_path / "PREFETCH.md").read_bytes()
    (tmp_path / "mine.md").write_text(PROSE, encoding="utf-8")
    refused(tmp_path, capsys, tmp_path / "mine.md", "--accept-embedded-json")
    assert (tmp_path / "PREFETCH.md").read_bytes() == before


# ---- a brief in plain words ------------------------------------------------------------------------------------------

def test_a_brief_that_names_only_a_function_finds_its_file(tmp_path, capsys):
    project(tmp_path, "`add_parcel` should take a sixth parcel.\n")
    _, _, text = fetch(tmp_path, capsys, "--for", "slice")
    assert "def add_parcel(shelf, name):" in section(text, "The code the brief names")
    assert "found by the name in the brief" in text


def test_a_function_named_beside_a_file_is_fetched_too(tmp_path, capsys):
    files = {**FILES, "van.py": "class Van:\n    def pack(self, box):\n        return [box]\n", "case.py": "class Case:\n    def pack(self):\n        return 0\n",
             "crate.py": "class Crate:\n    def pack(self):\n        return 1\n"}
    project(tmp_path, "desk.py gives nothing back. Look in `Van.pack` and fix it.\n", files)
    _, row, text = fetch(tmp_path, capsys, "--for", "slice")
    named = section(text, "The code the brief names")
    assert "def receive(shelf, label):" in named and "def pack(self, box):" in named
    assert row["files"] == ["desk.py", "van.py"]                            # the class says which of the three it is


def test_a_brief_in_plain_words_is_searched_and_says_so(tmp_path, capsys, ):
    project(tmp_path, "The shelf says it is full too early when a parcel is put on it.\n")
    os.environ["PREFETCH_MODEL_DIR"] = str(tmp_path / "no-model")           # keywords alone, on every machine
    try:
        _, _, text = fetch(tmp_path, capsys, "--for", "slice")
    finally:
        del os.environ["PREFETCH_MODEL_DIR"]
    assert "def add_parcel(shelf, name):" in section(text, "The code the brief names")
    assert "names no file, so a search chose" in text


def test_many_slices_in_one_command_read_the_project_once(tmp_path, monkeypatch, capsys):
    import around
    root = project(tmp_path, "Allow six in store.py:13\n")
    lines = []
    for name, brief in (("a", "store.py:13"), ("b", "desk.py:6"), ("c", "weather.py:2")):
        (tmp_path / f"{name}.md").write_text(f"Fix {brief}\n", encoding="utf-8")
        lines.append(json.dumps({"root": str(root), "brief": str(tmp_path / f"{name}.md"), "out": str(tmp_path / f"{name}-packet.md"), "for": "slice"}))
    (tmp_path / "list.jsonl").write_text("\n".join(lines), encoding="utf-8")
    made = []
    real = around.Project
    monkeypatch.setattr(around, "Project", lambda *a: made.append(1) or real(*a))
    assert packet.main(["--list-file", str(tmp_path / "list.jsonl")]) == 0
    rows = json.loads(capsys.readouterr().out)
    assert len(made) == 1 and rows[0]["uses"] == ["desk.py"] and rows[1]["calls"] == ["store.py:10 add_parcel"]


def test_a_file_that_changed_between_two_slices_is_read_again(tmp_path):
    root = project(tmp_path, "Allow six in store.py:13\n").resolve()
    batch = packet.Batch()
    item = packet.check_item({"root": str(root), "brief": str(tmp_path / "brief.md"), "out": str(tmp_path / "P.md"), "commands": [], "span": 30, "max_bytes": None,
                              "tests": list(packet.DEFAULT_TESTS), "for": "slice"})
    clock = lambda: __import__("datetime").datetime.now(__import__("datetime").timezone.utc)
    assert packet.make_packet(0, item, clock, batch)["ok"]
    write(root, {"store.py": "import os\n\n\n" + STORE})
    assert packet.make_packet(0, item, clock, batch)["ok"]
    named = section((tmp_path / "P.md").read_text(encoding="utf-8"), "The code the brief names")
    assert "   10  def add_parcel" not in named and "   13  def add_parcel" in named


def test_keywords_only_loads_no_model(tmp_path, monkeypatch, capsys):
    import meaning_packet
    monkeypatch.setattr(meaning_packet, "default_models", lambda: (_ for _ in ()).throw(AssertionError("a model was looked for")))
    project(tmp_path, "The shelf says it is full too early when a parcel is put on it.\n")
    code, _, text = fetch(tmp_path, capsys, "--for", "slice", "--keywords-only")
    assert code == 0 and "by keywords alone" in text


def test_a_setting_the_function_reads_is_shown(tmp_path, capsys):
    project(tmp_path, "Allow six in store.py:13\n")
    _, row, text = fetch(tmp_path, capsys, "--for", "slice")
    assert "LIMIT = 5" in section(text, "What it calls and reads") and "store.py:2 LIMIT" in row["calls"]


def test_options_that_need_for_are_refused_without_it(tmp_path, capsys):
    project(tmp_path, "Allow six in store.py:13\n")
    for extra in (["--wide-bytes", "50000"], ["--missing-from", "x.md"]):
        try:
            fetch(tmp_path, capsys, *extra)
        except SystemExit as exc:
            assert exc.code == 2
        else:
            raise AssertionError("not refused")


FORGED = 'Wider packet of: "a.md"'


def test_a_primary_that_quotes_the_wide_line_in_its_evidence_is_not_taken_for_a_companion(tmp_path, capsys):
    """The ownership line is read only where this script puts it, the second line. A brief's own packet at a.wide.md
    whose code or --command quotes that line word for word is still another brief's packet."""
    files = {**FILES, **MANY_USERS, "alpha.py": f"WIDE = '{FORGED}'\n\n\ndef alpha():\n    return WIDE\n"}
    root = project(tmp_path, "Check alpha.py:1\n", files)
    for more in (["--command", FORGED], []):
        target = tmp_path / "a.wide.md"
        target.unlink(missing_ok=True)
        assert packet.main(["--root", str(root), "--brief", str(tmp_path / "brief.md"), "--out", str(target), "--for", "slice", *more]) == 0
        capsys.readouterr()
        theirs = target.read_bytes()
        assert FORGED.encode() in theirs
        (tmp_path / "two.md").write_text("Allow six in store.py:13\n", encoding="utf-8")
        for sizes in (["--max-bytes", "60000"], ["--max-bytes", "5000", "--wide-bytes", "30000"]):
            assert packet.main(["--root", str(root), "--brief", str(tmp_path / "two.md"), "--out", str(tmp_path / "a.md"), "--for", "slice", *sizes]) == 0
            row = json.loads(capsys.readouterr().out)[0]
            assert row["wide"] == "" and target.read_bytes() == theirs and str(target) in row["note"]


def test_a_name_with_a_backtick_still_finds_its_own_wider_packet(tmp_path, capsys):
    project(tmp_path, "Allow six in store.py:13\n", {**FILES, **MANY_USERS})
    out = tmp_path / "odd`name.md"
    for sizes in (["--max-bytes", "5000", "--wide-bytes", "30000"], ["--max-bytes", "60000"]):
        assert packet.main(["--root", str(tmp_path / "repo"), "--brief", str(tmp_path / "brief.md"), "--out", str(out), "--for", "slice", *sizes]) == 0
        row = json.loads(capsys.readouterr().out)[0]
        assert "note" not in row
    assert not (tmp_path / "odd`name.wide.md").exists()               # its own wider packet was known and removed


def test_an_empty_file_at_the_wide_name_is_not_taken_as_this_packets_own(tmp_path, capsys):
    project(tmp_path, "Allow six in store.py:13\n", {**FILES, **MANY_USERS})
    empty = tmp_path / "PREFETCH.wide.md"
    empty.write_bytes(b"")
    code, row, _ = fetch(tmp_path, capsys, "--for", "slice", "--max-bytes", "60000")
    assert code == 0 and empty.exists() and empty.read_bytes() == b"" and str(empty) in row["note"]

def test_a_wider_packet_that_a_fixed_size_read_would_cut_inside_a_character_is_still_its_own(tmp_path, capsys):
    """Whose wider packet a file is comes from its first two lines alone. Evidence further on, in any language, does not
    decide it, even where a read of the first 8,192 bytes would end inside a character."""
    users = {f"part{i:03}.py": "from store import add_parcel\nvalue = add_parcel(1, 2)  # " + "測試用文字" * 29 + "\n" for i in range(48)}
    root = project(tmp_path, "Allow six in store.py:13\n", {**FILES, **users})
    cut = 0
    for n in range(4):                                # each longer name moves the evidence one byte along
        out = tmp_path / ("a" + "b" * n + ".md")
        for sizes in (["--max-bytes", "3000", "--wide-bytes", "80000"], ["--max-bytes", "80000"]):
            assert packet.main(["--root", str(root), "--brief", str(tmp_path / "brief.md"), "--out", str(out), "--for", "slice", *sizes]) == 0
            row = json.loads(capsys.readouterr().out)[0]
            if row["wide"]:
                raw = Path(row["wide"]).read_bytes()
                assert len(raw) > 8192
                try:
                    raw[:8192].decode("utf-8")
                except UnicodeDecodeError:
                    cut += 1
        print("PROOF_REACHED", flush=True)
        assert "note" not in row and not packet.wide_path(out).exists(), (n, row)     # its own, known and removed
        capsys.readouterr()                           # the marker, so that the next run's row is read alone
    assert cut                                        # at least one name put byte 8,192 inside a character

def test_a_header_line_cut_short_names_no_owner(tmp_path):
    path = tmp_path / "a.wide.md"
    head = f"{packet.MARKER}\n{packet.WIDE_OF}{json.dumps('a.md')}"
    for body, owner in ((head + "\n", "a.md"), (head, None), (head + " " * 8192 + "\n", None)):
        path.write_bytes(body.encode("utf-8"))
        assert packet.companion_of(path) == owner, body[-20:]



# ---- regressions found after row 9 r2: other spellings, receipt paths, CRLF companions, batch aliases -------------

@pytest.mark.skipif(os.name != "nt", reason="Windows opens one file under these other spellings")
def test_another_windows_spelling_of_a_runs_file_still_meets_its_receipt(tmp_path, capsys):
    """A trailing dot or space and the ::$DATA stream name the same file on Windows. Each must meet the receipt the
    true name meets: a failed last run, a recovery the run did not accept, a run artefact."""
    project(tmp_path, "Allow six in store.py:13\n")
    out = tmp_path / "out"
    launched(out, receipt(out, "batch.answer.md", STRICT), receipt(out, "batch.answer.md", ok=False, run="r2", error="max_tokens"))
    for spelling in ("batch.answer.md.", "batch.answer.md ", "batch.answer.md::$DATA"):
        refused(tmp_path, capsys, str(out / "batch.answer.md")[:-len("batch.answer.md")] + spelling, "max_tokens")
    launched(out, recovery(out, "batch.answer.md", accepted=False))
    for spelling in ("batch.recovered.json.", "batch.recovered.json::$DATA"):
        refused(tmp_path, capsys, str(out) + os.sep + spelling, "failed")
    (out / "0a1b2c.part").write_text(STRICT, encoding="utf-8")
    refused(tmp_path, capsys, str(out) + os.sep + "0a1b2c.part.", "run artefact")


def test_a_path_a_receipt_names_is_compared_as_text_and_never_looked_up(tmp_path, capsys, monkeypatch):
    """recovered_file and answer come from results.jsonl, which another program writes. A full path there that is not
    this folder is refused from its text: nothing on disk or on a network is asked about it."""
    project(tmp_path, "Allow six in store.py:13\n")
    out = tmp_path / "out"
    far = "//nohost.invalid/share/out/"
    row = recovery(out, "batch.answer.md")
    launched(out, row | {"answer": far + "batch.answer.md", "contract": row["contract"] | {"recovered_file": far + "batch.recovered.json"}})
    asked, real_stat = [], os.stat

    def stat(p, *a, **k):
        asked.append(str(p))
        return real_stat(p, *a, **k)
    monkeypatch.setattr(os, "stat", stat)
    refused(tmp_path, capsys, out / "batch.recovered.json", "not shown to be one pair")
    monkeypatch.undo()
    assert not [p for p in asked if "nohost" in p], asked


def test_a_wider_packet_given_crlf_line_ends_is_still_its_own(tmp_path, capsys):
    """is_packet reads a packet whose line ends a tool turned into CRLF; whose wider packet it is is read the same way."""
    project(tmp_path, "Allow six in store.py:13\n", {**FILES, **MANY_USERS})
    _, row, _ = fetch(tmp_path, capsys, "--for", "slice", "--max-bytes", "5000", "--wide-bytes", "30000")
    wide = Path(row["wide"])
    wide.write_bytes(wide.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    assert packet.companion_of(wide) == "PREFETCH.md"
    _, row, _ = fetch(tmp_path, capsys, "--for", "slice", "--max-bytes", "60000")
    print("PROOF_REACHED", flush=True)
    assert row["wide"] == "" and not wide.exists() and "note" not in row


@pytest.mark.skipif(os.name != "nt", reason="Windows drops a trailing dot from a file name")
def test_a_batch_item_cannot_replace_another_items_wider_packet_by_another_spelling(tmp_path, capsys):
    project(tmp_path, "Allow six in store.py:13\n", {**FILES, **MANY_USERS})
    (tmp_path / "two.md").write_text("Check desk.py:1\n", encoding="utf-8")
    root = tmp_path / "repo"
    listing = tmp_path / "list.jsonl"
    listing.write_text(json.dumps({"root": str(root), "brief": str(tmp_path / "brief.md"), "out": str(tmp_path / "a.md"),
                                   "for": "slice", "max_bytes": 5000, "wide_bytes": 30000}) + "\n"
                       + json.dumps({"root": str(root), "brief": str(tmp_path / "two.md"), "out": str(tmp_path / "a.wide.md.")}) + "\n",
                       encoding="utf-8")
    packet.main(["--list-file", str(listing)])
    rows = json.loads(capsys.readouterr().out)
    print("PROOF_REACHED", flush=True)
    assert rows[0]["ok"] and rows[0]["wide"] and not rows[1]["ok"] and "would both write" in rows[1]["error"]
    assert packet.companion_of(tmp_path / "a.wide.md") == "a.md"


# ---- a range the brief names, and lookups more than one hop out --------------------------------------------------

def test_a_named_range_is_shown_exactly_with_for_and_still_gets_its_surroundings(tmp_path, capsys):
    project(tmp_path, "Look at store.py:12-14 only\n")
    code, row, text = fetch(tmp_path, capsys, "--for", "slice", "--span", "1")
    named = section(text, "The code the brief names")
    assert code == 0 and "`store.py` lines 12-14 of" in named
    assert "clean = tidy(name)" in named and 'raise ValueError("full")' in named
    assert "def add_parcel" not in named and "return shelf" not in named     # not widened to the whole function
    assert row["uses"] == ["desk.py"] and "def tidy(name):" in section(text, "What it calls and reads")


def test_a_named_range_is_shown_exactly_with_for_when_packet_runs_as_a_script(tmp_path):
    # Run as a script, packet.py is the module __main__ and around.py imports a second copy of it as `packet`.
    root = project(tmp_path, "Look at store.py:12-14 only\n")
    env = {**os.environ, "PREFETCH_MODEL_DIR": str(tmp_path / "no-model")}
    done = subprocess.run([sys.executable, "-I", "-B", str(SCRIPTS / "packet.py"), "--root", str(root), "--brief", str(tmp_path / "brief.md"), "--for", "slice"],
                          capture_output=True, encoding="utf-8", env=env)
    assert done.returncode == 0, done.stderr
    named = section((tmp_path / "PREFETCH.md").read_text(encoding="utf-8"), "The code the brief names")
    assert "`store.py` lines 12-14 of" in named
    assert "def add_parcel" not in named and "return shelf" not in named     # not widened to the whole function


CHAIN = {
    **FILES,
    "store.py": STORE.replace("return name.strip().lower()", "return squash(name).lower()"),
    "text.py": "def squash(words):\n    return ' '.join(words.split())\n",
    "front.py": "from desk import receive\n\n\ndef open_door(shelf):\n    return receive(shelf, 'A')\n",
    "street.py": "from front import open_door\n\n\ndef knock(shelf):\n    return open_door(shelf)\n",
}


def test_without_depth_only_the_nearest_users_and_calls_are_fetched(tmp_path, capsys):
    project(tmp_path, "Allow six in store.py:13\n", CHAIN)
    _, row, text = fetch(tmp_path, capsys, "--for", "slice")
    assert "open_door" not in text and "def squash" not in text and "hops out" not in text
    assert "depth" not in row and "hops" not in row


def test_depth_two_adds_who_uses_the_users_and_what_the_called_code_calls(tmp_path, capsys):
    project(tmp_path, "Allow six in store.py:13\n", CHAIN)
    code, row, text = fetch(tmp_path, capsys, "--for", "slice", "--depth", "2")
    assert code == 0
    assert "return add_parcel(shelf, label)" in section(text, "Who uses it\n")
    users = section(text, "Who uses it, 2 hops out")
    assert "`front.py` (2 hops out, by name: uses `receive`)" in users and "return receive(shelf, 'A')" in users
    calls = section(text, "What it calls and reads, 2 hops out")
    assert "`text.py` `squash` (2 hops out, by name: reached from `tidy`)" in calls and "def squash(words):" in calls
    assert "knock" not in text                                              # three hops out
    assert "--depth 2:" in text and "do not prove who calls what" in " ".join(text.split("## The code")[0].split())
    assert row["depth"] == 2 and row["not_followed"] == []
    assert row["hops"] == [{"distance": 1, "uses": ["desk.py"], "calls": ["store.py:5 tidy", "store.py:2 LIMIT"], "left_out": 0},
                           {"distance": 2, "uses": ["front.py"], "calls": ["text.py:1 squash"], "left_out": 0}]


def test_each_further_hop_is_labelled_with_its_distance(tmp_path, capsys):
    project(tmp_path, "Allow six in store.py:13\n", CHAIN)
    _, row, text = fetch(tmp_path, capsys, "--for", "job", "--depth", "4")
    assert "return open_door(shelf)" in section(text, "Who uses it, 3 hops out")
    assert "## Who uses it, 4 hops out" not in text                         # nothing uses knock: no empty section
    assert [h["uses"] for h in row["hops"]] == [["desk.py"], ["front.py"], ["street.py"], []]
    assert text.index("## Tests that already touch it") < text.index("## Who uses it, 2 hops out")   # the nearest evidence first


def test_code_that_calls_itself_in_a_circle_is_not_followed_round_again(tmp_path, capsys):
    files = {"ring.py": "def ping(n):\n    return pong(n - 1)\n\n\ndef pong(n):\n    return ping(n - 1) if n else 0\n",
             "use.py": "from ring import ping\n\n\ndef start():\n    return ping(3)\n"}
    project(tmp_path, "Fix ring.py:2\n", files)
    code, row, text = fetch(tmp_path, capsys, "--for", "slice", "--depth", "4")
    assert code == 0 and "## Who uses it, " not in text and "## What it calls and reads, " not in text
    assert [h["uses"] for h in row["hops"]] == [["ring.py", "use.py"], [], [], []]
    assert [h["calls"] for h in row["hops"]] == [["ring.py:5 pong"], [], [], []]


def test_further_hops_stay_inside_the_size_limit_and_say_what_had_no_room(tmp_path, capsys):
    far = {f"far{i:02}.py": f"from desk import receive\n\n\ndef far{i}(s):\n    return receive(s, '{'x' * 150}')\n" for i in range(30)}
    project(tmp_path, "Allow six in store.py:13\n", {**CHAIN, **far})
    _, row, text = fetch(tmp_path, capsys, "--for", "slice", "--depth", "2", "--max-bytes", "5000", "--wide-bytes", "40000")
    assert len(text.encode()) <= 5000
    assert "return add_parcel(shelf, label)" in text and "def tidy" in text and "test_full" in text
    assert row["hops"][1]["left_out"] > 0 and "who uses it, 2 hops out:" in section(text, "Not included")
    assert "far29" in Path(row["wide"]).read_text(encoding="utf-8")


def test_names_past_the_limit_for_one_hop_are_not_followed_and_the_row_says_so(tmp_path, capsys, monkeypatch):
    import around
    monkeypatch.setattr(around, "FOLLOW", 2)
    desks = {f"desk{i}.py": f"from store import add_parcel\n\n\ndef receive{i}(shelf):\n    return add_parcel(shelf, 'x')\n" for i in range(5)}
    project(tmp_path, "Allow six in store.py:13\n", {**FILES, **desks})
    _, row, _ = fetch(tmp_path, capsys, "--for", "slice", "--depth", "2")
    assert row["not_followed"] == ["2 hops out: 4 more users were not followed (the limit is 2 names a hop)"]


def test_a_list_file_line_can_set_the_depth(tmp_path, capsys):
    root = project(tmp_path, "Allow six in store.py:13\n", CHAIN)
    line = {"root": str(root), "brief": str(tmp_path / "brief.md"), "out": str(tmp_path / "PREFETCH.md"), "for": "slice", "depth": 2}
    (tmp_path / "list.jsonl").write_text(json.dumps(line) + "\n", encoding="utf-8")
    assert packet.main(["--list-file", str(tmp_path / "list.jsonl")]) == 0
    row = json.loads(capsys.readouterr().out)[0]
    assert row["depth"] == 2 and row["hops"][1]["uses"] == ["front.py"]
