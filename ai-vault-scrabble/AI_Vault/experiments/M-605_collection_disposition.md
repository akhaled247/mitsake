# M605 invalid collection disposition

The initial attempt on preregistered seeds 20270333–20270372 is invalid and excluded. The collector ran without `--macondo-dir`; EX-043 therefore used its default `.tools/macondo-v0.13.8` instead of the preregistered Macondo v0.13.9. It also used the default shared helper because `MACONDO_CGP_BOT_EXE` was not set. The mismatch was detected before any outcome analysis. The process was stopped; its partial turn stream is preserved as `bench-external/M-605_INVALID_default-v0.13.8_partial_turns.jsonl` for diagnostics only. No results, states, or labels from it may enter M605 metrics.

The contaminated seed block is retired under the no-replacement rule. Do not rerun 20270333–20270372. A corrected fresh cohort is preregistered separately on seeds 20270373–20270412, with explicit Macondo 0.13.9 binary/data path, the M569-pinned CGP helper, 12-second sim context, one thread, and pinned runtime environment. This amendment changes only cohort provenance and invocation; selection rules, model, hypotheses, estimands, budgets, and gates remain fixed.

The first launch freeze records the collector inputs but omitted the executable/data paths. Treat it as an incomplete invalid-run manifest, not as a valid cohort freeze. The corrected cohort receives its own complete prelaunch manifest.
