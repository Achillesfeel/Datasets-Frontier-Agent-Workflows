# Build and test

```sh
python -m pytest -q tests/test_it_works.py
```

It runs the real commands on a small project, from a question to a tested patch, in a few seconds and for free. A tool that disappears or stops starting fails it.

The older tests, about 52,000 lines, were taken out on 31 December 2026 to keep this simple. To bring one back: `git checkout 039a119 -- plugins/prefetch/tests` (or `plugins/bare-agents/tests`).
