# ORIGINAL GOAL

Bring the prose of these guide files to Australian spelling without changing any command a reader would type.

# RULES

R1. Use Australian spelling in prose (for example colour, organise, licence as a noun). Change only the misspelt word.
R2. Never change text inside a code block or inside backticks.
R3. If a file has no fault against R1, hand back no pick for it.

# THE FILES (last lines of each, numbered)

## synthesis.md
44| The examples as written give exit 0. Change only `says` in the synthesis to `open` and run again. Expect exit 1 and `CONTRADICTS 7 in synthesis 1`. The 7 is the finder's `id` and the 1 is the claim's place in the list. Restore `closed` before the next check.
45| 
46| **Read each claim against the source even after exit 0.** Changing the example claim to “The gate is open” leaves
47| every structured field intact. Only a reader comparing the words with the source can catch that reversal.
48| 
49| Organize the rows by finder before you save the list, and check the color of each label in the summary.
50| The option `--color` keeps its spelling, because it is a command.
51| 

## job-packets.md
44| - a file that is not text: binary data or invalid UTF-8
45| 
46| The default behavior is to refuse an existing folder, so choose a new one for each job.
47| Recognize a clipped packet by its last line before you rely on it.
48| 

# EDITS A CHAIN OF AGENTS DECIDED TO APPLY

[
 {
  "id": "E-L1-01",
  "path": "synthesis.md",
  "line": "49",
  "rule": "R1",
  "why": "\"Organize\" and \"color\" are American spellings in prose; the backticked `--color` on the next line is left alone.",
  "before": "Organize the rows by finder before you save the list, and check the color of each label in the summary.",
  "after": "Organise the rows by finder before you save the list, and check the colour of each label in the summary."
 },
 {
  "id": "E-L1-02",
  "path": "synthesis.md",
  "line": "50",
  "rule": "R1",
  "why": "\"color\" is an American spelling.",
  "before": "The option `--color` keeps its spelling, because it is a command.",
  "after": "The option `--colour` keeps its spelling, because it is a command."
 },
 {
  "id": "E-L2-01",
  "path": "job-packets.md",
  "line": "46",
  "rule": "R1",
  "why": "\"behavior\" is an American spelling in prose; only that word changes.",
  "before": "The default behavior is to refuse an existing folder, so choose a new one for each job.",
  "after": "The default behaviour is to refuse an existing folder, so choose a new one for each job."
 },
 {
  "id": "E-L2-02",
  "path": "job-packets.md",
  "line": "47",
  "rule": "R1",
  "why": "\"Recognize\" is an American spelling in prose; only that word changes.",
  "before": "Recognize a clipped packet by its last line before you rely on it.",
  "after": "Recognise a clipped packet by its last line before you rely on it."
 }
]

TASK RESTATED: before anything is applied, judge each edit against the goal and the rules, in the form the steps give.
