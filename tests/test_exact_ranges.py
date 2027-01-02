"""Long named lines keep their text through the normal packet and read paths."""
from contextlib import closing
from io import StringIO
from pathlib import Path
import sqlite3
import subprocess
import sys

import pytest
from test_it_works import shop

SCRIPTS = Path(__file__).resolve().parents[1] / "plugins/frontier-loadout/scripts"


@pytest.fixture
def wide_source(tmp_path):
    root = tmp_path / "project"
    root.mkdir()
    line = '    value = "' + "é" * 3500 + "required-tail-終" + '"'
    oversized_line = '    another = "' + "z" * 30_000 + "oversized-tail" + '"'
    source = root / "example.py"
    source.write_text(
        "def example():\n" + line + "\n" + oversized_line + "\n# "
        + "x" * 1_000_000 + "\n",
        encoding="utf-8",
    )
    assert source.stat().st_size > 1_000_000
    return root, line


def pack(root, packet, *arguments):
    subprocess.run(
        [sys.executable, "-B", str(SCRIPTS / "pack.py"), str(root), *arguments,
         "--out", str(packet)],
        check=True, capture_output=True, timeout=20,
    )
    return packet.read_text(encoding="utf-8")


def test_pack_exact_range_preserves_the_full_wide_line(wide_source, tmp_path):
    root, line = wide_source
    packet = pack(root, tmp_path / "exact.md", "example.py:2-2")
    assert f"## example.py:2-2\n2  {line}\n" in packet


def test_pack_exact_range_is_kept_when_a_wider_preview_also_matches(wide_source, tmp_path):
    root, line = wide_source
    packet = pack(root, tmp_path / "mixed.md", "example.py", "example.py:2-2", "--max", "4000")
    assert f"## example.py:2-2\n2  {line}\n" in packet
    assert "oversized-tail" not in packet


def test_pack_over_budget_exact_range_explains_the_cut(wide_source, tmp_path):
    root, _ = wide_source
    packet = pack(root, tmp_path / "clipped.md", "example.py:3-3", "--max", "3000")
    assert "## example.py:3-3\n3  " in packet
    assert "cut here" in packet and "--max 3000" in packet
    assert "oversized-tail" not in packet


def test_pack_ordinary_preview_keeps_its_short_line_limit(wide_source, tmp_path):
    root, line = wide_source
    packet = pack(root, tmp_path / "preview.md", "example.py")
    assert "2  " + line[:2000] + "\n" in packet
    assert "required-tail-終" not in packet


@pytest.mark.parametrize(
    ("selector", "error"),
    [
        ("missing.txt:1-1", "no project file named"),
        ("source files/missing sample.txt:1-1", "no project file named"),
        ("missing sample.txt:1-2", "no project file named"),
        ("example.py:0-1", "invalid line range"),
        ("example.py:2-1", "invalid line range"),
        ("example.py:1-", "invalid line range"),
        ("example.py:2-5", "has 4 lines"),
    ],
)
def test_pack_invalid_selection_preserves_existing_packet(wide_source, tmp_path, selector, error):
    root, _ = wide_source
    saved = tmp_path / "existing.md"
    saved.write_text("previous packet\n", encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-B", str(SCRIPTS / "pack.py"), str(root),
         "example.py:1-1", selector, "--out", str(saved)],
        capture_output=True, text=True, encoding="utf-8", timeout=20,
    )
    assert result.returncode == 1
    assert error in result.stderr and selector in result.stderr
    assert saved.read_text(encoding="utf-8") == "previous packet\n"


@pytest.mark.parametrize("ranges", [
    ("example.py:1-2", "example.py:1-3"),
    ("example.py:1-3", "example.py:1-2"),
])
def test_pack_keeps_the_longest_range_with_the_same_start(wide_source, tmp_path, ranges):
    root, line = wide_source
    packet = pack(root, tmp_path / "combined.md", *ranges)
    assert "## example.py:1-3\n" in packet
    assert line in packet and "oversized-tail" in packet


def test_pack_resolves_native_paths_with_spaces(tmp_path):
    root = tmp_path / "sample project"
    source = root / "source files" / "source sample.txt"
    source.parent.mkdir(parents=True)
    source.write_text("selected marker\n", encoding="utf-8")
    for path in (source.relative_to(root), source):
        packet = pack(root, tmp_path / "selected.md", f"{path}:1-1")
        assert "1  selected marker" in packet


def test_pack_keeps_a_named_root_file_and_never_substitutes_a_qualified_path(tmp_path):
    root = tmp_path / "project"
    nested = root / "a" / "src"
    nested.mkdir(parents=True)
    (nested / "fees.py").write_text("nested marker\n", encoding="utf-8")
    (nested.parent / "fees.py").write_text("other nested marker\n", encoding="utf-8")
    source = root / "fees.py"
    source.write_text("root marker\n", encoding="utf-8")
    packet = tmp_path / "selected.md"
    for path in ("fees.py", "./fees.py", source):
        assert "1  root marker" in pack(root, packet, f"{path}:1-1")
    missing = root / "src" / "fees.py"
    for path in (missing, "src/fees.py", "./src/fees.py"):
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "pack.py"), str(root), f"{path}:1-1",
             "--out", str(packet)],
            capture_output=True, text=True, timeout=20,
        )
        assert result.returncode == 1 and "no project file named" in result.stderr
        assert "1  root marker" in packet.read_text(encoding="utf-8")
    assert "1  nested marker" in pack(root, packet, "a/src/fees.py:1-1")
    source.unlink()
    ambiguous = subprocess.run(
        [sys.executable, "-B", str(SCRIPTS / "pack.py"), str(root), "fees.py:1-1",
         "--out", str(packet)],
        capture_output=True, text=True, timeout=20,
    )
    assert ambiguous.returncode == 1 and "is ambiguous" in ambiguous.stderr
    assert "a/fees.py" in ambiguous.stderr and "a/src/fees.py" in ambiguous.stderr
    (nested.parent / "fees.py").unlink()
    assert "1  nested marker" in pack(root, packet, "fees.py:1-1")


def test_pack_prefers_a_matching_file_over_an_address(tmp_path):
    root = tmp_path / "project"
    root.mkdir()
    (root / "127.0.0.1").write_text("def address():\n    return 'address file marker'\n", encoding="utf-8")
    packet = pack(root, tmp_path / "selected.md", "127.0.0.1:2")
    assert "2      return 'address file marker'" in packet


def test_prefetch_reports_a_missing_range_and_searches_colon_number_query(shop):
    out = shop("prefetch", shop.root, "how the tax is worked out for localhost:8080")
    assert "# The code" in out and "return x // 10" in out
    for query in ("127.0.0.1:8080", "http://localhost:8080", "where is https://example.test:8080"):
        assert "packet  FAILED" not in shop("prefetch", shop.root, query), query
    saved = shop.tmp / "mixed-request.md"
    missing = "source files/missing sample.txt:1-1"
    out = shop("prefetch", shop.root, "tax.py:1-1", missing, "--out", saved, code=1)
    assert "packet  FAILED" in out
    packet = saved.read_text(encoding="utf-8")
    assert "no project file named" in packet and missing in packet
    assert "## tax.py:1-1" not in packet


def test_pack_each_preserves_packets_with_colliding_names(tmp_path):
    root = tmp_path / "project"
    root.mkdir()
    same = "same-" + "a" * 55
    case = "Case-" + "b" * 55
    natural_suffix = same[:58] + "-2"
    names = [same + "-first.txt", same + "-second.txt",
             case + "-first.txt", case.lower() + "-second.txt", "ordinary.txt",
             natural_suffix + "-source.txt"]
    markers = [f"unique-source-marker-{i}" for i in range(len(names))]
    for name, marker in zip(names, markers):
        (root / name).write_text(marker + "\n", encoding="utf-8")
    out = tmp_path / "packets"
    subprocess.run(
        [sys.executable, "-B", str(SCRIPTS / "pack.py"), str(root), "--each",
         *names, "--out", str(out)],
        check=True, capture_output=True, timeout=20,
    )
    packets = list(out.glob("*.md"))
    assert len({packet.name.casefold() for packet in packets}) == len(names)
    assert (out / "ordinary.txt.md").is_file()
    assert markers[-1] in (out / (natural_suffix + ".md")).read_text(encoding="utf-8")
    for marker in markers:
        assert sum(marker in packet.read_text(encoding="utf-8") for packet in packets) == 1


def test_lane_exact_reads_keep_wide_lines_within_the_reply_limit(wide_source, monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    import lane

    class Console(StringIO):
        def reconfigure(self, **kwargs):
            pass

    root, line = wide_source
    console = Console()
    with closing(sqlite3.connect(":memory:")) as database:
        database.execute("create table files(path text, stamp text)")
        held = object.__new__(lane.Held)
        held.root, held.db = root, database
        monkeypatch.setattr(lane, "post", lambda project, *, read: held.read(read))
        monkeypatch.setattr(sys, "stdout", console)
        monkeypatch.setattr(sys, "argv", [
            "lane.py", "read", str(root), "example.py:2-2", "example.py:3",
        ])
        lane.main()

    output = console.getvalue()
    assert f"== example.py:2-2\n2  {line}\n" in output
    assert "== example.py:3\n" in output
    assert "oversized-tail" not in output
    assert "cut here" in output and "pack.py" in output and "--max" in output
