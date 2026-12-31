# E03 learned score-sacrifice guard: minimal fit and 40-cluster matched-5s gate

**Stage:** mechanism development; fresh local nonofficial seeds only; no official
seeds, defaults, adoption, or promotion.

## Fit and frozen policy
Fit on disjoint synthetic 3-ply public prefixes seeds `996000001-996000808`
(800 roots, 370 native BASE pre-guard score-sacrifice disagreements), holdout
seeds `997000001-997000306` (300 roots, 149 disagreements). Label: paired
48-world native max-score-reply legacy utility difference challenger minus
equity_top. Features: score gap, KLV leave delta, base mean gap, turnover
delta, bingo flag, bag fraction, margin fraction, opponent rack fraction,
exposure delta, leave length delta, vowel balance, blank kept. L2 logistic
model frozen in `mitsake/scrabble_engine/e03_score_guard_model.py`; threshold
0.35 chosen before external panel (holdout: 20/149=13.4% override, 55%
precision, mean diff overridden +0.488 vs kept -5.764, sign accuracy 80.5%).

Opt-in default-off `SearchAgent(learned_score_sacrifice_guard=True)` reconstructs
the pre-guard native BASE challenger, evaluates the frozen public-feature
model only on guard disagreements at bag>=20, and overrides the score guard
only when predicted positive; mismatches fall back to the guarded native move.

## Panel protocol and result
Predeclared in `E03_LEARNED_GUARD_PREREG_2026-12-28.md`. 160 clusters was not
feasible this cycle; fixed largest feasible panel = 40 seat-swapped clusters,
fresh local seeds `998000001-998000040`, five 8-cluster chunks, matched 5,000ms
decision/SIU clocks, MDE (conservative SD0.44) 0.195 MP.

Panel: control MP 0.4000 vs candidate 0.3125; paired delta MP **-0.0875**,
95% CI **[-0.1875,+0.0125]**, cluster SD 0.3180, SE 0.05028. Delta spread
**-31.725**, CI [-46.1625,-18.2375]. Search ms/pair 2288.4 vs 2144.3; total
game wall 2139.8 vs 2126.5s per 80 games; max overrun 0.0ms. Guard
disagreements 245/968 candidate decisions (25.3%); overrides 79/245 = 32.2%
of eligible vetoes, 79/968 = 8.16% of all candidate decisions; 0 model
fallbacks; model elapsed total 5.25s.

## Disposition
Predeclared gate FAILED (delta MP<+.02, CI lower<0, spread<0), with strongly
negative spread despite >10% eligible veto activation. Route closed for
external advancement; code/model remain opt-in/default off. No official seeds,
default change, promotion, or confirmation.

Artifacts: `E03_LEARNED_GUARD_PREREG_2026-12-28.md`,
`E03_GUARD_MODEL_FIT_2026-12-28.json`, `E03_LEARNED_GUARD_PANEL_40_2026-12-28.json`,
`docs/research/tools/e03_guard_fit.py`, `docs/research/tools/early_rack_board_panel_dev.py`,
`mitsake/scrabble_engine/e03_score_guard_model.py`, `mitsake/tests/test_rust_learned_guard.py`.
