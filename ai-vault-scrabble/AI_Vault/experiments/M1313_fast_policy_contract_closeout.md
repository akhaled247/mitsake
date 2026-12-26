# M1313 fast policy contract closeout

**Disposition: parity passed; no production or training-policy change.** Eight fresh public roots and eight duplicate/blank-rack synthetic cases compared `native_topk_static_equity(k=6)` with production native equity-six ranking. Production matched an independent full legal-play sort in all 16 cases. Fast values matched declared loaded-KLV static equity and were nonincreasing in all 16. No non-tie mismatch was found.

The APIs returned different sequences in 7/16 cases, all due to equal-value ordering; the fast API uses stable move-generation order where production then breaks equality by score and `tie_key`. Top-six support differed in two synthetic tied-boundary cases. Across the eight actual roots, support agreed and the top action agreed in all eight. These are documented API-specific tie effects with no demonstrated actual-root action impact. No arbitrary tie change is warranted.

The initial JSON mislabeled the package initializer hash as the native extension hash. `M1313_environment_hash_correction.json` preserves the original result SHA and records the exact `.pyd` path/hash. This provenance correction changes no measured result.

No games, outcome data, match seeds, or strength claims were involved. Evidence: `M1313_policy_contract_preregistration.md`, `M1313_policy_contract.json`, `M1313_environment_hash_correction.json`, and `mitsake/scripts/m1313_fast_policy_contract.py`.

Next route: idea 4 in `LUNA_ENGINE_IDEAS_04.md`, a fresh bounded direct terminal-value pilot that retains zero/tied match-point differences rather than requiring stable nonzero labels. All data must use new public roots and fresh hidden-world/continuation seeds; M1297 exposed held-out data remains quarantined.
