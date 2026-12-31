"""Tests for frontier_capacity.py. Offline. The control-group text is made up here, never read from this machine."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import frontier_capacity
import stage as fc  # the code lives in stage.py; frontier_capacity.py passes it on

SCRIPT = Path(frontier_capacity.__file__)


def run(*args):
    return subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), *args], capture_output=True, text=True, timeout=30)


def put(folder, **files):
    folder.mkdir(parents=True, exist_ok=True)
    for name, body in files.items():
        (folder / name.replace("_", ".", 1)).write_text(body, encoding="utf-8")


def v2(mount, root="/"):
    return f"30 25 0:26 {root} {mount} rw,nosuid,nodev - cgroup2 cgroup2 rw,nsdelegate\n"


def v1(mount, controllers="cpu,cpuacct", root="/"):
    return f"31 25 0:27 {root} {mount} rw,nosuid - cgroup cgroup rw,{controllers}\n"


# --- the command line ---

def test_command_line_prints_one_json_line():
    done = run("--jobs", "6")
    assert done.returncode == 0 and done.stderr == ""
    assert done.stdout.endswith("\n") and len(done.stdout.splitlines()) == 1
    answer = json.loads(done.stdout)
    assert list(answer) == ["workers", "ready_jobs", "observed_cpu_limits"]
    assert type(answer["workers"]) is int and 1 <= answer["workers"] <= 6
    assert answer["ready_jobs"] == 6
    assert isinstance(answer["observed_cpu_limits"], dict)
    assert all(type(v) is int and v >= 1 for v in answer["observed_cpu_limits"].values())


def test_command_line_without_jobs_reports_none_and_at_most_eight():
    answer = json.loads(run().stdout)
    assert answer["ready_jobs"] is None and 1 <= answer["workers"] <= 8


@pytest.mark.parametrize("jobs", ["0", "-3"])
def test_command_line_refuses_a_job_count_below_one(jobs):
    done = run("--jobs", jobs)
    assert done.returncode == 2 and done.stdout == ""
    assert "job_count must be a positive integer" in done.stderr


def test_importing_the_module_prints_nothing(capsys):
    import importlib
    importlib.reload(frontier_capacity)
    assert capsys.readouterr().out == ""


def test_the_old_name_passes_on_the_same_functions():
    assert frontier_capacity.recommend_workers is fc.recommend_workers and frontier_capacity.cpu_limits is fc.cpu_limits


def test_stage_width_prints_the_same_line():
    done = subprocess.run([sys.executable, "-I", "-B", str(Path(fc.__file__)), "width", "--jobs", "6"],
                          capture_output=True, text=True, timeout=30)
    assert done.returncode == 0 and done.stdout == run("--jobs", "6").stdout


# --- recommend_workers ---

def test_a_small_job_count_caps_the_workers(monkeypatch):
    monkeypatch.setattr(fc, "cpu_limits", lambda: {"reported_logical_cpus": 16, "process_affinity": 12})
    assert fc.recommend_workers(3) == {"workers": 3, "ready_jobs": 3,
                                       "observed_cpu_limits": {"reported_logical_cpus": 16, "process_affinity": 12}}
    assert fc.recommend_workers(1)["workers"] == 1


def test_a_large_job_count_stops_at_eight_or_the_lowest_limit(monkeypatch):
    monkeypatch.setattr(fc, "cpu_limits", lambda: {"reported_logical_cpus": 64, "process_affinity": 32})
    assert fc.recommend_workers(10_000)["workers"] == 8
    assert fc.recommend_workers()["workers"] == 8 and fc.recommend_workers()["ready_jobs"] is None
    monkeypatch.setattr(fc, "cpu_limits", lambda: {"reported_logical_cpus": 64, "process_affinity": 32, "visible_cpu_quota": 2})
    assert fc.recommend_workers(10_000)["workers"] == 2
    assert fc.recommend_workers()["workers"] == 2


def test_no_readings_means_one_worker(monkeypatch):
    monkeypatch.setattr(fc, "cpu_limits", lambda: {})
    assert fc.recommend_workers(50) == {"workers": 1, "ready_jobs": 50, "observed_cpu_limits": {}}


@pytest.mark.parametrize("job_count", [0, -1, "6", 6.0, True])
def test_a_job_count_that_is_not_a_positive_integer_is_refused(monkeypatch, job_count):
    monkeypatch.setattr(fc, "cpu_limits", lambda: pytest.fail("limits were read before the count was checked"))
    with pytest.raises(ValueError, match="positive integer"):
        fc.recommend_workers(job_count)


# --- Linux control groups, from made-up text ---

def test_version_2_quota_is_read_from_the_group_and_its_parents(tmp_path):
    mount = tmp_path / "v2"
    put(mount / "pod" / "box", cpu_max="250000 100000\n")
    put(mount / "pod", cpu_max="max 100000\n")
    put(mount, cpu_max="400000 100000\n")
    assert fc._linux_quotas("0::/pod/box\n", v2(mount)) == [2, 4]


def test_version_2_without_a_limit_gives_nothing(tmp_path):
    put(tmp_path / "a", cpu_max="max 100000\n")
    assert fc._linux_quotas("0::/a\n", v2(tmp_path)) == []
    assert fc._linux_quotas("0::/missing/group\n", v2(tmp_path)) == []


def test_a_quota_below_one_processor_counts_as_one(tmp_path):
    put(tmp_path / "a", cpu_max="50000 100000\n")
    assert fc._linux_quotas("0::/a\n", v2(tmp_path)) == [1]


def test_version_1_quota_is_read_from_the_cpu_controller(tmp_path):
    cpu, memory = tmp_path / "cpu,cpuacct", tmp_path / "memory"
    put(cpu / "docker" / "abc", cpu_cfs_quota_us="350000\n", cpu_cfs_period_us="100000\n")
    put(cpu / "docker", cpu_cfs_quota_us="-1\n", cpu_cfs_period_us="100000\n")
    put(memory / "docker" / "abc", cpu_cfs_quota_us="100000\n", cpu_cfs_period_us="100000\n")
    membership = "5:memory:/docker/abc\n4:cpu,cpuacct:/docker/abc\n1:name=systemd:/docker/abc\n"
    mounts = v1(memory, "memory") + v1(cpu)
    assert fc._linux_quotas(membership, mounts) == [3]


def test_version_1_ignores_a_mount_without_the_cpu_controller(tmp_path):
    put(tmp_path / "a", cpu_cfs_quota_us="200000\n", cpu_cfs_period_us="100000\n")
    assert fc._linux_quotas("4:cpu,cpuacct:/a\n", v1(tmp_path, "memory")) == []
    assert fc._linux_quotas("4:cpu,cpuacct:/a\n", v1(tmp_path, "cpuset")) == []
    assert fc._linux_quotas("4:cpu,cpuacct:/a\n", v1(tmp_path)) == [2]
    # A controller whose name only starts with "cpu" is not the cpu controller.
    assert fc._linux_quotas("4:cpuset:/a\n", v1(tmp_path)) == []


def test_both_versions_mounted_together_are_both_read(tmp_path):
    put(tmp_path / "one" / "a", cpu_cfs_quota_us="600000\n", cpu_cfs_period_us="100000\n")
    put(tmp_path / "two" / "b", cpu_max="300000 100000\n")
    found = fc._linux_quotas("4:cpu:/a\n0::/b\n", v1(tmp_path / "one", "cpu") + v2(tmp_path / "two"))
    assert sorted(found) == [3, 6]


def test_a_group_seen_from_inside_its_own_namespace_starts_at_the_mount(tmp_path):
    put(tmp_path, cpu_max="200000 100000\n")
    # The mount shows /docker/abc as its root, and the process is in exactly that group.
    assert fc._linux_quotas("0::/docker/abc\n", v2(tmp_path, root="/docker/abc")) == [2]
    put(tmp_path / "inner", cpu_max="100000 100000\n")
    assert fc._linux_quotas("0::/docker/abc/inner\n", v2(tmp_path, root="/docker/abc")) == [1, 2]
    # A group outside the mount's root is taken as relative to the mount.
    assert fc._linux_quotas("0::/inner\n", v2(tmp_path, root="/docker/abc")) == [1, 2]


def test_a_mount_path_with_an_escaped_space_is_found(tmp_path):
    mount = tmp_path / "with space"
    put(mount / "a", cpu_max="500000 100000\n")
    assert fc._unescape_mount(r"/a\040b\011c\134d") == "/a b\tc\\d"
    assert fc._linux_quotas("0::/a\n", v2(str(mount).replace(" ", r"\040"))) == [5]


def test_odd_lines_and_unsafe_groups_are_skipped(tmp_path):
    put(tmp_path, cpu_max="200000 100000\n")
    put(tmp_path / "a", cpu_max="not numbers\n")
    assert fc._linux_quotas("0::/a/../..\n", v2(tmp_path)) == []
    assert fc._linux_quotas("0::relative\n", v2(tmp_path)) == []
    assert fc._linux_quotas("nonsense\n0::/a\n", "short line\n30 25 - cgroup2\n" + v2(tmp_path)) == [2]
    assert fc._linux_quotas("", v2(tmp_path)) == []
    assert fc._linux_quotas("0::/a\n", "") == []


# --- cpu_limits, with every reading replaced ---

class Texts:
    """Stands in for Path inside cpu_limits: the two /proc files hold made-up text."""

    files = {}

    def __init__(self, path):
        self.path = path

    def read_text(self):
        if self.path not in Texts.files:
            raise FileNotFoundError(self.path)
        return Texts.files[self.path]


@pytest.fixture
def machine(monkeypatch):
    """A made-up Linux machine: 16 processors reported, 12 allowed, 10 by Python's own count."""
    if os.name == "nt":
        pytest.skip("this test replaces the readings a non-Windows machine gives")
    monkeypatch.setattr(fc.os, "cpu_count", lambda: 16)
    monkeypatch.setattr(fc.os, "process_cpu_count", lambda: 10, raising=False)
    monkeypatch.setattr(fc.os, "sched_getaffinity", lambda pid: set(range(12)), raising=False)
    monkeypatch.setattr(fc.sys, "platform", "linux")
    monkeypatch.setattr(fc, "Path", Texts)
    monkeypatch.setattr(fc, "_windows_limits", lambda: pytest.fail("the Windows readings were taken off Windows"))
    Texts.files = {"/proc/self/cgroup": "0::/made/up\n", "/proc/self/mountinfo": "made-up mounts\n"}
    return monkeypatch


def test_cpu_limits_gathers_every_reading_and_the_lowest_quota(machine):
    seen = []
    machine.setattr(fc, "_linux_quotas", lambda membership, mounts: seen.append((membership, mounts)) or [6, 3, 5])
    assert fc.cpu_limits() == {"reported_logical_cpus": 16, "python_process_count": 10, "process_affinity": 12,
                               "visible_cpu_quota": 3}
    assert seen == [("0::/made/up\n", "made-up mounts\n")]
    assert fc.recommend_workers(100)["workers"] == 3


def test_cpu_limits_leaves_out_what_it_cannot_read(machine):
    machine.setattr(fc, "_linux_quotas", lambda membership, mounts: [])
    assert "visible_cpu_quota" not in fc.cpu_limits()
    Texts.files = {}
    machine.setattr(fc, "_linux_quotas", lambda membership, mounts: pytest.fail("there was no text to parse"))
    machine.setattr(fc.os, "cpu_count", lambda: None)
    machine.setattr(fc.os, "process_cpu_count", lambda: None, raising=False)

    def refused(pid):
        raise OSError("not permitted")
    machine.setattr(fc.os, "sched_getaffinity", refused, raising=False)
    assert fc.cpu_limits() == {}
    assert fc.recommend_workers()["workers"] == 1


def test_control_groups_are_read_only_on_linux(machine):
    machine.setattr(fc.sys, "platform", "darwin")
    machine.setattr(fc, "_linux_quotas", lambda membership, mounts: pytest.fail("control groups were read off Linux"))
    assert fc.cpu_limits() == {"reported_logical_cpus": 16, "python_process_count": 10, "process_affinity": 12}


@pytest.mark.skipif(os.name == "nt", reason="off Windows only")
def test_the_windows_readings_are_skipped_off_windows(monkeypatch):
    called = []
    monkeypatch.setattr(fc, "_windows_limits", lambda: called.append(1) or {"process_affinity": 1})
    monkeypatch.setattr(fc, "_linux_quotas", lambda membership, mounts: [])
    limits = fc.cpu_limits()
    assert called == [] and "default_cpu_sets" not in limits


@pytest.mark.skipif(os.name != "nt", reason="Windows only")
def test_the_windows_readings_are_whole_numbers_of_processors():
    limits = fc._windows_limits()
    assert limits and all(type(v) is int and v >= 1 for v in limits.values())
