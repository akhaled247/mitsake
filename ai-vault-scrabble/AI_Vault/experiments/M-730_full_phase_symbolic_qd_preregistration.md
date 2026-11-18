# M730 preregistration: full-phase symbolic action-value quality-diversity

**Status:** preregistered before implementation, collection, or label generation.  
**Primary family:** Evaluation, utility, and learned value/policy models (streak 1 after M729 Opponent action/reply streak 2).  
**Secondary family:** Evolutionary program search.  
**Scope:** offline fixed-support decision-value diagnostic. No engine integration, Macondo strength claim, default/champion change, or EX-182 promotion.

## Hypothesis and competing explanations

On ordinary legal NWL23 roots, a safe symbolic action ranker evolved with a MAP-Elites archive will reduce held-out regret against frozen native depth-2 common-world action values relative to static equity. It may also outperform equal-budget scalar genetic programming by retaining programs that specialize to different bag phases. M669 found a QD ranker useful in bag-empty exact endgames, but scalar GP was marginally better (1.874 vs 1.943 regret); M714 and M716 did not establish normal-play value-model gains. M730 tests transfer to non-endgame roots and whether phase-diverse stepping stones help.

Competing explanations: (1) symbolic interactions generalize across ordinary play phases; (2) QD's descriptors preserve useful phase specialists unavailable to scalar GP; (3) the improvement in M669 was restricted to small endgames and neither program search method beats equity here; (4) the fixed 12-action support or noisy depth-2 target obscures any gain; (5) development overfit erases apparent gains.

## Frozen cohort and labels

- Generate local NWL23 Greedy-vs-Random games, alternating seats, with development source seeds **73001001-73001100** and held-out source seeds **73001101-73001200**. These are proposed local diagnostic frames, not Macondo benchmark seeds; verify against the seed ledger before use. No source frame is reserved or consumed by this preregistration.
- Capture at most the first eligible root per source game: turns 8-40 inclusive, full seven-tile current rack, bag count 1-80, opponent rack nonempty, and 12-40 legal placements. Record public state and current rack needed for analysis; never capture the true opponent rack. Preserve every completed source game and eligibility decision. Require at least 30 eligible, distinct game groups in each split; otherwise stop as cohort infeasibility without changing frame/eligibility.
- Freeze development/held-out split by source seed before values are generated. Fixed action support is the 12 highest static-equity legal placements, with stable existing engine tie ordering. Pass/exchange positions are outside scope; eligibility requires 12-40 placements.
- For each root, draw 128 opponent racks without replacement from the public unseen physical-tile multiset using a frozen PCG64 root seed. Use the same 128 worlds and same trial seeds for every action. Compute each action's mean with `native_diagnostic_depth2_trial_value(... transition="legal_state", reply_model="max_score")`. The reference is the best mean among these same 12 actions. This is a common-world depth-2 diagnostic proxy, not an exact oracle, full-legal reference, or playing-strength result.
- On the first ten seed-ordered development roots, before any candidate evolution, cross-check the native values against an independently implemented Python one-world transition/reply evaluator. The comparison is exact on legal action identity, tile inventory, transition score, and within 1e-9 on value. If a valid independent oracle cannot be built or parity fails, stop before target label generation.
- Cohort collection cap: 900 seconds per split. Value-generation cap: 1,800 seconds per split and 120 seconds per root. A cap, integrity, or quota failure retires that frame; no replacement seeds.

## Candidate representation and evolution

- Safe immutable expression trees; no `eval`, generated code, network access, or model inference. Terminals: `equity`, `move_score`, `leave_value`, `leave_tile_points`, `leave_count`, `vowel_consonant_imbalance`, `bag_count`, `board_tile_count`, `score_difference_after_move`, `legal_count`, `opened_triple_word_count`, `exposed_premium_count`, `placements_count`, and constant 1.0. Every feature is finite and normalized by frozen fixed divisors recorded in the source.
- Operators: add, subtract, multiply, protected divide (return numerator if denominator magnitude <1e-9), min, max, abs, neg. Clamp finite intermediate magnitude to 1e6; non-finite output maps to 0. Max 31 nodes and depth 6. Stable tie-breaking by original equity support index.
- Treatment is MAP-Elites with a 3x3 archive descriptor: mean regret improvement versus equity in high-bag roots (bag >=20), binned as harm / neutral / improve at fixed 0.25-point boundaries, crossed with the same descriptor in low-bag roots (bag <20). Each cell retains the lowest overall equally weighted development regret, with fewer nodes then canonical program hash as tie-break. Parent selection is uniform over occupied cells.
- Control is scalar GP with the same initial 64 programs, grammar, mutation/crossover/structural-mutation probabilities (0.70/0.20/0.10), development rows, and 2,048 unique-program evaluation budget; it retains its single lowest-regret program. Fixed master/arm PRNG seeds and initialization are frozen before labels are opened. Treatment selection for heldout is the lowest overall development-regret archive elite, with the same tie-break; all 9 cells and lineages are retained.
- Static equity is the baseline. No tuning of grammar, descriptors, bins, seed, roots, labels, or evolution budget after heldout access.

## Metrics and decision rules

Primary outcome: per-game mean simple regret (best frozen-reference mean minus the chosen action's mean), averaged equally across eligible held-out source games. Compare QD and scalar GP separately against static equity, and QD versus scalar GP. Use a 10,000-replicate paired source-game bootstrap with frozen NumPy PCG64 seed 7300001.

QD advances to a separately preregistered competitive diagnostic only if all hold: (a) integrity and all ten independent oracle checks pass; (b) at least 30 held-out game groups; (c) QD minus equity regret <= -0.50 points/root with 95% CI upper endpoint <0; (d) QD is not worse than scalar GP by >0.25 points/root; and (e) at least 4/9 archive cells are occupied. This does not establish engine strength. Evidence against the transfer hypothesis requires the paired CI lower endpoint for QD-minus-equity regret >0. Otherwise result is inconclusive. QD superiority over scalar GP is a separate claim requiring its paired CI upper endpoint <0; otherwise do not claim a QD edge.

## Correctness, contamination, and resource safeguards

Freeze sources, dependencies, candidate grammar, analysis code, game seeds, split, support selector, label protocol, and artifact schema before collecting. Results must include full source/root/value/program hashes, lineages, per-root phase, legal support, calls, timing, and cell coverage. Keep development and heldout files separate. Freeze selected programs and their hashes from development before opening heldout. Never read hidden racks or private information for selection. No M669/M714/M716/M727 positions or labels, no M729 match outputs, no forbidden benchmark seeds, and no previously retired data are inputs. Do not inspect a live manifest during atomic replacement; collectors use append-only sidecars for progress and reconcile only after exit. A failed invocation retires its declared local frame.

## External mechanism transfer

MAP-Elites organizes candidate solutions by behavioral descriptors and keeps the best candidate per cell; it was introduced to illuminate solution spaces and preserve distinct high-performing behaviors. The original work's task domains do not imply a Scrabble gain. FunSearch searches programs with an evaluator and preserves diversity using island-based evolutionary search, but its original use also depends on pretrained model proposals. M730 transfers only deterministic program evolution, archive diversity, and objective-based evaluation; no paper code or model inference is used. Macondo's documented search uses truncated Monte Carlo lookahead, supporting the relevance of a fixed rollout-value target while not validating this offline proxy. Source notes with URLs and licensing/provenance are in `M-730_external_research_audit.md`.

## Frozen current authority

The validated champion remains `champion-guarded-legacy-depth1` with NWL23 and Rust default. Official competitive promotion remains governed by `CONSTRAINTS.md`, the champion registry, and the current Macondo ladder court. M730 has no authorization to alter production defaults, benchmark criteria, EX-182, or champion status.
