# M1153: expected post-play bingo opportunity versus realized refill

**Result:** the early/middle bingo opportunity gap was already present in the sampled expectation conditional on the recorded plays; Mitsake did not show a reliable overall negative refill residual.

The frozen cohort contained 1,250 legal play decisions from M1126 (634 Mitsake, 616 Quackle Toronto; 770 early and 480 middle) with bag >=20. Each decision used 12 deterministic worlds: public unseen tiles were split into a uniformly sampled hidden opponent rack and remaining bag, then the actor refill was drawn without replacement. Bingo legality was checked on the immediate post-play board. The observed next-own-turn rack was checked on that same board.

Across early and middle turns, sampled expected bingo opportunity was **19.16%** for Mitsake and **23.08%** for Quackle, a Mitsake-minus-Quackle gap of **-3.91 percentage points** (40-cluster bootstrap 95% CI **[-6.04, -1.80]pp**). Realized rates were 18.45% and 21.43%, respectively. Mitsake's realized-minus-expected residual was **-0.71pp** (95% CI **[-3.57, +2.18]pp**), not distinguishable from zero overall. Thus an overall bad-refill explanation is not supported; the lower conditional opportunity follows the recorded action and state under the public-pool model.

Outcome strata are descriptive and confounded: for Mitsake losses expected/realized rates were 19.30%/12.07% early (n=174) and 19.17%/17.00% middle (n=100); for wins they were 20.87%/23.39% early (n=218) and 16.37%/19.72% middle (n=142). The full strata are in `M1153_refill_opportunity_analysis.json`.

This does **not** isolate move choice from differing boards and racks, or prove a strength effect. The unseen-tile split assumes a uniform hidden opponent rack, and the test omits the opponent's reply board. It is a diagnostic conditional on selected moves, not a fair engine comparison. No production source, default, match seed, or champion changed.

Next: compare recorded Mitsake root choices against legal alternatives on fresh public decision views under paired refill worlds, with immediate post-play bingo opportunity as one outcome and two-ply utility as a guardrail. Do not retune M1153 views.

Artifacts: preregistration, frozen cohort, diagnostic runner, progress, cleaned results, analysis and integrity note. Runtime **2,416.7 s**.
