#!/usr/bin/env python3
"""Refresh the shipped script catalogue and its search entries, preserving research history."""
import sqlite3
from contextlib import closing
from pathlib import Path


PLUGIN = Path(__file__).resolve().parents[1] / "plugins" / "frontier-loadout"
SCRIPT_PATH = "plugins/frontier-loadout/scripts/"
CATALOGUE = {
    "batch.py": (
        "Run known commands or read files together. Use steps or waves for work that depends on earlier results.",
        '"git status --short" "git log -3 --oneline" --read README.md',
        ("burst",), (),
        ("Sending dependent commands together in a single call",),
    ),
    "build.py": (
        "Plan, build, check and review a whole job with parts that need to work together.",
        '"Build and check the agreed pieces" --root PROJECT --check "python -m pytest -q"',
        ("bare-worker-build",), ("builder",),
        ("In one run, the builder made a whole phone app",),
    ),
    "crew.py": (
        "Shared launcher and receipt accounting for the model-backed Loadout scripts. Imported by its callers.",
        "", (), (),
        ("A bare agent starts with far less context", "Most bare agents answer"),
    ),
    "db.py": (
        "Read the script catalogue, research findings, or run receipts on this machine.",
        "--script bare-worker-ask",
        (), (), (),
    ),
    "doers.py": (
        "Run a tool-enabled worker in an assigned folder or copy. It can receive a project skill.",
        '"Run the check and report the result" --folders WORK_FOLDER',
        ("skilled-worker",), ("pipeline",),
        ("Bare agents with tools have a long tail",),
    ),
    "files.py": (
        "List file sizes or compare two folder inventories, including copies.",
        "FOLDER --against OTHER",
        ("preload",), (), (),
    ),
    "gh.py": (
        "Batch GitHub reads or return an open pull-request table using the configured gh login.",
        "--prs OWNER/REPO",
        ("burst",), (), (),
    ),
    "hook.py": (
        "Handle a Claude Code session-open or message event and return optional project status or source context. "
        "Claude Code provides the event as JSON on stdin.",
        "", (), (), (),
    ),
    "lane.py": (
        "Use a warm project index for search, named line reads and file coverage. Open the named lane first.",
        "coverage PROJECT src/fees.py",
        ("preload",), (),
        ("Holding the index in memory beats reloading it", "A big project can be questioned while it is still loading"),
    ),
    "loop.py": (
        "Try candidates against a reproduced failure, or run a larger round that reads, checks and builds.",
        '"Fix the reproduced behavior" --root PROJECT --check "python check.py"',
        ("bare-worker-fix", "bare-worker-swarm"), ("escalate", "pipeline"),
        ("On requests that are already precise, a check and ladder",),
    ),
    "pack.py": (
        "Make a handoff packet from named source, exact lines, or related code. Use an open lane to discover by meaning.",
        "PROJECT src/fees.py:12-24 --out packet.md",
        ("payload",), (),
        ("Giving a model the code in a prepared packet", "A job packet holds more of the files"),
    ),
    "prefetch.py": (
        "Return project status and index progress with optional searches, file reads and command output.",
        'PROJECT "where the fee is set"',
        ("preload",), (),
        ("A big project can be questioned while it is still loading",),
    ),
    "pushed.py": (
        "After a push, run the project's tests behind the chat, or watch GitHub's checks, and wake the chat only if they fail. "
        "Claude Code runs it as a hook. With a project it says what it would do there.",
        "PROJECT",
        (), (), (),
    ),
    "send.py": (
        "Send a request and a packet to a bare worker, or return file-by-file answers from a reading job.",
        '"Draft a test for this function" --about PROJECT src/fees.py:12 --model sonnet',
        ("bare-worker", "bare-worker-swarm"), ("one-shot",),
        ("A bare agent writes small missing tests faster", "On a large pile of reports, bare agents find more facts"),
    ),
    "serve.py": (
        "Serve the Claude Code MCP tools and their results. The plugin starts it and supplies JSON-RPC on stdin.",
        "", (), (), (),
    ),
    "trace.py": (
        "Trace questions through project source and return short answers with source references.",
        'PROJECT "who calls the late fee calculation?"',
        ("bare-worker-ask",), ("tracers",),
        ("Many questions on a large project cost far less with tracers", "Bare agents quote real lines reliably"),
    ),
    "wave.py": (
        "Bring a GitHub project in waves: small files first, then the big ones, each checked against GitHub's fingerprint. "
        "A plain git clone is quicker for a small project on a good line.",
        "OWNER/REPO@BRANCH --to FOLDER",
        ("burst",), (), (),
    ),
}


def finding_title(db, prefix):
    rows = db.execute(
        "select finding from findings where substr(finding, 1, length(?)) = ?",
        (prefix, prefix),
    ).fetchall()
    if len(rows) != 1:
        raise ValueError(f"Expected one finding beginning {prefix!r}, found {len(rows)}.")
    return rows[0][0]


def refresh(db):
    db.execute("""create table if not exists script_links(
        script text not null references scripts(name),
        kind text not null check(kind in ('skill', 'earlier skill', 'finding')),
        value text not null,
        primary key (script, kind, value)
    )""")
    live = {file.name for file in (PLUGIN / "scripts").glob("*.py")}
    if live != CATALOGUE.keys():
        raise ValueError(f"Update the catalogue for: {', '.join(sorted(live ^ CATALOGUE.keys()))}")
    for script, (role, command, skills, earlier, finding_prefixes) in CATALOGUE.items():
        example = f"python -B {SCRIPT_PATH}{script} {command}" if command else ""
        db.execute(
            """insert into scripts(name, plugin, does, use, replaces) values (?, 'frontier-loadout', ?, ?, '')
               on conflict(name) do update set does=excluded.does, use=excluded.use
               where scripts.does is not excluded.does or scripts.use is not excluded.use""",
            (script, role, example),
        )
        desired = {("skill", name) for name in skills} | {("earlier skill", name) for name in earlier}
        existing = set(db.execute(
            "select kind, value from script_links where script = ? and kind <> 'finding'", (script,)
        ))
        db.executemany("delete from script_links where script = ? and kind = ? and value = ?",
                       [(script, kind, value) for kind, value in sorted(existing - desired)])
        db.executemany("insert into script_links values (?, ?, ?)",
                       [(script, kind, value) for kind, value in sorted(desired - existing)])
        db.executemany("insert or ignore into script_links values (?, 'finding', ?)",
                       [(script, finding_title(db, prefix)) for prefix in finding_prefixes])
        replaces = db.execute("select replaces from scripts where name = ?", (script,)).fetchone()[0]
        lines = [role, example]
        if skills:
            lines.append("Current skills: " + ", ".join(skills))
        if earlier:
            lines.append("Earlier skill names: " + ", ".join(earlier))
        if replaces:
            lines.append("Earlier scripts: " + replaces)
        content = "\n".join(line for line in lines if line)
        previous = db.execute(
            "select rowid, text from everything where kind = 'script' and title = ?", (script,)
        ).fetchone()
        if previous is None:
            db.execute("insert into everything(kind, title, text) values ('script', ?, ?)", (script, content))
        elif previous[1] != content:
            db.execute("update everything set text = ? where rowid = ?", (content, previous[0]))


if __name__ == "__main__":
    with closing(sqlite3.connect((PLUGIN / "frontier.db").as_uri() + "?mode=rw", uri=True)) as db, db:
        db.execute("pragma foreign_keys = on")
        db.execute("begin immediate")
        refresh(db)
    print(f"Refreshed {len(CATALOGUE)} script entries in frontier.db.")
