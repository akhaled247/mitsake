# M-346 preregistration: GADDAG shadow-bound feasibility

## Motivation and hypothesis

M-341 found own best-response generation consumes 93.93% of the post-reply interval. M-342 found no exact repeated response states. M-343–345 established that geometric anchor intervals remain nonselective even when rack scores and legal word boundaries are modeled.

Macondo v0.13.9's `movegen/shadow.go` computes an optimistic score bound per anchor using rack-possible letters, cross restrictions, effective letter multipliers, playthrough tiles, word multipliers, and perpendicular scores, then processes anchors best-first. The transferable mechanism is the stateful score-bound calculation; the implementation must be independently written for Mitsake's board, mask, rack, and GADDAG representations. Source reviewed at [v0.13.9 shadow.go](https://github.com/domino14/macondo/blob/v0.13.9/movegen/shadow.go), with original algorithm provenance pointing to [wolges details](https://github.com/andy-k/wolges/blob/main/details.txt). Macondo v0.13.9 is GPL-3.0 licensed; no source code is copied or adapted into this candidate.

H346a: a clean shadow-bound best-play generator can match the exhaustive generator's complete best-move identity on all registered states and reduce median traversal work by at least 20%, with >=10% median wall-time speedup after including bound construction.

## Candidate

**Phase A, registered refinement (2026-11-07):** Before native traversal work, audit whether cross-mask constraints and an exact rack-tile-to-square assignment make the per-anchor interval bound selective. On every interval, each new square must receive a distinct physical rack tile compatible with its packed cross mask (a blank can match any allowed letter but scores zero). Maximize the effective tile coefficients by bipartite assignment; retain the existing optimistic relaxations around word validity and interval geometry. Exhaustive legal moves remain the oracle. This is a substantial missing constraint in M-343–M-345, and it is inexpensive to falsify before writing a native search path.

Phase A gate: zero score-bound violations and >=20% of anchors strictly below the exhaustive best move score on >=12/20 states. If it fails, stop the current per-anchor interval-bound implementation path and revisit the shadow traversal formulation from first principles. If it passes, proceed to Phase B.

**Phase B:** Build a diagnostic-only native shadow pass that computes a conservative attainable-score upper bound per anchor/orientation using actual rack face values and tile availability, legal cross masks, occupied playthrough tiles, premium effects, perpendicular word contributions, and bingo bonus. Store bounds in a max-heap. Run the existing exhaustive per-anchor GADDAG path in descending bound order; stop only when the next upper bound is strictly below the incumbent score. Retain exhaustive fallback for unsupported states or uncertain bound cases. Do not alter `generate_plays_best` defaults during feasibility.

## Evaluation and gates

For Phase A, run the cross-mask/rack-assignment audit on the same 20 M-335 positions and report bound violations, selectivity, and runtime. If it passes, validate native bounds on focused synthetic boards covering blanks, cross-set restrictions, occupied playthrough letters, premium combinations, multiple anchors, and score ties; then run exact best-move parity and timing on the 20 M-335 NWL23 positions. Record shadow construction time, anchor bounds, anchors visited, GADDAG nodes visited, fallback count, exact action identity, and peak memory.

Correctness requires exact move identity on every case and zero cases where an unvisited anchor's true best score exceeds its bound. Compute support requires >=20% median node reduction and >=10% median total wall-time reduction; otherwise preserve the diagnostic implementation as a negative result and do not expand to strength panels. Bound ties cannot be pruned. A timeout, unsupported state, or uncertain arithmetic takes exhaustive fallback.

This is a deterministic local mechanism study, not a strength experiment. No competitive seeds, promotion, champion change, or production-default change. Any performance candidate needs a new preregistration and independent held-out validation.

## Preregistered implementation correction (2026-11-07)

The first Phase A run found five violations. Counterexample inspection isolated a scoring-formula omission: the cross-word coefficient for a new tile on a letter-premium square omitted that square's letter multiplier. The main-word coefficient and adjacent existing-tile constant were correct. Preserve the initial JSON and implementation as the failed v0 result. Correct the cross coefficient to `letter_multiplier * cross_word_multiplier`, rerun the same development states as a diagnostic refinement, then evaluate the corrected bound on a separate held-out local state set before any native pruning implementation. This correction is not a threshold or test-distribution change; it repairs a demonstrated implementation error.

The held-out local state set is frozen as the 20 distinct games in `experiments/traces/M-334_local_softmax_states_333020.jsonl`; development remains the M-335 trace. The corrected bound must have zero violations and meet the >=20% selectivity threshold on >=12/20 held-out states before Phase B.

Before Phase B, validate bounds separately for each `(anchor, main-word orientation)` task. The earlier Phase A screen compared each move to the maximum of both orientations, which is sufficient for anchor-level screening but weaker than the task-level pruning used by the native heap. For every move, compare its score against the bound for every covered anchor in the move's actual orientation. Require zero task-level violations on both development and held-out sets; retain the same selectivity gate.

## Preregistered structural mutation after native v1 (2026-11-07)

Native v1 processed each anchor/orientation by rerunning `scan_line` with a one-anchor filter. It preserved exact best-move identity on all 20 M-335 states, but median traversal nodes increased 50.4% and median wall time increased 179.6%; bound construction alone had 4.01ms median versus 1.91ms median exhaustive total. This fails both compute gates and is retained as a negative result.

Before considering a different bound formula, test lane-grouped best-first processing. Build one task per `(orientation, fixed row/column)`, with all anchors and anchor indexes on that lane; set its conservative upper bound to the maximum orientation-specific bound among those anchors. Call existing `scan_line` once for each lane, in descending bound order, and stop only when the remaining lane bound is strictly below the incumbent. This avoids rescanning prefixes once per anchor. It is safe if each legal play recorded in a lane covers an anchor in that lane and every such move score is bounded by that anchor's bound; the task-level audit above is the prerequisite.

Keep all Phase B parity, pruning, node, wall-time, fallback, and holdout gates unchanged. If lane grouping still fails, retain the upper-bound audit result and stop this move-generation route rather than repeatedly changing timing thresholds.

## Preregistered bound-cost ablation after lane v2 (2026-11-07)

Lane-grouped v2 preserved exact action parity on 20/20 states and reduced median traversal nodes by 24.2%, passing the node gate. It failed the wall gate: median shadow time 5.27ms versus 1.88ms baseline; bound construction alone was 3.83ms median. Test one predeclared relaxation before rejecting the route: for each interval square, independently take the highest-valued rack tile compatible with its cross mask, allowing the same physical tile to serve multiple squares in the bound. This is a safe optimistic upper bound, cheaper than exact assignment, but may be less selective.

First audit zero violations and selectivity on both frozen development and held-out state sets. If valid and selective, benchmark this relaxed bound with lane grouping against the unchanged original gates (exact action parity, >=20% median node reduction, >=10% median total wall-time reduction). If it is too loose or still too slow, stop this shadow-bound path and preserve all variants.

## Preregistered adaptive bound-construction optimization (2026-11-07)

The independent per-square bound is nonselective as a pruning bound, but it is still a safe upper bound on the exact rack-assignment bound for the same interval. Use it as a cheap screen: calculate it for all lane intervals, sort intervals descending by this value, and compute exact rack assignment only when the cheap bound exceeds the current exact best for at least one anchor covered by that interval. Update per-anchor exact maxima and continue. This cannot change any final anchor bound because intervals skipped by the screen cannot improve it; verify exact anchor-bound arrays against the original exhaustive Phase A implementation over development and held-out states before timing.

Record intervals screened, exact assignments performed, and prepass time. Then benchmark against the unchanged native gates. If the screen does not materially reduce exact assignments or misses the wall gate, stop and retain the verified negative evidence.

## Final disposition (2026-11-07)

Adaptive screening preserved exact orientation-bound arrays and exact best-action identity on all 20 M-335 development states and all 20 M-334 held-out states. Median traversal-node reduction was 24.25% and 33.13%, respectively, passing the node gate. Median total wall reduction was -7.22% on development and +0.17% on held-out, failing the required +10% on both. Bound construction fell to 0.57/0.56ms median, but did not make the method faster overall. Per the unchanged preregistered stop rule, reject this shadow-bound route for this architecture/workload and do not run a strength panel. Full memo: `M-346_gaddag_shadow_bound_results.md`.
