# `prefetch.py` (1.x)

**It reads many things from GitHub in one go, using your own GitHub sign-in.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-11-28 | 255 lines at first, 463 at most | 6 | `gh.py` does its job. The name `prefetch.py` now belongs to a different script. |

## How it works

```text
List of GitHub addresses (typed in, or from a file)
   │
   ▼
Check each one is safe and stays on GitHub
   │
   ▼
Read them side by side (8 unless set, up to 16)
   ├─ follow extra pages, if asked
   ├─ keep only the wanted parts, if asked
   ├─ try again if GitHub says "slow down"
   ├─ time limit applies during every read and retry
   └─ size limit applies to each response
        (from 2026-12-23, an oversized multi-page
         read is stopped early)
   │
   ▼
One result for each address
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Use seen in 10,045 logs covering six days | 363 single `gh api` calls, middle time 4.5 s each | 20 `prefetch.py` calls, middle size 2 reads. Time not recorded. |

These numbers show how often it was used. They do not show whether it is faster.

## How it was tested

**1. Was it being used? Date not recorded**
- **Tested on:** 10,045 logs covering six days
- **Against:** single `gh api` calls
- **Run by:** not recorded
- **Judged by:** number of calls, time per single call, reads per batch
- **Result:** 20 batch calls against 363 single calls
- **Falls short:** no time for the batch calls, so no speed comparison
- **Verdict:** can't tell if it helps. It shows low use in those logs.
- **Source:** lesson record "Prefetch helper barely gets used"

**2. Fault review and fixes, 2026-12-22**
- **Tested on:** the code, function by function, in the 1.10.0 release
- **Against:** each code fix had a test that failed before the fix
- **Run by:** three readers per function, then a builder and a reviewer. Models not recorded.
- **Judged by:** faults found and fixed, and tests
- **Result:** 86 faults fixed across the release. How many were in this script is not recorded.
- **Falls short:** does not measure speed or usefulness
- **Verdict:** only shows that it runs
- **Source:** pull request #4, 2026-12-22

## Where it broke

- Date not recorded: it was barely used in the logs checked. A fix is not recorded.
- Date not recorded: the default time limit of 300 s did not fit the tool timeout. Fixed: the default was lowered to 110 s.
- 2026-12-22: with the rate limit used up, it still waited and retried on each read. Fixed: the batch now stops early if the wait will not fit the time limit.
- 2026-12-23: oversized multi-page reads did not stop early. Fixed.
- 2026-12-23: an interrupted run did not print the finished results. Fixed.

## Worth keeping

Reading many addresses in one call: reach for it with three or more GitHub reads.  
The time limit and retries: `gh.py` had neither when it took over (2026-12-31).

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-11-28 | born | 255 | Parallel GETs with jq, pagination, list files, size cap, deadline, JSONL and retries. |
| 2026-12-04 | same | 247 | List-file decoder now imported from packet.py. Batch behaviour otherwise essentially unchanged. |
| 2026-12-23 | better | 365 | 110 s default fits tool timeout; spent limits stop doomed calls. Much added machinery. |
| 2026-12-23 | better | 426 | Oversized pagination now stops gh early; interrupted runs print finished rows. Otherwise hardening. |
| 2026-12-23 | bloat | 463 | 1.11.1 and 1.11.3: rate-limit edge cases, JSON guards, longer errors. Little speed gain. |
| 2026-12-31 | worse | 80 | Name now warms projects. gh.py took GitHub reads: far smaller, but no deadline or retries. |

### Every version on record: 20

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 235 | 2026-11-28 | 255 | private original |
| 266 | 2026-11-28 | 237 | private original |
| 171 | 2026-12-04 | 247 | `git show 70ccd2136a:skills/datasets-frontier-prefetch/scripts/prefetch.py` |
| 2918 | 2026-12-23 | 463 | `git show ea562de877:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/prefetch.py` |
| 3184 | 2026-12-23 | 461 | `git show 16ac0908d4:skills/datasets-frontier-prefetch/scripts/prefetch.py` |
| 3262 | 2026-12-23 | 426 | `git show a49cc0d741:skills/datasets-frontier-prefetch/scripts/prefetch.py` |
| 3440 | 2026-12-23 | 365 | `git show b17f8a3c28:skills/datasets-frontier-prefetch/scripts/prefetch.py` |
| 3479 | 2026-12-23 | 351 | `git show 7a522b7c68:skills/datasets-frontier-prefetch/scripts/prefetch.py` |
| 2013 | 2026-12-31 | 87 | `git show c366399731:plugins/frontier-loadout/scripts/prefetch.py` |
| 2034 | 2026-12-31 | 87 | `git show ccec697573:plugins/frontier-loadout/scripts/prefetch.py` |
| 2056 | 2026-12-31 | 87 | `git show d7c2ee7513:plugins/frontier-loadout/scripts/prefetch.py` |
| 2077 | 2026-12-31 | 88 | `git show 00d3bb260f:plugins/frontier-loadout/scripts/prefetch.py` |
| 2093 | 2026-12-31 | 88 | `git show d0ee933c80:plugins/frontier-loadout/scripts/prefetch.py` |
| 2109 | 2026-12-31 | 88 | `git show 4361a3a669:plugins/frontier/scripts/prefetch.py` |
| 2128 | 2026-12-31 | 88 | `git show cbe12ae89b:plugins/frontier/scripts/prefetch.py` |
| 2150 | 2026-12-31 | 81 | `git show fc5ef78f6d:plugins/prefetch/scripts/prefetch.py` |
| 2166 | 2026-12-31 | 76 | `git show 152fc24ca4:plugins/prefetch/scripts/prefetch.py` |
| 2190 | 2026-12-31 | 74 | `git show b6af02f5b6:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/prefetch.py` |
| 2199 | 2026-12-31 | 73 | `git show 520ec2b37e:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/prefetch.py` |
| 2213 | 2026-12-31 | 67 | `git show 15e234280b:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/prefetch.py` |

### What the old guides said about it: 25 lines

Commands here are the old ones, kept to read.

- **procedure:** `python plugins/prefetch/skills/datasets-frontier-prefetch/scripts/prefetch.py PROJECT "what the job is" --run "npm test"` reads the project into RAM and holds it, puts search on the GPU, runs commands side by side and returns a full packet (README.md, number 2202)
- **branch:** 28 November 2026: first public release, 1.0.0, batching read-only GitHub requests with per-request filters, paging, bounded retries, rows returned as completed, and a local Git recipe for commit subjects. Predecessor repo `prefetch` first commit c8bee4db800ac49fbe20ac3479dc25ea14c050d3; 1.0.1 (76419424) later that day (HISTORY.md, number 2300)
- **procedure:** `python "prefetch.py" PROJECT "job in plain words" --run "python -m pytest -q" --read README.md` (python3 if needed). Holds the project in RAM, searches by meaning on GPU, batches git status, recent commits and commands, and returns nearest code with dependencies, users and tests. `--out job.md` makes a worker packet (SKILL.md, number 2208)
- **procedure:** If the top lines say the GPU is NOT IN USE, tell the person and offer the shown `setup` line (one package and a 130 MB model, once per computer) (SKILL.md, number 2208)
- **procedure:** `python -I -B prefetch.py --jq .state "repos/OWNER/REPO/pulls/N1" "repos/OWNER/REPO/pulls/N2"`: parallel gh api GETs via existing login, input order (--jsonl as finished), per-row failures, --paginate, --max-bytes, --deadline (full-guide.md, number 2410)
- **rule:** Use for live state a clone cannot prove (local Git for immutable commits). GET only, no model; needs network permission and gh login, counts to API limits; private repos only when covered; approval before changing logins/tokens/permissions. Runs gh only from full-path PATH folders, not current folder (github-reads.md, number 2411)
- **procedure:** Run directly without login check or trial read: `--jq .name --first-line licenses/mit licenses/apache-2.0`. On missing gh, login errors or 401 stop and tell user, ask for no token; `gh auth status` output stays private (github-reads.md, number 2411)
- **rule:** Full repo paths; refuses {owner}, {repo}, :owner, :repo, :branch and braces (gh may fill from wrong repo; write `%3A` for such colons), leading slash, full URLs, `..`, GraphQL. --jobs 1–16, default 8 (github-reads.md, number 2411)
- **procedure:** `--jq .commit.message --first-line "repos/OWNER/REPO/commits/REF1" ...` (needs a filter per endpoint; omit --first-line for multi-line filters) (github-reads.md, number 2411)
- **procedure:** For long batches (Windows limit ~32,767 chars): one endpoint per line, UTF-8 or UTF-16 with BOM, optional tab plus per-line filter replacing --jq (github-reads.md, number 2411)
- **procedure:** `--paginate --jq ".[].key" "licenses?per_page=5"`; without it one page; jq runs per page; without jq array pages merge, object pages come as list; refuses with --first-line (github-reads.md, number 2411)
- **procedure:** Single-quote filters with string literals; in 7.2 and earlier escape inner double quotes `\"`, not in 7.3+ or bash; set `$CLAUDE_SKILL_DIR` or write full path; arrays `@paths` / `"${paths[@]}"` (github-reads.md, number 2411)
- **procedure:** No check needed; before big batches `--jobs 1 --jq .resources.core.remaining rate_limit` (free); `.reset` is UTC epoch seconds; search and code_search have own limits (github-reads.md, number 2411)
- **rule:** Spent limit: reads rate_limit, waits only if reset fits --deadline, else stops naming UTC reset; `Not requested.` means no call. Secondary without Retry-After: waits 60 s once if fits; with it, follows up to 60 s per endpoint, fails if reaching deadline. Unknown primary reset: retries 3 times at 2, 4, 8 s. No retry for other errors (502). Rerun at lower --jobs (github-reads.md, number 2411)
- **rule:** --max-bytes default 1,000,000 per endpoint (0 none), after filtering, all pages, not download traffic; gh call timeout 90 s except paginate; --deadline 110 s, keep below shell timeout; --jsonl rows survive a kill (restore by index) (github-reads.md, number 2411)
- **procedure:** Check exit: 0 all ok; 1 some rows failed (keep good); 2 input rejected/no gh, nothing sent; row 124 = timeout (deadline: retry unfinished; 90 s: narrow with state/since/filter). Rerun after reset or report. 404 may be no access. Oversize: narrow, smaller per_page, or raise --max-bytes with paginate. HTML/invalid JSON: check proxy/endpoint. Check `note` and `warning` even when ok; verify number/SHA; retry other errors once, never substitute local data (github-reads.md, number 2411)
- **procedure:** Say where looked; read all pages. Check named repo first, then say "not in that repository" and widen to owner's public repos (`--paginate "users/OWNER/repos?per_page=100"`, `search/code?q=TERM+repo%3AOWNER%2FREPO`) and covered private ones, asking before others. Never add is:public (returns nothing, no error). search/code covers default branch only: list branches (`repos/OWNER/REPO/branches?per_page=100`), read `contents/PATH?ref=BRANCH` in one batch, name branches read and unread (github-reads.md, number 2411)
- **procedure:** Check `gh auth status` (stop if not exit 0 or gh missing, tell user, do not ask for token, keep output private); first `prefetch.py --jobs 1 --jq .resources.core.remaining rate_limit`, then one needed endpoint, then broaden (github-reads.md, number 3565)
- **procedure:** Batch: `prefetch.py --jq .name --first-line licenses/mit licenses/apache-2.0` (or `--jq .commit.message --first-line repos/O/R/commits/REF1 …`); long batches: `--list-file reads.txt` (UTF-8/16, one endpoint per line, optional TAB filter overrides --jq) (github-reads.md, number 3526)
- **rule:** Live reads because a clone cannot prove what GitHub holds now; GET only, no model calls; counts against API limits; private repos only if the task covers them; approval before changing logins, tokens, permissions (github-reads.md, number 3527)
- **rule:** Write full repos/OWNER/REPO, never {owner}/{repo} (gh may use wrong local repo); no leading slash; refuses full URLs, .. paths, GraphQL; --first-line needs a filter per endpoint; --jobs 1–16, default 8 (github-reads.md, number 3526)
- **procedure:** All pages: `--paginate --jq ".[].key" "licenses?per_page=5"` (without it one page; with --jq filter runs per page, else arrays merged; refused with --first-line) (github-reads.md, number 3527)
- **rule:** PowerShell quoting: prefer no inner double quotes; single-quote filters with strings; PS ≤7.2 (incl. 5.1) escape inner quotes as \"; PS ≥7.3 default and bash omit backslashes; arrays as @paths or "${paths[@]}" (github-reads.md, number 3527)
- **rule:** Retries rate limits up to three times, ≤60 s waiting per endpoint, honours Retry-After within that; --max-bytes 1,000,000 per endpoint (0 none), checked after filtering over all pages so not a download limit; each gh call stops at 90 s; --deadline 300 s; results in input order with failures per row; --jsonl prints as finished (use index) (github-reads.md, number 3526)
- **rule:** Exit 0 all ok; 1 usually a row failed (keep good); 2 input rejected or no gh, nothing sent; row 124 timeout, retry fewer; 404 missing or no access; oversized fails with `bytes`, narrow; HTML/invalid JSON fails (check proxy/non-JSON); check `note` (empty) and `warning` (replaced bytes) even if ok; match returned IDs; report persistent failure, never substitute local data (check $LASTEXITCODE or $? at once) (github-reads.md, number 3527)
