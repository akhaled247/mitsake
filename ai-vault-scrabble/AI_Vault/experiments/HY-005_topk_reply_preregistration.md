# HY-005 — Top-K opponent reply ablation (preregistered, not executed)

## Hypothesis

Capping opponent reply evaluation to the top K moves by immediate score might approximate full max-reply search with lower cost.

## Rationale for deferral (session 3)

Current `SearchAgent` already computes `reply_score = max(score)` over **all** generated replies. Top-K changes the **game model** (weaker opponent) but does **not** reduce `generate_plays` cost unless generation itself is truncated. EX-004 shows generation + scoring dominate. Therefore this ablation is a **search-quality** study, not a latency fix, until incremental or bounded generation exists.

## If run later

- Positions: `sample_opening.json` opening + after-one-greedy (same as EX-005).
- Seeds: 0, 1, 2.
- Baseline: K = ∞ (all replies).
- Variants: K ∈ {1, 3, 10, 50}.
- Ranking: immediate play score descending; ties by `tie_key`.
- Primary outcome: agreement rate with baseline root move; secondary: mean estimated value delta.
- Decision rule: adopt K only if move agreement ≥95% on all positions at ≥10% wall-time savings.

## Status

**Future proposal** — preregistered only. Session 3 primary experiment was EX-006 (board context cache).
