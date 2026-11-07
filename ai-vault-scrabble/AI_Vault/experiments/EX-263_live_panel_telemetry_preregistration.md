# EX-263 preregistration — live panel telemetry collection

**Status:** Preregistered before implementation.  
**Date:** 2026-11-04.  
**Survey:** [M-280 live panel telemetry](M-280_live_panel_telemetry_survey.md).  
**Seeds:** registered first in [`benchmark-seeds.md`](../../../docs/plan/benchmark-seeds.md), `20265486–20265490`.  
**Purpose:** Collect trustworthy actual move/reply records to determine whether candidate-level opponent exposure merits a separate strength hypothesis. EX-263 is observational and cannot clear or advance a rung.

## Single intervention

Add an opt-in panel JSONL stream at the actual game transition boundary. Emit one record after each chosen move is applied, with a contiguous `turn_index`, `player`, `search_seat`, `agent_id`, move kind/notation, scored points, score and search-spread before/after, bag and rack counts before/after, board encoding before/after, and decision elapsed milliseconds. Include experiment ID, seed, and game index on each row. The panel aggregate JSON continues to record final game outcomes and search diagnostics.

Record only information public after the move, plus the acting player/agent identity. Do not record either player's rack identities, bag tile identities/order, or an inferred opponent rack. The logger is optional and must not alter the chosen move, RNG sequence, score, or existing panel JSON when disabled.

## Court and panel

- Engine: Rust.
- Opponent: `macondo-simming`, NWL23.
- Frozen EX-182 court: depth 2, 1,200 ms, 12 candidates, 8 trials, `equity_score_union`, uniform opponent rack, max-score reply, legacy transition/utility, spread objective, exact threshold 6.
- Five diagnostic games on seeds `20265486–20265490`, capped at 2 hours wall time.
- No treatment/control strength contrast and no exploration confirm. No hasty guardrail.

## Data-quality gates

1. All five games complete without truncation or timeout.
2. Each game's JSONL contains exactly one row per actual turn, with contiguous turn indices and the correct acting player/agent sequence, including alternating search seats.
3. Each row's score-before equals the prior row's score-after; final logged scores and spread equal the panel game's final scores and spread.
4. Each row's board-before equals the previous row's board-after; the board encodings must contain only public placed tiles.
5. The logger records no rack identities, bag order, or hidden opponent information.
6. Search seat, move notation, actual scored points, decision elapsed time, and link to the actual next opponent reply are sufficient to audit reply score and lead flips. Missing fields are not treated as a pass.

If any integrity gate fails, fix telemetry on new seeds; do not use partial records for risk-model calibration. No strength claim is allowed from EX-263. Rung 13 still requires a fresh EX-182 significant-win confirm (mean at least +8 and 95% CI lower bound above 0).

## Reproduction command

Run serially from `mitsake` with `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, and `PYTHONUNBUFFERED=1`:

```powershell
python scripts/ex043_macondo_panel.py --experiment-id EX-263 --macondo-opponent macondo-simming --base-seed 20265486 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-263_live_telemetry_20265486_5games.json --turn-jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\traces\EX-263_live_telemetry_20265486.jsonl --overwrite
```
