# M1406 closeout — exact proofs found some static-label errors, below the fit gate

**Verdict: label evidence, no value-head fit.** On 300 fresh games, 65/300 bag-empty roots completed an alpha-beta proof under 100 ms with up to 14 combined rack tiles (21.7% coverage). Static terminal outcomes disagreed with the exact root category in 5/65 proved games. Propagating exact categories backward changed 127/1,566 prefix labels, including 55/421 close-margin prefix rows. The registered game-equal close-margin flip rate was 0.0806 (cluster bootstrap 95% CI [0.0161, 0.1613]); its interval excludes zero, but the fixed 0.10 point-estimate gate failed. No value head was fit.

Median/p95 native proof time was 24.59/75.34 ms; proof nodes totaled 8,366. Independent final score settlement matched all 300 games. Unresolved proofs remained unknown. These labels come from the M1122 local policy and do not establish action value or strength. No production source/default changed.

Evidence: `M1406_results.json`, `M1406_progress.jsonl`, `M1406_smoke.json`, and `M1406_source_freeze.json`.
