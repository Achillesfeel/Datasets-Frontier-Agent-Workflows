"""Tests for chunk_packets.py. Offline."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import chunk_packets as cp
import packet

SCRIPT = Path(__file__).resolve().parents[1] / "skills/datasets-frontier-prefetch/scripts/chunk_packets.py"


@pytest.fixture
def tree(tmp_path):
    root = tmp_path / "proj"
    (root / "src").mkdir(parents=True)
    (root / "src/a.py").write_text("".join(f"x{i} = {i}\n" for i in range(1, 11)), encoding="utf-8")
    (root / "test_a.py").write_text("def test():\n    assert True\n", encoding="utf-8")
    (root / "notes.md").write_text("one\ntwo\nthree\n", encoding="utf-8")
    return root


def run(capsys, *args):
    """(exit code, rows printed, stderr). A usage error is argparse's exit 2."""
    try:
        code = cp.main([str(a) for a in args])
    except SystemExit as exc:
        code = exc.code
    got = capsys.readouterr()
    return code, json.loads(got.out) if got.out.strip() else [], got.err


def test_tree_is_cut_into_parts_that_cover_every_line(tree, tmp_path, capsys):
    out = tmp_path / "packets"
    code, rows, err = run(capsys, "--root", tree, "--chunk-lines", 4, "--include", "*.py", "--out-dir", out)
    assert code == 0, err
    assert sorted(p.name for p in out.iterdir()) == [
        "src_a.py_L01-04.md", "src_a.py_L05-08.md", "src_a.py_L09-10.md", "test_a.py_L1-2.md"]
    *packets, summary = rows
    assert [(r["file"], r["start"], r["end"], r["part"], r["parts"]) for r in packets] == [
        ("src/a.py", 1, 4, 1, 3), ("src/a.py", 5, 8, 2, 3), ("src/a.py", 9, 10, 3, 3), ("test_a.py", 1, 2, 1, 1)]
    assert all(r["ok"] and r["bytes"] == Path(r["out"]).stat().st_size for r in packets)
    assert summary["summary"] is True and summary["ok"] is True
    assert (summary["files"], summary["packets"], summary["lines"]) == (2, 4, 12)
    assert summary["bytes"] == sum(r["bytes"] for r in packets)
    assert summary["largest_bytes"] == max(r["bytes"] for r in packets)

    middle = (out / "src_a.py_L05-08.md").read_text(encoding="utf-8")
    assert middle.splitlines()[0] == cp.MARKER
    assert packet.is_packet(out / "src_a.py_L05-08.md", cp.MARKER)
    assert "part 2 of 3" in middle
    assert "Previous part: `src_a.py_L01-04.md`" in middle and "Next part: `src_a.py_L09-10.md`" in middle
    assert "`src/a.py` lines 5-8 of 10" in middle
    # the same numbering packet.py writes
    assert packet.numbered([(n, f"x{n} = {n}") for n in range(5, 9)]) in middle
    assert "x4 = 4" not in middle and "x9 = 9" not in middle
    first, last = (out / "src_a.py_L01-04.md").read_text(encoding="utf-8"), (out / "src_a.py_L09-10.md").read_text(encoding="utf-8")
    assert "Previous part: none" in first and "Next part: none" in last
    assert "part 1 of 1" in (out / "test_a.py_L1-2.md").read_text(encoding="utf-8")


def test_without_include_every_text_file_is_cut(tree, tmp_path, capsys):
    code, rows, _ = run(capsys, "--root", tree, "--chunk-lines", 100, "--out-dir", tmp_path / "p")
    assert code == 0
    assert [r["file"] for r in rows[:-1]] == ["notes.md", "src/a.py", "test_a.py"]


def test_include_matches_a_name_or_a_path(tree, tmp_path, capsys):
    code, rows, _ = run(capsys, "--root", tree, "--chunk-lines", 100, "--include", "src/**", "--include", "*.md",
                        "--out-dir", tmp_path / "p")
    assert code == 0
    assert [r["file"] for r in rows[:-1]] == ["notes.md", "src/a.py"]


def test_context_is_repeated_at_the_top_of_every_chunk(tree, tmp_path, capsys):
    out = tmp_path / "packets"
    code, rows, err = run(capsys, "--root", tree, "--chunk-lines", 5, "--include", "a.py", "--context", "test_a.py",
                          "--context", "notes.md:2-3", "--out-dir", out)
    assert code == 0, err
    texts = [p.read_text(encoding="utf-8") for p in sorted(out.iterdir())]
    assert len(texts) == 2
    for text in texts:
        assert "`test_a.py` lines 1-2 of 2" in text and "`notes.md` lines 2-3 of 3" in text
        assert packet.numbered([(2, "two"), (3, "three")]) in text and "    1  one" not in text
        assert text.index("## Context") < text.index("## Part")
    assert rows[-1]["context"] == ["test_a.py:1-2", "notes.md:2-3"]


def test_slice_writes_one_packet_into_a_new_folder(tree, tmp_path, capsys):
    out = tmp_path / "new" / "a.md"
    code, rows, err = run(capsys, "--root", tree, "--slice", "src/a.py:2-4", "--slice", "notes.md", "--context", "test_a.py",
                          "--out", out)
    assert code == 0, err
    text = out.read_text(encoding="utf-8")
    assert text.splitlines()[0] == cp.MARKER
    assert "`src/a.py` lines 2-4 of 10" in text and "`notes.md` lines 1-3 of 3" in text
    assert packet.numbered([(2, "x2 = 2"), (3, "x3 = 3"), (4, "x4 = 4")]) in text and "x5 = 5" not in text
    assert text.index("## The lines asked for") < text.index("## Context") < text.index("`test_a.py` lines 1-2 of 2")
    (row,) = rows
    assert row["ok"] and row["out"] == str(out) and row["bytes"] == out.stat().st_size
    assert row["slices"] == ["src/a.py:2-4", "notes.md:1-3"] and row["context"] == ["test_a.py:1-2"] and row["lines"] == 8
    # its own packet is replaced; anything else is not
    assert run(capsys, "--root", tree, "--slice", "notes.md", "--out", out)[0] == 0
    assert "x2 = 2" not in out.read_text(encoding="utf-8")
    out.write_text("my notes\n", encoding="utf-8")
    code, rows, err = run(capsys, "--root", tree, "--slice", "notes.md", "--out", out)
    assert code == 2 and rows == [] and "not replaced" in err
    assert out.read_text(encoding="utf-8") == "my notes\n"


@pytest.mark.parametrize("ref,why", [
    ("../x.py", "outside"), ("/etc/passwd", "absolute"), ("src/a.py:5-99", "10 lines"), ("src/a.py:0-2", "10 lines"),
    ("src/a.py:4-2", "10 lines"), ("nope.py", "not found"), (".env", "secret"), ("secrets/k.py", "secret"), ("blob.bin", "binary")])
def test_a_bad_slice_or_context_is_refused_and_nothing_is_written(tree, tmp_path, capsys, ref, why):
    (tree / ".env").write_text("KEY=1\n", encoding="utf-8")
    (tree / "secrets").mkdir()
    (tree / "secrets/k.py").write_text("k = 1\n", encoding="utf-8")
    (tree / "blob.bin").write_bytes(b"\0\1\2")
    (tmp_path / "x.py").write_text("x = 1\n", encoding="utf-8")
    code, rows, err = run(capsys, "--root", tree, "--slice", ref, "--out", tmp_path / "a.md")
    assert code == 2 and rows == [] and why in err
    assert not (tmp_path / "a.md").exists()
    code, rows, err = run(capsys, "--root", tree, "--chunk-lines", 5, "--context", ref, "--out-dir", tmp_path / "p")
    assert code == 2 and rows == [] and why in err
    assert not (tmp_path / "p").exists()


def test_a_packet_over_max_bytes_is_refused_before_any_is_written(tree, tmp_path, capsys):
    out = tmp_path / "packets"
    code, rows, err = run(capsys, "--root", tree, "--chunk-lines", 10, "--include", "*.py", "--out-dir", out, "--max-bytes", 600)
    assert code == 2 and rows == []
    assert "--max-bytes" in err and "--chunk-lines" in err and "src/a.py" in err
    assert not out.exists()
    code, rows, err = run(capsys, "--root", tree, "--slice", "src/a.py", "--out", tmp_path / "a.md", "--max-bytes", 400)
    assert code == 2 and rows == [] and "--max-bytes" in err and not (tmp_path / "a.md").exists()
    # the context counts towards each packet
    assert run(capsys, "--root", tree, "--chunk-lines", 2, "--include", "notes.md", "--out-dir", out, "--max-bytes", 600)[0] == 0
    assert run(capsys, "--root", tree, "--chunk-lines", 2, "--include", "notes.md", "--context", "src/a.py", "--out-dir", tmp_path / "q",
               "--max-bytes", 600)[0] == 2


def test_refuses_to_write_inside_the_project(tree, tmp_path, capsys):
    code, rows, err = run(capsys, "--root", tree, "--chunk-lines", 5, "--out-dir", tree / "packets")
    assert code == 2 and rows == [] and "outside --root" in err and not (tree / "packets").exists()
    code, rows, err = run(capsys, "--root", tree, "--slice", "notes.md", "--out", tree / "a.md")
    assert code == 2 and rows == [] and "outside --root" in err and not (tree / "a.md").exists()
    assert run(capsys, "--root", tree, "--chunk-lines", 5, "--out-dir", tree)[0] == 2


def test_out_dir_must_be_new_or_empty(tree, tmp_path, capsys):
    out = tmp_path / "packets"
    out.mkdir()
    assert run(capsys, "--root", tree, "--chunk-lines", 5, "--out-dir", out)[0] == 0
    before = sorted(p.name for p in out.iterdir())
    code, rows, err = run(capsys, "--root", tree, "--chunk-lines", 3, "--out-dir", out)
    assert code == 2 and rows == [] and "new or empty" in err
    assert sorted(p.name for p in out.iterdir()) == before


def test_secrets_binaries_links_and_caches_are_left_out_and_counted(tree, tmp_path, capsys):
    (tree / ".env").write_text("KEY=1\n", encoding="utf-8")
    (tree / "id_rsa.py").write_text("k = 1\n", encoding="utf-8")
    (tree / ".ssh").mkdir()
    (tree / ".ssh/config.py").write_text("k = 1\n", encoding="utf-8")
    (tree / "node_modules").mkdir()
    (tree / "node_modules/m.py").write_text("m = 1\n", encoding="utf-8")
    (tree / "blob.py").write_bytes(b"\0\1\2\n")
    (tree / "empty.py").write_bytes(b"")
    try:
        (tree / "link.py").symlink_to(tree / "notes.md")
        links = 1
    except (OSError, NotImplementedError):
        links = 0
    out = tmp_path / "packets"
    code, rows, err = run(capsys, "--root", tree, "--chunk-lines", 50, "--out-dir", out)
    assert code == 0, err
    assert [r["file"] for r in rows[:-1]] == ["notes.md", "src/a.py", "test_a.py"]
    summary = rows[-1]
    assert (summary["secrets_skipped"], summary["binary_skipped"], summary["empty_skipped"], summary["links_skipped"]) == (3, 1, 1, links)
    assert "KEY=1" not in "".join(p.read_text(encoding="utf-8") for p in out.iterdir())


def test_packet_names_are_unique_and_never_look_secret(tmp_path, capsys):
    root = tmp_path / "proj"
    (root / "a").mkdir(parents=True)
    (root / "tokens").mkdir()
    (root / "a/b.py").write_text("one = 1\n", encoding="utf-8")
    (root / "a_b.py").write_text("two = 2\n", encoding="utf-8")
    if not (root / "A_B.py").exists():                 # one file with a_b.py where the volume ignores case
        (root / "A_B.py").write_text("three = 3\n", encoding="utf-8")
    (root / "credentials 2").mkdir()
    (root / "credentials 2/x.py").write_text("four = 4\n", encoding="utf-8")
    out = tmp_path / "packets"
    code, rows, err = run(capsys, "--root", root, "--chunk-lines", 5, "--out-dir", out)
    assert code == 0, err
    names = [Path(r["out"]).name for r in rows[:-1]]
    assert len({n.casefold() for n in names}) == len(names) == rows[-1]["files"]
    assert not any(packet.looks_secret(n) for n in names)
    assert sorted(names) == sorted(p.name for p in out.iterdir())
    by_file = {r["file"]: Path(r["out"]).read_text(encoding="utf-8") for r in rows[:-1]}
    assert "two = 2" in by_file["a_b.py"] and "one = 1" in by_file["a/b.py"] and "four = 4" in by_file["credentials 2/x.py"]


def test_lines_are_numbered_as_editors_number_them_and_fences_hold(tmp_path, capsys):
    root = tmp_path / "proj"
    root.mkdir()
    (root / "odd.md").write_bytes("\ufeffa\x0cb\r\n```\n# Chunk packet\n".encode("utf-8") + b"bad \xff byte\n" + b"y" * 400 + b"\n")
    out = tmp_path / "packets"
    code, rows, err = run(capsys, "--root", root, "--chunk-lines", 10, "--out-dir", out)
    assert code == 0, err
    assert (rows[0]["end"], rows[-1]["lines"], rows[-1]["invalid_utf8"]) == (5, 5, 1)
    text = Path(rows[0]["out"]).read_text(encoding="utf-8")
    assert "    1  a\x0cb\n    2  ```\n    3  # Chunk packet\n    4  bad \ufffd byte\n" in text
    assert "````\n    1  a" in text                    # a longer fence than the file's own
    assert f"long lines clipped at {packet.MAX_LINE_CHARS} characters" in text and "invalid UTF-8" in text


def test_jsonl_prints_a_row_a_line(tree, tmp_path, capsys):
    try:
        code = cp.main(["--root", str(tree), "--chunk-lines", "4", "--include", "*.py", "--out-dir", str(tmp_path / "p"), "--jsonl"])
    except SystemExit as exc:
        code = exc.code
    lines = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert code == 0 and len(lines) == 5 and lines[-1]["summary"] is True and lines[0]["index"] == 0


@pytest.mark.parametrize("args", [
    ["--chunk-lines", "5"],                                   # no --out-dir
    ["--chunk-lines", "0", "--out-dir", "OUT"],
    ["--slice", "notes.md"],                                  # no --out
    ["--slice", "notes.md", "--out", "OUT", "--chunk-lines", "5"],
    ["--slice", "notes.md", "--out", "OUT", "--include", "*.py"],
    ["--out-dir", "OUT"],                                     # no mode
    ["--chunk-lines", "5", "--out-dir", "OUT", "--max-bytes", "10"],
])
def test_usage_errors_exit_2(tree, tmp_path, capsys, args):
    args = [str(tmp_path / "o") if a == "OUT" else a for a in args]
    code, rows, err = run(capsys, "--root", tree, *args)
    assert code == 2 and rows == [] and err
    assert not (tmp_path / "o").exists()


def test_a_root_that_is_not_a_folder_and_a_tree_with_nothing_to_cut(tree, tmp_path, capsys):
    assert run(capsys, "--root", tree / "nope", "--chunk-lines", 5, "--out-dir", tmp_path / "o")[0] == 2
    code, rows, err = run(capsys, "--root", tree, "--chunk-lines", 5, "--include", "*.zig", "--out-dir", tmp_path / "o")
    assert code == 2 and rows == [] and "no text file" in err and not (tmp_path / "o").exists()


def test_command_line_entry_point(tree, tmp_path):
    base = [sys.executable, "-I", "-B", str(SCRIPT)]
    shown = subprocess.run(base + ["--help"], capture_output=True, text=True, encoding="utf-8")
    assert shown.returncode == 0 and "--chunk-lines" in shown.stdout and "--slice" in shown.stdout
    done = subprocess.run(base + ["--root", str(tree), "--chunk-lines", "4", "--include", "*.py", "--out-dir", str(tmp_path / "p")],
                          capture_output=True, text=True, encoding="utf-8")
    assert done.returncode == 0, done.stderr
    assert json.loads(done.stdout)[-1]["packets"] == 4
    bad = subprocess.run(base + ["--root", str(tree), "--slice", "nope.py", "--out", str(tmp_path / "a.md")],
                         capture_output=True, text=True, encoding="utf-8")
    assert bad.returncode == 2 and "not found" in bad.stderr and bad.stdout == ""


def link(at, target, folder=False):
    """Make a link, or skip the test where links cannot be made."""
    try:
        at.symlink_to(target, target_is_directory=folder)
    except (OSError, NotImplementedError):
        pytest.skip("links cannot be made here")


def test_a_named_pipe_is_skipped_and_counted_not_opened(tree, tmp_path):
    if not hasattr(os, "mkfifo"):
        pytest.skip("no named pipes here")
    os.mkfifo(tree / "src/pipe.py")
    done = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), "--root", str(tree), "--chunk-lines", "50",
                           "--out-dir", str(tmp_path / "p")], capture_output=True, text=True, encoding="utf-8", timeout=30)
    assert done.returncode == 0, done.stderr
    rows = json.loads(done.stdout)
    assert [r["file"] for r in rows[:-1]] == ["notes.md", "src/a.py", "test_a.py"]
    assert rows[-1]["special_skipped"] == 1


def test_a_long_path_gets_a_short_packet_name(tmp_path, capsys):
    root = tmp_path / "proj"
    deep = root.joinpath(*["d" * 50] * 6)
    try:
        deep.mkdir(parents=True)
        (deep / "f.py").write_text("x = 1\n", encoding="utf-8")
    except OSError:
        pytest.skip("this volume does not hold a path that long")
    (root / "n.md").write_text("a\n", encoding="utf-8")
    out = tmp_path / "packets"
    code, rows, err = run(capsys, "--root", root, "--chunk-lines", 5, "--out-dir", out)
    assert code == 0, err
    row = next(r for r in rows[:-1] if r["file"].endswith("/f.py"))
    name = Path(row["out"]).name
    assert len(name.encode()) <= cp.MAX_STEM + 40 and name.endswith("_f.py_L1-1.md")
    assert row["file"] == "/".join(["d" * 50] * 6 + ["f.py"])        # the row and the packet keep the whole path
    assert f"File: `{row['file']}`" in Path(row["out"]).read_text(encoding="utf-8")


def test_names_shorten_a_long_stem_and_ignore_case():
    names = cp.Names()
    tail = "/".join(["d" * 50] * 6 + ["f.py"])
    one, two = names.stem("a/" + tail), names.stem("b/" + tail)       # the same end, so only the hash differs
    assert one != two and max(len(one), len(two)) <= cp.MAX_STEM and one.endswith("_f.py")
    assert cp.Names().stem("a/" + tail) == one                         # the same name on every run
    assert cp.Names().stem("x" * cp.MAX_STEM) == "x" * cp.MAX_STEM     # a stem at the limit is kept whole
    names = cp.Names()
    assert names.stem("A/b.py").casefold() != names.stem("a_B.py").casefold()
    long_secret = cp.Names().stem("d" * 200 + "/id_rsa")
    assert len(long_secret) <= cp.MAX_STEM + 12 and not packet.looks_secret(long_secret + "_L1-1.md")


def test_a_linked_folder_is_skipped_and_counted(tree, tmp_path, capsys):
    (tmp_path / "elsewhere").mkdir()
    (tmp_path / "elsewhere/far.py").write_text("far = 1\n", encoding="utf-8")
    link(tree / "outside", tmp_path / "elsewhere", folder=True)
    link(tree / "again", tree / "src", folder=True)
    link(tree / "link.py", tree / "notes.md")
    out = tmp_path / "packets"
    code, rows, err = run(capsys, "--root", tree, "--chunk-lines", 50, "--out-dir", out)
    assert code == 0, err
    assert [r["file"] for r in rows[:-1]] == ["notes.md", "src/a.py", "test_a.py"]
    assert rows[-1]["links_skipped"] == 3
    assert "far = 1" not in "".join(p.read_text(encoding="utf-8") for p in out.iterdir())


def test_slice_and_context_follow_a_link_only_to_an_open_file_inside_the_root(tree, tmp_path, capsys):
    (tree / ".env.real").write_text("KEY=1\n", encoding="utf-8")
    (tmp_path / "far.md").write_text("far\n", encoding="utf-8")
    link(tree / "inn.md", tree / ".env.real")
    link(tree / "away.md", tmp_path / "far.md")
    link(tree / "same.md", tree / "notes.md")
    for ref, why in (("inn.md", "secret"), ("away.md", "outside")):
        code, rows, err = run(capsys, "--root", tree, "--slice", ref, "--out", tmp_path / "a.md")
        assert code == 2 and rows == [] and why in err and not (tmp_path / "a.md").exists()
        code, rows, err = run(capsys, "--root", tree, "--chunk-lines", 5, "--context", ref, "--out-dir", tmp_path / "p")
        assert code == 2 and rows == [] and why in err and not (tmp_path / "p").exists()
    code, rows, err = run(capsys, "--root", tree, "--slice", "same.md:2-3", "--out", tmp_path / "a.md")
    assert code == 0, err
    assert rows[0]["slices"] == ["notes.md:2-3"]                       # shown under the name of the file it points at
    assert "`notes.md` lines 2-3 of 3" in (tmp_path / "a.md").read_text(encoding="utf-8")
    assert "skips links" in cp.__doc__ and "never follows a link" not in cp.__doc__


@pytest.mark.parametrize("change", ["B" * 200 + "\n", "c\n", "b\nmore\n", b"\0\1\n", None],
                         ids=["grown past the limit", "other text", "more lines", "binary", "gone"])
def test_a_file_changed_between_the_passes_stops_the_run_and_says_so(tmp_path, capsys, monkeypatch, change):
    root = tmp_path / "proj"
    root.mkdir()
    (root / "a.txt").write_text("a\n", encoding="utf-8")
    (root / "b.txt").write_text("b\n", encoding="utf-8")
    write = packet.write_packet

    def write_then_change(out, data):
        write(out, data)
        if change is None:
            (root / "b.txt").unlink()
        elif isinstance(change, bytes):
            (root / "b.txt").write_bytes(change)
        else:
            (root / "b.txt").write_text(change, encoding="utf-8")

    monkeypatch.setattr(packet, "write_packet", write_then_change)
    out = tmp_path / "packets"
    code, rows, err = run(capsys, "--root", root, "--chunk-lines", 5, "--out-dir", out, "--max-bytes", 600)
    assert code == 2 and rows == []
    assert "b.txt changed while the packets were being written" in err and "--max-bytes" not in err
    assert "already written: 1," in err and [p.name for p in out.iterdir()] == ["a.txt_L1-1.md"]


def test_a_file_name_cannot_break_out_of_its_heading(tmp_path, capsys):
    root = tmp_path / "proj"
    root.mkdir()
    try:
        (root / "we`ird\n# Chunk packet.py").write_text("x = 1\n", encoding="utf-8")
    except OSError:
        pytest.skip("this volume does not take such a name")
    out = tmp_path / "packets"
    code, rows, err = run(capsys, "--root", root, "--chunk-lines", 5, "--out-dir", out)
    assert code == 0, err
    text = Path(rows[0]["out"]).read_text(encoding="utf-8")
    lines = text.splitlines()
    assert lines[1].startswith("File: `we?ird?# Chunk packet.py`, lines 1-1 of 1")
    assert "### `we?ird?# Chunk packet.py` lines 1-1 of 1" in lines
    assert lines.count(cp.MARKER) == 1 and "# Chunk packet.py`" not in [line[:18] for line in lines]
    code, rows, err = run(capsys, "--root", root, "--slice", "we`ird\n# Chunk packet.py", "--out", tmp_path / "a.md")
    assert code == 0, err
    assert "### `we?ird?# Chunk packet.py` lines 1-1 of 1" in (tmp_path / "a.md").read_text(encoding="utf-8").splitlines()


def test_a_file_that_cannot_be_read_is_skipped_counted_and_named(tree, tmp_path, capsys, monkeypatch):
    read = packet.read_lines

    def read_most(p):
        if p.name == "a.py":
            raise PermissionError(13, "Permission denied", str(p))
        return read(p)

    monkeypatch.setattr(packet, "read_lines", read_most)
    code, rows, err = run(capsys, "--root", tree, "--chunk-lines", 50, "--out-dir", tmp_path / "p")
    assert code == 0, err
    assert [r["file"] for r in rows[:-1]] == ["notes.md", "test_a.py"]
    assert rows[-1]["unreadable_skipped"] == 1 and rows[-1]["unreadable"] == ["src/a.py"] and rows[-1]["files"] == 2


def test_clipped_lines_are_counted_so_coverage_is_not_overstated(tmp_path, capsys):
    root = tmp_path / "proj"
    root.mkdir()
    (root / "min.js").write_text("x" * 5000 + "\nshort\n" + "y" * (packet.MAX_LINE_CHARS + 1) + "\n", encoding="utf-8")
    (root / "ok.js").write_text("z" * packet.MAX_LINE_CHARS + "\n", encoding="utf-8")
    code, rows, err = run(capsys, "--root", root, "--chunk-lines", 2, "--out-dir", tmp_path / "p")
    assert code == 0, err
    assert [(r["file"], r["clipped_lines"]) for r in rows[:-1]] == [("min.js", 1), ("min.js", 1), ("ok.js", 0)]
    assert rows[-1]["clipped_lines"] == 2 and rows[-1]["clipped_files"] == ["min.js"] and rows[-1]["lines"] == 4
    code, rows, err = run(capsys, "--root", root, "--slice", "min.js:1-2", "--context", "min.js:3-3", "--context", "ok.js",
                          "--out", tmp_path / "a.md")
    assert code == 0, err
    assert rows[0]["clipped_lines"] == 2
