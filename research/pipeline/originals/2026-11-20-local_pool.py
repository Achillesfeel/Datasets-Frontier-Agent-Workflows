# Number 1855, as it was. Kept to read, not to run. Names and paths taken out.
"""Reuse a bounded pool for independent Python jobs across logical groups.

Call from inside a main guard. Workers need an importable top-level function.
The pool uses spawn on every platform and retains at most twice its worker
count in submitted futures. Results follow input and group order.
"""

from collections import deque
from concurrent.futures import ProcessPoolExecutor
import multiprocessing


class LocalProcessPool:
    def __init__(self, workers=4, *, job_count=None, initializer=None, initargs=()):
        if workers == "auto":
            from frontier_capacity import recommend_workers
            workers = recommend_workers(job_count)["workers"]
        elif job_count is not None:
            raise ValueError("job_count applies to automatic worker selection")
        if type(workers) is not int or not 1 <= workers <= 8:
            raise ValueError("workers must be 'auto' or an integer between 1 and 8")
        self.workers = workers
        self.initializer = initializer
        self.initargs = initargs
        self.executor = None

    def __enter__(self):
        if self.executor is not None:
            raise RuntimeError("pool is already open")
        self.executor = ProcessPoolExecutor(
            max_workers=self.workers, mp_context=multiprocessing.get_context("spawn"),
            initializer=self.initializer, initargs=self.initargs,
        )
        return self

    def map_groups(self, function, groups):
        """Yield a list of results per finite group, including empty groups."""
        if self.executor is None:
            raise RuntimeError("open the pool with a with statement")
        group_end = object()

        def inputs():
            for group in groups:
                yield from group
                yield group_end

        iterator = iter(inputs())
        pending = deque()
        exhausted = False
        results = []
        try:
            while True:
                while not exhausted and len(pending) < 2 * self.workers:
                    try:
                        item = next(iterator)
                    except StopIteration:
                        exhausted = True
                    else:
                        if item is group_end:
                            pending.append(group_end)
                        else:
                            pending.append(self.executor.submit(function, item))
                if not pending:
                    break
                entry = pending.popleft()
                if entry is group_end:
                    yield results
                    results = []
                else:
                    results.append(entry.result())
        finally:
            for future in pending:
                if future is not group_end:
                    future.cancel()

    def __exit__(self, exc_type, exc_value, traceback):
        try:
            self.executor.shutdown(wait=True, cancel_futures=True)
        finally:
            self.executor = None
