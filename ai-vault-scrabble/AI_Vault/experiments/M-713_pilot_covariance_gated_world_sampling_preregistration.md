# M713 preregistration: pilot covariance-gated shared-world sampling

**Date:** 2026-11-17. **Primary family:** Compute allocation, sampling, and metareasoning (streak 1 after M712 Evaluation). **Class:** fresh legal-state move-identification diagnostic; no full-game strength or promotion claim.

## Prior evidence and hypothesis

M636's eight-world pilot rule passed a bounded synthetic mechanism test: after a shared pilot identifies the provisional best/runner-up actions, reuse common random worlds for the remaining evaluations only if their sample covariance is positive; otherwise evaluate actions independently. M636 did not establish transfer to Scrabble. M637 attempted a legal-state covariance diagnostic but its fixed generator produced zero eligible roots before any return calls. M686 later demonstrated a bounded quota-sampling procedure that can collect fresh low-bag public roots. M376 found positive shared-world covariance in a different bag-positive cohort, and M377 found paired sequential halving reduced selected-action regret versus independent uniform allocation. Neither tests whether a pilot covariance sign gate improves on unconditional paired sampling.

**Hypothesis:** On fresh NWL23 bag-1-to-3 legal roots, covariance-gated sampling will lower held-out simple regret by at least 1.0 point versus unconditional paired-uniform sampling at the same 64 native evaluations per candidate. Secondary comparison is against independent-uniform sampling. If covariance is almost always positive, the treatment should converge to paired uniform and the incremental hypothesis will not advance.

## Frozen algorithm and budgets

At each root, freeze the first 12 unique legal candidates from the Rust `equity_score_union` pool, with exact Python/Rust order parity. Lower candidate index breaks exact ties.

Each method receives exactly 64 fixed-world evaluator calls per candidate (768 per method/root):

1. **Independent uniform control:** 64 independently sampled opponent-rack/draw worlds per candidate.
2. **Paired uniform control:** 64 common opponent-rack/draw worlds across all 12 candidates.
3. **Covariance-gated treatment:** evaluate the first 8 worlds commonly across all candidates; choose the pilot leader and runner-up by sample mean; compute their unbiased sample covariance. If covariance is strictly positive, use 56 additional common worlds across all candidates. If covariance is zero or negative, use 56 independently sampled worlds per candidate. The eight pilot observations remain in every candidate mean.

An evaluator call is `native_diagnostic_depth2_trial_value` on the frozen public view, candidate move, sampled opponent rack, and deterministic transition seed. Shared worlds reuse both the opponent-rack multiset and the evaluator seed across candidates. Independent worlds use per-candidate rack and evaluator streams. Every method uses the same public marginal distribution and exactly the same call budget.

Use 256 disjoint common holdout worlds per candidate/root to estimate held-out candidate means and simple regret. Holdout-world IDs/seeds are disjoint from all discovery streams. The holdout oracle is the best of the frozen 12 candidates under those 256 sampled worlds; it is not a game-theoretic or full-legal-move oracle.

## Cohort and split

Generate fresh local NWL23 public states using the M684 state-directed rack-preserving policy and a fixed 20-root quota per split. Eligibility: bag 1-3, seven-tile acting rack, nonempty opponent rack, 12-40 legal plays, and valid public unseen-tile inventory. Retain the first eligible root per completed deterministic game; capture one root/game only. Store public board/history, acting rack, unseen multiset, scores, player, bag/rack sizes, and legal counts. Never serialize the opponent rack or ordered bag.

- Development frame: seeds **7130201-7130450**; stop at 20 roots.
- Heldout frame: seeds **7131001-7131250**; begin only after development roots, values, and analysis are frozen; stop at 20 roots.
- Require 20 roots in each split. If either fixed frame fails its quota, stop that split as infeasible; no replacement, extended frame, or eligibility change.

Public root selection uses only seed order and eligibility, before candidate values. No M636/M637/M686/M376/M377 roots, values, world samples, or labels are reused.

## Correctness and staged gates

Before seed reservation, Tier1 must establish: (a) exact M636 branch rule, unbiased covariance and tie semantics on deterministic synthetic matrices; (b) equal 768-call budgets and equal 64 samples/candidate for all methods; (c) shared-world arms use identical rack/evaluator seeds across candidates, independent arms do not; (d) each action is legal and fixed-world repeated evaluations are deterministic; (e) root board/tile inventory is unchanged; (f) a separate physical multiset sampler confirms rack marginal legality; and (g) the holdout stream is disjoint from discovery. Freeze the loaded native binary and exact source before any seed is invoked.

Run development first. A split is complete only if all 20 roots finish all three methods and 256-world references within the 240-second per-root cap, with exact call counts and all invariants. Freeze development outputs and analysis before opening heldout. If fewer than 16 development roots complete, stop without heldout. Heldout is run once; a primary diagnostic requires at least 16 complete heldout roots.

Hard aggregate analysis cap is 14,400 seconds per split. On root timeout, native error, nonfinite output, or invariant failure, preserve a terminal status and stop the split; do not replace the root or analyze incomplete values. Do not increase caps or drop the independent holdout.

## Metrics, gates, and falsification

For each complete root/method, report selected candidate, holdout mean/regret, oracle match, decision-call count, elapsed time, adaptive covariance estimate/sign, shared-vs-independent branch, and pairwise return covariance/variance ratios. The primary contrast is **adaptive treatment regret minus paired-uniform regret**, equal-weighted across heldout roots. Compute a 10,000-resample root/game-cluster percentile bootstrap interval with fixed seed 7130001.

Advance the mechanism diagnostic only if the heldout gate is met (at least 16 complete roots, mean delta <= -1.0 point, bootstrap 95% upper endpoint < 0) and mean native call counts match exactly. An upper endpoint < 0 is evidence for this adaptive coupling rule on the registered low-bag domain. A lower endpoint > 0 is evidence against it. All other outcomes are inconclusive. The independent-uniform comparison and covariance diagnostics are secondary; they cannot replace the primary gate. No p-value or population-strength estimate is claimed.

## External transfer and limits

The transferable mechanism is conditional common-random-number coupling: pilot covariance estimates whether synchronizing future stochastic scenarios should reduce or increase action-difference variance. Xie, Frazier & Chick (2016), DOI [10.1287/opre.2016.1480](https://doi.org/10.1287/opre.2016.1480), study sequential selection with covariates; Wright & Ramsay (1979), [*On the Effectiveness of Common Random Numbers*](https://doi.org/10.1287/mnsc.25.7.649), document that common random numbers can either help or hurt variance. M636's synthetic Rademacher model and M377's sampled evaluator differ from those theoretical settings. M713 directly measures legal Scrabble evaluator returns; it does not establish online confidence guarantees or competitive strength. No external code is copied.

## Seeds and promotion boundary

Local seeds are reserved only after focused Tier1 and source/native freeze. No Macondo strength seeds, EX-182 panels, default, champion, or official ladder settings are changed. This diagnostic cannot promote a search allocator; any production decision requires a separately preregistered matched-compute full-game panel.
