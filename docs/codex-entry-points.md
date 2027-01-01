# Frontier Loadout in Codex

The four Codex project skills are in `.agents/skills/`. Use the [short request examples](../README.md#pick-the-next-step) to work out what should come back. The local helper gives a quick checkout read or a named-file packet. The original plugin supplies the search index and packet builder. Its worker transport starts Claude Code.

| Loadout workflow | Codex approach |
|---|---|
| Preload | Use `frontier-codex-preload` for the revision and current changes. Open a lane explicitly when the question benefits from index search. |
| Payload | Use `frontier-codex-payload` for named tracked text. Use the owner’s existing packet builder when caller and test discovery are needed. |
| Evidence | Use `frontier-codex-evidence` for `db.py --script NAME`, source links and the conditions of a recorded result. |
| Bare worker ask | A direct read can settle a known source. For independent traces, use the assigned worker route and check the source lines it returns. |
| Bare worker | Use `frontier-codex-workers` for a named isolated return. |
| Burst | Batch known commands or reads. For dependent steps, inspect the result that the next step needs. |
| Bare worker swarm | Apply the same worker and receipt checks between dependent steps. Pass the verified preceding result forward. |
| Bare worker fix | Preserve the first failure and a valid comparison. Re-run the original failure before crediting a repair. |
| Skilled worker | Use the tool-enabled route in the assigned checkout, with the chosen skill supplied when needed. |
| Bare worker build | Keep a single plan with the actual outcome, owners and acceptance evidence. Use one writer per file set. |

The local helper runs immediately on a named checkout. Packet inputs use exact tracked paths and a byte limit. Both commands report the revision and whether working files differ. An index start or worker run uses a separate route.

```powershell
python -B tools/codex_local.py status .
python -B tools/codex_local.py payload . plugins/frontier-loadout/scripts/prefetch.py
python -B plugins/frontier-loadout/scripts/db.py --script prefetch.py
```

For a named file omitted from search, read the needed lines directly. When a lane is open, `lane.py coverage PROJECT PATH` shows the reason when the size limit excluded it. Use the named range with `pack.py` if the next part needs those lines. [Local comparison](../research/EVIDENCE.md#checking-a-large-file)

The [working-checkout record](../STATUS.md#working-checkout) says what was proved in Codex, what used Loadout's Claude transport and what still needs runtime evidence.
