# M1102 fresh holdout recovery preregistration

**Purpose.** Evaluate the already-trained M1102 outcome model on a new, disjoint native self-play holdout after the original sealed evaluation was opened by analysis-code failures. Keep the original 120-game training/validation/test split, model weights, calibration, and selection fixed. Do not inspect the opened original test labels or use them for tuning.

## Frozen cohort and policy mix

- 15 paired clusters, 30 complete games, fresh local seeds **110300001–110300015**. These are development self-play seeds, not official match seeds.
- Five clusters each of C-G, C-D, and G-D using the exact M1102 frozen agent configurations. Each cluster plays twice with seats swapped; the pair shares its cluster seed.
- All 15 clusters and all 30 games are holdout only. No training, checkpoint selection, feature or calibration changes, or policy tuning after generation.
- Persist actor-only public pre-move views, applied legal action, game/cluster/seat IDs, and decision wall; persist terminal labels separately. Complete-game cluster is the unit for uncertainty.
- Freeze source, model/checkpoint and lexicon hashes before self-play. After generation, audit completeness, action legality, public-view privacy, and game/label linkage. Before parsing holdout labels, freeze both files and a decision-only counterfactual position list.

## Measures and fixed gates

- Compare frozen MLP W/D NLL and Brier against the already-fitted linear W/D model, using each game's equal total weight and a 20,000-resample paired bootstrap over the 15 clusters (seed 110302001). Report ECE (10 bins), W/D prevalence, and calibrated spread MAE against the already-fitted five-feature linear spread baseline.
- Select positions without outcomes: for cluster offsets 0, 1, 5, 6, 10, 11, take the first recorded game-0 decision in turn bins 0–7, 8–17, 18+, respectively. Missing bins remain missing; no replacement. This yields at most two positions per phase and six total.
- On each selected public view, compare the frozen MLP's highest `P(win)+0.5*P(draw)+0.05*clip(calibrated spread/100,-1,1)` legal action with champion SearchAgent's action. Evaluate 16 fresh matched unseen-rack/bag worlds per position; both root actions receive the same world, then the frozen champion continuation. Record legality, chosen action, end-to-end root scoring latency, paired W/D and spread deltas, and cluster-bootstrap interval. World base seed 110310001.
- The only screen-pass gates are all: MLP NLL improvement with cluster-bootstrap lower bound >0; MLP ECE <=0.10; calibrated spread MAE lower than the frozen linear baseline; positive mean counterfactual W/D delta; no negative phase mean. Report latency regardless. A smoke or screen pass alone is not competitive strength evidence.
- If any gate fails, stop without integration or games. If all pass, integrate only as an opt-in, preserve champion defaults, run focused correctness checks, and only then consider a separately preregistered fresh equal-clock game comparison. No champion promotion from this screen.

## Integrity

No original M1102 test labels or positions may enter the new analysis. The initial evaluator failures and their artifacts remain intact. No existing game seeds are reused, no match seed is reserved here, and no criteria may be changed after outcomes are read.
