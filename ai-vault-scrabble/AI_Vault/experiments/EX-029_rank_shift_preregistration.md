# EX-029 — Shared-rack rank order on the EX-021 positions

Status: **preregistered** before any EX-029 replay.

Option B from the session-28 ranking. Mechanism only. No match. EX-026 already measured winner changes (60/109 notations, override rate 0.596 to 0.413). This id asks whether the full candidate order moves, not whether the winner moves.

## Hypothesis

**HY-030.** On the EX-021 rollout decisions, ranking the same six candidates by independent trial means and by shared-rack means changes the order on at least 20% of decisions.

## One comparison

| Side | Racks |
| --- | --- |
| Independent | Each candidate's own four recorded trial utilities |
| Shared | All six candidates scored on the equity-best candidate's four recorded racks |

No new draw. No `SearchAgent.rng` advance beyond the replay that reproduces EX-021. Candidates stay 6. Trials stay 4. Utility stays `score - reply_score + leave`. Tie-break is `ranks_from_means`: higher mean first, earlier equity-order index on a tie.

## Primary outcome

Fraction of rollout decisions whose six-candidate rank vector differs. The EX-026 bar is reused: **RANK_SHIFT** if that fraction is ≥ 0.20, otherwise **NO_RANK_SHIFT**.

## Secondary

Mean Spearman correlation of the two utility vectors, averaged over decisions where both vectors have nonzero variance. Reported. It does not change the label.

## Validity

- Exact EX-021 row match on `ply`, `search`, `heuristic`, `equity1`, `exact`, `override`.
- 109 rollout decisions, 6 candidates and 4 trials on each.
- Shared rescore of the equity candidate matches its recorded mean within 1e-6.
- Independent-vs-shared winner notation differs on **60** decisions. Any other count means this is not the EX-026 comparison, and the run is **INVALID**.
- `rollout_index == selected_index` on every rollout.
- Wall ≤ 1200 s. Lexicon size 168551. Champion defaults unchanged.
- No overwrite.

## Non-goals

Strength. Adoption. A new seed. Editing EX-021, EX-026, EX-027, or EX-028.
