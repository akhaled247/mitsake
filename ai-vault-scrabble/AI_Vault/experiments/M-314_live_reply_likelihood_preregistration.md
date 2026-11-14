---
title: M-314 live reply-choice likelihood calibration preregistration
agent_load: optional
---

# M-314: public-only latent-rack reply-choice likelihood

**Registered:** 2026-11-06, after M-313 passed its data-feasibility gate and before likelihood computation. **Type:** model calibration only; no engine/search change and no strength panel.

## Hypothesis

A single softmax temperature over Mitsake's static equity for all legal moves, marginalized over public-consistent opponent racks, may predict live Macondo-simming choices better than uniform legal-move choice and the fixed temperature-6 likelihood used by EX-222. The mechanism is a response-choice likelihood over legal actions, not a root move allocator or a posterior rack search.

## Data and rack uncertainty

- Use only the 218 validated play replies in the M-313 audit, from 20 M-310 games. Exclude its 16 terminal replies without a subsequent Mitsake rack observation and four non-play actions; do not add or replace rows.
- Use five-fold holdout by game only in the form of leave-one-game-out validation: for each held-out game, fit the temperature on the other 19 games and evaluate once on the held-out game.
- For each observed reply, derive the public unseen multiset from the board before the reply and Mitsake's known current rack from the following live search row. Verify unseen count equals bag plus opponent rack size.
- Condition old-rack proposals on containing the played tiles, sampling without replacement. Compute the exact multivariate hypergeometric mass that a uniformly sampled rack contains those played tiles. Multiply the conditional mean choice probability by this mass when calculating the observed-action likelihood; do not treat conditional samples as the prior.
- Sample exactly 64 deterministic public-consistent conditional racks per reply. For each rack, generate all legal moves, verify the observed move is legal and its raw placement score matches notation, then include every legal move in the policy normalization, including the observed action when outside any ordinary candidate cut.
- No opponent rack identity, Macondo-private state, replay outcome, or training data outside these 20 games may be used.

## Frozen policy family and analysis

For rack `r`, board `b`, legal move set `A(r,b)`, and static move equity `q`, define

`P_tau(a | r,b) = exp(q(a)/tau) / sum_{m in A(r,b)} exp(q(m)/tau)`.

For an observed action with played-tile multiset `t`, estimate

`P_tau(a | public state) = P(rack contains t) * mean_{r sampled | contains t} P_tau(a | r,b)`.

Fit only one scalar temperature per leave-one-game-out fold from the fixed grid `{0.5,1,2,3,4,6,8,12,16,24,32,48,64,96,128}` by maximizing training reply log likelihood; if training values tie, choose the lower temperature. Compare held-out per-reply log likelihood with (a) fixed `tau=6`, (b) uniform over all legal moves (`tau -> infinity`). Report game-level paired differences and a deterministic game-cluster bootstrap 95% interval with 10,000 resamples, fold temperatures, boundary selection count, per-game results, Monte Carlo wall time, and exclusions. Do not choose a new grid after results.

## Feasibility gate

Proceed to a separate fresh-seed strength preregistration only if the leave-one-game-out fitted model improves held-out mean log likelihood over **both** fixed `tau=6` and uniform choice, and the game-cluster 95% bootstrap lower bound is above zero for both differences. Otherwise archive the response-choice likelihood as a no-go or inconclusive calibration result. Passing this gate does not establish strength and does not authorize default changes.

## Budget and provenance

Run one serial offline job with 64 rack hypotheses per reply and a hard two-hour wall cap. If incomplete, report incomplete and do not infer model quality from partial folds. Record source hashes and exact command. No engine module is modified.

Macondo's [AI explainability manual](https://domino14.github.io/macondo/manual/ai-explainability.html) reports comparing the move actually played even when it is outside the ordinary candidate cut. This audit uses that diagnostic principle independently, with Mitsake's legal move generation and public rack uncertainty; no Macondo source or hidden state is imported.

