# M-361: bounded endgame continuation versus exact minimax — preregistration

## Question and hypothesis

M-360 found exact minimax regret in four of seven audited empty-bag positions above the current six-tile threshold. Exact solves at seven/eight combined rack tiles were slow (means 16–23 seconds; maxima about 45 seconds). This experiment tests whether the existing PEG1 bounded continuation can distinguish exact-better moves from the observed move at a practical fixed budget.

**H1:** On M-360 positions with positive exact regret, the bounded continuation ranks the exact-optimal move above the observed move more often than raw immediate score does, and lowers mean exact regret of its selected action among the frozen candidate set.

This is a mechanism diagnostic on a tiny, previously inspected oracle cohort. It is neither a general-strength estimate nor independent confirmation.

## Frozen inputs and state reconstruction

- Use exactly the 12 positions in `M-360_pooled_empty_bag_exact_oracle_audit.json`, linked to the M-352/M-357 trace rows by `(cohort, seed, game_index, turn_index)`.
- Verify both trace hashes against the M-360 artifact, verify public unseen-tile multiset equals the opponent rack at bag count zero, and verify the current move plus M-360 exact-best move are legal with matching placement identity and score.
- Use the exact current-board/rack/scores/turn/end-mode/pass-count state from those trace rows. The complete opponent rack is derivable only because the bag is empty.
- Use M-360 exact action values as the fixed oracle. Child continuations are valued from the original mover's perspective; after applying an action, the child is opponent-to-move and its zero-sum value is negated. Preserve the M-359/M-360 correction.

## Treatment and comparator

- **Comparator:** rank the fixed candidate set by immediate move score.
- **Treatment:** evaluate each candidate by the existing native bounded PEG1 alpha-beta continuation with greedy terminal completion, iterative transposition table, maximum depth 3, and a 250ms deadline per action. Root utility remains score difference for the original mover. No LMR, PVS, aspiration window, shared-world cache, or other optional variant is enabled.
- **Candidate set:** top 8 legal root actions under immediate score, plus the observed move and exact-oracle best move if absent, deduplicated by full placement identity. This deliberately tests move selection within a candidate set and does not claim recovery of omitted moves. Report exact-best shortlist coverage before evaluating treatment.
- An action with incomplete search at its 250ms deadline receives no PEG1 value; do not substitute a partial-depth value. Report completion rate. For treatment selection, if any candidate is incomplete, use the best fully completed PEG1 candidate only when at least two candidates completed; otherwise mark the position unevaluable. Report these rules without exception.

## Primary measures

On the four M-360 positions with positive exact regret:

1. Exact-best-over-observed pairwise ordering rate for PEG1 versus immediate-score ranking.
2. Mean exact minimax regret of the highest-ranked candidate under each ranking. M-360 stores exact values for the current move and exact-best move; for any distinct highest-ranked action not already valued, run the corrected forced-action exact solver from that child state (opponent to move, negate score difference). Cache by full oriented placement identity. Re-solve the M-360 best root value only to recover its oriented action, and require exact agreement with its frozen value and placement identity.

Secondary: all-12-position exact regret; Spearman rank correlation against exact action values within each candidate set; exact-best shortlist coverage; PEG1 completed-action fraction, nodes, and wall time; results split by 7 versus 8 combined rack tiles.

No significance claim will be made from four positive-regret states. Preserve per-position values and uncertainty; this screen can support follow-up design or falsify a strong mechanism claim, not establish strength.

## Resource limits and integrity gates

- Maximum 12 positions; each PEG1 action receives one 250ms deadline. Whole process wall cap 60 minutes; abort and preserve partial artifacts if reached.
- No new game seeds, strength panels, or M-301 data. No external helper or background process.
- Exact reference and candidate legal-action parity must pass on all 12 states; oracle monotonicity violations must remain zero. Every selected action used in a regret measure must have a completed exact value, and the recomputed exact root value must equal M-360. Any mismatch invalidates the affected position and blocks an algorithmic conclusion.
- The native build and targeted Rust/Python bridge correctness checks must pass before running the evaluator. New API, if needed, is diagnostic-only and has no agent/default routing.

## Decision and falsification rules

- **Promising mechanism signal:** PEG1 orders exact-best above observed in at least 3/4 positive-regret states, improves mean exact regret over immediate-score ranking by at least 5 points, exact-best is in every positive-regret candidate set, and at least 90% of candidate evaluations complete within budget.
- **Falsify this bounded configuration:** PEG1 ordering is no better than immediate score (or worse) on at least 3/4 positive-regret states, or treatment mean exact regret is not lower than the comparator despite >=90% completion and complete exact-best shortlist coverage.
- **Inconclusive/implementation or budget failure:** exact-best shortlist misses, legal/oracle integrity fails, or completion <90%. Diagnose the specific cause; do not tune thresholds on this cohort or claim the hypothesis is false.

Regardless of result, no production default or exact threshold changes. Any later strength test requires a new preregistration, fresh data, representative positions, and the approved exploration/promotion gates.

## Planned implementation and reproduction

Implement only a narrow PyO3 diagnostic seam if no existing public bridge supports full-information PEG1 continuation. Use an explicit enum/config for the fixed PEG1 settings, return per-action completed depth/value/nodes/time, and keep the exact solver separate as oracle. The offline evaluator will live at `mitsake/scripts/m361_bounded_endgame_continuation.py` and write JSON to `ai-vault-scrabble/AI_Vault/experiments/M-361_bounded_endgame_continuation.json`.

Preregistered before M-361 implementation or evaluation. No seed reservations are required.
