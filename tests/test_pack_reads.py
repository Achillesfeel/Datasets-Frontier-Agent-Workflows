"""Packet creation reuses source reads and keeps line numbering."""
import io
from pathlib import Path
import runpy
import sys

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "plugins/frontier-loadout/scripts"


class Console(io.StringIO):
    def reconfigure(self, **kwargs):
        pass


def run_pack(monkeypatch, source, out, *args):
    source_reads = []
    open_path = Path.open

    def record_open(path, mode="r", *args, **kwargs):
        if path == source and "r" in mode:
            source_reads.append(mode)
        return open_path(path, mode, *args, **kwargs)

    monkeypatch.syspath_prepend(str(SCRIPTS))
    monkeypatch.setattr(Path, "open", record_open)
    monkeypatch.setattr(sys, "stdout", Console())
    monkeypatch.setattr(sys, "argv", [
        "pack.py", str(source.parent), *args, "--out", str(out)
    ])
    runpy.run_path(str(SCRIPTS / "pack.py"), run_name="__main__")
    return source_reads


def test_exact_packet_reuses_source_for_validation_and_rendering(monkeypatch, tmp_path):
    root = tmp_path / "project"
    root.mkdir()
    source = root / "source.txt"
    source.write_bytes(b"first\r\nsecond\nthird\n")
    packet = tmp_path / "selected.md"

    source_reads = run_pack(monkeypatch, source, packet, "source.txt:2-2", "source.txt:3-3")

    assert packet.read_text(encoding="utf-8") == (
        "# The code\n## source.txt:2-2\n2  second\n\n## source.txt:3-3\n3  third\n"
    )
    assert len(source_reads) == 1


@pytest.mark.parametrize(
    ("arguments", "expected"),
    [
        (("--fill", "20"), ["## source.txt:1-4\n1  first\n2  second\n3  third\ufffd\n4  "]),
        (("--cut", "2"), ["## source.txt:1-2\n1  first\n2  second",
                         "## source.txt:3-4\n3  third\ufffd\n4  "]),
    ],
)
def test_bulk_packets_read_each_file_once(monkeypatch, tmp_path, arguments, expected):
    root = tmp_path / "project"
    root.mkdir()
    source = root / "source.txt"
    source.write_bytes(b"first\r\nsecond\rthird\xff\n")
    (root / "binary.txt").write_bytes(b"\x00binary")
    out = tmp_path / "packets"

    source_reads = run_pack(monkeypatch, source, out, *arguments, "*.txt")

    assert [packet.read_text(encoding="utf-8") for packet in sorted(out.glob("*.md"))] == expected
    assert len(source_reads) == 1
