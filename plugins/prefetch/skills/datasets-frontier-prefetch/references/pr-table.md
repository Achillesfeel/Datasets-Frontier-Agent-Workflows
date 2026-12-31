# Pull request table

Use `pr_table.py` to see every open pull request across several repositories at once, with one word for the checks. It reads GitHub live through [prefetch.py](github-reads.md) in a few batches.

```sh
python -I -B "${CLAUDE_SKILL_DIR}/scripts/pr_table.py" OWNER/REPO1 OWNER/REPO2 --out WORK/pulls.tsv
```

Claude Code fills in `${CLAUDE_SKILL_DIR}` on the skill page only. When you run the command by hand, substitute the skill folder's full path. Use `python3` instead of `python` on Linux and macOS.

## Cost and authority

- It makes no model calls, starts no agents and sends only GET requests. It uses the existing `gh` login and counts towards that account's API limits: about three requests for each pull request, plus one for each name.
- Name private repositories only when the task covers them. A bare `OWNER` lists every repository of that owner that the login can see, private ones included.

## Choose what to list

- `OWNER/REPO` lists one repository. Give as many as you need.
- `OWNER` alone lists all of that owner's repositories, through GitHub's search. If the search is incomplete the script stops, so name the repositories instead.
- `OWNER --repo NAME NAME` is a shorter way to name several repositories of one owner.
- `--out FILE.tsv` also writes the rows to a new tab-separated file. Its folder must exist, and it never writes over a file.
- `--deadline SECONDS` limits each run of the reader (default 110). One table usually takes three or more runs, so a big list can outlast a 120-second shell tool.

## Read the table

```text
gadgets#7   draft  dirty      red      2b2b2b...  Fix the walk
widgets#12  ready  clean      green    1a1a1a...  Add a reader
pr_table: 2 open pull requests
```

- **Merge state** is GitHub's own word. `clean` can merge, `dirty` has conflicts, `behind` needs the base branch, `blocked` is held by a rule and `unstable` has a check that did not pass. `unknown` means GitHub had still not worked it out after four reads.
- **Checks** cover check runs and commit statuses on the head commit. `red` means one failed or was cancelled, `pending` means one has not finished, `none` means there are none and `green` means the rest.
- `green` does not say that every required check has started. Read the merge state as well.
- The head commit is printed in full, so a later step can confirm that the branch has not moved.

Exit 0 means the table is complete. A red pull request is a row, not an exit code. Exit 2 means the script could not decide: it prints the reason on standard error and no table.

## Keep replies between runs

`--cache DIR` saves each good reply in `DIR` and never asks for it again. A failed read is not saved, so running the same command after a rate limit asks only for what is missing. The last lines say how many replies came from the cache and when the oldest was read.

The saved table does not follow GitHub. Use a new folder, or leave the option out, before you merge anything. Use a separate folder for each GitHub host and login too, because the saved replies do not record them. Saved replies can hold private data, so keep `DIR` outside the repository.

## What it does not do

- It does not merge, close, comment or change anything on GitHub.
- It does not name the files in conflict, show reviews or list merged pull requests.
- It does not mask titles. They print as GitHub holds them, with control characters turned into spaces.
