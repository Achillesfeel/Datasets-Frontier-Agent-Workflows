import os
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path


PLUGIN = Path(__file__).resolve().parents[1] / "plugins" / "frontier-loadout"


def test_script_lookup_follows_earlier_skill_names_to_current_evidence():
    command = [sys.executable, "-B", str(PLUGIN / "scripts" / "db.py"), "--script"]
    earlier = subprocess.check_output([*command, "tracers"], encoding="utf-8")
    current = subprocess.check_output([*command, "frontier-loadout:bare-worker-ask"], encoding="utf-8")

    assert earlier == current
    assert "[script] trace.py" in current
    assert "Current skills: bare-worker-ask" in current
    assert "Earlier skill names: tracers" in current
    assert "Conditions: Ten questions on 17,747 files" in current
    assert "Record: research/EVIDENCE.md" in current
    burst = subprocess.check_output([*command, "burst"], encoding="utf-8")
    assert "[script] batch.py" in burst
    assert "[script] gh.py" in burst


def test_shipped_catalogue_lists_each_live_script_and_search_entry():
    wanted = sorted(path.name for path in (PLUGIN / "scripts").glob("*.py"))
    with sqlite3.connect((PLUGIN / "frontier.db").as_uri() + "?mode=ro", uri=True) as database:
        live = database.execute("select name from scripts where plugin='frontier-loadout' order by name").fetchall()
        indexed = database.execute("select title from everything where kind='script' order by title").fetchall()
        assert [row[0] for row in live] == wanted
        assert indexed == live
        assert not database.execute("pragma foreign_key_check").fetchall()


def test_prefetch_and_packet_lookups_link_to_the_current_proof():
    command = [sys.executable, "-B", str(PLUGIN / "scripts" / "db.py"), "--script"]
    prefetch = subprocess.check_output([*command, "prefetch.py"], encoding="utf-8")
    packet = subprocess.check_output([*command, "pack.py"], encoding="utf-8")
    assert "Each Prefetch request carries its own packet" in prefetch
    assert "research/EVIDENCE.md#prefetch-reports-partial-outcomes" in prefetch
    assert "research/EVIDENCE.md#bounded-lane-startup" in prefetch
    assert "research/EVIDENCE.md#exact-ranges-with-wide-lines" in packet
    assert "research/EVIDENCE.md#packing-without-repeated-reads" in packet
    assert "byte-identical packets" in packet


def test_preload_alias_and_full_text_link_to_the_new_speed_proof():
    command = [sys.executable, "-B", str(PLUGIN / "scripts" / "db.py")]
    preload = subprocess.check_output([*command, "--script", "frontier-loadout:preload"], encoding="utf-8")
    sections = preload.split("\n\n")
    lane = next(section for section in sections if section.startswith("[script] lane.py"))
    assert "research/EVIDENCE.md#bounded-lane-startup" in lane
    assert "0.10 s" in lane

    findings = subprocess.check_output([*command, "packet rendering cut"], encoding="utf-8")
    assert "[finding] Packet rendering reuses source reads in exact, fill and cut modes" in findings


def test_runs_can_read_an_isolated_local_receipt(tmp_path):
    path = tmp_path / "isolated # runs.db"
    with closing(sqlite3.connect(path)) as database, database:
        database.execute("create table runs(id, at, script, seconds, usd, ended, ask)")
        database.execute("insert into runs values (1, 'test', 'trace', 1, 0, 'pass', 'local fixture')")
    before = path.read_bytes()
    command = [sys.executable, "-B", str(PLUGIN / "scripts" / "db.py"), "--runs"]
    isolated = subprocess.check_output(
        command, env={**os.environ, "FRONTIER_RUNS_DB": str(path)}, encoding="utf-8"
    )

    assert "trace\t1\t0\tpass\tlocal fixture" in isolated
    assert path.read_bytes() == before
    remote = subprocess.run(
        command,
        env={**os.environ, "FRONTIER_RUNS_DB": r"\\server\share\runs.db"},
        capture_output=True,
        encoding="utf-8",
    )
    assert remote.returncode == 1
    assert "needs a local file path" in remote.stderr
