# M742 disposition: sampled hidden-history subgame feasibility

**Date:** 2026-11-19. **Primary family:** Search structure and endgame solving (streak 1). **Outcome:** Tier 1 passed; registered Scrabble feasibility failed at the parent resource cap. No strength evidence.

## Registered claim and evidence

M742 preregistered an explicit perfect-recall scenario-tree compiler and exact sequence-form solve, distinct from EX-242's shared UCB visit pooling and absent from M718's toy matrix/probe implementation. Tier 1 passed: five focused tests covered the strategy-fusion reversal, private-observation split, action-support constraints, invalid information-set rejection, and 100 deterministic finite trees compared against an independent normal-form LP. The largest asserted value/duality error was within 1e-8; the test suite completed in approximately 36 seconds.

The deterministic public NWL23 fixture was captured and frozen before Tier 2. It contains ten source plies, 48 board tiles, bag count 38, and 191 legal root plays. Only its public digest and aggregate counts were persisted; actual source racks, ordered bag, moves, scores, and outcomes were not.

Tier 2 did not produce a worker report. The first launch failed before worker start due to package import path; a preregistered invocation repair was frozen before retry. The corrected run then exceeded the 20-second parent cap and was terminated. The worker produced no result artifact, so no selection, payoff, policy, regret, or hidden assignment was read or retained. The registered failure is `FAIL_PARENT_RESOURCE_CAP`; it is not evidence for or against strategic strength.

## Diagnosis and limits

The aggregate timeout does not identify whether cold fixture reconstruction, repeated exhaustive legal reply generation, information-set compilation, or the LP dominated runtime. Static source review identifies repeated full reply generation as a plausible cost, but that cause is unverified. Do not repeat the same fixture, runner, caps, or source unchanged. Any component profiling or architecture change needs a new preregistration and a new fixture frame.

The Tier 1 solver remains a validated synthetic primitive. The Scrabble adapter failed the registered one-fixture feasibility gate, so there is no basis for the separate competitive panel. No Macondo seed was consumed; next fresh Macondo seed remains 20297080. Champion/defaults, EX-182, and promotion gates are unchanged.

## Artifacts and reproduction

- Registration: `M-742_delayed_resolution_subgame_preregistration.md` and amendments 01-02.
- Tier 1 source freeze and result: `M-742_implementation_freeze.json`, `M-742_tier1_results.json`.
- Tier 2 sources and fixture: `M-742_tier2_source_freeze.json`, `M-742_tier2_source_freeze_amendment01.json`, `M-742_fixture_public_digest.json`, `M-742_fixture_freeze.json`.
- Runner preflight correction: `M-742_tier2_runner_launch_correction01.md`.
- Tier 2 attempt: from `mitsake/`, `.venv/Scripts/python.exe -m scripts.m742_run_tier2`; parent killed the process at 20 seconds with no worker artifact.

## Continuation

The M742 Search family remains streak 1. Do not modify the champion or run a Macondo panel for M742. Generate a three-family slate for the next hypothesis; candidate directions include Compute allocation with event-keyed paired worlds, Evaluation with lead/volatility-conditioned utility, and Belief with a discrete opponent-profile posterior. The next hypothesis must have a newly frozen fixture and exact reproducible gates.
