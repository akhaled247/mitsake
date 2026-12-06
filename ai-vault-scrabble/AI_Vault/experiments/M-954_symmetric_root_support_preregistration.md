# M954 preregistration: diagonal-symmetry quotient for root support

## Status and question

Fresh development-screen protocol, registered after M953 stopped after one paired cluster because the pair-level checker incorrectly treated 96 opening visits as a whole-game total, and before any M954 source freeze or game. M953 seed block 20298151–20298190 is retired and excluded; its integrity-only cause is recorded in `M-953/integrity_stop_diagnosis.md`. M954 carries forward the same single treatment, with only the erroneous whole-game visit assertion corrected and the shared-opening work explicitly checked. Does collapsing exact main-diagonal-equivalent root placements on a transpose-symmetric board improve NWL23 match spread with the same per-root trial and cap policy, without increasing total Mitsake thinking time, versus the frozen M951 independent-world policy?

M951's post-hoc opening diagnosis found 5–6 transpose-equivalent actions among the first 12 ranked roots in each of 20 empty-board positions. That cohort is descriptive only and is excluded from all M954 outcomes and tuning. The method is mathematically exact on a state invariant under transposition: the NWL23 lexicon is unchanged, the board and rack state map bijectively, and pinned Macondo's premium map satisfies `premium(row,col) == premium(col,row)`. Existing M846 tests check transformed legal-action parity. M954 tests whether using the freed root slots for the next distinct ranked actions has practical decision value.

## Treatment definition and correctness safeguards

Control is the frozen M951 policy. Treatment is a default-off option applied after root ranking and before the existing root-count cap: if every board-cell byte equals its transposed cell, retain the first action in each orbit under placement-coordinate transpose, then continue down the existing ranked list until the normal 12-root cap is filled or legal roots are exhausted. Placement tile IDs and blank flags must be preserved. Do not quotient actions on boards that are not exactly transpose-symmetric. Do not alter candidate order within an orbit, evaluator, trial allocation, random sampling, cap, clock policy, or any default.

Before native match execution, require all of the following:

1. Unit tests prove premium symmetry for all 225 cells; a non-symmetric board is unchanged; a symmetric empty board maps each deduplicated root to one legal representative; transformed placements retain identical score, leave, word sequence, and blank assignment.
2. For every eligible transformed action, applying the original action and its transpose then transposing the resulting state gives byte-identical boards and equal rack/scores/turn/end-state. A corpus of legal NWL23 roots must show exact transformation parity.
3. On the shared empty-board opening, each arm must search exactly 12 roots for eight visits/root (96 opening visits); treatment contains no duplicate transpose-orbits and control/treatment root work is matched. On non-symmetric states, treatment root lists must be byte-identical for equal public states. On later boards the union ranker may return 12–24 roots; verify eight visits/root and reconcile total visits with panel counters without imposing a fixed game-total visit count.
4. Fixed-world depth-two values for an action and its transposed image must be exactly equal under the same sampled opponent rack and draw order. Search tests must preserve legal fallback and deadline behavior.
5. Release binary and source freeze must pass clean preflight; arm parity must hold except for the registered initial root list and any downstream states caused by the selected move. Any correctness, integrity, resource, or deadline fault stops the panel and retires the entire seed block without outcome analysis.

## Frozen game screen

- Fresh official seeds: **20298191–20298230**, 40 paired one-game seed clusters; no retries or replacements.
- Control and treatment both use NWL23, WESPA rules, pinned Macondo v0.13.9 `SIMMING_BOT`, identical hardware, helper, KLV assets, one Mitsake native worker, the same `equity_score_union` policy, eight serial depth-two trials per returned root, independent rack samples, and a 6,000 ms depth-two cap. The union ranker can return 12–24 roots on later boards; root count and total work are reconciled per decision and per game, not assumed to be 12 roots over the whole game. Alternate arm order by seed.
- The native build is identical between arms except the registered treatment option; Python/config, lexicon, rules, opponent, timing, and all other search arguments are frozen.
- Initial public state, acting rack, game seed, rules, lexicon and opponent setup must match in each pair. Record per-decision root support, requested/completed visits, fallback/cap status, selected action, decision wall/CPU time, total Mitsake thinking wall/CPU per game, helper wall/CPU, and source/binary hashes.
- Integrity-only logging until all 40 clusters pass. Use a 21,600-second per-arm cap and a 43,200-second total wall cap; stop on the first integrity or runtime failure, retire uninvoked seeds, and do not analyze any spread/winner before closure.

## Outcomes and one-shot screen gate

Primary strength: paired treatment-minus-control game spread, paired by seed, two-sided 95% Student-t interval. Report both absolute spread means/95% intervals and W/D/L. Primary efficiency: geometric mean total Mitsake thinking-wall ratio, two-sided 95% log-t interval and one-sided 95% upper bound. Report decision-time distribution, CPU, root work and cap/fallbacks.

Screen advances only if all conditions hold: (1) 40/40 integrity pass; (2) paired spread point estimate ≥0 and two-sided 95% lower bound >−25 points/game; (3) treatment absolute mean spread >−30 points/game and score rate ≥0.30; (4) one-sided 95% upper total-thinking ratio ≤1.05; (5) no treatment-only correctness fault, depth-two fallback, or cap-hit increase. Passing permits only a separate fresh, seat-swapped confirmation. It is not promotion evidence. A failed or inconclusive screen retires the candidate; do not tune on these seeds.

No interim peeking, stopping for strategic outcomes, pooling with M951, seed replacement, repeated analysis, or champion/default changes. Preserve the M951 and existing champion binaries as frozen controls.
