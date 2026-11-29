# M847 checkpoint: transpose-key transfer failed

- **Current champion/defaults:** unchanged. M794 remains the latest valid competitive screen and did not advance.
- **Preregistration:** `experiments/M-847_reachable_transpose_tt_transfer_preregistration.md`; source and cohort were frozen before comparison.
- **Outcome:** eight fresh local bag-empty reachable states (<=6 combined rack tiles), seeds 8471001, 8471002, 8471003, 8471004, 8471005, 8471007, 8471009, 8471010. Exact value/action parity 8/8; legal transition/invariant 8/8. All boards transpose-asymmetric; node counts identical in every pair, 0/8 >=10% reductions. Transfer gate failed.
- **Timing caveat:** `process_time` values quantized at 0.015625 s; one treatment call measured zero. The worker's 0.0302 geometric CPU ratio is unreliable. Do not cite speed. No rerun or alternative analysis on the frozen cohort.
- **Artifacts:** `experiments/M-847_results.md/.json`, `M-847_cohort_freeze.json`, `M-847_source_freeze.json`, and `M-847_children/{capture_worker,compare_worker,capture_supervisor,compare_supervisor}/`. Position SHA-256 `0bf80b3e3457767c36fb11dc25e9fb0fc422940aa767c32106ca18f8e66b695c`; paired-result SHA-256 `4ab58e654b86bd13a62db882b04ff5a5d4f62a0bd17a81d01c97d5a438b56d42`.
- **Scope:** diagnostic only; no Macondo, official seeds, cloud, strength claim, production-default change, or promotion. M796 host and M815 cloud-rights constraints remain.
- **Next:** Before a new substantive implementation, prepare the M848 three-family slate required by the research-diversity policy. Search structure is now at a two-experiment streak, so select a different primary family. Compare evidence from prior hypotheses, practical strength potential, information value, resource cost, and external source support. Do not rerun M847 or consume official benchmark seeds.
- **Reproduction:** archived compare command is in `experiments/M-847_source_freeze.json`; do not execute it because the cohort is closed.
