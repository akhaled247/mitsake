# M530 calibration closure and M531 route (2026-11-13)

## Authority and baseline

- Mission remains NWL23 Macondo competitive strength. Current promotion court: EX-182. No champion/default change.
- M527 remains a clock characterization only, not a playing-strength baseline. M530 is a calibration diagnostic, not a strength test. Do not pool either result into strength.
- M530 used fresh seeds 20269678-20269697; the block is spent. Next unused seed is 20269698; it has not been reserved.

## M528-M530 findings

- M528 retry1 corrected the `search_seat` bookkeeping error. On 232 M527 development states, tau3 composition Brier was 0.003495 vs uniform 0.003262. Do not treat the initial zero-eligible-state run as data.
- M529 five-fold grouped CV selected tau6 in every fold and improved held-out error vs tau3 4.44%, but remained worse than uniform. This authorized only prospective calibration replication.
- M530: all 20 fresh games completed in 976.2s. All 20 replayed exactly; 230 eligible turns; zero truncations/overruns; Macondo median 3,096.5ms. Game-equal Brier: uniform 0.003313, tau3 0.003384, tau6 0.003325. Tau6-uniform +0.0000128; 95% game-cluster bootstrap [-0.0000389,+0.0000580], relative change 0.39% worse; 5/20 games favor tau6. Gate failed. Close temperature-only recalibration. No move-strength inference.
- Analysis deviation preserved: first analyzer replayed/predicted and then aborted because `Game.game_over` does not exist; source uses `Game.over`. No aggregate result was written. Retry1 changed only that terminal check; exact same frozen traces/settings were analyzed; all inherited hashes matched. See M530 amendment and retry freeze.

## Artifacts

- Preregistration: `ai-vault-scrabble/AI_Vault/experiments/M-530_fresh_rack_posterior_calibration_preregistration.md`
- Collector/analyzer: `mitsake/scripts/m530_fresh_rack_calibration_collection.py`, `mitsake/scripts/m530_fresh_rack_posterior_calibration.py`
- Panel/traces: `M-530_panel.json`, `M-530_panel.jsonl`, `M-530_panel.log`; supervisor JSON
- Result: `M-530_calibration.json`, `M-530_results.md`
- Freeze/audit: `M-530_implementation_freeze.json`, `M-530_retry1_implementation_freeze.json`, `M-530_analysis_amendment_retry1.md`, `M-530_integrity_audit.json`
- Research docs: registry, hypotheses, decision log, research log, task routing, seed manifest updated. No commit.

## External source finding and next action

Macondo v0.13.9 exposes `SIMMING_INFER_BOT`, `SIMMING_WITH_ML_EVAL_BOT`, `InferenceTau`, `InferenceSimIters`, and deterministic inference-leaf budgets. Its `decidelab` compares inference/no-inference against a no-inference repeat noise floor, then judges changed moves with true leave. Its `taufit` scores observed choices with shallow 2-ply simulation win-probability logits to model a 5-ply policy. Links: https://pkg.go.dev/github.com/domino14/macondo%40v0.13.9/cmd/taufit ; https://pkg.go.dev/github.com/domino14/macondo%40v0.13.9/gen/api/proto/macondo ; https://pkg.go.dev/github.com/domino14/macondo%40v0.13.9/cmd/decidelab ; https://pkg.go.dev/github.com/domino14/macondo%40v0.13.9/rangefinder . No code copied.

**Resume at M531 source/runtime audit:** inspect the pinned v0.13.9 source/config and local `MACONDO_BOT_INVENTORY` for infer and ML-simming bot coverage, prove the helper can run each at bounded settings on a fixed NWL23 position, and audit actual clock/inference settings. Do not reserve competitive seeds or infer a strongest opponent until this is verified. Then preregister fresh matched-budget characterization against the strongest runnable configuration. A simulation-conditioned opponent-choice likelihood is a separate high-upside model-class hypothesis; any future confirmation needs fresh data, uniform baseline, decision-value evidence, and a measured compute budget.
