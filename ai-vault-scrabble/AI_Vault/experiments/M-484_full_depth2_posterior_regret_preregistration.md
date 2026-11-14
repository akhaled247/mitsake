# M484 preregistration: full-depth-2 posterior decision regret

## Question and hypothesis

M482's one-reply proxy produced almost no reference action changes and failed its leverage-prediction gates. M483 showed that the native fixed-world depth-2 evaluator can provide an independent reference at practical cost. H484: when decisions are selected from 32 rack worlds, posterior-weighted selection has lower *independent full-depth-2 posterior-reference regret* than uniform-rack selection on fresh NWL23 Macondo public states. This is a model-conditional decision-value diagnostic, not a playing-strength claim.

## Seeds and public-state collection

- Five fresh games, seeds `20268183-20268187`, against pinned Macondo v0.13.8 `macondo-simming`, using the verified seeded helper at 16 simulation threads.
- Mitsake uniform control settings: Rust depth 2, 12 `equity_score_union` candidates, 48 search trials, 6,000ms decision/rollout caps, 250ms reserve, warm native call, exact threshold 6, max-score reply, legacy utility/transition.
- Capture public transitions and the acting Mitsake rack for tile accounting. No opponent hidden rack may be serialized to analysis or passed to the evaluator.
- Run M310 public audit before evaluation. Use its earliest position per bag bin. Exclude states without a prior observed opponent move from posterior evaluation. Require at least 12 eligible states in at least four game groups and exact M310 candidate identity/order parity; otherwise classify infeasible and stop.
- Collection cap 3,600 seconds; no retries, replacements, or seed substitutions.

## Frozen decision-value procedure

For each eligible public state:

1. Reconstruct the 64-particle, tau-3 normalized-softmax rack posterior using only the public previous opponent play and current public view; use the deadline-aware native inference call with 500ms cap. Incomplete posterior falls back to uniform and is reported; no partial particle weights are used.
2. Rebuild the exact M310 top-12 candidate slate and verify stable candidate IDs/order.
3. Generate independent, domain-separated rack lists for each belief arm and stage. Pilot uses 32 posterior-weighted worlds and 32 public-uniform worlds. Reference uses independent 128 posterior-weighted and 128 public-uniform worlds. Each rack list is shared across all 12 root candidates.
4. Evaluate each root candidate on every rack using `native_diagnostic_depth2_trial_value`, `transition="legacy"`, which matches the production depth-2 transition. For a given state and world index, use a common refill RNG stream across all roots and both arms. Pilot and reference world streams are independent.
5. Select the pilot posterior action and pilot uniform action by maximum mean depth-2 legacy utility, with the frozen candidate order breaking exact ties. Evaluate both selected actions on the independent posterior-reference worlds.

Primary per-state outcome is `Q_ref_posterior(a_posterior_pilot) - Q_ref_posterior(a_uniform_pilot)`. Positive values mean the posterior-selected action performs better under the posterior-conditioned full-depth-2 reference. Average states within each game first; the five game means are the independent clusters. Also report posterior/uniform pilot and reference action changes, each arm's regret against its own reference best, candidate coverage, posterior completion/ESS, runtime, and paired world-level uncertainty. Use a fixed-seed 10,000-resample game-cluster bootstrap for a descriptive 95% interval; do not treat the 5-game interval as promotion evidence.

## Screen gate and falsifiers

A development screen signal requires all data/correctness gates, a positive mean primary outcome of at least 0.5 points per eligible state, a positive mean in at least four of five games, and a game-cluster bootstrap 95% interval lower endpoint above zero. Otherwise record no signal/inconclusive or infeasible according to the relevant gate; do not increase rack counts, alter metrics, or retune on these states. A signal authorizes only a separately preregistered fresh 20-game exploration confirmation with an independent reference and compute cap. It does not authorize a production default or strength claim.

Analysis cap: 3,600 seconds. Stop at cap and preserve partial rows without computing a complete primary statistic. No defaults, champion, or EX-182 changes.

## Provenance and reproduction

Seed registration is recorded in `docs/plan/benchmark-seeds.md` before this preregistration. Pin the M482-derived collector, M310 audit, M484 analysis, Rust extension, lexicon, Macondo installation, and helper hashes in the implementation freeze before collection. M483's single development state may be used only for feasibility/runtime calibration, never as an M484 observation.
