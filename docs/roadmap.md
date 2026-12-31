# Experiments worth running

**Start with R1, below.** In the [reader study](evidence.md#what-a-warm-lane-bought), the readers on the shared, already open index finished sooner and lost marks. Establish where evidence went missing before spending more on parallelism. These are proposed contributions. Each can end in a negative result.

The [catalogue](../catalog.json) includes matching IDs and study references. The [dataset](../benchmarks/results.json) records prior observations. Please use small, original or openly licensed fixtures that another developer can run offline.

## R1 · Where does evidence get lost?

**Question.** Did retrieval miss the decisive line, did delivery trim it, or did the reader misinterpret it?

Create two similar call paths with different behaviour. Put the correct call behind a default setting and the plausible alternative behind an opt-in setting. Add one example where the evidence is insufficient. Freeze the expected answer and source spans before running either method.

Record which spans were ranked, rendered, actually delivered and cited. Use lengths and content digests to compare the transitions. A matching digest checks transmission. A separate behavioural check should distinguish the two call paths. Include a correct abstention. Report recall, supported answers, wrong confident answers and delivery failures separately.

**First contribution.** Supply the fixture, answer key and offline assertions. An authorised model trial can follow. The earlier reader study did not prove a particular script fault.

## R2 · Can an experiment stay small as it changes?

Compare a bounded working area with a fresh copy per attempt. Keep original, current and best verified states identifiable. Test changes to a shared dependency, a rename, a new untracked file, a stale edit and an interruption. Verify the records after a restart. Record who can edit each area and who still reads it.

Measure peak disk use, retained bytes per accepted change, recovery time and stale answers per query. Stop on unbounded growth, missing unique work or unverified recovery. Report cleanup candidates for review. Avoid automatic deletion.

## R3 · When should an index stay warm?

Use the same source and queries for direct search, a reusable lexical index, cold semantic retrieval, reopening a saved index and keeping it resident. Vary the number of questions. Change a file between batches and check freshness. Include the time to first useful answer while a larger index builds.

Measure discovery, build, open, lookup and answer separately. Alternate run order and report CPU, GPU, disk and RAM conditions. Include poor fits, such as a known file and a one-line question. Test parking one lane and resuming another before automating a switch.

## R4 · How much context earns its place?

Compare the same capable model with a minimal brief, an evidence packet, tools and selected skills. Keep the outcome, budget and independent grader fixed. Then vary model strength. Collect startup, cache reads, cache writes, generated tokens, tool calls, retries, missing results and verified outcomes. Report cost per correct job and the total cost of stops. Keep subscription usage separate from reported API-equivalent figures.

This can test the hypothesis that a strong worker with little startup context needs less correction than a cheaper worker with a large harness. The paging pilot had only one observation per setup.

## R5 · What should return to the allocator?

Start with one job, two readers, a synthesiser and a separate reviewer. Compare direct returns with a single batch return. Require unchanged findings, dissent, verified changes, unresolved decisions and a way to inspect the underlying evidence. Give the independent reviewer the approved objective and access to the source, excluding the workers' deliberations. Compare a fresh reviewer with a retained reviewer.

Repeat one bounded cycle. Check that documentation, changed files, refreshed evidence and the next assignment agree. Test an incorrect result that looks convincing, a missing worker and a job that already meets the objective. Measure wake-ups, repeated input, review overhead, fault detection and total time to acceptance.

The historical 30 → 15 → 6 → 3 chain is a starting observation. A [model-free rehearsal](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/complete-loop.md#rehearse-it-without-a-model) of ten such cycles over a held lane shows the plumbing holds. It measures no model behaviour. One cycle with six live agents on four models, one drift trial and one gate trial were then each run once. Their [raw records](../benchmarks/trials/2026-12-31-loop/README.md) are single runs, so they give no rate. A 100 Haiku → 50 Sonnet → 10 Opus → 1 Fable hierarchy and a smaller team of highly capable workers are competing ideas. Neither allocation is a recommended default. Compare equivalent work and account for every reviewer before scaling.

## Acceptance across a cycle

Assess the baseline, design the comparison, locate the implementation, run the named checks and get independent assessment. For delivery work, track merge, installation, loading, observed behaviour and measured benefit separately. An experiment can finish with a finding. An end-to-end rollout needs evidence through the last applicable step.

## Left open by the last pull requests

These are not experiments. The last pull requests of the earlier repositories left one choice open for the owner and one platform untested. They are recorded here so they are not lost.

- **Warn or refuse.** From Bare Agents 2.8.13 a plan and a launch [warn](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/commands.md#start-with-one-free-plan) about a packet that is the prompt file, may be a brief, or is the wider packet of another. The launch still sends it. Whether the launcher should refuse or skip such a file was left open. No trial here bears on it.
- **Platforms.** The last pull requests were not run on macOS. [What GitHub runs](../CONTRIBUTING.md#what-github-runs) lists the systems that are tested.
