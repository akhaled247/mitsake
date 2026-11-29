# Held-out synthetic root-ranker comparison disposition (2026-11-28)

Protocol: `2026-11-28-heldout-root-ranker-preregistration.md`. Results: `2026-11-28-heldout-root-ranker-results.json`. The preregistered runner completed all three fixtures and all 15 within-seed pairs with alternating arm order. Both arms used the normal Rust `SearchAgent.choose` path, 500ms total decision deadline, 125ms reserve, 12 candidates, 8 configured trials/candidate, and identical synthetic fixtures/seeds. No NWL23, game trace, match seed, or external lexicon asset was used.

| Fixture | Legal moves | Control median wall / rank | Cached median wall / rank | Control full trials | Cached full trials | Mean paired static-equity delta | Mean static-equity regret (control / cached) |
|---|---:|---:|---:|---:|---:|---:|---:|
| H1: EAT horizontal, AEIRST? | 85,518 | 410.6 / 145.2ms | 402.0 / 119.3ms | 0 | 64 | +4.4 | 4.4 / 0.0 |
| H2: AIR vertical, AEINRS? | 97,898 | 411.9 / 82.6ms | 408.6 / 123.4ms | 0 | 0 | +4.0 | 4.0 / 0.0 |
| H3: REST horizontal, AEILRS? | 35,448 | 385.4 / 286.2ms | 392.9 / 57.3ms | 0 | 96 | 0.0 | 0.0 / 0.0 |

Across 15 pairs, selected static-equity difference averaged +2.8 and median +4.0 for cached ranking. No decision exceeded 500ms; all 30 actions were legal. Cached ranking matched the exhaustive equity-top action on all H1 and H3 calls and 3/5 H2 calls. Control's H3 regret was also zero despite a 0/5 exact-action top rate because distinct legal moves tied at the exact maximum static equity. Cached rank time was lower on H1/H3, higher on H2, and paired wall time was similar. Cached ranking released enough work for 64 and 96 full trials median on H1 and H3; H2 remained ranking-bound in both arms.

Interpretation: this held-out synthetic evidence supports the cached ranker as a better static-equity selector and shows that it can fund additional depth-2 work under a fixed total decision cap on some dense boards. It does not establish game wins, strategic strength, generalization beyond three constructed positions, less total thinking time per game, or a win over Macondo. No tuning, exclusion, promotion, default/champion change, or official match was performed. Continue to require fresh authorized game confirmation for any strength claim.

Verification: `cargo test --lib deadline` passed 8/8; `pytest tests/test_depth2_rollout.py -k total_decision_deadline -q` passed 2/2; release extension was built before the run; `git diff --check` passed aside from repository line-ending notices. Runner source is `mitsake/scripts/compare_root_rankers_heldout_synthetic.py`; generic profiling helper is `mitsake/scripts/profile_deadline_fallback_synthetic.py`.
