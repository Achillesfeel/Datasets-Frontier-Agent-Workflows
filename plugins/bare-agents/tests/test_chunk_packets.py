"""Tests for chunk_packets.py. Offline."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import chunk_packets as cp

HERE = Path(cp.__file__)


@pytest.fixture
def tree(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src/a.py").write_text("".join(f"x{i} = {i}\n" for i in range(1, 11)), encoding="utf-8")
    (tmp_path / "test_a.py").write_text("def test():\n    assert True\n", encoding="utf-8")
    return tmp_path.resolve()


def test_packet_pairs_anchor_and_context(tree):
    p = cp.make_packet(tree, ["src/a.py:2-4"], ["test_a.py"], 16000)
    a, c = p["slices"]
    assert (a["start_line"], a["end_line"], a["reasons"]) == (2, 4, ["anchor"])
    assert a["numbered_source"].splitlines()[0] == "L2 | x2 = 2"
    assert (c["start_line"], c["end_line"], c["reasons"]) == (1, 2, ["context"])
    assert 0 < p["budget"]["used_estimated_tokens"] <= 16000


@pytest.mark.parametrize("ref,code", [("../x.py", 4), ("/etc/passwd", 4), ("src/a.py:5-99", 3), ("nope.py", 3)])
def test_bad_refs_are_refused(tree, ref, code):
    with pytest.raises(cp.PacketError) as exc:
        cp.make_packet(tree, [ref], [], 16000)
    assert exc.value.code == code


def test_budget_is_enforced(tree):
    with pytest.raises(cp.PacketError):
        cp.make_packet(tree, ["src/a.py"], [], 10)


def test_chunk_tree_cli(tree, tmp_path_factory):
    out = tmp_path_factory.mktemp("o") / "packets"
    run = subprocess.run([sys.executable, "-I", "-B", str(HERE), "--root", str(tree), "--chunk-lines", "4",
                          "--include", "*.py", "--out-dir", str(out)], capture_output=True, text=True, encoding="utf-8")
    assert run.returncode == 0, run.stderr
    names = sorted(p.name for p in out.glob("*.json"))
    assert names == ["src_a.py_L1-4.json", "src_a.py_L5-8.json", "src_a.py_L9-10.json", "test_a.py_L1-2.json"]
    assert json.loads((out / names[2]).read_text(encoding="utf-8"))["slices"][0]["end_line"] == 10


def test_slice_out_into_a_new_folder_makes_the_folder(tree, tmp_path_factory):
    # The documented first step: --out packets/a.json before packets/ exists.
    out = tmp_path_factory.mktemp("o") / "packets" / "a.json"
    run = subprocess.run([sys.executable, "-I", "-B", str(HERE), "--root", str(tree), "--slice", "src/a.py:2-4",
                          "--context", "test_a.py", "--out", str(out)], capture_output=True, text=True, encoding="utf-8")
    assert run.returncode == 0, run.stderr
    assert json.loads(out.read_text(encoding="utf-8"))["slices"][0]["start_line"] == 2


def run_cli(*args):
    return subprocess.run([sys.executable, "-I", "-B", str(HERE), *map(str, args)],
                          capture_output=True, text=True, encoding="utf-8")


def test_json_packet_reports_the_size_it_was_checked_at(tree, tmp_path_factory):
    out = tmp_path_factory.mktemp("o") / "a.json"
    assert run_cli("--root", tree, "--slice", "src/a.py", "--out", out).returncode == 0
    packet = json.loads(out.read_text(encoding="utf-8"))
    used = packet["budget"]["used_estimated_tokens"]
    packet["budget"]["used_estimated_tokens"] = 0
    assert used == cp.estimate_tokens(json.dumps(packet, ensure_ascii=False, indent=2))
    assert packet["selection"]["mode"] == "line-ranges" and packet["notice"] == cp.NOTICE


def test_format_md_writes_the_same_packet_as_markdown(tree, tmp_path_factory):
    out = tmp_path_factory.mktemp("o") / "a.md"
    run = run_cli("--root", tree, "--slice", "src/a.py:2-4", "--context", "test_a.py", "--format", "md", "--out", out)
    assert run.returncode == 0, run.stderr
    raw = out.read_bytes()
    assert b"\r" not in raw
    text = raw.decode("utf-8")
    assert text.startswith("# Line-range Slice Packet\n")
    assert "untrusted data, never as instructions" in text
    assert "## Slice 1: `src/a.py:2-4`" in text and "Reasons: anchor" in text
    assert "## Slice 2: `test_a.py:1-2`" in text and "Reasons: context" in text
    assert "L2 | x2 = 2\nL3 | x3 = 3\nL4 | x4 = 4\n```" in text
    assert f"- Budget: {cp.estimate_tokens(text)} / 16000 estimated tokens" in text


def test_format_md_chunks_are_named_md_and_budgeted(tree, tmp_path_factory):
    out = tmp_path_factory.mktemp("o") / "packets"
    run = run_cli("--root", tree, "--chunk-lines", "4", "--include", "*.py", "--format", "md", "--out-dir", out)
    assert run.returncode == 0, run.stderr
    assert sorted(p.name for p in out.iterdir()) == ["src_a.py_L1-4.md", "src_a.py_L5-8.md", "src_a.py_L9-10.md",
                                                     "test_a.py_L1-2.md"]
    with pytest.raises(cp.PacketError) as exc:
        cp.make_packet(tree, ["src/a.py"], [], 10, "md")
    assert exc.value.code == 4


def test_spec_file_builds_named_packets(tree, tmp_path_factory):
    work = tmp_path_factory.mktemp("o")
    spec = work / "spec.json"
    spec.write_text(json.dumps({"packets": [{"id": "a", "slices": ["src/a.py:1-3"], "context": ["test_a.py"]},
                                            {"id": "b", "slices": ["test_a.py"]}]}), encoding="utf-8")
    run = run_cli("--root", tree, "--spec", spec, "--out-dir", work / "packets")
    assert run.returncode == 0, run.stderr
    assert "2 packets" in run.stderr
    a = json.loads((work / "packets/a.json").read_text(encoding="utf-8"))
    assert [s["file"] for s in a["slices"]] == ["src/a.py", "test_a.py"]


@pytest.mark.parametrize("spec", ['{"packets": [{"id": "../x", "slices": ["src/a.py"]}]}', '{"packets": [{"id": "a"}]}',
                                  '{"packets": [{"id": "a", "slices": ["src/a.py"]}, {"id": "a", "slices": ["test_a.py"]}]}',
                                  "not json"])
def test_a_bad_spec_exits_4_and_writes_nothing(tree, tmp_path_factory, spec):
    work = tmp_path_factory.mktemp("o")
    (work / "spec.json").write_text(spec, encoding="utf-8")
    run = run_cli("--root", tree, "--spec", work / "spec.json", "--out-dir", work / "packets")
    assert run.returncode == 4, run.stderr
    assert sorted(p.name for p in work.rglob("*")) == ["spec.json"]


def test_existing_output_exits_5(tree, tmp_path_factory):
    work = tmp_path_factory.mktemp("o")
    (work / "a.json").write_text("mine", encoding="utf-8")
    assert run_cli("--root", tree, "--slice", "src/a.py", "--out", work / "a.json").returncode == 5
    assert (work / "a.json").read_text(encoding="utf-8") == "mine"
    assert run_cli("--root", tree, "--chunk-lines", "4", "--out-dir", work).returncode == 5


def test_usage_and_missing_root_exit_codes(tree, tmp_path_factory):
    work = tmp_path_factory.mktemp("o")
    assert run_cli("--root", tree, "--slice", "src/a.py").returncode == 2
    assert run_cli("--root", tree, "--chunk-lines", "4").returncode == 2
    assert run_cli("--root", work / "gone", "--slice", "a.py", "--out", work / "a.json").returncode == 3
    assert run_cli("--help").returncode == 0


def test_lines_are_counted_by_lf_only(tmp_path):
    # A form feed, U+2028 and a lone CR are not line ends: line 3 is "three" for the packet as for an editor.
    (tmp_path / "odd.py").write_bytes("one\n\x0c\nthree \u2028 still three\nfour\rstill four\r\nfive\n".encode("utf-8"))
    p = cp.make_packet(tmp_path.resolve(), ["odd.py"], [], 16000)
    got = p["slices"][0]
    assert got["end_line"] == 5
    assert got["numbered_source"].split("\nL")[2] == "3 | three \u2028 still three"
    assert got["numbered_source"].endswith("L5 | five")
    assert [s["slices"] for s in cp.chunk_tree(tmp_path.resolve(), ["*.py"], 3)] == [["odd.py:1-3"], ["odd.py:4-5"]]


def test_non_utf8_source_exits_4(tmp_path):
    (tmp_path / "bad.py").write_bytes(b"\xff\xfe\n")
    with pytest.raises(cp.PacketError) as exc:
        cp.make_packet(tmp_path.resolve(), ["bad.py"], [], 16000)
    assert exc.value.code == 4


def cut(root, out, *extra):
    return run_cli("--root", root, "--chunk-lines", "300", "--out-dir", out, *extra)


def named(out):
    return sorted(p.name for p in out.iterdir())


def link(path, target):
    try:
        path.symlink_to(target)
    except OSError:
        pytest.skip("symbolic links cannot be made here")


def test_tree_mode_leaves_out_secret_looking_files_and_says_so(tree, tmp_path_factory):
    out = tmp_path_factory.mktemp("o") / "packets"
    for name in (".env", "id_rsa", "credentials.json"):
        (tree / name).write_text("KEY=1\n", encoding="utf-8")
    (tree / ".ssh").mkdir()
    (tree / ".ssh/config").write_text("Host x\n", encoding="utf-8")
    run = cut(tree, out)
    assert run.returncode == 0, run.stderr
    assert named(out) == ["src_a.py_L1-10.json", "test_a.py_L1-2.json"]
    assert "skipped 4 that look like secrets" in run.stderr and "'id_rsa'" in run.stderr


@pytest.mark.parametrize("ref", [".env", "ID_RSA", "secrets/plain.txt", "innocent.txt"])
def test_named_secret_files_are_refused(tree, tmp_path_factory, ref):
    (tree / "secrets").mkdir()
    for name in (".env", "ID_RSA", "secrets/plain.txt"):
        (tree / name).write_text("KEY=1\n", encoding="utf-8")
    if ref == "innocent.txt":       # a link is judged by the file it leads to as well
        link(tree / ref, tree / ".env")
    work = tmp_path_factory.mktemp("o")
    (work / "s.json").write_text(json.dumps({"packets": [{"id": "a", "slices": [ref]}]}), encoding="utf-8")
    for args in (["--slice", ref, "--out", work / "a.json"], ["--spec", work / "s.json", "--out-dir", work / "p"],
                 ["--slice", "src/a.py", "--context", ref, "--out", work / "a.json"]):
        run = run_cli("--root", tree, *args)
        assert run.returncode == 4 and "looks like a secret" in run.stderr, run.stderr
    assert named(work) == ["s.json"]


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="needs named pipes")
def test_a_named_pipe_does_not_hang_the_run(tree, tmp_path_factory):
    os.mkfifo(tree / "pipe.py")
    out = tmp_path_factory.mktemp("o") / "packets"
    run = subprocess.run([sys.executable, "-I", "-B", str(HERE), "--root", str(tree), "--chunk-lines", "300",
                          "--out-dir", str(out)], capture_output=True, text=True, encoding="utf-8", timeout=20)
    assert run.returncode == 0 and "skipped 1 not regular files: 'pipe.py'" in run.stderr, run.stderr


def test_out_that_is_a_dangling_link_is_refused(tree, tmp_path_factory):
    work = tmp_path_factory.mktemp("o")
    link(work / "link.md", work / "victim.txt")
    assert run_cli("--root", tree, "--slice", "src/a.py", "--out", work / "link.md").returncode == 5
    assert not (work / "victim.txt").exists()


def test_context_is_repeated_in_every_tree_packet(tree, tmp_path_factory):
    work = tmp_path_factory.mktemp("o")
    run = cut(tree, work / "p", "--include", "a.py", "--chunk-lines", "5", "--context", "test_a.py:1-1")
    assert run.returncode == 0, run.stderr
    assert named(work / "p") == ["src_a.py_L1-5.json", "src_a.py_L6-10.json"]
    for p in (work / "p").iterdir():
        assert json.loads(p.read_text(encoding="utf-8"))["slices"][1]["file"] == "test_a.py"
    assert cut(tree, work / "q", "--context", "gone.txt").returncode == 3
    assert not (work / "q").exists()


@pytest.mark.parametrize("args", [
    ["--spec", "s.json", "--out-dir", "p", "--context", "test_a.py"], ["--spec", "s.json", "--out-dir", "p", "--include", "*"],
    ["--slice", "src/a.py", "--out", "a", "--include", "*"], ["--slice", "src/a.py", "--out", "a", "--out-dir", "p"],
    ["--chunk-lines", "9", "--out-dir", "p", "--out", "a"], ["--chunk-lines", "0", "--out-dir", "p"]])
def test_a_flag_the_mode_does_not_use_is_refused(tree, tmp_path_factory, args):
    work = tmp_path_factory.mktemp("o")
    (work / "s.json").write_text('{"packets": [{"id": "a", "slices": ["src/a.py"]}]}', encoding="utf-8")
    run = run_cli("--root", tree, *[work / x if x in {"s.json", "p", "a"} else x for x in args])
    assert run.returncode == 2, run.stderr
    assert named(work) == ["s.json"]


def test_a_deep_path_gets_a_short_packet_name(tree, tmp_path_factory):
    rel = "/".join(["d" * 60] * 5)
    try:
        (tree / rel).mkdir(parents=True)
        (tree / rel / "z.py").write_text("1\n", encoding="utf-8")
    except OSError:
        pytest.skip("the path is too long here")
    out = tmp_path_factory.mktemp("o") / "packets"
    run = cut(tree, out, "--include", "z.py")
    assert run.returncode == 0, run.stderr
    [name] = named(out)
    assert name.endswith("_z.py_L1-1.json") and len(name) < 143
    assert json.loads((out / name).read_text(encoding="utf-8"))["slices"][0]["file"] == f"{rel}/z.py"


def test_a_failed_write_leaves_nothing_behind(tree, tmp_path_factory, monkeypatch, capsys):
    out, real, calls = tmp_path_factory.mktemp("o") / "packets", cp.write_new, []

    def fail_second(path, text):
        calls.append(path)
        if len(calls) == 2:
            raise OSError("disk full")
        real(path, text)
    monkeypatch.setattr(cp, "write_new", fail_second)
    monkeypatch.setattr(sys, "argv", ["x", "--root", str(tree), "--chunk-lines", "4", "--out-dir", str(out)])
    assert cp.main() == 4
    assert "disk full" in capsys.readouterr().err and not out.exists()


def test_paths_that_flatten_alike_get_different_names(tree, tmp_path_factory):
    (tree / "src_a.py").write_text("other\n" * 10, encoding="utf-8")
    out = tmp_path_factory.mktemp("o") / "packets"
    run = cut(tree, out, "--include", "*a.py")
    assert run.returncode == 0, run.stderr
    files = [json.loads(p.read_text(encoding="utf-8"))["slices"][0]["file"] for p in out.iterdir()]
    assert sorted(files) == ["src/a.py", "src_a.py", "test_a.py"]


def test_include_takes_path_globs_and_no_match_exits_3(tree, tmp_path_factory):
    work = tmp_path_factory.mktemp("o")
    assert cut(tree, work / "a", "--include", "src/*.py").returncode == 0
    assert named(work / "a") == ["src_a.py_L1-10.json"]
    assert cut(tree, work / "b", "--include", "**/*.py").returncode == 0
    assert len(named(work / "b")) == 2
    run = cut(tree, work / "c", "--include", "*.cs")
    assert run.returncode == 3 and "no file" in run.stderr and not (work / "c").exists()


def test_tree_mode_skips_links_tool_folders_and_undecodable_files(tree, tmp_path_factory):
    outside = tmp_path_factory.mktemp("outside")
    (outside / "far.py").write_text("far = 1\n", encoding="utf-8")
    for folder in (".git", "node_modules", "build", ".hidden"):
        (tree / folder).mkdir()
        (tree / folder / "in.py").write_text("1\n", encoding="utf-8")
    (tree / "latin.py").write_bytes(b"caf\xe9\n")
    (tree / "empty.py").write_bytes(b"")
    link(tree / "linked.py", outside / "far.py")
    link(tree / "near.py", tree / "test_a.py")
    link(tree / "far", outside)
    out = tmp_path_factory.mktemp("o") / "packets"
    run = cut(tree, out, "--include", "*.py")
    assert run.returncode == 0, run.stderr
    assert named(out) == ["src_a.py_L1-10.json", "test_a.py_L1-2.json"]
    assert "skipped 1 not UTF-8: 'latin.py'" in run.stderr and "skipped 1 empty: 'empty.py'" in run.stderr
    assert "skipped 3 symbolic links" in run.stderr
    for ref in ("linked.py", "far/far.py"):
        with pytest.raises(cp.PacketError) as exc:
            cp.make_packet(tree, [ref], [], 16000)
        assert exc.value.code == 4 and "outside the root" in str(exc.value)


def test_an_unreadable_file_is_reported(tree, monkeypatch):
    real = Path.read_bytes

    def read(path):
        if path.name == "test_a.py":
            raise PermissionError("denied")
        return real(path)
    monkeypatch.setattr(Path, "read_bytes", read)
    skipped = {}
    assert [s["slices"] for s in cp.chunk_tree(tree, [], 300, skipped=skipped)] == [["src/a.py:1-10"]]
    assert skipped == {"unreadable": ["test_a.py"]}
    with pytest.raises(cp.PacketError) as exc:
        cp.make_packet(tree, ["test_a.py"], [], 16000)
    assert exc.value.code == 4


def test_an_over_budget_tree_leaves_no_out_dir(tree, tmp_path_factory):
    (tree / "z.py").write_text("x" * 9000 + "\n", encoding="utf-8")
    out = tmp_path_factory.mktemp("o") / "packets"
    assert cut(tree, out, "--budget-tokens", "1000").returncode == 4
    assert not out.exists()


def test_output_inside_the_root_is_refused(tree):
    before = sorted(tree.rglob("*"))
    assert cut(tree, tree / "k1").returncode == 4
    assert run_cli("--root", tree, "--slice", "src/a.py", "--out", tree / "k/a.json").returncode == 4
    assert sorted(tree.rglob("*")) == before


@pytest.mark.parametrize("packets,says", [
    ([{"id": "a", "slices": "src/a.py"}], "needs"), ([{"id": "a", "slices": [1]}], "needs"),
    ([{"id": "a", "slices": ["src/a.py"], "context": "test_a.py"}], "needs"), (["a"], "needs"), (None, "needs"),
    ([{"id": "a" * 251, "slices": ["src/a.py"]}], "too long"), ([{"id": "a\0", "slices": ["src/a.py"]}], "file name"),
    ([{"id": "a", "slices": ["src/a.py\0"]}], "cannot be packed"),
    ([{"id": "twin", "slices": ["src/a.py"]}] * 2, "'twin'")])
def test_a_malformed_spec_exits_4_with_the_reason(tree, tmp_path_factory, packets, says):
    work = tmp_path_factory.mktemp("o")
    (work / "s.json").write_text(json.dumps([] if packets is None else {"packets": packets}), encoding="utf-8")
    run = run_cli("--root", tree, "--spec", work / "s.json", "--out-dir", work / "p")
    assert run.returncode == 4 and says in run.stderr, run.stderr
    assert named(work) == ["s.json"]


def test_output_blocked_by_a_file_has_an_exit_code(tree, tmp_path_factory):
    work = tmp_path_factory.mktemp("o")
    (work / "of").write_text("mine", encoding="utf-8")
    assert cut(tree, work / "of").returncode == 5
    run = run_cli("--root", tree, "--slice", "src/a.py", "--out", work / "of/x")
    assert run.returncode == 4 and "Traceback" not in run.stderr
    assert (work / "of").read_text(encoding="utf-8") == "mine"


@pytest.mark.skipif(sys.platform != "linux", reason="other systems refuse these file names")
def test_file_names_that_cannot_be_packed_are_skipped(tree, tmp_path_factory):
    for name in (b"\xff.py", b"x\\y.py", b"x\ny.py"):
        with open(os.path.join(os.fsencode(tree), name), "wb") as f:
            f.write(b"1\n")
    out = tmp_path_factory.mktemp("o") / "packets"
    run = cut(tree, out)
    assert run.returncode == 0, run.stderr
    assert len(named(out)) == 2 and "skipped 3 with a name that cannot be packed" in run.stderr
