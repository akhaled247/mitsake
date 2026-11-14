# M531 preregistration: pinned Macondo v0.13.9 bot inventory and helper feasibility

**Date:** 2026-11-13. **Class:** source/runtime audit only; no strength inference and no competitive seed consumption.

## Hypothesis and scope

The current Mitsake external-opponent inventory may not cover all relevant Macondo v0.13.9 policy classes. The versioned API exposes `SIMMING_INFER_BOT` and `SIMMING_WITH_ML_EVAL_BOT`; the local ladder already lists the former but does not list the latter. Source classification may show that an exposed code is not a simming configuration, and the current helper may not expose inference-budget controls. This audit determines what is actually runnable and what settings are applied; bot names or successful startup do not establish playing strength.

## Frozen procedure

- Inspect Macondo module v0.13.9 at tag commit `8a2a24b89445e52162b37ff850e2c1f944fca797`, specifically bot-code classification, `BestPlay`, inference defaults/budget handling, and the `SIMMING_WITH_ML_EVAL_BOT` path. Compare with `mitsake/scrabble_engine/macondo_opponents.py` and the pinned `.tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe` build metadata/source copy.
- Hash the exact checked-in helper executable, Macondo executable/data, ONNX Runtime library, fixed input trace, local inventory and source files, and this probe before execution. Preserve the original pre-run freeze.
- Select mechanically the first M530 public trace state where Macondo is to move, the bag is nonempty, and Mitsake has made at least three prior plays. Reconstruct from the recorded public actions; do not inspect outcome metrics. Emit one CGP with the acting Macondo rack and hidden Mitsake rack.
- Sequentially call the pinned helper once each with `SIMMING_BOT`, `SIMMING_INFER_BOT`, `FAST_ML_BOT`, and `SIMMING_WITH_ML_EVAL_BOT`. Fix `MACONDO_DEFAULT_LEXICON=NWL23`, one simulation thread, the verified ONNX Runtime 1.29.1 path, a 3s helper decision context, 15s outer process timeout per bot, and 90s total cap. Record response/error and wall time. No retries.
- This is a single-position wiring/feasibility probe, not a policy ranking or strength experiment. No bot code is added to the product ladder and no production defaults change.

## Decision rule

Classify each code from pinned source, then report whether it returns a helper response within 15s on this one fixed position. A simming inference code that exceeds the cap is infeasible under this helper configuration; source findings must state whether the inferencer uses the outer move deadline and whether leaf-budget/time controls are configurable. The result may authorize a separate helper implementation and fresh-game preregistration, but cannot select a stronger opponent by outcome or support a playing-strength claim.

## Artifacts

- Runner: `mitsake/scripts/m531_macondo_bot_inventory_audit.py`
- Freeze: `M-531_implementation_freeze.json`
- Result: `M-531_macondo_bot_inventory_audit.json`
