---
title: EX-224 deterministic counter-search reply preregistration
agent_load: optional
---

# EX-224: reply selection by immediate counter-search

Registered 2026-10-29 at clean HEAD `24f491e`, after seed registration and before implementation or strength play. Rung 13 remains blocked.

Hypothesis: score-only simulated opponents overlook replies that deny our immediate bingo. A sampled opponent choosing a reply after searching our counterplay will reduce optimistic continuation estimates. Expect improved rung-13 spread; abandon this package on crushed screen or a confirm without significant_win, with no tuning of reply width after results.

Single primary intervention: opt-in `search_depth2_inner_eval=counter_search`. For the first opponent ply, generate the three highest-scoring replies; sample our refill once from the residual unseen bag, shared across those replies; choose the reply minimizing `max_score(our counter on resulting board) - reply.score`, with move-generator order breaking ties. Execute that reply and reuse its counter. Other evaluation terms stay legacy. Opponent post-reply refill comes from the remaining bag. This reorders exchangeable hidden draws, uses only simulated racks, and grants the simulated opponent knowledge of a sampled future rack, never the real hidden rack. The resulting determinization bias is a known approximation and a reason this package may fail. Check the cap between reply evaluations; incomplete trials use the existing depth-1 fallback.

Court: Rust, depth 2, 1200 ms, candidates 12, trials 8, equity_score_union, uniform opponent racks, max_score outer reply setting, legacy utility, spread objective, exact threshold 6, score-sacrifice guard on; no posterior or win-probability changes. `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, `PYTHONUNBUFFERED=1`.

Seeds: screen `20263981`–`20263985`; if not crushed, confirm `20263981`–`20264000` (20 games including the screen prefix). Guardrail vs hasty-cgp `20264001`–`20264005`. No screen clears a rung. Crushed means mean <= -40 OR score_rate <= .15. Confirm significant_win means mean >= +8 AND CI95 lower > 0; significant_loss means mean <= -8 AND CI95 upper < 0; otherwise ambiguous. No threshold changes after results.

Required: pre/post full pytest, native rebuild, focused legality and counter-blocking tests; no full pytest during a panel. Matching timelines for actual panel games with `--inner-eval counter_search`. JSON and results md must record mean/CI95, score rate, cap-hit, exact/posterior diagnostics, wall time, exact CLI, dirty-code provenance, and 3–5 loss patterns. Results file is created before any confirm.

Panel CLI (from mitsake; change games/output only for confirm):

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-224 --macondo-opponent macondo-simming --base-seed 20263981 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --search-depth2-inner-eval counter_search --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-224_scrun_20263981_5games.json --overwrite
```

Provenance: Quackle's [original simulation explanation](https://people.csail.mit.edu/jasonkb/quackle/doc/how_quackle_plays_scrabble.html) describes reply then counterplay and static inner selection. Macondo's GPL mechanism was reviewed locally (`ai/bot/elite.go`, `montecarlo/montecarlo.go`); no source or tables copied. This package extends inner reply selection with an original deterministic counter-search; it does not repeat static-equity selection, stochastic top-K sampling, or depth-4 equity rollout. The three-reply bound controls branching, and replies are selected by searched continuation rather than a top-K probability distribution. Exhaustive reply minimax is deferred due to the clock.
