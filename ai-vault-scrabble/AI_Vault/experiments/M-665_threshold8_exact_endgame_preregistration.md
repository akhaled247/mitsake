# M665 preregistration: bounded exact solving at 7-8 combined rack tiles

**Date:** 2026-11-16, after M664 disposition and before state collection or M665 implementation.  
**Primary family:** Search structure and endgame solving (family streak 1).  
**Secondary family:** Compute allocation.  
**Status:** Preregistered diagnostic; prospectively amended for a common decision budget before implementation or data; no strength claim or production change.

## Hypothesis

The current exact endgame solver activates only for bag-empty positions with at most six combined rack tiles. Some positions with seven or eight combined rack tiles may be tractable under the existing bounded native exact solver and contain decisions where the M595 E4+S8 search leaves material exact regret. Changing only the exact eligibility threshold from six to eight, with a shared two-second deadline and legal fallback applied to both arms, will reduce held-out exact regret without exceeding the frozen diagnostic budget. [`M-665_budget_amendment.md`](M-665_budget_amendment.md) records that M595 itself has no total-decision deadline; M665 is not a direct M595 court replication.

This tests a specific architecture boundary. It does not retune M664 and does not imply that trajectory outcome prediction estimates counterfactual action values.

## Fresh state allocation

Reserve 1,000 NWL23 HASTY_BOT-vs-HASTY_BOT Macondo games: development seeds **20295028-20295427** (400 games) and held-out seeds **20295428-20296027** (600 games). Derive seed bytes as unpadded base64url `SHA256(UTF8("M665:game-seed:<decimal-id>"))`; pinned Macondo v0.13.8, deterministic, eight threads, one attempt, 3,600-second collection cap. Keep both cohorts separate by game. These are state-generation seeds, not competitive-strength seeds. No M618/M619 position, M664 game, or previous exact-endgame state may be reused.

Capture all decision roots where the bag is empty and the total physical tiles in both racks is seven or eight. The current actor rack, board, score, turn, scoreless count, and public unseen multiset define the root. With an empty bag, unseen tiles must equal the opponent rack. Do not use future rows or terminal summaries to construct root features. For primary analysis, retain one root per game. Seed parity assigns target rack-count stratum seven (even seed) or eight (odd seed); select the earliest eligible root in that stratum, falling back to the earliest root in the other stratum if needed. This sampling rule was frozen before values; all other captured roots are archived but excluded from primary metrics. Apply it identically to development and held-out games. Development roots may select implementation details only within the preregistered mechanism (threshold eight, shared deadline/fallback); held-out roots remain sealed until source and parameter hashes are frozen.

If fewer than 24 distinct game groups provide a valid root in either cohort, classify the study as state-support inconclusive and do not replace seeds or relax eligibility.

## Arms and reference values

- **Control:** M595 tested E4+S8 search settings (Rust depth 2, 8 base trials, 12 candidates, 1,200ms rollout cap, uniform rack model/allocation, max-score replies, legacy utility/transition, spread objective, score-sacrifice guard, `equity4_score8_budget96` candidate pool), with exact-endgame threshold six.
- **Treatment:** identical search settings; the only strategic change is exact-endgame threshold eight. Both arms also receive the common 2,000ms deadline, 50ms reserve and cooperative move-generation deadline in the preregistered budget amendment. This is a bounded diagnostic adaptation, not the official M595/EX-182 configuration. If bounded exact solving does not complete, return the existing legal fallback. Record timeout/fallback and preserve the original action.
- Use an independently implemented exact root-action oracle with per-state and aggregate node/time caps. For every available legal root action, compute its terminal score-difference value from the current root player's perspective; verify the selected exact-best action by an independent cross-check on a preregistered subset. Terminal rack settlement follows the current NWL23 ruleset and is tested explicitly.

## Metrics, gates, and falsification

Primary held-out metrics are paired per-root exact regret (best oracle value minus chosen-action oracle value), action change rate, solve-completion rate, and total-decision latency. Cluster all uncertainty by source game. Report results separately for states with seven versus eight combined rack tiles and archive board openness, legal action count, score margin, and nodes.

The mechanism advances only if: (1) at least 24 held-out game groups complete exact oracle checks; (2) treatment mean regret improves by at least **2 score points** versus control, with a game-cluster 95% interval excluding zero; (3) treatment reduces or preserves the fraction of roots with regret >=10; (4) p95 full-decision latency stays within the amended 2,000ms common diagnostic budget, with no illegal/fallback-less decision; and (5) all root reconstructions, exact values, and independent subset checks pass. This is an oracle-regret diagnostic, not competitive-strength evidence. If it passes, preregister a separate compute-matched EX-182 comparison before any strength claim.

Falsify or stop the candidate if held-out regret does not improve, the exact solver rarely completes within budget, action changes only rearrange equal-value moves, support is too sparse, or any legal-state/score reconciliation fails. Do not tune on held-out roots or alter the thresholds after inspecting results.

## Compute and integrity controls

Cap collection at 3,600 seconds; development exact analysis at 1,800 seconds; held-out analysis at 2,400 seconds; and 150,000 oracle nodes per root. Record actual elapsed work and native runtime hashes. Source, feature extraction, treatment/control configurations, oracle, tests, seed files, Macondo executable/data, and all development/held-out group assignments must be frozen before evaluating root values. Retire each seed block after one collection attempt. Preserve partial outputs on timeout and report incomplete evidence without replacing roots.

## Provenance

The local exact solver is independently authored in `mitsake/scrabble_engine/endgame.py` and `mitsake/scrabble_native/src/endgame.rs`; Macondo v0.13.8 is used only to generate fresh competitive-policy trajectories. Prior evidence: M618 found no current-path strategy-fusion defect for its <=6 exact state; M619's stricter 7-10-tile/1-12-play selection produced zero eligible states, so it gives no move-quality result. M665 removes that low-legal-play-count filter and uses a fresh cohort. No Macondo code, models, or weights are copied. The shared-deadline amendment is frozen before M665 implementation, collection, or oracle values.

See the prospective statistical analysis amendment in `M-665_budget_amendment.md` for the paired-game bootstrap seed, estimator, missing-root handling, and latency percentile definition.
