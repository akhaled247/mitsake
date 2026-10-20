# EX-140 — Rung 12 improvement: dual pool + equity-static court

**Preregistered:** 2026-10-18 (session 69)

## Trigger

EX-136/138/139 vs `macondo-level5-prob` all **ambiguous** (means +24.6, +64.7, +40.5; CIs cross 0). Rung 11 cleared; rung 12 is first **near-parity** stochastic opponent under court kwargs.

## Hypothesis (behavioral / game theory)

Level-5 bot randomizes among strong plays. Equity-only candidate pool may miss **high-score** lines the opponent still finds; union pool restores **best-response** coverage while `equity_lead_floor=1e9` keeps root on static equity (same package as EX-121+122 on HASTY).

## Single knob

`search_candidate_pool=equity_score_union` (floor stays `1e9`).

## Panel

Seeds `20262921`–`20262930`, 10 games, rust, opponent `macondo-level5-prob`.
