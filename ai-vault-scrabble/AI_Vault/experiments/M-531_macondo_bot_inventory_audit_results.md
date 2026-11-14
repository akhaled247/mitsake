# M531 Macondo v0.13.9 bot inventory and helper audit

**Status:** `SOURCE_AUDIT_COMPLETE; INFERENCE_BOT_RUNNABLE_ON_PROBE; STRONGEST_CONFIG_NOT_YET_ESTABLISHED`. One position only; no strength ranking.

## Source findings

- The local opponent inventory already lists `SIMMING_INFER_BOT` as a separate Macondo rung. The pinned v0.13.9 source classifies it as both simming and inference-enabled.
- `SIMMING_WITH_ML_EVAL_BOT` is present in the v0.13.9 protocol enum but `ai/bot.HasSimming` excludes it. `BotTurnPlayer.BestPlay` therefore does not route this code through `eliteBestPlay`/Monte Carlo simming. It is not a stronger simming configuration based on its name.
- `FAST_ML_BOT` is a separate ML policy, not a simming rung. The helper failed to load it because ONNX Runtime reported API 17 available while the binary requested API 29; the attempted DLL environment override did not change the loaded runtime.
- `SIMMING_INFER_BOT` defaults to `InferenceBudget=0` and `InferenceTimeSecs=0`, which use the source default 20s inference timeout. That inference timeout is created from `context.Background()` rather than inheriting the helper's outer 3s move context. The helper does not expose the v0.13.9 inference leaf-budget/tau/mini-sim-iteration fields. A one-position completion is not a worst-case timing guarantee; current setup is not yet suitable for a fair 3s inference-bot strength panel.
- The panel helper's executable is v0.13.9 and carries the explicit 3s decision-context override. Its build source lives in `.tools/macondo-cgp-bot-v0.13.9/`, while the initial M530 freeze hashed the different tracked `mitsake/cmd/macondo-cgp-bot/` tree. M530's exact executable hash matched; execution is reproducible from that binary, but the original source-level build provenance was incomplete. M531 freezes both trees.

## Fixed-position probe

The preregistered deterministic selector chose M530 seed 20269678, game 0, turn 5, with three prior Mitsake plays and 65 tiles in the bag. The same hidden-rack CGP was supplied to all four codes; 48 frozen project/binary/data/source hashes matched before the probe.

| Bot code | Probe result | Elapsed | Interpretation |
| --- | --- | ---: | --- |
| `SIMMING_BOT` | `B6 FLED` | 1.210s | Reference response on this state |
| `SIMMING_INFER_BOT` | `B6 CLEF` | 1.193s | Inference policy returned within the cap; one position only |
| `FAST_ML_BOT` | ONNX API error | 0.073s | Not runnable with this runtime setup |
| `SIMMING_WITH_ML_EVAL_BOT` | `B6 CLEF` | 0.059s | Returns a move, but source does not classify it as simming |

Different moves on one position do not show which policy is stronger. No games, seed allocation, or promotion procedure were changed.

## Decision and next step

Do not label any newly exposed bot as the strongest Macondo opponent yet. The immediate blocker for a fair `SIMMING_INFER_BOT` comparison is inference compute control: expose its existing leaf-count budget (and record tau/mini-sim settings) in the pinned helper, verify that the outer decision deadline remains respected, then preregister a fresh matched-budget characterization. Investigate ONNX runtime wiring separately before considering `FAST_ML_BOT`. Preserve current Macondo ladder inventory until the settings and strength ranking are measured.

Artifacts: `M-531_implementation_freeze.json`, `M-531_macondo_bot_inventory_audit.json`, `mitsake/scripts/m531_macondo_bot_inventory_audit.py`.
