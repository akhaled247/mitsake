# Session 238 checkpoint — M-409 deadline-saturating search

## Verified baseline and champion

M-407 remains the latest fresh strength screen and remains **NO-GO** because its decision-compute gate failed. Champion, production defaults, EX-182 evaluation court, and seed pointer 20267135 are unchanged.

## M-409 outcome

Preregistered 25 paired depth-two searches across five M-407 control-trace public states. Control requested 48 trials; treatment requested 4,096; all other settings, state, and paired seed were identical. Both used 6,000ms decision/search caps, 250ms reserve, 12 equity-score-union candidates, and the same uniform legacy depth-two configuration.

The gate required >=20% median full-call gain in >=3/5 states, treatment cap hits >=80%, and p90 overrun <=250ms. Treatment hit the cap 25/25 and p90 overrun was 0ms (maximum 115.6ms), but >=20% gain occurred in only 1/5 states. The mechanism gate failed; no strength screen.

| State seed / turn | Root count | Control median full calls | Treatment median full calls | Median paired relative change |
|---|---:|---:|---:|---:|
| 20267130 / 2 | 18 | 864 | 1,470 | +70.1% |
| 20267131 / 3 | 16 | 566 | 581 | +1.6% |
| 20267132 / 2 | 18 | 479 | 484 | 0.0% |
| 20267133 / 3 | 18 | 550 | 561 | +0.2% |
| 20267134 / 2 | 21 | 678 | 665 | +0.4% |

Control hit cap in 20/25 decisions, with four states capped on every repetition. Pooled full-call medians were 582 vs 591. The broad ceiling hypothesis is falsified for these states: the existing 48-trial request generally already reaches the clock limit.

## Implementation and failed attempts

The first high-ceiling warm-up exceeded 20 seconds. Inspection found the `uniform`/zero-rebalance native search loop omitted deadline checks between candidate trials. This differs from neighboring allocator paths. The implementation was amended to check the existing cap before each candidate and break when it is reached. Release extension rebuilt successfully. Focused post-fix treatment returned in 5,782ms, hit the 5,750ms search cap, and completed 1,435 full calls plus one fallback.

Two runner issues before measurement are preserved as partial progress files: the first reran expensive Python legal generation after a warm-up; the second tried serializing in-memory `Move` objects in the manifest. Both were fixed before collection. The pre-fix stalled warm-up and initial manifests are retained. Corrected v4 completed all 25 pairs, with legal returned moves and deterministic candidate hashes.

The deadline guard is retained as a correctness fix for the existing clock contract. No defaults or champion changed.

## Artifacts

- Registration: `experiments/M-409_deadline_saturating_search_preregistration.md`
- Post-fix freeze: `experiments/M-409_implementation_freeze_postfix.json`
- Raw numeric results: `experiments/M-409_deadline_saturating_search_results_v4.json`
- Append-only pair progress: matching `.progress.jsonl`
- Results and analysis: `experiments/M-409_deadline_saturating_search_results.md`, `experiments/M-409_analysis_manifest.json`
- Runner: `mitsake/scripts/m409_deadline_saturating_search_diagnostic.py`
- Changed native source: `mitsake/scrabble_native/src/search.rs`

## Continuation

Investigate a materially different within-cap root allocation policy. Start with a deterministic mechanism diagnostic of candidate coverage and compute allocation; do not retune the 4,096 ceiling on these states. Any strength claim requires a separately preregistered fresh-seed screen under unchanged M-402/M-407 gates.

Reproduce M-409 from `mitsake/`:

```powershell
.\.venv\Scripts\python.exe -m maturin develop --release
.\.venv\Scripts\python.exe scripts\m409_deadline_saturating_search_diagnostic.py `
  --trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-407_control_20267130.jsonl `
  --audit ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20267130_M407_control.json `
  --output ..\ai-vault-scrabble\AI_Vault\experiments\M-409_deadline_saturating_search_results_v4.json
```
