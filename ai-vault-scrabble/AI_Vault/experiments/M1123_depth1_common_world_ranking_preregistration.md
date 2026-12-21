# M1123 depth-one common-world root ranking

Date registered: 2026-12-19. Route: seedless frozen-position decision-quality diagnostic; no live games, official match seeds, champion defaults, or cloud data.

## Hypothesis and disproof

At depth one, the current native rollout path gives each candidate root independent unseen opponent racks. The native depth-two path already supports paired common worlds (`pair_trial_samples`). Sharing each sampled opponent rack and compatible draw order across all root candidates should reduce variance in pairwise candidate comparisons at the same number of trial evaluations. This can fail if common worlds do not improve selected-action value, if action choices remain unchanged, or if the paired loop materially increases decision wall time.

The treatment is the existing opt-in `pair_trial_samples=True` applied to depth-one native search. The control is the same native depth-one search with independent worlds. Both use the same frozen six-root list, four trials per root, a 1,200 ms end-to-end decision deadline with zero reserve, root filters, reply evaluator, utility, lexicon, and single worker. No other search option changes. The shipped default remains unchanged.

## Cohort and leakage controls

Use eight M1099 public views, one per independent seed cluster: four from clusters with two historical Mitsake losses and four from clusters with at least one historical Mitsake win. Select the lowest eligible cluster seeds after excluding every M1099 seed already used by M1103 or M1106: loss seeds 20301829, 20301839, 20301841, 20301842; control seeds 20301828, 20301830, 20301832, 20301833. Within each cluster select the earliest chronological champion decision at `turn_index <= 3`, from a game matching the cluster's declared outcome where applicable. Freeze exact serialized public view, rack, unseen multiset, rules, source hashes, selected candidate identities and action before generating/evaluating holdout worlds. If any named seed lacks exactly one eligible public view, stop and report the cohort failure; do not substitute after inspecting candidate values.

For each view, use a preregistered deterministic seed schedule derived from `11230001 + cluster ordinal`. Search-world draws select the action independently for each arm; these draws are discovery only. Freeze both actions and the full candidate lists before generating the separate 64 paired holdout hidden worlds per view. Each holdout world is replayed once for each frozen root action, with identical opponent rack and compatible draw order. Continue the game with the same unmodified champion configuration for both arms. The holdout worlds are independent of search-world draws and are never used to alter actions or settings. Do not inspect or use historical hidden state.

## Measurements and gates

First require parity of the frozen legal root list and exactly four completed native trials per root in both arms, no timeout/fallback, and legal returned actions. Report paired action-change rate, per-root variance/standard error, decision wall per arm, and complete holdout W-D-L, match-point rate, and spread. Wall includes root generation, sampling, native calls, and wrapper overhead. A holdout game that does not complete legally invalidates the affected cluster; no replacement views or worlds.

Advance to a fresh external strength panel only if all integrity gates pass, geometric mean paired-search wall ratio is at most 1.20, treatment-minus-control holdout match-point delta is at least +0.025 with a 20,000-resample seed-cluster bootstrap 95% interval lower bound above zero, and mean spread delta is nonnegative. These are exploratory advancement bars, not champion adoption criteria. Otherwise close with no integration/default change. No post-result retuning or reuse of this cohort.

## Implementation boundary

The only production source changes permitted for this screen are relaxing the Python native-eligibility guard and routing paired depth-one calls through the existing `search_choose_depth2` binding with `rollout_depth=1`, plus focused regression coverage proving native activation, equal completed work, and legal action parity. The existing native `pair_trial_samples` implementation is reused unchanged. Preserve all other dirty source hunks. If native paired depth one fails correctness, restore only the owned dispatch/guard/test hunks and close the screen.

## Pre-measurement cohort amendment — 2026-12-19

The first action-freeze preflight inspected only whether the named historical public views existed; it stopped before generating or comparing any candidate action because cluster 20301830 has no winning-game champion turn at exactly `turn_index == 3`. No search action, holdout world, or result was produced. The original selection rule above is superseded by the explicit `turn_index <= 3` rule in the first section. The eight seed clusters, all outcome gates, trial counts, world counts, and analysis criteria are unchanged. This is a feasibility correction made before measurement, not an outcome-based change.
