# M1407 closeout — rare but decisive exact endgame mistakes; integration gate failed

**Verdict: no integration advance.** Across 300 fresh first bag-empty roots with 7–14 combined rack tiles, Mitsake's current 6×4 SearchAgent completed in median 23.56 ms and p95 203.71 ms; no choice exceeded 2,050 ms. The 100 ms exact root solver completed 90 roots, and fixed-action exact proofs completed 107. Both proofs completed on 62 roots. On those, the production choice had a strictly worse exact W/D/L category in **3/62** cases; all three were two-category gaps (exact root win versus production loss). There were zero contradictions.

The preregistered gate required at least five strict regrets among at least 20 paired proofs. The 3/62 result fails it. This is strong evidence that rare, large endgame errors exist, but it does not authorize an integration or strength claim. Current search often uses far less than the 2 s cap; root-proof completion/order is the next diagnostic target. No source/default changed.

Evidence: `M1407_results.json`, `M1407_progress.jsonl`, `M1407_smoke.json`, and `M1407_source_freeze.json`.
