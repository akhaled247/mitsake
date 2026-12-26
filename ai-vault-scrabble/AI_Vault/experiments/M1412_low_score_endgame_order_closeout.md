# M1412 closeout — low-score-first ordering rejected

**Verdict: no advance.** On 300 fresh local bag-empty roots (7–14 combined tiles), the candidate low-score-first order completed 5/300 W/D/L proofs (1.7%), while the production rack-out-first order completed 72/300 (24.0%), a −22.3 percentage-point candidate-minus-control difference. All five shared completed proofs agreed; there were no cap violations. The registered +10-point completion gate failed decisively.

The native root-order diagnostic API was removed and the release extension rebuilt from the default-only source. The M1412 source patch is preserved for exact reproduction. No production behavior or default changed.

Fresh seeds 141210001–141210300; 100 ms per solver; process wall 96.23 s and CPU 92.95 s. Evidence: `M1412_results.json`, `M1412_progress.jsonl`, `M1412_source_freeze.json`, `M1412_source_patch.diff`, and runner `mitsake/scripts/m1412_low_score_endgame_order.py`.
