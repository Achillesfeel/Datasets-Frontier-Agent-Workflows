"""Read local CPU limits and suggest a width for one CPU-bound process pool.

  frontier_capacity.py [--jobs N]

The code is in stage.py, which must sit beside this file, and "stage.py width" prints the same line. This name is kept
for callers that already use it.

From the Claude Boost tooling. MIT licence: see LICENSE-claude-boost.txt in this folder, and stage.py.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stage import cpu_limits, recommend_workers, width_main  # noqa: E402,F401

if __name__ == "__main__":
    sys.exit(width_main(sys.argv[1:]))
