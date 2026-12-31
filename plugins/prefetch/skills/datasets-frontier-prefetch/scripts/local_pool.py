"""Local process pool : keep one bounded set of Python workers for independent jobs across logical groups.

A module to import, with no command line. The code is in stage.py, which must sit beside this file. This name is kept for
callers that already use it. New code can import LocalProcessPool from stage.

From the Claude Boost tooling. MIT licence: see LICENSE-claude-boost.txt in this folder, and stage.py.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stage import LocalProcessPool  # noqa: E402,F401
