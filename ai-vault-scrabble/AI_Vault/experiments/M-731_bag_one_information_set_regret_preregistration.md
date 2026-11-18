# M731 preregistration: exact observation-consistent value of current endgame decisions

**Status:** preregistered before implementation, fixture collection, or target collection.  
**Primary family:** Search structure and endgame solving (streak 1 after M730 Evaluation).  
**Secondary family:** Hidden-information modeling and exact decision-value measurement.  
**Scope:** offline diagnostic on reachable NWL23 bag-one states. No engine integration, Macondo strength claim, default/champion change, or EX-182 promotion.

## Hypothesis

The current champion's depth-1 decision has actionable regret in some bag-one states because its local sampled reply estimate does not optimize the next root decision under a shared public-information policy. A finite exact two-root-decision value model that enumerates physical hidden-rack worlds and chooses one common root action at each public information set will identify those errors. On heldout roots, the current champion's mean exact regret will exceed static-equity regret by at least 0.5 points/root; the exact best action itself is a diagnostic oracle and is not a deployable policy claim.

M675 found a positive clairvoyant-versus-observation-consistent value gap on four of five heldout bag-1-to-3 roots, but did not measure current champion regret. M718's abstract shared-information matrix oracle passed while its broad Scrabble adapter timed out at 6 seconds. M699's exact belief DAG stopped because its uncached control exceeded 60 seconds on development root 3, before measuring the DAG treatment. M731 changes the estimand to regret of the actual current champion move and restricts the hidden support to bag-one states, where the public unseen pool contains the opponent's rack plus one tile. It does not reuse prior states or outcomes.

## Formal decision model

- State: a reachable local NWL23 public view with bag count exactly 1, both players' racks at their rules-defined sizes at the decision, and 1-80 legal placements. Pass is included as an action. Store only the acting player's rack, board, scores, public history, bag count, unseen multiset, and seed/turn provenance; do not store the opponent's actual rack or bag order.
- Hidden support: enumerate every physical-index partition of the public unseen multiset into the opponent rack and one bag tile. Assign exact uniform physical-subset probabilities. Distinct physical tiles with identical tokens retain their multiplicity. The number of worlds is at most 8 for a seven-tile opponent rack plus one bag tile.
- Opponent policy: frozen deterministic `GreedyAgent` on the opponent's full rack. Its rack is available to that opponent in the simulated world, as in actual play.
- Utility: terminal score spread from the root player's perspective using the existing game rules. Search two root decisions: the action under evaluation, one Greedy opponent response, then an observation-consistent root action in each resulting public information set. Enumerate refill chance exactly; stop on terminal states.
- Treatment reference: for each legal root action, compute its expected utility with the second root action selected once per identical public observation group, never separately by hidden world. Pick the maximum-value root action over all legal actions.
- Baselines: (a) the validated current champion configuration explicitly set as `SearchAgent(seed=source_seed, candidates=6, trials=4, exact_endgame=True, exact_endgame_tile_threshold=6, opponent_rack_model="uniform", reply_eval="max_score", rollout_utility="legacy", rollout_depth=1, reject_score_sacrifice_override=True)`, run once; (b) `HeuristicAgent` static-equity action. Record the chosen action and its exact treatment-reference value. The opponent remains fixed Greedy for the finite-horizon diagnostic. Because the checkout is dirty, freeze and report the exact source hash and verify these options against the registered champion behavior before any fixture call; abort if they differ.
- Independent oracle: a separately written physical-index exhaustive enumerator will score the champion action, equity action, and best root action by explicitly advancing one fixed root action, expanding exact opponent response/refill, partitioning by public observation, and optimizing the final root action. It must not call the primary belief-DAG solver. It may share `Game.apply`, the existing legal move generator, and the frozen GreedyAgent; therefore it verifies the search/probability decomposition, not the rules engine.

## Cohort, split, and prospective selection

- Seed-free fixture: local Greedy-vs-Random games from source seeds **7310001-7310020**. Search every ply from turn 8 to terminal. Eligibility is bag=1, current rack size 7, opponent rack size 7, and 1-80 legal placements. Keep at most the first eligible root per source game, in source-seed order. The gate requires at least 3 roots, all 3 exact treatments to finish, and the independent oracle to match every action value on the first seed-ordered fixture root. Fixture results are feasibility only.
- Development games: **73101001-73101200**. Heldout games: **73102001-73102200**. These are local diagnostic seeds, not Macondo benchmark seeds. They remain unreserved until the source freeze and fixture gate pass. Capture the first eligible root per game using the same rule. Require at least 8 distinct eligible games in each split; if either quota fails, retire the entire split and stop without changing eligibility or frame.
- Before any exact values are computed, freeze all eligible roots and select 8 roots per split by ascending `legal_placement_count`, then ascending source seed and turn. Do not filter or rank by any evaluated move, SearchAgent output, hidden rack label, or exact value. Development and heldout selection are independent.
- Independently oracle-check the first two seed-ordered development roots and first two seed-ordered heldout roots, selected before any values are opened. Exact score equality is required for all root actions on those roots.

## Resource and implementation gates

- Per-root hard cap: 250,000 state expansions, 60 seconds wall, and 2 GiB process RSS. The process supervisor must enforce the wall/RSS limit; no live replace-on-write manifest reads. Persist append-only result rows after each root.
- Fixture cap: 240 seconds total. It passes only if three roots are available, all complete under per-root caps, independent parity passes on the preregistered fixture oracle case, and every value/action is finite, legal, and tile-conserving.
- Target exact evaluation cap: 3,600 seconds per split. Any root cap failure retires the split; do not drop the slow root and continue. No retries/replacements on the same seeds.
- Tier 1 synthetic games have exact rational payoffs and exhaustive expected values. Test action sharing, physical multiplicity, observation partitioning, terminal utility, deterministic ties, and parity between the primary grouped-belief solver and independent physical-index oracle before fixture collection.

## Outcomes and decision rules

Primary metric is paired per-root exact regret difference: current champion regret minus static-equity regret, where each regret is the exact treatment-reference best value minus the exact value of that agent's selected action. Average roots equally. Report each split separately. On heldout, compute a paired bootstrap over source games (10,000 replicates, NumPy PCG64 seed 73109999, disjoint from all source seed frames) and a two-sided 95% interval.

Evidence for actionable champion headroom requires all: integrity/oracle parity pass; at least 8 heldout source games; champion-minus-equity regret >= +0.50 points/root; and the paired 95% CI lower endpoint >0. Evidence against this specific headroom hypothesis requires the CI upper endpoint <=0. Otherwise classify as inconclusive. The absolute champion/equity regret, action agreement, hidden-world support, solver expansions, and runtime are secondary diagnostics. The finite Greedy-opponent two-decision result is not general playing-strength evidence. Any engine change requires a later independent matched-budget Macondo panel under the official promotion court.

## Contamination and provenance

Do not use M675/M718/M699 positions, exact values, failed runtime outputs, or heldout results. Prior artifacts may inform implementation design only. Do not inspect the two M730 fixture roots or run their scorer. No external game data or hidden rack labels are inputs. No changes to champion defaults, EX-182, seed policy, or official ladder criteria. Save source hashes, dependencies, lexicon identity, root and result hashes, full exact action values, oracle outputs, resource telemetry, and reproduction commands.

## External mechanism and source provenance

M675's exact observation-consistent search motivates the finite policy constraint; M718 confirms an abstract shared-information value can differ from perfect-information evaluation; M699's exact DAG suggests a grouped-belief implementation. These are internal findings with limited settings, not evidence for M731. The transferable idea from imperfect-information search is to choose one action per information set. M731 implements no imported external code; see M729 and M730 external audits for primary-source references and license/provenance notes.
