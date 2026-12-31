"""Tests for local_pool.py. Offline. One test starts real worker processes; the rest use a stand-in executor."""
import operator

import pytest

import local_pool
import stage  # the code lives in stage.py; local_pool.py passes it on
from local_pool import LocalProcessPool


class Job:
    """Stands in for a future: it holds the answer and remembers a cancel."""

    def __init__(self, function, item):
        self.function, self.item, self.cancelled = function, item, False

    def result(self):
        return self.function(self.item)

    def cancel(self):
        self.cancelled = True


class Executor:
    """Stands in for ProcessPoolExecutor: jobs run in this process when their result is read."""

    made = []

    def __init__(self, **settings):
        self.settings, self.jobs, self.shutdowns = settings, [], []
        Executor.made.append(self)

    def submit(self, function, item):
        self.jobs.append(Job(function, item))
        return self.jobs[-1]

    def shutdown(self, **how):
        self.shutdowns.append(how)


@pytest.fixture
def executor(monkeypatch):
    Executor.made = []
    monkeypatch.setattr(stage, "ProcessPoolExecutor", Executor)
    return Executor


def fail_on_three(item):
    if item == 3:
        raise KeyError(item)
    return item


def test_real_workers_keep_item_and_group_order():
    groups = [[3, -1, 2], [], [-7], list(range(-20, 0)), []]
    with LocalProcessPool(2) as pool:
        assert list(pool.map_groups(operator.neg, groups)) == [[-3, 1, -2], [], [7], list(range(20, 0, -1)), []]
        # The same pool takes a second run, which is the point of keeping it open.
        assert list(pool.map_groups(abs, [[-1], [-2, 3]])) == [[1], [2, 3]]


def test_the_old_name_passes_on_the_same_class():
    assert local_pool.LocalProcessPool is stage.LocalProcessPool


def test_order_is_kept_across_groups(executor):
    with LocalProcessPool(3) as pool:
        assert list(pool.map_groups(str, [[1, 2], [3], [4, 5, 6, 7, 8, 9, 10]])) == [
            ["1", "2"], ["3"], ["4", "5", "6", "7", "8", "9", "10"]]


def test_empty_groups_yield_empty_lists(executor):
    with LocalProcessPool(2) as pool:
        assert list(pool.map_groups(str, [[], [1], [], []])) == [[], ["1"], [], []]
        assert list(pool.map_groups(str, [])) == []
        assert list(pool.map_groups(str, iter([iter([])]))) == [[]]
    assert [job.item for job in executor.made[0].jobs] == [1]


def test_default_is_four_workers_and_one_to_eight_are_taken():
    assert LocalProcessPool().workers == 4
    assert [LocalProcessPool(n).workers for n in (1, 8)] == [1, 8]


@pytest.mark.parametrize("workers", [0, 9, -1, "4", 2.0, True, None])
def test_workers_outside_one_to_eight_are_refused(workers):
    with pytest.raises(ValueError, match="between 1 and 8"):
        LocalProcessPool(workers)


def test_job_count_without_auto_is_an_error():
    with pytest.raises(ValueError, match="job_count applies to automatic"):
        LocalProcessPool(4, job_count=10)


def test_auto_sizes_the_pool_from_the_cpu_limits_and_the_job_count(monkeypatch):
    monkeypatch.setattr(stage, "cpu_limits", lambda: {"reported_logical_cpus": 16, "process_affinity": 6})
    assert LocalProcessPool("auto", job_count=3).workers == 3
    assert LocalProcessPool("auto", job_count=500).workers == 6
    assert LocalProcessPool("auto").workers == 6
    monkeypatch.setattr(stage, "cpu_limits", lambda: {"reported_logical_cpus": 64})
    assert LocalProcessPool("auto", job_count=500).workers == 8


@pytest.mark.parametrize("job_count", [0, -2, "6", 2.0, True])
def test_auto_with_no_jobs_or_a_bad_count_is_an_error(monkeypatch, job_count):
    monkeypatch.setattr(stage, "cpu_limits", lambda: {"reported_logical_cpus": 16})
    with pytest.raises(ValueError, match="positive integer"):
        LocalProcessPool("auto", job_count=job_count)


def test_use_outside_a_with_block_is_an_error(executor):
    pool = LocalProcessPool(2)
    with pytest.raises(RuntimeError, match="with statement"):
        next(pool.map_groups(str, [[1]]))
    with pool:
        assert list(pool.map_groups(str, [[1]])) == [["1"]]
    with pytest.raises(RuntimeError, match="with statement"):
        next(pool.map_groups(str, [[1]]))
    assert executor.made == [executor.made[0]] and len(executor.made[0].jobs) == 1


def test_reopening_an_open_pool_is_an_error(executor):
    pool = LocalProcessPool(2)
    with pool:
        with pytest.raises(RuntimeError, match="already open"):
            pool.__enter__()
        assert len(executor.made) == 1
    # Once closed, it may be opened again, with a new executor.
    with pool:
        assert pool.executor is executor.made[1]
    assert pool.executor is None


def test_the_executor_is_built_with_spawn_and_the_given_settings(executor):
    with LocalProcessPool(3, initializer=print, initargs=("ready",)):
        settings = executor.made[0].settings
    assert settings["mp_context"].get_start_method() == "spawn"
    assert settings["max_workers"] == 3
    assert (settings["initializer"], settings["initargs"]) == (print, ("ready",))


def test_leaving_the_block_waits_and_cancels(executor):
    with LocalProcessPool(2) as pool:
        made = executor.made[0]
    assert made.shutdowns == [{"wait": True, "cancel_futures": True}]
    assert pool.executor is None


def test_at_most_twice_the_workers_are_waiting_at_once(executor):
    taken = []

    def items():
        for n in range(50):
            taken.append(n)
            yield n

    with LocalProcessPool(2) as pool:
        run = pool.map_groups(str, [[0], items()])
        assert next(run) == ["0"]
        # One item and its group end were read off; four slots are refilled from the second group.
        assert len(executor.made[0].jobs) <= 1 + 4 and len(taken) <= 4
        assert next(run) == [str(n) for n in range(50)]


def test_pending_work_is_cancelled_when_the_caller_stops_early(executor):
    with LocalProcessPool(2) as pool:
        run = pool.map_groups(str, [[0], range(1, 30)])
        assert next(run) == ["0"]
        run.close()
        jobs = executor.made[0].jobs
    assert not jobs[0].cancelled
    waiting = [job for job in jobs if job.cancelled]
    assert waiting == jobs[1:] and 1 <= len(waiting) <= 4


def test_pending_work_is_cancelled_when_a_job_fails(executor):
    with LocalProcessPool(1) as pool:
        with pytest.raises(KeyError):
            list(pool.map_groups(fail_on_three, [[1, 2, 3, 4, 5, 6, 7]]))
        jobs = executor.made[0].jobs
    assert [job.item for job in jobs if job.cancelled] == [4]
    assert len(jobs) == 4
