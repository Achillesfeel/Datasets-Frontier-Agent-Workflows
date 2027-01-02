#!/usr/bin/env python3
"""Refresh the shipped script catalogue and its search entries, preserving research history."""
import sqlite3
from contextlib import closing
from pathlib import Path


PLUGIN = Path(__file__).resolve().parents[1] / "plugins" / "frontier-loadout"
SCRIPT_PATH = "plugins/frontier-loadout/scripts/"
CATALOGUE = {
    "batch.py": (
        "Run known commands or read files together. Use steps or waves for work that depends on earlier results. "
        "Use --require-reads when a requested file needs to be read for the call to pass.",
        '"git status --short" "git log -3 --oneline" --read README.md',
        ("burst",), (),
        ("Sending dependent commands together in a single call", "Prefetch reports failed requested work",
         "Quick Windows batches exit cleanly"),
    ),
    "build.py": (
        "Plan, build, check and review a whole job with parts that need to work together.",
        '"Build and check the agreed pieces" --root PROJECT --check "python -m pytest -q"',
        ("bare-worker-build",), ("builder",),
        ("In one run, the builder made a whole phone app", "Build skips checkout copies already replaced by staged pieces"),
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
        ("preload",), (), ("Folder inventory computes each category once per file",),
    ),
    "gh.py": (
        "Batch GitHub reads or return an open pull-request table using the configured gh login.",
        "--prs OWNER/REPO",
        ("burst",), (), ("Independent GitHub owner lookups run together",),
    ),
    "hook.py": (
        "Handle a Claude Code session-open or message event and return optional project status or source context. "
        "Claude Code provides the event as JSON on stdin.",
        "", (), (), (),
    ),
    "lane.py": (
        "Use a warm project index for search, named line reads and file coverage. "
        "Open it with a wait limit to let startup continue in the background.",
        "coverage PROJECT src/fees.py",
        ("preload",), (),
        ("Holding the index in memory beats reloading it", "A big project can be questioned while it is still loading",
         "Exact ranges keep wide lines", "The lane open wait covers holder startup"),
    ),
    "loop.py": (
        "Try candidates against a reproduced failure, or run a larger round that reads, checks and builds.",
        '"Fix the reproduced behavior" --root PROJECT --check "python check.py"',
        ("bare-worker-fix", "bare-worker-swarm"), ("escalate", "pipeline"),
        ("On requests that are already precise, a check and ladder",),
    ),
    "pack.py": (
        "Make a handoff packet from named source, exact lines, or related code. Exact lines use the overall packet limit. "
        "Use an open lane to discover by meaning.",
        "PROJECT src/fees.py:12-24 --out packet.md",
        ("payload",), (),
        ("Giving a model the code in a prepared packet", "A job packet holds more of the files",
         "Exact ranges keep wide lines", "Each Prefetch request carries its own packet",
         "Packet rendering reuses source reads in exact, fill and cut modes"),
    ),
    "prefetch.py": (
        "Return project status, index progress and an isolated packet. Report failed requested work in the summary, "
        "including with --out.",
        'PROJECT "where the fee is set"',
        ("preload",), (),
        ("A big project can be questioned while it is still loading", "Each Prefetch request carries its own packet",
         "Prefetch reports failed requested work", "The lane open wait covers holder startup"),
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
        "The first stage reports readiness after checkout. The second estimates a per-file transfer allowance.",
        "OWNER/REPO@BRANCH --to FOLDER",
        ("burst",), (), ("Wave reports actual small-file checkout before declaring readiness",),
    ),
}

LOCAL_FINDINGS = (
    (
        "Can Build join the pieces without first copying files it will replace?",
        "Build skips checkout copies already replaced by staged pieces",
        "The join copied 19 files, including six old 4 MiB files immediately overwritten.",
        "The join copied 13 files. Median moved from 155.7 to 136.2 ms, with the same staged and joined bytes.",
        "Five alternating Windows pairs with six replaced files, one unchanged file and the joined check.",
        "2 January 2027",
        "Local wire-in and check fixture. The timing covers neither model work nor whole-job speed.",
        "thin",
        "research/EVIDENCE.md#joining-staged-build-files",
    ),
    (
        "Can folder inventory avoid repeating the same path categorisation?",
        "Folder inventory computes each category once per file",
        "Median 0.283 s; category keys were computed twice.",
        "Median 0.166 s. Every output matched byte for byte.",
        "3,600 nested files; seven alternating Windows CLI runs per version after warm-up.",
        "2 January 2027",
        "Fixture-specific command times including startup; file contents varied in length.",
        "thin",
        "research/EVIDENCE.md#folder-inventory-and-comparisons",
    ),
    (
        "Can independent GitHub owners be looked up together?",
        "Independent GitHub owner lookups run together",
        "Median 363.0 ms with serial owner lookups.",
        "Median 123.1 ms with the existing pool, preserving all three output rows.",
        "Windows stand-in, three owners with a fixed 120 ms request delay, five paired runs after warm-up.",
        "2 January 2027",
        "Controlled lookup delay; live GitHub latency was outside the fixture.",
        "thin",
        "research/EVIDENCE.md#independent-github-owner-lookups",
    ),
    (
        "Can a staged checkout announce that the files are usable before Git has checked them out?",
        "Wave reports actual small-file checkout before declaring readiness",
        "A failed small-file checkout printed 5 of 5 files and returned exit 0.",
        "The checkout error returns exit 1. A separate successful run resumed a big file at byte 5,000.",
        "Local Git and HTTP stand-in with a 307,200-byte file and a deliberately unavailable small path.",
        "2 January 2027",
        "Checks checkout accuracy and resume. The 15% is transfer headroom, independent of measured speed.",
        "thin",
        "research/EVIDENCE.md#staged-checkout-and-transfer-timing",
    ),
    (
        "Does a quick Windows batch finish cleanly?",
        "Quick Windows batches exit cleanly",
        "The runner wrote a success marker and then crashed at interpreter shutdown.",
        "The runner exits normally. Eight-command median went from 1,384.3 ms to 389.5 ms.",
        "Fifteen alternating Windows runs per version after one warm-up, with every command output checked.",
        "1 January 2027",
        "Synthetic local Windows fixture. The continuation regression exercised a separate deadline case.",
        "thin",
        "research/EVIDENCE.md#quick-batch-runner-shutdown",
    ),
    (
        "Can two Prefetch requests use one checkout without mixing packets?",
        "Each Prefetch request carries its own packet",
        "A second request could replace the first request's intermediate file and the full packet named in a short reply.",
        "Both requests kept their own markers, and the first full packet was still readable after the next request.",
        "Controlled write and read interleaving on synthetic local Windows fixtures, before at ca9d4cf.",
        "1 January 2027",
        "Controlled ordering, with no estimate of how often the collision occurs.",
        "thin",
        "research/EVIDENCE.md#keeping-each-prefetch-packet-with-its-request",
    ),
    (
        "Does Prefetch show when explicitly requested work failed?",
        "Prefetch reports failed requested work in the saved-output summary",
        "A failed command, missing read or out-of-range packet could return success, and --out could hide the failure.",
        "The displayed summary names failed requested work, preserves the available output and returns a nonzero status.",
        "Synthetic Windows failures and normal-result controls, before at ca9d4cf.",
        "1 January 2027",
        "Checks CLI behavior on local fixtures. An ordinary indexed miss remains a valid result.",
        "thin",
        "research/EVIDENCE.md#prefetch-reports-partial-outcomes",
    ),
    (
        "Can I retrieve a fitting wide line by exact range?",
        "Exact ranges keep wide lines within the overall reply or packet budget",
        "A per-line clip could omit the tail of a named line that fit the overall budget.",
        "A named read returned the complete UTF-8 line from an excluded file, and packet tests kept fitting text.",
        "A synthetic file above the index size limit, a real local Windows holder, and budget fixtures. Before at ca9d4cf.",
        "1 January 2027",
        "Local fixtures. An over-budget range reports the limit. Search preview limits are separate.",
        "thin",
        "research/EVIDENCE.md#exact-ranges-with-wide-lines",
    ),
    (
        "Does the open wait include startup and an unfinished holder response?",
        "The lane open wait covers holder startup",
        "With a 0.10 s wait, a controlled slow holder startup took 0.55 s. Prefetch printed NOT HELD in a delayed Windows test.",
        "The same lane case returned loading after 0.10 s. A real holder finished in the background. "
        "Prefetch returned still loading while the delayed holder started.",
        "Controlled clock, localhost incomplete response, real local Windows holder, and a separate "
        "Prefetch fixture with seven seconds of holder startup delay.",
        "1 January 2027",
        "The timing covers lane open inside the script. Prefetch also runs its own checkout, packet and card work.",
        "thin",
        "research/EVIDENCE.md#bounded-lane-startup",
    ),
    (
        "Can packing reuse file contents while keeping the packet the same?",
        "Packet rendering reuses source reads in exact, fill and cut modes",
        "Exact, fill and cut opened the same source 11, 3 and 203 times. Median times were 157, 50 and 1,245 ms.",
        "Each mode opened it once. Median times were 120, 44 and 160 ms, with byte-identical packets.",
        "Synthetic 16,000-line Windows file, two exact ranges, fill with 60,000 bytes, and cut at 80 lines into 201 packets.",
        "1 January 2027",
        "Local medians across five measured runs per version. Results depend on the source, packet mode and filesystem.",
        "thin",
        "research/EVIDENCE.md#packing-without-repeated-reads",
    ),
)


def finding_title(db, prefix):
    rows = db.execute(
        "select finding from findings where substr(finding, 1, length(?)) = ?",
        (prefix, prefix),
    ).fetchall()
    if len(rows) != 1:
        raise ValueError(f"Expected one finding beginning {prefix!r}, found {len(rows)}.")
    return rows[0][0]


def refresh(db):
    for entry in LOCAL_FINDINGS:
        title = entry[1]
        db.execute(
            """insert into findings(question, finding, before, after, how, measured, limits, strength, seen_in)
               select ?, ?, ?, ?, ?, ?, ?, ?, ?
               where not exists (select 1 from findings where finding = ?)""",
            (*entry, title),
        )
        db.execute(
            """insert into everything(kind, title, text)
               select 'finding', ?, ?
               where not exists (select 1 from everything where kind = 'finding' and title = ?)""",
            (title, "\n".join(entry[2:]), title),
        )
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
