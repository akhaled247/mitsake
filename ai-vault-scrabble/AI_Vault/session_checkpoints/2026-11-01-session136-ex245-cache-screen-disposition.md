# Session 136 checkpoint: EX-245 cache screen disposition

## Mission state

NWL23 rung 13 (`macondo-simming`) remains blocked. EX-245 is an exploration-only package under the owner-approved post-EX-239 policy. No rung advancement or champion default change.

## EX-245 outcome

- Treatment screen, seeds `20264591`–`20264595`: 1–0–4, mean spread **−46.8** (95% CI **−134.67 to +41.07**), score rate **0.20** (95% CI −0.192 to +0.592), cap hit 30/62 (0.484), mean search 5,337.9 ms/decision, total wall 1,044.6 s.
- Matched control, seeds `20264596`–`20264600`: 2–0–3, mean spread **−77.6** (95% CI **−260.55 to +105.35**), score rate **0.40** (95% CI −0.080 to +0.880), cap hit 28/58 (0.483), mean search 5,382.0 ms/decision, total wall 696.2 s.
- Treatment completed 53,268 full trials and 15,148 depth-1 fallbacks. Control completed 51,001 full trials and 12,871 fallbacks.
- The treatment met the preregistered crushed stop threshold. The expected context build/reuse counters were absent from panel JSON and available replay records, so the performance/fidelity gate did not pass. No confirm or guardrail ran.
- The treatment replay was interrupted during its third game after the Macondo helper exceeded 4 GB and made no observable progress. Two games / 45 plies remain as incomplete diagnostic evidence only. Do not use the replay to attribute panel outcomes.

## Verification

- Pre-change full pytest: 458 passed, 1 skipped.
- Focused Rust cache parity/reuse test passed; Rust release suite 27 passed; focused depth-2 pytest 29 passed; release native build succeeded.
- Final full pytest: **459 passed, 1 skipped in 393.63s**.
- Worktree was dirty at panel revision `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the hash does not include the treatment implementation.

## Seed disposition

Consumed: treatment `20264591`–`20264595`, control `20264596`–`20264600`. Reserved, unused, unavailable for recycling: confirms `20264601`–`20264620`, guardrail `20264621`–`20264625`. Register entirely fresh blocks above `20264625` for M-261.

## Artifacts

- Results: [`EX-245_movegen_context_cache_results.md`](../experiments/EX-245_movegen_context_cache_results.md)
- Preregistration: [`EX-245_movegen_context_cache_preregistration.md`](../experiments/EX-245_movegen_context_cache_preregistration.md)
- Partial replay: `../experiments/traces/EX-245-treatment-screen.jsonl`
- Updated seed ledger: [`benchmark-seeds.md`](../../../../docs/plan/benchmark-seeds.md)

## Next

M-261 must survey an untried exploration package, register fresh seeds before preregistration, and use the expanded lane where justified: integrated hypotheses, up to 6,000 ms per decision, bounded 8-hour effort, 2-hour five-game screen, and 4-hour 20-game exploration confirm. Promotion remains frozen to EX-182 with mean spread at least +8 and 95% CI lower bound above zero.
