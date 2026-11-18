# M681 disposition — exact public-information root policy

**Date:** 2026-11-16  
**Primary family:** Search structure and endgame solving (streak 1)  
**Secondary family:** Belief state and hidden-information modeling  
**Classification:** Development feasibility failure; strategic hypothesis unadjudicated  
**Production status:** No default, champion, ladder, or EX-182 change.

## Registered claim and frozen procedure

M681 preregistered an exact public-information root policy against a top-static-equity root action followed by the same GreedyAgent continuation. Each selected NWL23 bag-1-3 root used exact hidden-rack support, one shared first action, an observation-consistent second root action, and exact chance. The treatment and baseline were independently recomputed by physical-tile-index subset enumeration. Per-policy/per-root limits were 250,000 expansions, 60 seconds, and 2 GiB.

The registered cohort was collected once from local RandomAgent self-play seeds 6810201-6810240. It contains only sanitized public roots, acting racks, and public unseen multisets; no opponent rack or bag order was serialized. Collection produced 37 eligible games (18 development, 19 heldout). Public complexity ranking was frozen before any policy values. The top 10 roots in each split were selected.

## Correctness and feasibility

Focused Tier 1 verification passed 9/9 tests across M681 and M675 information-set tests. On a legal-tile-invariant low-bag fixture, the optimized treatment and baseline values exactly matched a separately implemented physical-index subset oracle. The selected treatment move was legal in every indistinguishable hidden world. This verifies the tested toy-tree mechanism, not the full cohort solver.

All ten selected development treatment evaluations reached the registered 60-second wall cap. None produced an exact treatment value, so no baseline or independent value-oracle call was started for those roots. Total development evaluation time was 600.28 seconds. The partial results record each timeout and the frozen root descriptors; the runner did not record expansion counts at timeout, which limits diagnosis of whether wall time or expensive branching dominated before the cap.

| Development roots | Exact treatment values | Resource caps | Oracle mismatches |
| ---: | ---: | ---: | ---: |
| 10 | 0 | 10 | 0 observed* |

*No cohort oracle call completed; zero observed is not evidence of cohort oracle parity. Tier 1 fixture parity passed independently.

The heldout public cohort and its top-10 ranking remain frozen, but **no heldout policy values were opened**. After 10/10 development treatments failed the hard cap, heldout computation could not provide a confirmation of a treatment value or a useful-effect estimate. Stopping before heldout values is a feasibility disposition; it does not alter any registered threshold or imply evidence for or against the strategic hypothesis. The M681 local seed block is retired and must not be reused for tuning or replacement.

## Interpretation

This experiment shows that the registered exhaustive treatment was not feasible on the preregistered complexity-selected development roots under its 60-second cap. It does not show that public-information search is strategically worse, because no exact treatment-minus-baseline value was obtained. The top selected states included 29-92 hidden worlds and 41-2,645 legal root plays. Repeated full second-decision evaluation for every first action is a likely cost source, but the frozen runner did not preserve enough partial counters to establish the bottleneck. Treat that explanation as a follow-up hypothesis, not a finding.

After the frozen M681 run, a non-preregistered runtime probe on the separate synthetic Tier 1 fixture generated the same 44 legal plays with Python and Rust move generators. Across 30 warmed calls, median latency was 1.605ms Python and 0.432ms Rust; first-call latency was 4.656ms and 6.689ms respectively. This tiny fixture does not explain the cohort timeouts or establish an end-to-end search speedup. It is only a reason to measure native generation on a fresh controlled search fixture in future runtime work.

Do not repeat the same full-width procedure on these roots or seeds. A future search-family experiment needs a materially different computation-sharing or admissible-pruning mechanism, a fresh cohort, and preregistered progress counters. The next substantive hypothesis must be chosen from a fresh three-family slate under the Research Diversity Policy. M680's sealed partial labeled stream and M675 roots/heldout values remain excluded.

## Frozen artifacts and reproduction

- Preregistration: M-681_public_information_root_search_preregistration.md
- Implementation/native/lexicon/leave-table freeze: M-681_implementation_freeze.json; embedded freeze digest c5e5f25b92864b31571a8062ce7c013607a62f36c0f8ca7c36d2f0f09ce2e298; artifact SHA-256 d6646e30a8e650a48338234e8f7a07b7e4283d897508c870cb989f2da7e5be64
- Public cohort: M-681_public_cohort.json; SHA-256 bff833850c2daf1e4ee8ec29938e2430bcfbc1c75e7f078b7af21a7d60be4187
- Blind ranking freeze: M-681_cohort_freeze.json; SHA-256 af473e516d2b6a71716c145b93b851110fea8959ef0959b67baecde4348d1da5
- Development exact results: M-681_development_exact_results.json; SHA-256 0fecb7fc2dd6f57cf0eaa89f113426c5993fdde209e992012656b2cafabb7934
- Development analysis freeze: M-681_development_analysis_freeze.json; embedded digest b88374699574ed841fd6810f82cdb818c86f4f7176c14f3809fb840e4cfce369
- Focused command, from mitsake/: .venv/Scripts/python.exe -m pytest tests/test_m681_root_policy.py tests/test_m675_information_set.py -q
- One-shot collection: .venv/Scripts/python.exe scripts/m681_collect.py
- Blind ranking: .venv/Scripts/python.exe scripts/m681_freeze_cohort.py
- Development evaluation: .venv/Scripts/python.exe scripts/m681_run.py development
- Development freeze: .venv/Scripts/python.exe scripts/m681_freeze_development.py

## Next action

Retain M681 as an informative exact-search feasibility failure. Build a new three-family slate, choose a different primary family, preregister a materially distinct hypothesis, and use fresh data. Before any follow-up exact solver run, add bounded progress/expansion diagnostics and verify feasibility on non-cohort fixtures.
