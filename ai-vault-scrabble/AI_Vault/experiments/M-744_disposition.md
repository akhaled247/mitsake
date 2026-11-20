# M744 disposition: Pareto support Tier 2 telemetry incomplete

**Date:** 2026-11-20. **Primary family:** Root candidate generation and action support. **Classification:** Tier 1 passed; Tier 2 stopped as incomplete after the one-shot retry runner reported a digest-serialization error. No strategic or strength result.

## What was verified

M744 implements an opt-in native/Python support rule: compute score, current rack-leave value, and geometric triple-word exposure for legal plays; peel nondominated fronts and order within fronts by current equity. The treatment matches the unique support count of the existing equity-score union. It does not alter defaults or the champion.

The release native extension built successfully. Twenty-eight focused tests passed, covering a synthetic dominated-action fixture, opt-in eligibility, deterministic support and Python/Rust parity on a legal NWL23 opening. This verifies component behavior only.

The first seedless runtime fixture used 264 legal actions and produced control/treatment support sizes of 15 each. Across ten calls per arm, median selection time was 16.50ms control vs 17.91ms treatment; p95 was 18.32ms vs 18.34ms. Both timing limits passed. However, that probe did not capture peak working set.

Under amendment 01, the distinct turn-9 fixture invoked both arms and called Windows `GetProcessMemoryInfo`, but a missing `Board.to_rows()` method raised after measurement and before output. No result was persisted; that root is retired. Amendment 02 preregistered a fresh turn-10 fixture, corrected runner, and the original gates. Its output persisted the required resource/support metrics, but the runner then reported `INCOMPLETE` because an additional public-state digest attempted to serialize a method. Recorded turn-10 metrics: 227 legal actions; 14 unique legal actions in each arm; control/treatment rank times 16.448/16.880ms; total wall 3.999s; PeakWorkingSetSize 387,444,736 bytes (<2GiB). The output is `M-744_tier2_feasibility_retry1.json` and freeze is `M-744_tier2_freeze_retry1.json`.

The numeric resource/support gates are satisfied, but the frozen amendment treats a failed/incomplete run output as a Tier 2 stop. Do not relabel the runner's `INCOMPLETE` status, do not retry, and do not reserve or run the 300-seed source cohort. The extra digest was not a preregistered strength metric, but its serialization failure still closed this one-shot fixture by amendment.

## Interpretation and continuation

The Pareto action-support mechanism has not been evaluated on hidden-world action values. Timing and memory data are feasibility-only and not evidence of improved move quality. The serializer error is an experiment-runner defect, not falsification of Pareto support. Preserve all three attempts; do not reuse any fixture for strategic value comparisons. No M744 source seeds or Macondo seeds were reserved or used.

The action-support implementation remains opt-in and unpromoted. No production default, champion, EX-182 criterion, benchmark definition, or seed policy changed. Next fresh Macondo seed remains 20297180. M745's completed three-family slate selects restricted-sequence double-oracle feasibility in `M-745_post_disposition_three-family_slate.md`, with its protocol in `M-745_restricted_sequence_double_oracle_preregistration.md`. M744 remains untested and closed; do not use its fixtures or collect its source cohort.

## Artifacts

- Registration: `M-744_pareto_root_support_preregistration.md`, amendments 01-02.
- Tier 1: `M-744_tier1_validation.json`.
- Tier 2: `M-744_tier2_feasibility.json`, `M-744_tier2_feasibility_retry1.json`, and `M-744_tier2_freeze_retry1.json`.
- Implementation: `mitsake/scrabble_engine/agents.py`, `mitsake/scrabble_native/src/search.rs`.
- Tests: `mitsake/tests/test_search_candidate_pool.py`, `mitsake/tests/test_rust_union_candidate_parity.py`.
