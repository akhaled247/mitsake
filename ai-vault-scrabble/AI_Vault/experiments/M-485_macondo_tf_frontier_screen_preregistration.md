# M485 — Macondo v0.13.9 transformer frontier screen

**Status:** reserved and preregistered before the strength run. **Classification:** exploratory frontier-opponent baseline; not an official ladder result, EX-182 promotion panel, or champion change.

## Question and hypothesis

Can the frozen Mitsake EX-182 decision policy compete with Macondo's current shipped `FAST_ML_BOT` using the `macondo-tf` model, when both receive the same NWL23 game starts and the same maximum decision budget? This is a matchup measurement, not a claim that the opponent is universally strongest: Macondo reports the model's 57.65% paired win rate specifically against HastyBot, and also reports that HastyBot-trained and self-play models rank differently across opponents.

The directional research hypothesis is that a spatial transformer evaluator that incorporates board geometry and unseen-tile features will expose strategic weaknesses in Mitsake's shallow simulation evaluator. Predict a negative Mitsake spread, with the largest losses associated with missed board-control or leave opportunities. A nonnegative result would falsify this directional prediction for this matchup; it would not establish broad superiority.

Source mechanism and provenance: Macondo v0.13.9 tag at commit `8a2a24b`, PR #535, and Del Solar's October 18, 2026 report. The release's `macondo-tf` model is used only as an external opponent artifact. No Macondo code or model weights enter Mitsake product code. The upstream published match results are claims from the authors, not independent evidence gathered here.

## Frozen comparison

- **Mitsake:** Rust EX-182 court, NWL23, candidate count 12, eight requested depth-2 trials, 1,200 ms rollout cap, `equity_score_union`, max-score reply, legacy transition/utility, uniform opponent-rack model and allocation, spread objective, exact endgame tile threshold 6, score-sacrifice guard enabled. No other search switches enabled. This is the existing reference court, not the production default champion.
- **Opponent:** Macondo v0.13.9 `FAST_ML_BOT`, `macondo-tf`, CPU ONNX Runtime 1.29.1, one helper/search thread, NWL23. Isolated seeded CGP helper and local environment overrides select the model and data path; the user's shared Macondo config is not edited.
- **Games:** five fresh starts, seeds `20268188-20268192`, first player assigned by the harness's alternating game-index rule. Same game seed determines the tile order. The Macondo helper sees its own rack as its game state requires; Mitsake receives only its acting player's rack and public state.
- **Budget:** five-game screen, maximum 7,200 seconds wall time, no retries or substitutions. Mitsake uses its registered 1,200 ms rollout cap. Macondo's actual per-decision process time is recorded from the harness turn events; the helper timeout is only a safety ceiling, not a claim that Macondo used that much compute. Report both agents' per-decision time distributions and total panel wall time.
- **Frozen inputs:** panel runner, search implementation, native extension, lexicon, Macondo executable/data, model, ONNX Runtime library, seeded helper source/binary, and this preregistration. Hashes are recorded in `M-485_implementation_freeze.json` before the panel starts.

## Outcomes and decision rule

- **Primary:** mean Mitsake score spread over the five games (Mitsake score minus Macondo score).
- **Secondary:** individual game spreads, score rate, end reasons, seat, and per-decision wall-time distributions split by agent. Report the five-game t interval descriptively; do not treat it as promotion evidence.
- **Continuation screen:** classify as crushed only if mean spread is at most -40 or Mitsake score rate is at most 0.15, matching the project's existing exploratory screen convention. If not crushed and the run passes legality/integrity checks, consider a separately preregistered 20-game frontier characterization on fresh seeds. No outcome-dependent threshold or configuration changes.
- **Falsification and invalidation:** any illegal action, wrong lexicon/model/runtime provenance, seed mismatch, incomplete game, model-load failure, or cap breach invalidates strength interpretation. A timeout or cap breach retires the full seed block; no replacement games.

## Reproduction

From `mitsake/`, set `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_EXE` to the frozen v0.13.9 CGP helper, `MACONDO_DATA_PATH` to `.tools/macondo-v0.13.9/data`, `MACONDO_DEFAULT_LEXICON=NWL23`, `MACONDO_TRITON_MODEL_NAME=macondo-tf`, and `MACONDO_ONNXRUNTIME_LIB` to the frozen ONNX Runtime 1.29.1 DLL. Set `EX043_OPPONENT_VERSION=v0.13.9+NWL23+macondo-tf+onnxruntime-1.29.1`. Run:

```powershell
.venv/Scripts/python.exe scripts/ex043_macondo_panel.py `
  --experiment-id M-485 --base-seed 20268188 --games 5 `
  --macondo-dir ../.tools/macondo-v0.13.9 `
  --macondo-opponent macondo-fast-ml `
  --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 `
  --search-candidates 12 --search-trials 8 `
  --search-candidate-pool equity_score_union --search-reply-eval max_score `
  --search-rollout-utility legacy --search-depth2-transition legacy `
  --search-depth2-rack-sampling uniform --search-depth2-allocator uniform `
  --search-depth2-objective spread --search-exact-endgame-tile-threshold 6 `
  --turn-jsonl-out ../ai-vault-scrabble/AI_Vault/experiments/M-485_turns.jsonl `
  --json-out ../ai-vault-scrabble/AI_Vault/experiments/M-485_results.json
```

The official Macondo v0.13.8 ladder, EX-182 promotion court, default opponent mapping, and champion registry remain unchanged.
