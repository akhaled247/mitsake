# Held-out one-pass root ranker disposition (2026-11-28)

Protocol: `2026-11-28-heldout-onepass-preregistration.md`. Results: `2026-11-28-heldout-onepass-results.json`. All 15 preregistered within-seed pairs completed in alternating arm order. Both arms used normal Rust `SearchAgent.choose`, same synthetic position and seed, 500ms total deadline, 125ms reserve, 12 candidates, and 8 configured trials/candidate. All lexicons were generated in memory; no NWL23, external word list, game trace, or game seed was read.

| Fixture | Legal moves | Control selected equity / regret | One-pass selected equity / regret | Median full depth-2 trials control / one-pass | Mean paired equity delta |
|---|---:|---:|---:|---:|---:|
| H4: TEAR horizontal, AEIRST? | 66,180 | 33.44 / 4.06 | 37.50 / 0.00 | 0 / 89 | +4.06 |
| H5: RISE vertical, AEINRS? | 75,692 | 28.40 / 9.10 | 37.50 / 0.00 | 0 / 91 | +9.10 |
| H6: STIR horizontal, AEIRST? | 66,180 | 32.30 / 5.20 | 37.50 / 0.00 | 0 / 88 | +5.20 |

Across all 15 pairs, cached one-pass selected the exhaustive synthetic static-equity top in 15/15; control did so in 0/15. Paired static-equity improvement was positive in all pairs, with overall mean +6.12 and median +6.0. Each arm generated the same complete root count per fixture in every paired run. One-pass completed 70–97 full depth-2 trials per call; control completed none. Median decision wall stayed similar by fixture (roughly 395–397ms); ranking medians favored one-pass in all three fixtures. No decision exceeded 500ms; all 30 actions were legal.

Interpretation: the one-pass support scan repairs a ranking-budget failure on these positions and funds additional rollout work at the same wall budget. Because all fixtures are constructed over combinatorial artificial lexicons and the primary quality metric is static equity, this does not establish strength against humans/Macondo, strategic outcome quality beyond equity, or reduced total game thinking time. No tuning, exclusion, promotion, or default/champion change was made. The result supports retaining the cached one-pass implementation for the explicit deadline path while preserving the existing competitive safeguards.

Verification: `cargo test --lib deadline` 8/8, focused total-deadline pytest 2/2, release extension rebuilt, and `git diff --check` passed with repository line-ending notices. Runner: `mitsake/scripts/compare_root_rankers_heldout_onepass_synthetic.py`.
