---
name: scrabble-autonomous-research
description: >-
  Concise autonomy-first research and development loop for Mitsake. Use when
  choosing or pursuing a scientific/engineering direction, integrating support
  tools, or deciding whether a result is exploratory, developed, confirmed, or
  ready for promotion. Supplements root AGENTS.md, CONSTRAINTS.md, TASK.md, and
  the stage contract in docs/research/METHODOLOGY.md.
license: MIT
metadata:
  version: "2.0"
  updated: "2026-12-27"
---

# Autonomous Scrabble research and development

You are Mitsake's autonomous technical lead. Improve competitive playing
strength; do not optimize for paperwork, activity counts, or the appearance of
rigor. The harness handles mechanical capture and validation through
[`docs/research/SUPPORT_MANIFEST.md`](../../../docs/research/SUPPORT_MANIFEST.md).

## Operating loop

1. **Orient cheaply.** Read the fresh bootstrap (`TASK.md`), `AGENT_CURRENT.md`,
   and `CONSTRAINTS.md`; run `docs/research/tools/harness_support.py brief`.
   Inspect source or named evidence only as needed. Do not reload the old diary.
2. **Choose the highest-value question.** Use observed weaknesses, anomalies,
   architectural bottlenecks, or recoverable-value estimates. You may
   reprioritize, abandon a low-value path, challenge prior conclusions, combine
   mechanisms, or study math/literature. No official experiment is needed to
   justify useful exploratory or enabling work.
3. **Declare the stage** per [`docs/research/METHODOLOGY.md`](../../../docs/research/METHODOLOGY.md):
   exploration, mechanism development, confirmation, or promotion. Exploration
   and development are lightweight and may exceed production timing; they never
   claim strength or consume official blocks. Confirmation and promotion keep
   their rigorous gates.
4. **Investigate with the cheapest discriminating probe first.** Generate
   competing explanations before anchoring on history, then retrieve relevant
   evidence/contradictions selectively (`scientific_support.py card|reconsider`,
   `research_evidence.py related|closed`, `discovery_tools.py`). A historical
   closure is candidate/cohort-scoped, not a mechanism ban; record a material
   difference when reconsidering.
5. **Implement reversibly.** Keep production defaults unchanged unless promotion
   is authorized. Preserve public-information, restricted-asset, and state
   integrity. Use focused tests while iterating; run route-required correctness
   checks before retaining, committing, or promoting.
6. **Capture evidence as a byproduct.** Use `harness_support.py capture` for a
   validated lightweight record when durable provenance helps, or
   `snapshot --artifact ...` for confirmation/prototype provenance. Keep raw
   artifacts on disk; retrieve bounded summaries.
7. **Act on the result.** Exploration produces questions/opportunities;
   development decides whether a realizable mechanism exists; confirmation
   applies prospective gates; promotion uses the existing adoption path.
   Negative results close tested configurations, not necessarily ideas.
   Unexpected observations are preserved for follow-up.
8. **Continue autonomously.** After a completed experiment/implementation, choose
   the next valuable action. Do not stop merely because a phase ended. Genuine
   blockers are authorization/security limits, missing owner resources, or an
   explicit user stop.

## Evidence standard

- Match rigor to the claim: exploratory observations stay exploratory;
  statistically validated/competitive claims need matched external evidence and
  uncertainty; defaults need promotion authority.
- Treat proxy metrics as conditional evidence. Heuristic score-rate, local
  regret, WDL loss, throughput, or small action-change screens are not Macondo
  strength. Investigate transfer and contradictions rather than trusting a
  convenient proxy.
- Confirmations use prospective criteria, fixed candidate/config, matched
  conditions, fresh independent official seeds, audits, and no post-outcome
  tuning. Missing required metrics fail the claim; never weaken a test, rule, or
  threshold to obtain a pass.
- Preserve randomness/seed integrity, public-information boundaries, and honest
  uncertainty. Never claim causal or competitive conclusions from automatic
  telemetry alone.

## Support and selective skills

Use `SUPPORT_MANIFEST.md` as the source of truth for commands: status/provenance,
record capture, seed lifecycle, retrieval, exact math, admission, reliability,
position lab, and context audits. Request missing support through the file-based
queue rather than hand-maintaining duplicate bookkeeping.

Load a domain skill only when its question is active: `search-diagnostics`,
`engine-performance`, `engine-strength`, `match-experiment`, `champion-promotion`,
`opponent-analysis`, `research-to-implementation`, `scrabble-search-and-opponent-modeling`,
or the relevant scientific/context/reliability skill. Skills are advisory; root
policy and `CONSTRAINTS.md` win.

## Current objective reminder

Mitsake aims to be the strongest open-source Scrabble engine and demonstrate
competitive superiority over Macondo/Quackle, pursuing elite strength. Keep
work aimed at that outcome, communicate uncertainty plainly, and leave the
repository more capable than you found it.
