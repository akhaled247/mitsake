# RENEW weak-keep duration pricing: census opportunity failed (closed)

**Tree node:** RENEW (parent ROOT).
**Status:** ROOT H planning/diagnostic only; default-off; no official seeds,
promotion, defaults, engine change, or strength claim. **Census pair
prevalence 10/512 = 1.953% fell far below the preregistered >=10% (`>=52`)
trigger.** Per preregistration, held-out three-pair evaluation was not run;
route closed without retuning or expanding the census.

## Predictor training (fresh independent games)

512 static-equity self-play predictor games `9141000001-9141000512`, 10,504
player-turn rows (Amendment 01 before census: all turns with at least two
subsequent own turns; retained-letter type counts + bag/board/margin features;
ridge-logistic L2=1.0).
- One-step label (next own legal max <20): rate 0.0620, Brier 0.0526,
  accuracy 0.9380.
- Two-step duration label (next two consecutive own legal maxima <20): rate
  0.0345, Brier 0.0215, accuracy 0.9660.
- Predictor frozen in `RENEW_DURATION_PREDICTOR_2026-12-28.json` before census.

## Natural 512-game census

Fresh local nonofficial natural champion self-play games
`9140000001-9140000512`, actor seat uniform `{0,1}`, 1-based own turn uniform
`{2..7}`; 496 eligible (`bag_count >= 25`), 16 `bag_lt25` zero opportunity,
0 unreached. At each eligible root, compared guard-feasible support actions
(`score >= floor`) within 3 static equity points with different frozen
predicted clearance (`|Delta p_two| >= 0.001`; Amendment 01 minimum
non-degenerate probability difference).

- Qualifying pair roots: **10/512 = 1.953%** of natural games (10/496 =
  2.016% eligible).
- Required >=10% (`>=52/512`): **FAIL**.
- Among the 10 qualifying roots: mean Delta p_two 0.00180, median 0.00167;
  mean |Delta equity| 1.076 points; mean |Delta placements| 1.0; only 2
  exact-matched (`|Delta equity|<=1` and same draw count).
- 486 eligible roots had no qualifying pair. The predictor/target is very
  sparse at these bag>=25 early/midgame roots; most feasible alternatives did
  not reach the frozen predicted-duration separation.

## Decision

**FAIL / CLOSED at census opportunity gate.** No held-out three-pair residual
evaluation, no outcome claim, no retuning of predictor/threshold/equity window,
no support or default change. Duration pricing is not advanced on this
preregistered test.

Evidence: `RENEW_DURATION_PREREG_2026-12-28.md`,
`RENEW_DURATION_PREDICTOR_2026-12-28.json`,
`RENEW_DURATION_CENSUS_2026-12-28.json`,
`docs/research/discovery/tools/renew_duration.py`.
