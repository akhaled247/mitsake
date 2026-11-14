# M605 resample-move action-support results

**Disposition:** Registered support/runtime gate failed. The one-proposal resample-move candidate is not supported as an action-support improvement under the 500 ms budget. No hidden-rack likelihood comparison, playing-strength inference, or production change.

## Collection and integrity

The first collection attempt was invalid because EX-043 defaulted to Macondo v0.13.8. Its 21-row partial stream is retained in `bench-external/M-605_INVALID_default-v0.13.8_partial_turns.jsonl`; seeds 20270333–20270372 are retired and none of those records entered analysis. The corrected, separately frozen collection used seeds 20270373–20270412, explicit Macondo v0.13.9 `SIMMING_BOT`, the version-pinned CGP helper, 12-second helper context, and one thread. It completed 40/40 games with zero truncations in 1,217.806 seconds. The panel metadata confirmed the frozen 12-candidate, 8-trial, depth-2, 1,200 ms EX-182 settings and rack telemetry isolation.

Full turn replay passed for 40 terminal games and 994 turns, including board, score, bag, rack-size, tile conservation, and actual Macondo-rack checks. No Mitsake rack telemetry was present. The frozen selector produced 38 eligible prediction states; three of their next Macondo actions were exchanges and were excluded from the conditional-on-playing support metric. This leaves 35 target plays, above the preregistered minimum of 30. Both control and treatment rack ensembles were frozen before action scoring; all scoring inputs passed the pre-score hash manifest.

The main replay checked observed board, score, bag-count, rack-size, and rack telemetry transitions. A separate 100-tile inventory invariant audit was run immediately after scoring as an integrity-only check: all 40 games and 994 turn states conserved exactly 100 tiles. It computed no outcome metrics and did not change the frozen support result.

## Registered mechanism result

| Ensemble | Supported target plays | Support |
|---|---:|---:|
| Normalized T4 control | 15/35 | 42.9% |
| One-proposal T4 resample-move | 10/35 | 28.6% |
| Uniform unseen-rack reference | 17/35 | 48.6% |

Treatment minus control support was **−14.3 percentage points**, opposite the registered +15-point improvement requirement. Treatment support also missed the 70% floor. Median inference time was **526.3 ms**, above the 500 ms cap; the control median was 247.5 ms. All 35 treatment updates returned a posterior, but **0/35** completed the full registered resample-move pass before the deadline. Mean post-move unique racks were 12.4/64, and mean reported ESS was 29.93.

The preregistered support/runtime gate failed, so the scorer did **not** compute or open the target-action likelihood comparison or its bootstrap interval. This experiment rejects the tested one-proposal resample-move configuration as a coverage improvement under this deadline. It does not show that every resample-move kernel is ineffective, and no competitive-strength claim follows.

## Diagnosis and next research direction

The result suggests the fixed 500 ms budget leaves too little time to complete one MH proposal for each of 64 particles; incomplete rejuvenation produced only 12.4 unique racks on average and lower observed-action support than both control and uniform. Repeating this configuration unchanged is not warranted. The detailed-balance and tiny-state stationarity tests remain useful correctness evidence, but they do not imply useful mixing at this proposal budget.

The next distinct algorithm candidate is response-model transfer, not another resample-move constant: compare the current `softmax(static_equity/4)` choice likelihood with Macondo's mini-simulation `softmax(logit(win probability)/τ)` likelihood on fresh, game-held-out turns with actual rack labels. Macondo's author reports this inference model uses τ=0.05 and mini-sim win probabilities, while M531 found the shipped v0.13.9 helper did not expose its leaf-count and simulation controls. A fair test therefore needs an explicit fixed compute budget and a separate fresh cohort; M605 labels are now opened and must not be reused as confirmation. See `M-607_candidate_mini_sim_response_model_memo.md`. The immediate M606 engineering task is to expose those existing Macondo controls in an isolated experimental helper before deciding whether that candidate can be tested fairly.

## Research provenance and reproduction

The resample-move transfer follows Scibior's 2018 Cambridge dissertation, which describes target-invariant MH rejuvenation after particle resampling ([source PDF](https://mlg.eng.cam.ac.uk/pub/pdf/Sci19.pdf), Chapter 7.1). Macondo's mini-sim response-model details are from Del Solar's author article ([source](https://cesardelsolar.com/posts/2026-04-26-bayesian-inference-scrabble/)); its win-rate claims are author-reported and are not treated as independent evidence here. No external code was copied.

From `mitsake/`, after the collection and freeze artifacts are present:

```powershell
& .\.venv\Scripts\python.exe scripts/m605_freeze_analysis_inputs.py
& .\.venv\Scripts\python.exe scripts/m605_resample_move_action_support.py --predict
& .\.venv\Scripts\python.exe scripts/m605_freeze_scoring_inputs.py
& .\.venv\Scripts\python.exe scripts/m605_resample_move_action_support.py --score
```

Key artifacts: corrected collection freeze and panel/turn stream; analysis-source freeze; 38 prediction rows and prediction freeze; pre-score freeze; results JSON; invalid-attempt audit; cohort amendment and seed reservation. The result is a predictive mechanism test only, not a ladder match.
