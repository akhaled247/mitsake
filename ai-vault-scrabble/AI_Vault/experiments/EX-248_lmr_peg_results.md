# EX-248 results: late-move reductions for bounded PEG

## Disposition

**Exploration result: ambiguous; no promotion.** The treatment screen was positive but noisy. Its ten-game exploration confirm was +9.7 (95% CI −36.56 to +55.96), while LMR activated zero times in those ten games. The unpaired treatment-minus-control confirm difference was +71.7 (Welch 95% CI −10.61 to +154.01), also inconclusive. The screen signal did not replicate on eligible positions. Keep EX-182 as the official promotion court and proceed to a new mechanism.

## Panel outcomes

| Panel | Games | Mean spread (95% CI) | Score rate | Cap-hit fraction | Mean Mitsake search time/decision |
|---|---:|---:|---:|---:|---:|
| Treatment screen, 20264701–05 | 5 | +69.0 (−42.66, +180.66) | .60 | .2833 | 3,900.1 ms |
| Independent control screen, 20264706–10 | 5 | −22.6 (−53.20, +8.00) | .40 | .6780 | 7,581.0 ms |
| Treatment confirm, 20264711–20 | 10 | +9.7 (−36.56, +55.96) | .50 | .4032 | 4,665.0 ms |
| Independent control confirm, 20264721–30 | 10 | −62.0 (−122.80, −1.20) | .10 | .3846 | 5,344.6 ms |
| Hasty guardrail, 20264731–35 | 5 | +49.6 (−29.35, +128.55) | .60 | .5085 | 5,332.5 ms |

The screens used independent seed blocks, not paired seeds. The unpaired screen difference was +91.6 (Welch 95% CI −64.33 to +247.53). The unpaired confirm difference was +71.7 (Welch 95% CI −10.61 to +154.01). Both intervals include zero. The panels were completed under the registered 6,000 ms per-decision exploration cap. Panel wall time was 1,352 seconds for the treatment screen, 865 seconds for the control screen, 2,743 seconds for treatment confirm, 1,933 seconds for control confirm, and 319 seconds for guardrail. Macondo per-decision time is not exposed by this harness; whole-panel wall time includes both seats and helper overhead.

## Search diagnostics and fidelity

- Treatment screen: two one-bag PEG activations; 24 stage-zero candidate screens; eight finalist slots; eight physical worlds completed out of 64 requested finalist-world evaluations; both activations fell back atomically without a finalist completing all eight worlds. Stage-one PEG time was 9,001.6 ms total.
- LMR recorded 2,960 reductions and zero full-depth re-searches. The iterative TT recorded 6,302 probes, 2,960 hits/cutoffs, and reached depth three. The reduced searches reused shallower entries from earlier iterations; the policy did not complete full finalist coverage.
- Treatment confirm: no eligible one-bag PEG decisions, so LMR reductions and PEG worlds were both zero. Its +9.7 mean is ordinary 6,000 ms stage-zero/control behavior, not evidence that LMR helped.
- Guardrail: one PEG activation, two worlds completed, one fallback; 296 reductions and zero re-searches. The +49.6 screen is diagnostic non-collapse evidence only.
- Control cap-hit fractions are based on reported decision caps; `mean_search_ms_per_decision` can exceed 6,000 ms because the report includes accumulated rollout timing and process overhead. Effective cap metadata was 6,000 ms throughout.

## Same-seed timelines

- [`EX-248-treatment-screen.jsonl`](traces/EX-248-treatment-screen.jsonl): 118 turns, five games.
- [`EX-248-control-screen.jsonl`](traces/EX-248-control-screen.jsonl): 123 turns, five games.
- [`EX-248-treatment-confirm.jsonl`](traces/EX-248-treatment-confirm.jsonl): 253 turns, ten games; mirrored the LMR flag, with no eligible PEG activation.
- [`EX-248-control-confirm.jsonl`](traces/EX-248-control-confirm.jsonl): 248 turns, ten games.
- [`EX-248-guardrail.jsonl`](traces/EX-248-guardrail.jsonl): 117 turns, five games.

## Reproduction commands

All panels used `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, `PYTHONUNBUFFERED=1`, `--search-rollout-depth 2`, `--search-rollout-depth-ms-cap 6000`, `--search-candidates 12`, `--search-trials 64`, `--search-candidate-pool equity_score_union`, and `--overwrite`.

```text
EX-248 treatment screen:  --experiment-id EX-248 --macondo-opponent macondo-simming --base-seed 20264701 --games 5 --search-depth2-peg1-lmr --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-248_treatment_screen_20264701_5games.json
EX-248 control screen:    --experiment-id EX-248-control --macondo-opponent macondo-simming --base-seed 20264706 --games 5 --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-248_control_screen_20264706_5games.json
EX-248 treatment confirm: --experiment-id EX-248-treatment-confirm --macondo-opponent macondo-simming --base-seed 20264711 --games 10 --search-depth2-peg1-lmr --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-248_treatment_confirm_20264711_10games.json
EX-248 control confirm:   --experiment-id EX-248-control-confirm --macondo-opponent macondo-simming --base-seed 20264721 --games 10 --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-248_control_confirm_20264721_10games.json
EX-248 guardrail:         --experiment-id EX-248-guardrail --macondo-opponent macondo-hasty-cgp --base-seed 20264731 --games 5 --search-depth2-peg1-lmr --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-248_guardrail_20264731_5games.json
```

## Quality and provenance

Pre-change full pytest: 463 passed, 1 skipped. Post-change full pytest: **464 passed, 1 skipped in 402.36s**. Focused Python tests: 36 passed. Rust release tests: 29 passed; `maturin develop --release` succeeded. No test or quality floor was weakened.

The mechanism was independently implemented from the official Stockfish LMR search mechanism; no GPL source or tuning data was copied. Panel JSON records HEAD `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the worktree was dirty, so this hash does not contain the uncommitted LMR implementation. All EX-248 seed blocks `20264701`–`20264735` are consumed. Rung 13 remains blocked.
