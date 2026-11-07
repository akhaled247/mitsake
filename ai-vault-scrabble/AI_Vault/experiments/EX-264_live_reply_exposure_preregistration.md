# EX-264 preregistration — live reply exposure data panel

**Status:** Preregistered after seeds were registered and before the panel.  
**Date:** 2026-11-04.  
**Survey:** [M-281 actual reply exposure](M-281_actual_reply_exposure_survey.md).  
**Seeds:** `20265491–20265510`, registered first in [`benchmark-seeds.md`](../../../docs/plan/benchmark-seeds.md).  
**Purpose:** Increase the actual opponent-reply sample to support or reject a later candidate-risk hypothesis. This is observational data collection, not a strength comparison or rung test.

## Fixed court

- Rust vs `macondo-simming`, NWL23.
- Depth 2, `search_candidates=12`, `search_trials=48`, 6,000 ms per Mitsake decision.
- `equity_score_union`, spread objective, uniform rack model, max-score reply, legacy transition/utility, exact endgame threshold 6.
- One 20-game panel on seeds `20265491–20265510`, maximum 4 hours wall time.
- Turn JSONL enabled using the EX-263 validated event schema. Same-seed replay is run for each completed game using mirrored court kwargs, as a diagnostic only.

## Single primary measurement

Describe the observed actual reply-score distribution and the proportion of search turns where the following Macondo reply crosses the search-relative spread through zero. Also report game phase, score before reply, and score change. Replies with score at least 70 are a descriptive subgroup only; the pilot value is not a threshold to optimize.

## Integrity and stop gates

1. All scheduled games complete without truncation within the four-hour cap. If the cap prevents completion, report the panel incomplete and use the rows only as operational evidence.
2. Every actual game turn has one contiguous, correctly seated telemetry event. Scores, spread, and board transitions match the panel state and final game JSON.
3. No hidden rack identities or bag order appear in telemetry.
4. Replay/live divergence is reported; replay events never substitute for actual opponent replies.
5. Do not claim search strength or rung progress from this one-arm observational panel. Do not tune a risk coefficient or threshold on EX-264 outcomes.

After the audit, decide whether to preregister an exposure-aware treatment/control package on fresh seeds. If data does not support it, survey the next untried mechanism instead. Promotion stays frozen on EX-182.

## Reproduction command

Run serially from `mitsake`, with `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, and `PYTHONUNBUFFERED=1`:

```powershell
python scripts/ex043_macondo_panel.py --experiment-id EX-264 --macondo-opponent macondo-simming --base-seed 20265491 --games 20 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 48 --search-candidate-pool equity_score_union --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-264_live_reply_exposure_20265491_20games.json --turn-jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\traces\EX-264_live_reply_exposure_20265491.jsonl --overwrite
```
