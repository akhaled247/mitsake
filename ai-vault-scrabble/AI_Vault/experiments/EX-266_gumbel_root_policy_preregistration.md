# EX-266 preregistration — Gumbel root policy improvement

**Status:** Registered seeds first, then M-283 survey; frozen before implementation and panels.
**Date:** 2026-11-04.
**Survey:** [`M-283_gumbel_root_policy_survey.md`](M-283_gumbel_root_policy_survey.md).
**Promotion lane:** None. Formal rung promotion remains on the frozen EX-182 court.

## Hypothesis

For a fixed root rollout budget, sampling candidate moves without replacement from a static-equity rank prior and reusing the same Gumbel perturbations when selecting the final move will choose better moves than taking the top 12 static candidates and selecting by the uniform rollout mean. The package applies the Gumbel root policy-improvement mechanism from Danihelka et al. to Mitsake's existing static candidate ranking and noisy hidden-rack rollout values.

## Treatment and control

Both arms use Rust against NWL23 `macondo-simming`; depth 2, 12 searched candidates, 64 requested trials, 6,000 ms per decision, `equity_score_union`, spread objective, uniform opponent rack model, max-score reply, legacy transition and utility, flat clock policy, uniform root allocation, exact endgame threshold 6, and the score-sacrifice guard. No other search feature is enabled. Record actual search compute, cap hits, full/fallback trials, per-root visit counts, and candidate ranks for both arms.

The sole treatment is `search_gumbel_root_policy_improvement`:

1. Build the treatment's 16-move `equity_score_union` pool, sorted by existing static equity. The control uses the ordinary top-12 pool.
2. Assign rank-prior mass `p_i = (1/i) / sum_j(1/j)` for 1-based static-equity rank `i`; use `log(p_i)` as the prior logit. No temperature or fitted parameter.
3. Draw one standard Gumbel variate `g_i = -ln(-ln(U_i))` per pool candidate using the agent's search RNG. Select the 12 moves with greatest `g_i + log(p_i)` without replacement.
4. Allocate the same 64 requested rollout trials uniformly across those 12 selected candidates, using existing depth-2 rollout and fallback behavior.
5. At final root choice, rank the selected moves by their observed rollout mean (spread); map best to 1 and worst to 0, average tied ranks, and use 0.5 if all means tie. Select the move maximizing `g_i + log(p_i) + q_rank_i`. Reuse the original Gumbel draws. Break exact ties by the existing move key.

Control disables the treatment and uses the top 12 static candidates with the same 64 trials allocated uniformly; it selects the greatest rollout mean with the existing deterministic tie-break.

The implementation must preserve legal-move parity, one-time candidate generation, and the configured 6,000 ms cap. It must expose pool ranks, Gumbel-selected roots, final Q ranks, and per-root visits to diagnostics. If actual compute differs between arms, report the realized compute-for-strength tradeoff; do not retune from these seeds.

## Registered panels and gates

| Panel | Seeds | Games | Gate |
|---|---:|---:|---|
| Treatment screen | 20265566–20265570 | 5 | Run first; max 2 hours |
| Control screen | 20265571–20265575 | 5 | Run serially after treatment; max 2 hours |
| Treatment exploration confirm | 20265576–20265595 | 20 | Only if both screens complete and neither is crushed |
| Control exploration confirm | 20265596–20265615 | 20 | Only if both screens justify continuation; serial with treatment under combined 4-hour cap |
| Hasty guardrail | 20265616–20265620 | 5 | Conditional non-collapse diagnostic after substantive treatment evidence |

Started blocks are consumed in full on timeout, correctness abort, or early stop. Screens and confirms are serial. Never run full pytest concurrently with a Macondo panel.

**Crushed screen:** mean spread ≤−40 or score rate ≤.15. Do not launch confirms after a crushed arm or correctness/fidelity failure. A non-crushed positive five-game screen is not a promotion result. If both arms complete and are non-crushed, proceed to confirms unless diagnostics show the treatment mechanism failed to execute or invalidated the matched court.

**Exploration disposition:** report each arm's mean spread and 95% CI, score rate, wall time, cap-hit fraction, full/fallback trials, mean/median/p90 search time, Gumbel root-selection diagnostics, and the treatment-control mean difference with an approximate 95% interval. Classify each arm and their comparison without promotion. Run the guardrail only if the treatment confirm has a positive mean treatment-control difference and is not a significant loss versus `macondo-simming`; the guardrail is non-collapse evidence only.

## Required quality and correctness gates

1. Full pytest green before and after; do not weaken floors, delete tests, or add skips. Focused Rust/Python tests cover Gumbel sampling without replacement, prior ranks, shared-noise final choice, rank normalization including ties, uniform requested-trial allocation, deterministic tie-breaks, fallback/cap behavior, and exact disabled-mode parity.
2. Release Rust extension build succeeds with `VIRTUAL_ENV` set to `ai-vault-scrabble/.venv`; native Rust tests pass.
3. Fixed synthetic state verifies treatment flag reaches Rust and emits diagnostics; treatment selects 12 distinct moves from a 16-move pool and final action equals the preregistered formula. Control returns the existing top-12 uniform path.
4. No panel begins until the gates above pass. No test run overlaps any Macondo panel.

## Replay and artifacts

Replay every completed screen, confirm, and conditional guardrail with identical seeds and mirrored treatment kwargs. Record the exact CLI, JSON git revision and dirty-tree note, 3–5 live-confirm loss patterns from timeline diagnostics, panel/replay divergence, and all root-policy diagnostics. Live panel JSON is authoritative; replay is diagnostic only.

## Frozen command template

From `mitsake`, with `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, and `PYTHONUNBUFFERED=1`:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-266-treatment --macondo-opponent macondo-simming --base-seed 20265566 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union --search-gumbel-root-policy-improvement --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-266_treatment-screen_20265566_5games.json --overwrite
```

Control uses base seed `20265571`, experiment id `EX-266-control`, and omits the treatment flag. Confirms mirror these commands with their registered 20-game blocks; no other kwargs change.
