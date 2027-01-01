# `pack.py`

**It gathers what one job needs into one file that a bare agent can read.**

| Born | Size | Versions | Now |
|---|---|---|---|
| not recorded | not recorded | not recorded (today's is in Frontier Loadout 1.2.0) | on, used by payload, one-shot and pipeline |

## How it works

```text
project + places, names or words
 │
 ├─ --fill ─► whole files, packed into big packets
 ├─ --cut ──► every matching file, cut into small packets
 │
 ▼  otherwise (--each: one packet per name)
find the places ── plain words need an open "lane" (search)
 ▼
take the whole function or class, or the exact lines
 ▼
add what it relies on, its imports and constants
 ▼
one packet file
```

The file's own note says the packet also holds who uses the code, its tests, docs and last changes. The code we were given stops before those steps.

## The numbers

No measurement on record.

## How it was tested

**1. Building packets from a small shop project, date not recorded**
- **Tested on:** a made-up three-file shop project, plus files the test adds
- **Against:** nothing
- **Run by:** automatic tests, with a stand-in for the models
- **Judged by:** expected text and file counts appear. This covers a named line, plain words, exact lines and `--fill`
- **Result:** pass or fail results not recorded. The tests are set up for Linux and Windows
- **Falls short:** does not show that a packet helps an agent do a job better. No real model or real project
- **Verdict:** only shows that it runs
- **Source:** `test_lane_and_pack`

**2. Cutting files into packets and sending them, date not recorded**
- **Tested on:** the same shop project, using `--cut`
- **Against:** nothing
- **Run by:** automatic tests, with a stand-in for the models
- **Judged by:** one answer file comes back for each packet
- **Result:** pass or fail results not recorded
- **Falls short:** does not check what is inside the cut packets, or whether they help. The rest of this test is about other tools
- **Verdict:** only shows that it runs
- **Source:** `test_send_and_doers`

The tests shown do not try `--each` or `--whole`.

## Where it broke

No failure on record.

## Worth keeping

Reach for it when an agent has only one file to work from.
Name the places if you know them. Plain words need a lane opened first.
Which part does the most good has not been recorded.

---

## The full record

- **The code:** [`pack.py`](../../../plugins/frontier-loadout/scripts/pack.py)
- **Every change to it:** `git log --follow -- plugins/frontier-loadout/scripts/pack.py`
- **Its tests:** [`tests/test_it_works.py`](../../../tests/test_it_works.py), which use a stand-in for the models
