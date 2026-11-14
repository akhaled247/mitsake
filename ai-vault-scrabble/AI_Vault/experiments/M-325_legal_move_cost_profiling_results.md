# M-325 results: legal-move cost profile

**Disposition: the preregistered mechanism gate passed.** On the frozen 20 M315 states, total legal actions evaluated across 64 sampled racks strongly predicted native likelihood time: Spearman ρ=0.877, state-bootstrap 95% CI [0.612, 0.994], two-sided permutation p=0.00005 (20,000 permutations; minimum reportable value). The wrapper replayed each native batch exactly; all 20 posteriors updated with no fallback or error.

Across states, median total legal plays was 40,519; p90 was 420,672 and maximum 1,025,728. Native likelihood median was 258 ms, p90 2,018 ms, maximum 4,177 ms. The slowest state had 19 occupied board squares and 1,025,728 legal-play evaluations; the next had 17 squares and 420,672. A notable exception was the 8-square state with 28,307 evaluations but 1,508 ms, indicating other factors (rack-specific branching, cache behavior, or scoring cost) also contribute. Board tile count alone is not an adequate runtime predictor.

The result supports legal-action enumeration as a major latency driver and argues against treating particle count as the only cost control. It does not establish that reducing the move denominator preserves posterior quality or competitive strength. The next candidate should test a compact high-equity denominator against the exact normalized likelihood, while retaining the exact numerator for the observed play and measuring both fit and root-action stability.

## Artifacts and reproduction

- Preregistration: [`M-325_legal-move-cost-profiling_preregistration.md`](M-325_legal-move-cost-profiling_preregistration.md)
- Raw states and timing: [`M-325_legal_move_cost_profile.json`](M-325_legal_move_cost_profile.json)
- Script: `mitsake/scripts/m325_legal_move_cost_profile.py`
- Command: `python mitsake/scripts/m325_legal_move_cost_profile.py --turn-jsonl ai-vault-scrabble/AI_Vault/experiments/traces/M-310_live_collection_20266169.jsonl --output-json ai-vault-scrabble/AI_Vault/experiments/M-325_legal_move_cost_profile.json`
- No strength seed consumed; next fresh strength seed remains `20266249`.

Rung 13 remains blocked on the frozen EX-182 significant-win court.
