# EX-141 — Rung 12: champion rollout (no equity floor)

**Preregistered:** 2026-10-18 (session 69)

## Trigger

EX-136–140 fail `significant_win` under equity-static court vs `LEVEL5_PROBABILISTIC`.

## Hypothesis

Stochastic level-5 opponent violates the **policy-alignment** assumption of equity-static root (opponent is not playing static equity). Champion **depth-1 rollout** (`max_score` reply, `legacy` utility) reintroduces one-ply lookahead appropriate for **unknown** opponent policy (MDP: robust reply model).

## Single knob

Remove `search_equity_lead_floor` (default `None`). All other kwargs champion.

Seeds `20262931`–`20262940`.
