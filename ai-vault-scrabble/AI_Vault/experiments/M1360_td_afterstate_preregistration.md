# M1360 preregistration — compact TD afterstate value feasibility

## Hypothesis and distinction

M1122 trained the same general afterstate feature family directly against final residual/WDL labels and failed its held-out predictive gate. This route tests a different credit-assignment method: a fixed linear afterstate value trained with semi-gradient fitted TD(λ), using score-margin increments between consecutive decisions by the same player and exact terminal residuals. It is not a new architecture sweep or a retuning of the M1122 MLP.

## Data and fixed learner

Generate fresh local NWL23/WESPA self-play games under a deterministic mixture of static-equity top play, current champion 6×4, and stochastic top-four play. Use disjoint blocks: 120 training games from 13600001–13600120 and 24 validation games from 13600201–13600224. Separate smoke games 13600991–13600992. Do not reuse M1122 or other prior state/data. Persist each completed game and its ordered post-action states, actor rack after refill, board, scores and bag count. No restricted assets leave the machine.

Feature extraction is the frozen M1122 public afterstate vector (`m1122-board-letter-rack-phase-v1`), reused only as input representation. Freeze a CPU-only ridge-linear value model, λ=0.7, γ=1, ridge=0.1, 30 fitted-TD passes, zero initialization and seed 13600001. For each actor trajectory, reward is the change in that actor's score margin between successive post-action states; the last transition uses exact terminal margin residual. Compute λ-returns backward from the frozen previous-pass model, then fit the next linear model. No feature or hyperparameter selection on validation.

## Action test and gates

Collect 16 fresh public roots from seeds 13600301–13600380, distinct from all data games. For each root, compare current champion 6×4 with a frozen model selector over static-equity top-12 legal actions. Estimate each action's afterstate value on eight paired public-consistent bag/rack worlds; all actions in a root use the same worlds. Keep the current score guard and exact-endgame dispatch. Record legal support, sampled afterstate inference, spread estimate, action switches and time. Smoke must verify sampled tile conservation, transition legality, deterministic feature/inference output and the <2,050 ms decision clock.

The action gate is at least 4/16 switches and no illegal/clock failures. If it fails, close without terminal outcomes. If it passes, freeze the model, roots and choices, then on separately fresh continuation worlds compare model-selected actions with champion actions against pinned Macondo v1.0.8 `go auto`; W/D/L is primary, spread secondary, incomplete games retained. Any engine integration requires positive paired MP with a cluster-bootstrap lower 95% bound above zero; predictive fit alone never authorizes integration. No official match seeds or default change.
