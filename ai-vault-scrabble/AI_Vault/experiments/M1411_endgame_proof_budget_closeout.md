# M1411 closeout — larger proof budget did not expose actionable regrets

**Verdict: no advance.** On 300 fresh first bag-empty roots with 7–14 combined tiles, the unchanged production 6x4 choice was compared with the bounded rack-out-first exact solver and a fixed-action proof, each capped at 250 ms. Root proofs completed on 78 roots, chosen-action proofs on 116, and both completed on 45. Only one strict production W/D/L regret appeared; the other 44 shared proofs tied and none contradicted. The registered gate required at least five strict regrets and failed.

Production decision median/p95 was 19.91/152.73 ms with zero >2,050 ms. The larger per-proof budget did not produce more paired proofs than M1407's independent 100 ms cohort (45 vs 62), so this does not support increasing the live exact-search spend. This is diagnostic evidence only; no integration/default change.

Seeds 141110001–141110300; proof cap 250 ms; process wall 159.47 s, CPU 155.23 s. Evidence: `M1411_results.json`, `M1411_progress.jsonl`, `M1411_source_freeze.json`, and runner `mitsake/scripts/m1411_endgame_proof_budget.py`.
