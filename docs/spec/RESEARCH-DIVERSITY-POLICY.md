> CURRENT OWNER OVERRIDE (2026-11-19): The active mission is docs/plan/mitsake-integration-efficiency-mission.md. The content below is historical reference for the previous open-ended phase. Its discovery-first mandate, mandatory family rotation and QD requirements are superseded for the integration phase. Original experiment rules and correctness/seed/promotion safeguards still apply.
# Research diversity policy

**Purpose:** prevent the open-ended Mitsake research mission from collapsing into repeated local variations while preserving evidence, correctness, and promotion standards.

## Effective point

Apply this policy when selecting the next new research hypothesis after M-611 has been completed or formally disposed of. M-611 remains governed by its existing preregistration, frozen inputs, and seed rules. Do not reopen its data or alter its acceptance criteria to apply this policy retroactively.

## Family assignment

Before preregistration, assign each substantive hypothesis one primary mechanism family. Use the following stable families unless the mechanism is materially outside them:

- Search structure and endgame solving
- Belief state, rack inference, and hidden-information modeling
- Opponent action or reply policy
- Root candidate generation and action support
- Compute allocation, sampling, and metareasoning
- Evaluation, utility, and learned value or policy models
- Data, opponent characterization, or empirical behavioral models
- Runtime, correctness, and measurement infrastructure
- Other: define the mechanism and explain why existing families do not fit

Classify by the mechanism being tested, not by code changed, experiment ID, data source, or a renamed variant. Record secondary families for integrated packages, but choose one primary family for the consecutive-experiment rule. Infrastructure-only work that tests no playing or decision mechanism is recorded but does not reset or advance the substantive-family streak.

## Hard diversity guardrail

After two consecutive substantive experiments in the same primary family, the next new hypothesis must use a different primary family. Before choosing it, record at least three candidate hypotheses from three distinct families and compare their evidence, expected information value, potential strength impact, cost, and uncertainty. Choose among that slate using the documented evidence; do not default to the most recent experiment's nearest variation.

A same-family exception is limited to either:

1. A correctness, data-integrity, or protocol repair needed to finish or formally dispose of an already registered experiment, without changing its hypothesis or examining outcomes beyond its frozen rules; or
2. A documented result that makes a same-family follow-up unusually valuable. The record must identify the new evidence, explain why the three-family slate does not offer comparable information value, and state why the follow-up is not a threshold or implementation retune on the same evidence.

Exceptions do not permit changing frozen criteria, reusing held-out outcomes for tuning, or relabeling a mechanism to evade the family rule. Record the exception and its rationale before implementation or new data collection.

## Required record and selection

For each substantive experiment, add its primary family, any secondary families, and whether it advances the family streak to the preregistration and result record. At disposition, update the streak and the next required family in `AGENT_CURRENT.md` and the active task routing. If the current streak reaches two, route the next task to a different family or document a permitted exception before creating a new experiment task.

The diversity rule selects where to explore; it does not weaken correctness, resource, privacy, seed, compute-matching, or official promotion requirements. Diagnostics remain distinct from strength evidence. Historical experiment artifacts remain immutable research evidence and are not deleted or rewritten to satisfy this policy.
