# EX-230 preregistration: counterfactual move-choice rack belief

## Hypothesis

EX-222's soft action likelihood left a diffuse rack posterior (mean ESS near 140/256). A hard counterfactual choice constraint will remove rack hypotheses inconsistent with the opponent's observed move, concentrating the simulated rack distribution and reducing missed opponent bingos.

## Single primary intervention

Add opt-in `search_opponent_rack_model=counterfactual_choice_filter` to Rust depth-2. Keep the corrected EX-229 PUCT allocator off; use the EX-182 uniform 12-candidate/eight-trial lead court and change only the rack belief.

For each sampled feasible opponent rack before the observed action, generate the opponent's legal action set with the existing static ranker. Rank by the current deterministic Macondo-compatible candidate ordering. Retain a hypothesis iff the observed action is among that rack's top three legal plays, or the rack's top-ranked action is within 15 points of the observed move's score. Apply this as a hard support filter to the existing public-information particle proposal; do not change likelihood temperatures, EX-222 temperature, or EX-223 win-probability constants. If fewer than 16 particles survive, use the existing supported-transition fallback and increment an explicit fallback counter. Preserve exact bag counts and observed plays; never use hidden opponent racks from the simulator.

No change to move evaluator, rollout objective, time cap, exact-endgame threshold, candidate/trial count, opponent reply policy, or score-sacrifice guard. The panel court otherwise remains EX-182. Record ESS, survivors, fallback frequency, bingo-rate calibration, and sampled rack legality.

## Seeds and gates

- Reserved before implementation: screen `20264131–20264135`; eligible confirm `20264131–20264150`; hasty-cgp guardrail `20264151–20264155`.
- Full pre-change and post-change pytest; release Rust build and focused posterior/legality tests before panel. No full pytest concurrent with a strength panel.
- Crushed screen: mean spread `<= -40` or score rate `<= .15`; otherwise run all 20 confirm games.
- Clear requires mean spread `>= +8` and 95% CI lower `>0`; significant loss requires mean `<= -8` and CI upper `<0`; otherwise ambiguous and no promotion.
- Matching timelines for each run, visit/policy diagnostics, exact CLI, JSON revision and dirty-tree status, and loss patterns are required. Seeds are consumed on timeout and never reused.

## Provenance

Mechanism transfer from Richards and Amir, [*Opponent Modeling in Scrabble*](https://ijcai.org/proceedings/2007/239), which frames rack inference as combining feasible hidden racks with a model of the opponent's move selection. This implementation uses an original top-three / 15-point support rule; no source code or game data is copied. EX-222 and EX-226 remain negative evidence against diffuse soft posterior-only belief and bingo-stratified sampling alone.
