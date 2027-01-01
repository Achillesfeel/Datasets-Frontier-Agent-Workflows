# Architecture

The parts, what each owns, and how they join.

```text
              your chat
                 │ loads a skill
   ┌─────────────┼──────────────────────────────┐
   │ free        │                              │ paid, with a cap
 burst        preload ── payload        bare-worker · -ask · -fix · -swarm · -build        skilled-worker
 batch, gh    lane        pack            send      trace      loop       loop       build
                 │          │               └─────────┴──── crew ─┴──────────┘
                 └── the project, held warm in memory. Everyone asks the same copy
```

The helper and the hooks sit in front of all this. They start with the chat and need no skill.

| Script | Owns | Used by |
|---|---|---|
| `serve.py` | The helper: five tools beside Bash, each running one of the scripts below, and the cap for a chat | every chat, through the plugin's `mcpServers` |
| `hook.py` | The two hooks: hold a project when a chat opens in it, and add the code a message is about | every chat, through `hooks/hooks.json` |
| `batch.py` | Many commands in one call, side by side, in steps or in waves | burst |
| `gh.py` | Many GitHub reads at once, every open pull request in a table | burst |
| `wave.py` | A project from GitHub: the small files at once, then the big ones, each checked against GitHub's own | burst |
| `prefetch.py` | The first call on a job: warm the project, run the first commands, find the nearest code, say its size | preload |
| `lane.py` | The project held in memory: words, meaning and exact lines. One holder for everyone | preload, and every script that looks at a project |
| `files.py` | What fills a folder, what is there twice | preload |
| `pack.py` | One file with everything a job needs | payload, bare-worker, bare-worker-swarm |
| `send.py` | One question to many packets, one bare worker for each | bare-worker, bare-worker-swarm |
| `trace.py` | A standing crew of Haikus for questions | bare-worker-ask |
| `loop.py` | The climb from Haiku to Opus, and the full round with a judge | bare-worker-fix, bare-worker-swarm |
| `build.py` | A whole job in ten steps, one `loop.py` for each piece | bare-worker-build |
| `doers.py` | Skilled workers: tools, a copy each, and a skill if you give one | skilled-worker |
| `crew.py` | Loaded bare workers that answer, are wiped and take the next job. The project a bare worker may look at | trace, loop, send, doers, build |
| `db.py` | Searching `frontier.db` and your own runs | anyone with a question about a number |

- **Skills** hold the moment and the commands. **Scripts** hold the work. Each script explains itself with `--help`.
- **`frontier.db`** ships with the plugin: the findings, the results behind them, the lessons, and the family of every script. Your own runs are in `~/.frontier/runs.db`, on your computer only.
- **Results land in a folder of their own.** `loop.py --apply FOLDER` puts files into the project, and `--undo` takes them out.
- **The builder stops before the merge.** It ends with files that were made, tested and attacked by someone who did not build them. Merged, installed, loaded and working are still to be proved.

## The pipeline

```text
                    YOU
              what you asked for
                     │
                     ▼
   ┌───────────►  CONDUCTOR   pictures the finished thing, sends the next batch
   │                 │
   │                 ▼
   │             WARM LANE  ◄── the project, held in memory. Every level can go back in
   │                 │
   │              HAIKU      many. Look, read, follow
   │              SONNET     fewer. Check, correct, join
   │              OPUS       a few. Each brings the whole finished thing
   │              FABLE      one. Passes it, or sends it back
   │                 │
   │             ADVERSARY   knows only what you first asked for
   │                 │
   └───── a small result, and what is still open
```
