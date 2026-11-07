# EX-265 preregistration — lead-flip selective extension

**Status:** Preregistered after fresh seed blocks were registered and before engine changes.
**Date:** 2026-11-04.
**Survey:** [`M-282_lead_flip_extension_survey.md`](M-282_lead_flip_extension_survey.md).
**Purpose:** Test whether selectively resolving sampled reply lines that cross the current lead improves exploration strength against `macondo-simming`.

## Hypothesis

An opponent reply that changes the search-side spread's sign marks an unstable two-ply horizon. Extending that sampled line through one more complete turn cycle lets the search account for Mitsake's counterplay and the following opponent response before choosing among root candidates. The treatment should outperform the matched-control search at the same per-decision exploration budget.

This is an exploratory treatment/control comparison. A result cannot clear rung 13 or change champion defaults. The promotion court remains frozen on EX-182.

## Single treatment package

- Rust engine vs NWL23 `macondo-simming`; control uses current `equity_score_union` candidate selection.
- Both arms: depth 2, 12 candidates, 48 requested trials, 6,000 ms per Mitsake decision, `equity_score_union`, spread objective, uniform rack model, max-score reply, legacy transition and utility, uniform allocator, exact endgame tile threshold 6, score-sacrifice guard enabled.
- Treatment enables only `search_lead_flip_extension`: after the first simulated opponent reply, if the search-side score spread changes sign (including zero as nonnegative), extend that sample from two to four plies. This adds our next move and the opponent reply after it. Use the already sampled physical tile world and the existing leaf evaluator. Do not extend additional cycles.
- Control disables the extension. Both arms receive the same 6,000 ms configured decision cap. Record actual mean/median/p90 compute, cap hits, completed trials, fallback trials, and extension counts; if realized arm compute differs, report the compute-for-strength tradeoff without retroactive retuning.
- No bingo-specific trigger, probability objective, posterior, stochastic top-K reply, score threshold, or coefficient is added. EX-264's reply scores are not used to fit a parameter.

## Registered panels and continuation gates

| Panel | Seeds | Games | Gate |
|---|---:|---:|---|
| Treatment screen | 20265511–20265515 | 5 | Run first; max 2 hours |
| Control screen | 20265516–20265520 | 5 | Run serially after treatment; max 2 hours |
| Treatment exploration confirm | 20265521–20265540 | 20 | Run only if treatment screen is not crushed and correctness/fidelity gates pass |
| Control exploration confirm | 20265541–20265560 | 20 | Run only if both screens justify continuation; treatment/control confirms serial, combined cap 4 hours |
| Hasty guardrail | 20265561–20265565 | 5 | Conditional non-collapse diagnostic after substantive treatment evidence; not a promotion gate |

All seeds were registered before this preregistration and are consumed if a panel starts, including on timeout. Screens and confirms are serial; never run pytest concurrently with a Macondo panel.

**Screen stop:** no confirm after correctness failure, panel invalidity, or a crushed treatment screen (mean spread ≤ −40 or score rate ≤ .15). A positive or noisy five-game screen is never a rung clear. Continue to confirms only when both arms complete, treatment is not crushed, and runtime/fidelity evidence supports the matched-budget comparison.

**Exploration disposition:** report each arm's mean spread and 95% CI, score rate, actual per-decision compute, cap hits/fallbacks, extension activation, and treatment-control difference with an approximate 95% interval. Classify a strength comparison as significant win/loss/ambiguous using the existing thresholds, but do not promote from EX-265. No coefficient or trigger is tuned on these seeds.

## Required correctness and quality gates

1. Full pytest must pass before and after the Rust change; focused tests must prove the sign-crossing trigger, zero convention, exact one-cycle extension, no trigger when lead sign is stable, and parity with the ordinary depth-2 path when disabled.
2. `maturin develop --release` with `VIRTUAL_ENV` set to `ai-vault-scrabble/.venv` must pass. Rust unit tests and Python/native court validation must pass.
3. No automated quality floor may be weakened. No tests are deleted or skipped.
4. Before panels, verify the treatment flag reaches Rust and its extension diagnostic is nonzero in a fixed synthetic case. Confirm disabled mode matches the current path exactly.

## Timelines and analysis

Replay every completed screen, confirm, and guardrail game with identical treatment flags and all court kwargs. Replay is diagnostic only; live panel JSON and telemetry are authoritative. Include exact CLI commands, HEAD and dirty-tree note, mean spread and 95% CI, 3–5 loss patterns, compute, extension/cap/fallback diagnostics, and live/replay divergence in the results memo.

## Frozen command templates

Treatment screen, from `mitsake`, with `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, `PYTHONUNBUFFERED=1`:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-265-treatment --macondo-opponent macondo-simming --base-seed 20265511 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 48 --search-candidate-pool equity_score_union --search-lead-flip-extension --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-265_treatment-screen_20265511_5games.json --overwrite
```

Control uses seed `20265516`, `--experiment-id EX-265-control`, output `EX-265_control-screen_20265516_5games.json`, and omits `--search-lead-flip-extension`. Confirm commands mirror the respective screen with 20 games and their registered base seeds; no other kwargs change.
