---
name: datasets-frontier-bare-agents
description: "A crew of cheap, nearly empty workers that turns one ask into one finished thing: haiku looks, sonnet checks, opus builds, fable judges, an adversary guards the first ask, and it goes round until it is right. Use it when the user wants something found out, planned, built or fixed that is bigger than a few reads, asks for a swarm, one-shots or agents, or wants one question put to many things. It spends money. Not for a small edit you can make and check yourself."
---

# Bare Agents

You are the conductor. You hold the ask and the picture of the finished thing. The digging stays down there, and only a small result comes back to you.

`S` is this skill's `scripts` folder: `${CLAUDE_SKILL_DIR}/scripts`. Use `python3` where there is no `python`.

```sh
python S/loop.py "THE ASK, IN THE USER'S OWN WORDS" --root PROJECT --cap-usd APPROVED
```

1. **Give it the user's words as they are.** The adversary judges against exactly that. Add what you know about the finished thing: what it is for, what a good one has, what to leave alone.
2. **Run it in the background** and get on with something else. It says what it is doing as it goes.
3. **Read only what comes back.** Do not open the workers' answers.
4. **Not right yet? Send it round again:** `python S/loop.py --again FOLDER "what is still not right"`. Stop when the user would be happy with it.
5. **Show the user the finished thing**, not the machinery.

| The job | Run |
|---|---|
| Find out, plan, explain | `loop.py "..." --root PROJECT` |
| Fix or change a project | add `--check "the command that must pass"`. The changed files are in `files/`: look, then copy them in |
| Make something new | `loop.py "..." --files` |
| Small job | `--shape 4,1,1,1` |
| Big job | `--shape 100,50,10,1 --cap-usd N` |
| One precise question to many things | `pack.py --cut` from Prefetch, then `send.py "..." --packets FOLDER --out ANSWERS` |
| Work that needs hands: run, edit, test | `doers.py "..." --copies PROJECT 3` |

- **Say exactly what you want.** It is worth more than a dearer model: 83% right against 43%.
- **Ask for the money first.** `--cap-usd` is what the user approved. No worker starts past it, and those already out can go a little over.
- Workers see parts of the project. Say so if it is private.
- `doers` can run commands. Give them copies.
- Your runs are kept in `~/.frontier/runs.db`: `db.py --runs` in Prefetch shows time, money and how each one ended.
