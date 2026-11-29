# Reduced-budget one-pass ranker disposition (2026-11-28)

Protocol: `2026-11-28-reduced-budget-onepass-preregistration.md`. Results: `2026-11-28-reduced-budget-onepass-results.json`. All 15 preregistered pairs completed in alternating order. Control used the old repeated-equity comparator with 500ms total budget and 125ms reserve; treatment used cached one-pass ranking with 400ms total and 100ms reserve. Both used normal Rust SearchAgent, same boards/racks/within-pair RNG seeds, 12 candidates, and 8 configured trials/candidate.

| Fixture | Legal roots generated (both arms) | Control median wall | One-pass median wall | Control full trials | One-pass full trials | Treatment static-equity gain | Control regret / one-pass regret |
|---|---:|---:|---:|---:|---:|---:|---:|
| H7: TIER horizontal, AEIRST? | 66,180 | 393.5ms | 319.9ms | 0 | 86 | +4.8 | 4.8 / 0.0 |
| H8: RAIL vertical, AEILNR? | 75,692 | 396.2ms | 323.2ms | 0 | 68 | +9.2 | 9.2 / 0.0 |
| H9: SIRE horizontal, AEILRS? | 75,692 | 397.4ms | 321.3ms | 0 | 45 | +6.0 | 6.0 / 0.0 |

Cached one-pass selected the exhaustive synthetic static-equity top in all 15 treatment pairs; control did so in 0/15. Paired static-equity improvement was positive in every pair; overall mean +6.67, median +6.0. Treatment median decision wall averaged 321.5ms vs 395.7ms control, 74.3ms (18.8%) lower, despite a 20% lower configured cap. Each arm generated the complete same root set on every run. All 30 actions were legal; neither arm exceeded its configured deadline.

Interpretation: this is encouraging per-decision efficiency and static-equity evidence on three artificial lexicons/positions. It does not prove game wins, strategic strength, reduced total game thinking time, or superiority over Macondo. No NWL23 or external data, match/game seed, tuning, promotion, or default/champion change. The broader goal still requires fresh authorized same-hardware Macondo matches under existing promotion safeguards.

Verification: release extension already built for the one-pass implementation; Python runner compiled; `cargo test --lib deadline` 8/8 and focused total-deadline pytest 2/2 passed after the implementation. `git diff --check` passed with repository line-ending notices. Runner: `mitsake/scripts/compare_root_rankers_reduced_budget_synthetic.py`.
