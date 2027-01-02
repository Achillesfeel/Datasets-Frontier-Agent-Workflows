import hashlib
import json
import socket

from test_it_works import SCRIPTS, shop


def test_trace_waits_for_a_new_holder_after_a_stale_registration(shop):
    (shop.tmp / "sitecustomize.py").write_text(
        "import asyncio, sys\n"
        "if sys.argv[1:2] == ['hold']:\n"
        "    start_server = asyncio.start_server\n"
        "    async def delayed(*args, **kwargs):\n"
        "        await asyncio.sleep(0.35)\n"
        "        return await start_server(*args, **kwargs)\n"
        "    asyncio.start_server = delayed\n",
        encoding="utf-8",
    )
    shop.env.update(PYTHONPATH=str(shop.tmp), CLAUDE_CONFIG_DIR=str(shop.tmp))
    shop.env.pop("FRONTIER_RUNS_DB", None)
    script = SCRIPTS["trace"]
    version = str([path.stat().st_mtime_ns for path in (script, script.with_name("crew.py"))])
    login = hashlib.sha256(str(shop.tmp).encode()).hexdigest()[:8]
    state = shop.tmp / ".frontier" / f"crew-{login}.json"
    state.parent.mkdir()
    with socket.socket() as stale:
        stale.bind(("127.0.0.1", 0))
        state.write_text(json.dumps({"port": stale.getsockname()[1], "key": "stale", "version": version}),
                         encoding="utf-8")
        try:
            first = shop("trace", shop.root, "where is tax set", "--stay", "0.2")
            second = shop("trace", shop.root, "where is tax set")
            assert "1 of 1 answered" in first and "1 of 1 answered" in second
        finally:
            shop("trace", "--stop")
