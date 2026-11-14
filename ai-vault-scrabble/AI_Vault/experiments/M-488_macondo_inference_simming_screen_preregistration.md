# M488 — Macondo v0.13.9 inference-aware simming screen

**Registered before the strength run.** Separate exploratory frontier-opponent characterization; not the official v0.13.8 ladder or an EX-182 promotion result.

## Hypothesis

Macondo v0.13.9's `SIMMING_INFER_BOT` combines search with rack inference over observed play. Under a fixed 1,200 ms per-decision budget, this integrated policy will be a tougher and more strategically distinct opponent for Mitsake EX-182 than the static `FAST_ML_BOT` transformer screened in M485/M486. Predict a negative Mitsake spread. This prediction is not inferred from M485/M486's outcomes; those studies only establish the static opponent's feasibility and uncertainty.

The mechanism is publicly described in Macondo's release history and the authors' Bayesian rack-inference report. The source transfer is that conditioning simulations on move-choice evidence can alter the sampled opponent-rack distribution. It may fail if inference is miscalibrated for Mitsake, if search dominates under this short budget, or if the budget is too small for the bot to realize its policy. The screen does not distinguish those causes.

## Fixed budget and comparison

- **Mitsake:** frozen EX-182 court, unchanged from M485–M487: Rust, 12 candidates, eight requested depth-2 trials, 1,200 ms cap, `equity_score_union`, max-score reply, legacy transition/utility, uniform rack model/allocation, spread objective, exact endgame threshold 6, score-sacrifice guard on.
- **Opponent:** Macondo v0.13.9 (`8a2a24b`), NWL23 `SIMMING_INFER_BOT`, seeded CGP helper, one simulation thread. The helper's `MACONDO_BOT_DECISION_TIMEOUT_SEC=1.2` sets a per-call context deadline; its subprocess safety timeout is 15 seconds. Record actual end-to-end time for both agents. This explicit helper cap is a wrapper-level budget setting, not a change to Macondo's decision algorithm.
- **Seeds:** five fresh game starts, `20268223-20268227`, with the harness's alternating seat assignment. The diagnostic opening preflight may reuse the already consumed M485 opening CGP only to verify successful completion and legality; it contributes no scored game or strength data.
- **Screen budget:** maximum 7,200 seconds total; no retries, substitutions, or replacements. Freeze all inputs and output paths before collection.

## Primary outcome and gates

- **Primary:** mean Mitsake score spread across the five games; also report each game, seat, win/draw/loss, and the panel's interval descriptively. A five-game estimate is not a strength claim.
- **Continuation screen:** classify as crushed only when mean spread <=−40 or score rate <=0.15, matching the project's exploratory screen convention. If not crushed and integrity passes, a fresh separately preregistered 20-game frontier characterization may follow.
- **Integrity:** all moves legal, NWL23 consistent, correct version/bot/helper/time cap, five unique reserved seeds, no truncations, and full public turn telemetry with per-agent wall-time distributions. Any violation or cap breach retires the whole seed block and invalidates strength interpretation.

## Frozen inputs and reproduction

The isolated helper source adds only an explicit `MACONDO_BOT_DECISION_TIMEOUT_SEC` override to bound the `BestPlay` context independently of process startup. No Mitsake product code changes. The M488 freeze pins this wrapper source/binary, the v0.13.9 release/data, the 1,200 ms context setting, the Mitsake search/native files, and this preregistration.

Before the panel, run a single opening-CGP feasibility check using the M485 already-consumed public opening state. Verify return code, a parseable legal move, and measured wall time; archive it as technical feasibility only. Then run the EX043 harness from `mitsake/` with `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_EXE` set to the frozen M488 helper, `MACONDO_DATA_PATH` set to v0.13.9 data, `MACONDO_DEFAULT_LEXICON=NWL23`, `MACONDO_CGP_BOT_TIMEOUT_SIM=15`, `MACONDO_BOT_DECISION_TIMEOUT_SEC=1.2`, and `MACONDO_BOT_SIM_THREADS=1`:

```powershell
.venv/Scripts/python.exe scripts/ex043_macondo_panel.py `
  --experiment-id M-488 --base-seed 20268223 --games 5 `
  --macondo-dir ../.tools/macondo-v0.13.9 `
  --macondo-opponent macondo-simming-infer `
  --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 `
  --search-candidates 12 --search-trials 8 `
  --search-candidate-pool equity_score_union --search-reply-eval max_score `
  --search-rollout-utility legacy --search-depth2-transition legacy `
  --search-depth2-rack-sampling uniform --search-depth2-allocator uniform `
  --search-depth2-objective spread --search-exact-endgame-tile-threshold 6 `
  --turn-jsonl-out ../ai-vault-scrabble/AI_Vault/experiments/M-488_turns.jsonl `
  --json-out ../ai-vault-scrabble/AI_Vault/experiments/M-488_results.json
```

The official v0.13.8 Macondo mapping, EX-182 court, promotion process, and champion defaults remain unchanged.
