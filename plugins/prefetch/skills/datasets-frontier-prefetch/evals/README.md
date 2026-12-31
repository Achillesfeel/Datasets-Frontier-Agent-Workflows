# Evals for the GitHub and local Git reads

These are three written cases for an agent that carries this skill, plus a stand-in `gh` so that none of them touches GitHub. No runner ships with the plugin. One offline test replays the two GitHub cases through the stand-in.

## The three cases

Each case is a folder with `prompt.md` (what the agent is asked), `case.yaml` (the outcome expected) and `graders/` (one statement per file for a reviewer or a grading model to mark true or false, 18 in all).

- `big-batch-with-failures`: ten reads in one go. Six commit subjects come back as single lines, a 404 and an HTML page from a proxy are failed rows, a rate-limited read is retried and succeeds, a reply with invalid UTF-8 succeeds with a `warning`, and the exit status is not zero.
- `paginated-list-size-cap-deadline`: every page of a list merges into one list of six items, a response over `--max-bytes` is a failed row with its size in `bytes`, and a slow read is an exit 124 row at `--deadline`.
- `git-subjects-dup-missing-blob`: the [local Git](../references/local-git.md) recipe on five IDs, with a duplicate, a made-up ID and a blob. It uses no `gh`. The case expects a checkout at `./repo` and the IDs in `ids.txt`. Neither ships, so make a small repository of your own first.

## The stand-in gh

`fakebin/gh` is a short Python script that answers `gh api` from the words in the endpoint. It needs no network and no login.

- `commits/REF` gives the message `Subject of REF` with a body line.
- `notfound` or `/missing` fails with HTTP 404.
- `ratelimit` is refused once with HTTP 429 and `Retry-After: 1`, then succeeds.
- `alwayslimit` is always refused with HTTP 429 and no Retry-After. After it, `rate_limit` reports the core limit as spent for an hour.
- `rate_limit` answers the quota lookup, with 5,000 core requests left until then.
- `html` prints an HTML page, `latin` a byte that is not UTF-8, and `bigN` a reply of N bytes.
- `slowN` waits N seconds first.
- `/issues` and `/pages` give three pages of two items with `--paginate`, and one page without it.
- Anything else gives a small JSON object that echoes the endpoint.

It appends each endpoint asked for to `calls.log` in the folder named by `FAKE_STATE`, and keeps its counters there. Set `FAKE_STATE` to a new folder for each run. If it is unset, the system's `/tmp` is used. `--jq` is not a real filter here: `.commit.message` and plain fields of `rate_limit` work, and any other filter prints the whole reply.

## Use it by hand

[prefetch.py](../scripts/prefetch.py) takes `gh` from the first `PATH` folder that has one, so put `fakebin` first. Use the folder's full path, because a relative `PATH` entry is ignored. `SKILL` below is the skill folder's full path.

```sh
PATH="SKILL/evals/fakebin:$PATH" FAKE_STATE="$(mktemp -d)" python3 -I -B "SKILL/scripts/prefetch.py" --jq .commit.message --first-line "repos/acme/widgets/commits/abc1" "repos/acme/widgets/commits/abc2"
```

- This works on Linux and macOS, with `python3` on `PATH` and the file's execute permission kept. On Windows the helper looks for `gh.exe`, and a script with no extension cannot stand in for it.
- To try a case on an agent, start the agent with that `PATH` and `FAKE_STATE`, give it the case's `prompt.md`, and mark its transcript against each file in `graders/`. Starting an agent is a paid model run and needs the user's approval. Nothing here starts one.

## The offline test

`test_eval_batches_run_through_the_stand_in_gh` in the plugin's `tests/test_prefetch.py` puts `fakebin` first on `PATH` and runs `prefetch.py` over the reads of the two GitHub cases, then the quota lookup and a spent limit. It checks what the script returns, not what an agent would do with it. It is skipped on Windows.
