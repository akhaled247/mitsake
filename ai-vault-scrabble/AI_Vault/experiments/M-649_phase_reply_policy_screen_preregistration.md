# M649 preregistration: phase-conditioned stochastic reply screen

**Date:** 2026-11-15. **Primary family:** Opponent action/reply policy (first after Compute-allocation streak 2). **Secondary family:** Search procedure. **Class:** exploratory matched-budget EX-182-derived strength screen; not an official rung or promotion result.

## Hypothesis and mechanism

Macondo v0.13.9 `SIMMING_BOT` chooses actions according to a public bag-phase-conditioned static-equity softmax more accurately than a deterministic best-score reply model. In depth-2 search, sampling the opponent reply from the existing streamed softmax (temperature 6 when the projected public bag after our root move is >=10, otherwise 4) may improve Mitsake's decisions against that opponent relative to max-score replies.

The policy temperature is not gamma=1.25. That coefficient belongs to a separate action-likelihood/rack-inference path and is absent from this native reply sampler. M632's predictive result is motivation only; this experiment tests competitive outcomes directly. The hypothesis is falsified on this screen if the paired 95% interval's upper endpoint is <=0 with all integrity gates passed. A positive mean alone is not evidence of improvement.

## Arms and frozen court

Run the existing `equity_score_union` package in both arms. Control uses `reply_eval=max_score`; treatment uses `reply_eval=equity_softmax_phase_stream`. Change no other SearchAgent setting. Both arms use Rust depth 2, 12 candidates, 8 requested trials, 1,200ms depth-2 cap, 6-tile exact endgame threshold, spread objective, legacy transition and utility, uniform rack model/sampling/allocation, flat clock, and the existing score-sacrifice guard. No total-decision deadline, deadline reserve, cooperative-movegen override, candidate-pool change, or clock-policy change.

Use pinned Macondo v0.13.9 `SIMMING_BOT`, NWL23, one helper thread, 24-second helper context, the existing EX-182 master seed and executable/runtime configuration. Run 10 games/arm on seeds **20271223-20271227**, with adjacent seat-swapped games per seed (`--seat-swap-pairs`, 10 games), using identical seeds and seat order in both arms. This yields five independent seed clusters and balances starting seat. Run arms sequentially. Each per-decision search cap is the unchanged 1,200ms; no additional compute is allocated to treatment. Hard cap is 3,600 seconds combined. Stop at the first helper failure, source/hash mismatch, truncated game, or wall cap; retire the whole seed block, make no replacements, and do not analyze outcomes.

## Outcomes and gates

Primary endpoint: for each seed, average the two seat-swapped treatment-minus-control `spread_search` differences; analyze the five seed-cluster averages with a two-sided paired t 95% interval (df=4). The screen advances only if the mean is >=+8 points and the interval lower endpoint >0. It is evidence against the policy on this cohort if the interval upper endpoint <=0; all other valid misses are inconclusive. No repeated looks or tuning.

Integrity requires exactly 10 terminal, non-truncated games in each arm; exactly two games for each reserved seed with matching indices/seat assignments across arms; zero helper errors/panics/timeouts; pinned opponent version and expected search configuration; matching runtime/source freeze; and combined panel wall <=3,600 seconds. If integrity fails, the analyzer must emit no outcome statistics.

A screen pass authorizes only an independent confirmation on fresh seeds under the same EX-182 court. Confirmation must use 20 games/arm (10 seat-swapped seed clusters), satisfy the repository's official absolute rung criteria for the treatment (mean spread >=+8 and 95% spread-CI lower >0), and report the paired policy delta and its uncertainty. It does not itself change defaults, champion, or rung status. A screen result cannot be used to tune temperatures or other settings.

## Confounders and limitations

The stochastic reply changes RNG consumption and may alter root trial throughput within the same 1,200ms cap; report full decision times, completed/fallback trials, and deadline diagnostics. Equal caps establish equal decision-time budgets, not equal completed work. The five-cluster screen has low power and can only reject a large, consistent effect; it is a screening decision, not a general-strength claim. The result applies to this Macondo configuration and does not establish robustness to other opponents.

## Reproduction sequence

First run `mitsake/.venv/Scripts/python.exe mitsake/scripts/m649_verify_freeze.py`; collection is permitted only if it reports `freeze_verified=true`. Then run the exact frozen control command followed by the treatment command in `M-649_implementation_freeze.json`. Preserve raw panel JSON, per-turn artifacts, logs, and exact command output; run `mitsake/.venv/Scripts/python.exe mitsake/scripts/m649_analyze_screen.py` once only after both panels finish. Seeds 20271223-20271227 are retired regardless of outcome.
