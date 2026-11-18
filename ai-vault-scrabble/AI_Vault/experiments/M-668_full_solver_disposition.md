# M668 full-solver compact-key disposition

**Date:** 2026-11-16  
**Primary family:** Runtime, correctness, and measurement infrastructure; infrastructure-only, so it does not advance or reset the substantive family streak.  
**Status:** Closed; exact identity mechanism passed, registered full-solver speed gate failed.

## Result

The corrected, hash-verified release run compared the existing exact-search state key with the compact tile-count key over the preregistered 16 synthetic bag-empty eight-tile fixtures. All exact score, pass/play, canonical root action, and expanded-node checks matched. The registered median paired baseline/compact solve-time ratio was **1.0012**, below the **1.10** gate. No fixture's median compact-key slowdown exceeded 20%. The 80 paired solves took 0.045 seconds in total.

This does not meet the full-solver runtime gate. The earlier un-frozen 1.0024 timing is exploratory. A later launch with a bad working-directory hash check and uncaptured process result is unobservable and excluded. The valid run used the unchanged preregistered fixtures, estimator, and threshold after the fail-fast hash-check/capture repair. See the two protocol-correction notes and `M-668_full_solver_source_freeze.json`.

## Interpretation

The key-only microbenchmark's 2.0841x improvement did not transfer to full solves on these fixtures. At this scale, key construction is not a material share of total solve time, or the fixtures do not exercise enough transpositions for the key cost to matter. The result rejects advancement of this compact-key candidate under the registered gate; it does not establish that compact keys can never help larger reachable searches. No search/default/champion/EX-182 or strength claim follows. Keep the key prototype and generic test seam as archived diagnostic code only; production remains on the legacy key.

## Verification and reproduction

Frozen valid probe:

```powershell
$env:PYTHONHOME = 'C:\Program Files\WindowsApps\PythonSoftwareFoundation.Python.3.13_3.13.3824.0_x64__qbz5n2kfra8p0'
cargo test --release endgame::tests::full_exact_solver_compact_key_parity_and_timing_probe -- --nocapture
```

Run from `mitsake/scrabble_native`; verify all source/protocol SHA-256 values in `M-668_full_solver_source_freeze.json` from the repository root first. Outcome: exact parity passed, runtime gate failed, process exit 0. The other 18 `endgame::tests` passed in a separate release run with the timing probe excluded; the probe itself passed its correctness assertions.

The compact key and generic solver seam remain test-only. No production files beyond the Rust endgame module were changed for M668; no seeds were used.

## Next research implication

The performance bottleneck in M665/M666 is not explained by tile-multiset key construction on small synthetic endgames. A follow-up should change the search/decision mechanism or profile reachable difficult positions under a new preregistration, rather than repeat this key benchmark unchanged. M668 contributes no playing-strength result.
