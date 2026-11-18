# M728 disposition: Macondo collection integrity failure

**Date:** 2026-11-17. **Primary family:** Opponent action or reply policy (family streak advances to 1 after M727 Belief state). **Disposition:** INCOMPLETE; no algorithm inference.

## Verified pre-collection gates

Tier 1 focused correctness checks passed, Tier 2 passed on 80/80 legal decisions with no 6,000ms overruns, the implementation freeze verified, and the two fresh seed ranges were reserved before collection. The frozen config was NWL23 / Macondo v0.13.9, four reply-policy arms per profile, and a 7,200-second total cap. See the preregistration, Tier 1/Tier 2 records, freeze, and reservation.

## Collection failure

The one-shot runner started the HASTY max-score control panel on seeds 20296758-20296787. Its log records 28 completed games (seeds 20296758-20296785). During game 29, `macondo_hasty_play` raised `RuntimeError` because its Macondo subprocess returned nonzero with both captured stderr and stdout empty. The traceback does not preserve the subprocess return code or the failing seed's completed-game state. No panel JSON was produced. The outer collection manifest remained `RUNNING` after all processes had exited; it has been repaired to `INCOMPLETE` and records the failure and data disposition.

The collection did not reach the other three HASTY arms or any SIMMING arm. The HASTY paired seed block is invalid under the preregistered all-arms-per-seed integrity gate. The SIMMING block was reserved but never launched. No replacement seeds are authorized under M728.

## Evidence disposition

- Quarantine `bench-external/M-728_macondo-hasty_max-score_20296758_30games.log`; do not compute summaries or reuse its partial spreads.
- Retire the entire HASTY range 20296758-20296787, including seeds without a completed game.
- Retire the unused SIMMING range 20296788-20296817 from this experiment; do not launch it as a stand-alone comparison.
- Preserve the failed manifest and log for harness diagnosis. No treatment effect, paired estimate, mechanism conclusion, or playing-strength claim is supported.
- No production defaults, champion, ladder rung, or EX-182 state changed.

## Interpretation and follow-up

This is a collection and artifact-persistence failure, not evidence for or against stochastic reply modeling. The empty subprocess output does not identify whether Macondo encountered a recoverable runtime error or crashed. The stale `RUNNING` manifest is a separate defect in the collection lifecycle or its termination handling. Before a future external collection, a new preregistration must specify failure-safe status persistence and per-game recovery semantics. M728's frozen implementation and reserved seeds remain immutable; do not retry them.

The M728 hypothesis is closed without a strength result. The next hypothesis was selected from the required three-family slate; see `M-728_post_disposition_three_family_slate.md`.

## Reproduction and artifacts

The partial panel command is preserved in `M-728_collection_manifest.json`; the traceback and 28 completed-game lines are in `bench-external/M-728_macondo-hasty_max-score_20296758_30games.log`. The manifest now explicitly records `INCOMPLETE`, 28 logged games, no panel JSON, quarantined partial data, and retired seed ranges. No rerun is valid.
