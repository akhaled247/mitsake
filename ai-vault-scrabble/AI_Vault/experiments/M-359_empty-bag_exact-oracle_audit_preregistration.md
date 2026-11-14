# M-359: Empty-bag exact endgame oracle audit — preregistration

**Date:** 2026-11-07. **Type:** bounded post-hoc mechanism diagnostic on fresh M-357 states. No strength panel, strategy fitting, or production change.

## Rationale and hypothesis

M-357/M-358 independently replicated a positive association between selected-board opponent-score exposure and actual reply points, strongest in the frozen low-bag bin. Exact tile accounting implies that with an empty bag the unseen multiset is exactly the opponent's rack. M-357 contains 18 such positions, but only seven have at most eight combined rack tiles. EX-221 already crushed a broad threshold-10 exact-search intervention and showed costly tail cases; do not repeat that intervention. Instead use the existing exact solver as a diagnostic oracle on the small subset where cost is bounded.

**H1:** At empty-bag positions with at most eight combined rack tiles, the current exact solver is a valid minimax oracle and some baseline selected actions may remain measurably below its value; candidate-board exposure may help identify that regret.

**Hard correctness invariant:** For every legal forced root action, exact minimax root value must be greater than or equal to the exact value after that forced action. Any violation invalidates regret interpretation and is recorded as an exact-solver consistency failure.

**Falsification:** The selected action matches the valid exact oracle at all eligible states, or all forced-action exact value differences are zero. A solver consistency failure instead falsifies the oracle's validity and routes the work to an endgame correctness investigation.

## Frozen population and method

- Use only the 18 M-357 positions with bag count zero; include all and only those with `len(Mitsake rack) + opponent rack size <= 8`. Expected eligible count: seven (combined rack totals 5, 6, 7, or 8).
- When bag is empty, reconstruct opponent rack solely as the public unseen multiset; require its count to equal opponent rack size. No hidden rack access or future-tile conditioning.
- Reconstruct the exact public game state and all legal root plays. Independently validate the logged selected move's placement identity and score.
- Use Rust `native_solve_exact` with `max_rack_tiles=8` to compute (a) exact best root move/value and (b) exact value after forcing the logged selected move. If the forced child has already ended the game, use its settled terminal score difference directly.
- Report exact move agreement and root-minus-forced value for every state; verify the minimax monotonicity invariant and threshold-6 baseline value agreement on combined tile totals <=6. Report selected-board mean exposure, exposure rank, and descriptive association with value delta only if all solver invariants pass; do not infer from seven positions.
- Enforce a 20-minute wall cap and record per-solve time, nodes, failures, and maximum RSS if available. Any incomplete eligible state makes the audit incomplete; no partial summary.

This is a targeted explanation audit on already inspected M-357 data. It cannot support a general strategy or strength claim. In particular, it does not authorize increasing the production exact threshold; EX-221 remains rejected.

## Amendment after initial forced-child convention error

The first execution stopped at seed `20266300`, game 1, turn 21 (7 combined rack tiles): Rust exact root value was -18, while a child solve passed the original root player and returned -11. The same sign/side-to-move mistake appeared in Python. Both exact solver entry points select their root action by maximizing for `root_player`; the child is the opponent's turn. The initial forced value was therefore invalid. The subsequent seven-state artifact using that convention is superseded and must not be interpreted. A memoized full minimax check without alpha-beta on a five-tile state returned 94 for both the root and logged action, consistent with the corrected convention. The corrected audit solves the child from its side-to-move perspective and negates the zero-sum score difference to the original player's perspective. The seven-state cohort, invariant, limits, and thresholds are unchanged. No criterion is relaxed.

## Reproduction

From `mitsake/`:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m359_empty_bag_exact_oracle_audit.py --m357-json ..\ai-vault-scrabble\AI_Vault\experiments\M-357_fresh_exposure_replication.json --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-357_fresh_exposure_replication_20266299.jsonl --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-359_empty_bag_exact_oracle_audit.json --wall-cap-seconds 1200
```
