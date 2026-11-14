# M-359: Empty-bag exact endgame oracle audit — results

## Disposition

The corrected exact-oracle audit completed all seven preregistered M-357 states. **Four of four states inside the current six-tile threshold had zero exact value regret and selected the exact-best move.** Of the three states with seven or eight combined rack tiles, two had zero regret; one seven-tile state had an 11-point exact minimax gap. The broad claim that late-game exposure marks common exact-search failures is not supported in this tiny subset.

No production solver threshold or policy changed. EX-221's crushed threshold-10 intervention remains closed. This is a diagnostic on only seven positions, not a strength estimate.

## Integrity and measurements

- 7/7 empty-bag M-357 states with at most eight combined rack tiles; unseen tiles exactly matched the opponent rack.
- Exact move placement and recorded move score validated. All solver calls completed; total runtime 103.8 seconds, maximum rack tile total 8.
- Exact root/forced values obeyed minimax monotonicity after correcting the child side-to-move perspective: zero violations.
- Current threshold-six subset: 4 positions, zero forced-value disagreement, 4/4 selected move identities matched the exact best.
- Across all seven: 6 zero-regret positions, one 11-point gap at seven combined rack tiles. The seven-position exposure/regret correlation is descriptive and not interpreted.

## Protocol correction

The first forced-child comparison incorrectly passed the original player as `root_player` after the move, even though the child is the opponent's turn. The exact solver's root action loop maximizes for `root_player`, so this returned an opponent choice favorable to Mitsake. The corrected procedure solves from the side to move and negates the zero-sum score difference. A memoized no-alpha-beta full minimax on one five-tile state confirmed root and forced selected values both 94. The initial incorrect artifact was superseded; only the final corrected JSON is valid.

## Next

Run M-360 on the combined M-352 and M-357 empty-bag states with at most eight combined rack tiles, using the corrected oracle convention. This expands the bounded diagnostic from seven to twelve states and checks whether the single seven-tile gap recurs. No seeds or strength panels are needed. If the gap remains rare, close this exact-exposure route and return to other search/evaluation hypotheses.

## Reproduction

From `mitsake/`:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m359_empty_bag_exact_oracle_audit.py --m357-json ..\ai-vault-scrabble\AI_Vault\experiments\M-357_fresh_exposure_replication.json --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-357_fresh_exposure_replication_20266299.jsonl --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-359_empty_bag_exact_oracle_audit.json --wall-cap-seconds 1200
```

The superseding artifact with hashes and per-position values is [`M-359_empty_bag_exact_oracle_audit.json`](M-359_empty_bag_exact_oracle_audit.json). Preregistration and the side-to-move correction are in [`M-359 preregistration`](M-359_empty-bag_exact-oracle_audit_preregistration.md).
