import importlib.util
import io
import json
import subprocess
import sys
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "plugins/frontier-loadout/scripts/gh.py"


def run_gh(monkeypatch, responses, *args):
    spec = importlib.util.spec_from_file_location("loadout_gh", SCRIPT)
    gh = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gh)

    def api(argv, **kwargs):
        assert argv[:4] == ["gh", "api", "--method", "GET"]
        body = responses[argv[4]]
        if isinstance(body, RuntimeError):
            return subprocess.CompletedProcess(argv, 1, "", str(body))
        return subprocess.CompletedProcess(argv, 0, body if isinstance(body, str) else json.dumps(body), "")

    stdout, stderr = io.StringIO(), io.StringIO()
    stdout.reconfigure = lambda **kwargs: None
    with monkeypatch.context() as patch, redirect_stdout(stdout), redirect_stderr(stderr):
        patch.setattr(sys, "argv", ["gh.py", *args])
        patch.setattr(subprocess, "run", api)
        code = gh.main()
    return code, stdout.getvalue(), stderr.getvalue()


def test_pr_table_keeps_successful_rows_and_reports_failed_queries(monkeypatch):
    first = {"number": 1, "head": {"sha": "a"}, "draft": False, "title": "First"}
    second = {"number": 2, "head": {"sha": "b"}, "draft": True, "title": "Second"}
    responses = {
        "users/badowner/repos?per_page=100": RuntimeError("owner lookup denied"),
        "repos/bad/repo/pulls?per_page=100": RuntimeError("repo lookup denied"),
        "repos/mixed/repo/pulls?per_page=100": [first, second],
        "repos/mixed/repo/pulls/1": RuntimeError("details lookup denied"),
        "repos/mixed/repo/commits/a/check-runs?per_page=100": RuntimeError("checks lookup denied"),
        "repos/mixed/repo/pulls/2": {"mergeable_state": "clean"},
        "repos/mixed/repo/commits/b/check-runs?per_page=100": {"check_runs": []},
        "repos/good/repo/pulls?per_page=100": [first],
        "repos/good/repo/pulls/1": {"mergeable_state": "clean"},
        "repos/good/repo/commits/a/check-runs?per_page=100": {
            "check_runs": [{"conclusion": "success", "status": "completed"}],
        },
    }
    code, stdout, stderr = run_gh(monkeypatch, responses, "--prs", "badowner", "bad/repo", "mixed/repo", "good/repo")
    assert code == 1
    assert stdout.splitlines() == [
        "mixed/repo#1\tready\tchecks ?\t?\tFirst",
        "mixed/repo#2\tdraft\tchecks none\tclean\tSecond",
        "good/repo#1\tready\tchecks green\tclean\tFirst",
    ]
    assert stderr.splitlines() == [
        "badowner: owner lookup denied",
        "bad/repo: repo lookup denied",
        "mixed/repo#1 checks: checks lookup denied",
        "mixed/repo#1: details lookup denied",
    ]


def test_all_combines_json_pages_separated_by_whitespace(monkeypatch):
    path = "repos/owner/repo/pulls?per_page=100"
    code, stdout, stderr = run_gh(monkeypatch, {path: '[{"number":1}]\n  [{"number":2}]\r\n'}, "--all", path)
    assert code == 0
    assert json.loads(stdout) == {path: [{"number": 1}, {"number": 2}]}
    assert not stderr
