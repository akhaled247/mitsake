# Mitsake research batch 2 — stronger evaluation and effective search

## Starting evidence

As of the M1276 closeout, M1258 is the closest useful competitive baseline for this batch: production depth 1, 6x4 and 6x64 each scored 38-0-42 against pinned Macondo Zig 1.0.8 over 80 games per arm. Their paired match-point difference was 0.000, CI [-0.1375, +0.1250]. The larger budget spent about 12 times more Mitsake thinking time. M1272 found no score-guard benefit in games. M1273 found a mean raw modal action share of 0.490, but its proxy favored the guard, which did not transfer externally. M1274 and M1275 found no support for wider admission and depth-two 6x4. M1265's pairwise model and M1243's auxiliary WDL model failed their advancement gates.

M1276 found a synthetic batch-of-seven Macondo value-model latency of 364 ms at four CPU threads. Real features, correct value orientation, action ranking, end-to-end latency and transfer all remain open. Model and source usage must comply with project and license restrictions.

Use this batch as a set of candidate routes. Read the latest live state before choosing. Continue the work already underway if it is promising. Check each specific mechanism against the relevant historical experiments. Use a new route and independent development or confirmation evidence where required. Never alter a live panel, consume its embargoed outcomes, or repeat an already closed comparison without a materially different hypothesis.

## Prioritized experiments

### 1. Show that a stronger value function actually picks stronger moves

**Observation:** M1276 supplies only model timing. M1243's aggregate WDL and M1265's native-reference ranking tests were insufficient to establish move improvement.

**Experiment:** Finish the independent encoder investigation. Verify pinned feature layout, board orientation, rack visibility, actor/score perspective, bag/turn state, output-head meaning and any required draw/refill treatment using public fixtures and known legal transitions. Check perspective/encoding invariants and scalar vs real heterogeneous batch parity. Use the model's intended state semantics throughout. Estimate an action's value by integrating any unknown refill or reply required by that contract. The actual future draw or hidden opponent rack must never be given to the decision procedure.

On fresh development views, freeze the same legal root pool for production and alternative ranking. Compare production, static equity, shallow search, and the permitted stronger evaluator on independent continuation outcomes. Evaluate disagreements and all eligible views. Report paired selected-action regret or terminal match points, action changes, calibration and complete CPU decision time. Keep the comparator external and local where permitted, with no copied source or bundled incompatible weights. If the external model cannot be used under project rules, use black-box opponent recommendations and original local evaluation instead. Advance to a compact original evaluation implementation only if the teacher supplies useful independent signal.

**Decision:** A valid encoder and latency alone justify no integration. A repeatable improvement in actual decisions is the advancement signal. M1276's 8-thread timing is a separate hardware configuration, not proof of four-thread performance.

### 2. Correct shallow simulation with a smaller number of deeper simulations

**Observation:** Independent extra depth-one samples bought no game strength in M1258, and four depth-two samples per root bought no development advantage in M1275. Native `legacy_trial_value` uses immediate play score, opponent maximum reply score and leave. Deeper trials add a different continuation.

**Hypothesis:** A cheap rollout can reduce the sampling cost of estimating the deeper value, while a paired deep-minus-cheap correction preserves action-specific information lost at depth one.

**Experiment:** On separate calibration positions, sample fixed public hidden worlds and calculate cheap and expensive values for identical legal roots on those worlds. For each contender pair estimate covariance of their action gaps, variance of the correction, and total cost of both paths. Check the ranking target and units. Use one valid two-fidelity estimator, such as a deeply evaluated sample mean plus beta times the difference between a larger cheap mean and its mean on the corresponding deep sample. Fit or freeze beta using only separate calibration data. Alternatively use a fixed beta=1 as an initial baseline. Match the marginal world distribution and preserve any shared draw order correctly.

Compare this with depth-two-only and depth-one-only estimates under the same end-to-end compute budget. Evaluate selection regret on independent reference worlds. Include pure deep and pure cheap ablations and a paired cost/variance breakdown. Test a diagnostic use of existing native APIs before adding a production flag. If gap correlation or cost savings are poor, reject immediately. If successful, implement the estimator with explicit per-root completed-work accounting.

This differs from adding another common rack trial (M1259/M1248), rack-point control variates (EX-271), and staged one-bag refinement (M261). Verify that the exact proposed estimator has not already been screened.

**Research:** Peherstorfer, Willcox and Gunzburger, [Optimal Model Management for Multifidelity Monte Carlo Estimation](https://dspace.mit.edu/entities/publication/f104683d-44c4-40ec-bd06-47502c5c0bfd).

### 3. Learn when to trust simulation and when to trust a prior

**Observation:** M1273 found noisy root choices. A hard score guard improved repeatability and a reference proxy but did not improve competitive results.

**Hypothesis:** Noisy action-value gaps can be regularized toward a cheap, informative action-value prior with weights determined by independently estimated sampling uncertainty. A hard score override may discard genuine tactical signals.

**Experiment:** Use paired root gaps and an existing static or independently useful evaluator on separate calibration clusters. Fit a simple, frozen reliability model for the relative information supplied by the prior and simulation. Compare raw simulation, static-only, existing guard, and uncertainty-weighted estimates at identical root support and trial budget. A prior must be in compatible target units and calibrated separately from evaluation. Do not estimate cross-root variance from individual score variances alone. Evaluate decisions that were stable and unstable before the intervention.

Advance only if held-out action regret improves materially without harmful clock costs. Then test against a serious opponent. This is an action-gap estimator, rather than the hidden-rack posterior shrinkage M567/568 or another guard threshold. Check earlier root priors, root rankers, and EX-273 before selecting it. A distinct new mechanism or better independent evidence is necessary.

### 4. Determine whether the development proxy predicts actual wins

**Observation:** M1270/M1273 favored score protection in a local reference, whereas M1272 did not establish a game benefit. This suggests the reference may be a weak filter for some improvements.

**Experiment:** On a small set of valid historical comparisons with both frozen position evidence and independent game results, align the exact tested configurations. Record whether direction of local regret, spread and external match-point differences agrees, including uncertainty and selection effects. Stop the retrospective portion if too few genuinely comparable cases exist.

Then use a fresh public-position cohort where genuinely distinct evaluators disagree. Freeze the actions before terminal evaluation. Force each legal root on independent matched sampled worlds and use the same public-information continuation policies to terminal play. Report paired W/D points, spread, and per-position uncertainty. Include a strong alternative continuation policy where feasible and representative ordinary positions. Use staged development work and independent evaluation rather than a large speculative run. M1106 used four early positions and score-vs-equity alternatives; the new question is whether the current reference and new evaluator predict the same root advantages on disjoint disagreements.

**Decision:** Favor an inexpensive reference that demonstrably selects stronger moves under an independent policy. If the existing proxy is systematically misleading for a family, repair that family's experiment design instead of iterating coefficients against the same proxy. A terminal rollout is still a policy-dependent approximation, so external matches remain the strength court.

### 5. Train a small original continuation evaluator from game trajectories

**Observation:** M1071 found noisy pairwise labels from depth-two worlds. M1265's pairwise teacher screen failed its quality and CPU gates. M1243's absolute WDL model did not establish a gain.

**Hypothesis:** Learning continuation value directly from diverse legal self-play trajectories can provide information independent of the shallow reference, at consumer-CPU inference cost.

**Experiment:** Audit local, permitted trajectory data and prior temporal-difference/value-learning routes. If a useful corpus exists, fit a compact original afterstate value model using bootstrapped continuation targets anchored by terminal W/D outcomes. Define afterstate and the acting perspective precisely. Score, side to move, public unseen tiles, leave and simple board geometry are candidates for compact inputs. No hidden information may enter production features. Split by original game/seed cluster before constructing targets, keep a fresh test set, use diverse legal continuation policies, and check terminal sign/draw treatment with toy games.

Evaluate the student against a static baseline in independent candidate-choice tests, separately from position prediction metrics. Test a native small linear or MLP inference implementation and the full feature cost only if the offline signal is credible. This differs from regressing shallow pairwise teachers or repeating the same spatial WDL classification experiment. A stronger teacher or a better target must explain why it could succeed.

**Research:** Tesauro, [Programming backgammon using self-teaching neural nets](https://doi.org/10.1016/S0004-3702(01)00110-2), and Baxter, Tridgell and Weaver, [TDLeaf(lambda): Combining Temporal Difference Learning with Game-Tree Search](https://arxiv.org/abs/cs/9901001). Transfer only the method where the information-set and chance semantics are valid for Scrabble.

### 6. Remove orientation artifacts from the new evaluator

**Observation:** A legal board transpose can describe the same public position under a symmetry of the board and word directions, with corresponding transposed actions. An evaluator that produces different decisions on equivalent views wastes representational capacity.

**Experiment:** First verify the premium layout and legal move/scoring/rack equivalence under transpose, including blanks and edge cases. Do not treat arbitrary flips or rotations as valid transformations of written words. On independently chosen states, test the original-model encoder and predictions on transposed views with correctly mapped actions. Quantify within-position differences and score-ranking flips. If meaningful and feasible, test a transpose-invariant feature representation, symmetric data augmentation grouped by original game, or two-view averaging, against the same model and independent outcome/value targets. Compare whole-decision CPU cost.

**Decision:** Pursue only if a real invariance defect affects action ranking. This is a value-model consistency test on occupied boards, distinct from empty-board root deduplication (M1020).

### 7. Make a faster evaluator by reusing features across candidate afterstates

**Observation:** M1265 exceeded its feature-plus-inference latency gate. M1276 timed only the model with synthetic inputs. Full feature construction may dominate small-model or repeated leaf evaluations.

**Experiment:** Profile real feature construction, packing, inference and legal transition work separately. Identify features invariant across roots (public score/phase fields where applicable, board regions, rack counts) and those changed by the candidate. Implement an original incremental or batched builder that recomputes all changed features, including cross-word effects. Verify element-by-element parity against the full recomputation on real positions and legal plays, including passes, exchanges, blanks and terminal transitions if supported. Compare end-to-end latency and memory on the actual inference path. Model batching needs real distinct rows and correct output identity.

**Decision:** Retain a speed improvement only when applicable correctness and measurement gates are satisfied. Spend saved time on demonstrably useful evaluator calls and compare equal-clock decisions. Do not redesign move generation based only on feature timings.

### 8. Concentrate additional computation on proven decision-sensitive positions

**Observation:** M1258 showed spending more time uniformly did not raise match points. Previous static-gap time banks and selective common-rack schemes also lacked reliable support.

**Experiment:** After establishing a stronger independent evaluator or a viable multi-fidelity estimate, test whether disagreement between two genuinely different value estimates predicts when more computation changes decisions usefully. Calibrate with fresh baseline repeats and independent continuation values. Estimate net value of one extra calculation, including the cost of identifying it. Compare a frozen disagreement trigger against (a) no extra work and (b) budget-matched uniform extra work. The selective treatment should spend the same total time as the uniform-budget comparator, within registered tolerance. Track false triggers, missed opportunities, changed choices and overall held-out payoff. Never inspect real hidden information or use eventual game outcomes as a trigger.

**Decision:** Use this only after a credible value signal exists. It differs from static-gap clock banking (M1104/M789), same-evaluator move-stability stopping, and allocating one additional common sample to leading roots. Do not retune those closed mechanisms.

## Operating decisions

- Initial priority is the active M1276 follow-up, then the inexpensive gap-covariance and cost test in idea 2. Choose among the others according to current evidence.
- Finish a small feasibility or implementation cycle before starting another. For a novel source mechanism, freeze a minimal development comparison and use focused correctness checks.
- Use the corrected clock telemetry and audited runners. Preflight exact model, rules, charged clock, actual root/work counts, failure and exit propagation on independent smoke data. Register realistic prospective pilot and formal stopping rules; abrupt or incorrectly audited runs remain ineligible for strength inference.
- Register a fresh serious-opponent comparison as soon as a plausible material game improvement is supported. Preserve existing champion adoption, independent confirmation and route-specific correctness rules. Winning match points is the main outcome. Record actual total thinking time and hardware.
- Do not reuse exposed clusters as fresh confirmation. No copied competitor source, restricted lexicon transfer, paid services, unauthorized weights integration or NASPA contact. Preserve unrelated changes and scope commits explicitly.
- Reuse scripts and automate statistical summaries. Avoid repeated model polling, giant tool responses and paperwork-only cycles. Return decisive evidence, action and a short artifact reference.
