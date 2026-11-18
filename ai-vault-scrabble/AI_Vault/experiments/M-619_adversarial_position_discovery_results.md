# M619 results: reachable low-branching endgame witness search

**Disposition:** Development gate failed at state-generation eligibility. No engine weakness, oracle value, or playing-strength inference.

## Frozen experiment

- Primary family: **Other — adversarial position discovery / counterexample generation** (family streak 1).
- Frozen baseline: champion-config `SearchAgent` on the current checkout, with registered depth-1/legacy/max-score/exact-threshold-6 settings. The worktree contains unpromoted code changes, so this is not represented as the historical champion binary.
- Reference: independent unpruned minimax; 150,000 recursive-call cap per state, 600-second aggregate analysis cap.
- Source/runtime freeze was written before collection. NWL23 lexicon SHA256: `fe303b9bee29cfe56415913e8c16bdc7c457631297bb1b74d242b16461dd540b`; runner SHA256: `1d96e2d09b78bfc7e59349646a2b6c90b6cc1acda0dfd0faff4930aff5db8094`.
- Local diagnostic seeds: `61910001–61910048`, split 24 development / 24 held-out. No M614 states or EX-182 match seeds were used.

## Outcome

The generator completed all 48 greedy self-play games in 118.603 seconds. It captured **zero** eligible states: no development or held-out state met the preregistered combination of bag empty, combined rack size 7–10, and 1–12 legal root plays. The predeclared discovery gate therefore failed with zero oracle calls. Held-out outcome evaluation remained sealed; the frozen cohort itself contains no retained states.

This is a sampling/stratum-feasibility failure, not evidence that the champion-config policy is accurate or inaccurate near its exact-search threshold. Since no state entered the cohort, legal-state reconstruction, baseline choice, and oracle behavior could not be exercised in this experiment.

The first runner launch stopped before collection because it imported `rust_engine_enabled` from the wrong module. The import was corrected in a preregistered pre-collection amendment; no data or seeds were consumed by that launch. The corrected source/runtime freeze preceded the full run, with all criteria unchanged.

## Artifacts and reproduction

- `M-619_adversarial_position_discovery_preregistration.md`
- `M-619_external_research_audit.md`
- `M-619_implementation_freeze.json`
- `M-619_position_cohort.json`
- `M-619_cohort_freeze.json`
- `M-619_development_results.json`
- `M-619_heldout_results.json`
- Runner: `mitsake/scripts/m619_adversarial_position_discovery.py`
- Reproduce with `mitsake/.venv/Scripts/python.exe mitsake/scripts/m619_adversarial_position_discovery.py` (would overwrite the same M619 paths; do not rerun unchanged).

No benchmark criteria, official thresholds, defaults, champion status, or promotion gates changed. The M619 seed block is spent. Follow the post-disposition slate before registering another substantive experiment.
