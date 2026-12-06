# M922: action-conditioned opponent-rack posterior diagnostic

**Status:** preregistered; M-921’s cohort was retired without analysis after a validator expected game-level seat metadata that the panel does not provide. **Date:** 2026-12-02.

## Question and scope

Does Mitsake's existing, opt-in `observed_play_softmax_phase_budgeted_posterior` predict a pinned Macondo v0.13.9 SIMMING opponent's hidden full rack better than the uniform public-tile prior, on fresh complete-game trajectories? Does that prediction improve same-position move value enough to justify a separate game-strength screen at its measured inference cost?

This is a predictive and decision-value diagnostic only. It cannot promote a search mode, change the champion/defaults, or establish strength against the ladder. A successful result authorizes only a new preregistered end-to-end strength/time screen. A failed or inconclusive result closes this candidate unchanged.

## Correction from M-921

M-921 completed 20 games but retired the entire block at integrity validation. The collector incorrectly required `search_seat` in each `games_detail` entry. The panel records the seat on each turn row instead. M-921 outcomes and labels were not analyzed and are not reused. This fresh block validates the alternating seat from `game_index` and turn-level `search_seat`, and checks every row in each game agrees before any analysis.

## Source-backed mechanism and transfer boundary

The pinned Macondo v0.13.9 `ai/bot/elite.go` routes its inference-enabled SIMMING profile through `RangeFinder`, runs inference before Monte Carlo, and supplies the rack posterior to SIMMING. Its inference is behaviorally relevant but opponent/profile-specific. Mitsake already has an independent public-action-conditioned rack update in `scrabble_engine/opponent_belief.py`; this diagnostic evaluates the existing implementation and copies no external code. M782 found that the tested uniform-rack budget package did not use inference, so its result does not measure this mechanism. M782's disposition names calibration, inference cost, and a decision-value bridge as prerequisites; this protocol supplies those checks with all-new seeds.

## Frozen candidate and control

- **Candidate:** existing `observed_play_softmax_phase_budgeted_posterior`; 64 initial particles, normalized all-legal-move softmax likelihood; fixed phase temperature selected by the current implementation (T6 only when both observed pre-action and current bag counts are at least 10, otherwise T3); native batched likelihoods; 500 ms inference budget; existing fallback behavior unchanged.
- **Predictive control:** exact multivariate-hypergeometric rack prior from the current public `unseen` multiset, before action conditioning. No fitted or selected alternative model.
- **Reproducibility:** offline posterior RNG seed is the first 64 bits of SHA-256 over `M922|master-seed|game-seed|global-turn-index-of-search-decision`; all seed text is ASCII and integer conversion is unsigned big-endian.
- **Trajectory policy:** frozen M920 serial-depth-two control configuration (same repaired source build, NWL23, WESPA, 12-per-ranking equity/score union, eight trials/root, 6,000 ms cap), against the pinned Macondo v0.13.9 SIMMING_BOT, four Macondo threads. This generates observations only; posterior predictions are computed offline and cannot affect these games.
- **Rules and assets:** NWL23, 196,601 words, same Macondo binary/helper/KLV2 data, rules, and Cloud host. No external NWL23 transfer. Freeze exact hashes, runtime, and host metadata before the first game.

## Fresh cohort and collection

Reserve seeds **20297771–20297790**, one complete game per seed (20 game clusters), alternating the Mitsake starting seat by seed index. These seeds follow M920's reserved 20297731–20297750 block and must pass an exact collision audit before invocation. Collect only after M920 has closed and its outcome analysis is complete.

Capture the public view and own move at each Mitsake decision, and Macondo's actual `acting_rack_before` at each Macondo decision. For an eligible Mitsake state, the next Macondo `acting_rack_before` is the ground-truth hidden rack at the Mitsake state: Mitsake's intervening move cannot change the opponent rack. Join only consecutive half-turns from the same game and verify rack size, public unseen multiplicities, bag counts, and the tile invariant. A game/state with a missing or inconsistent label fails integrity; no replacement games or seeds.

For each game, evaluate every eligible Mitsake decision for which the preceding Mitsake public view and own move allow the existing action-conditioned update to reconstruct the intervening Macondo play and refill. Decisions without that history are excluded by rule and counted. The truth rack is withheld from the model and exposed only to the scorer after prediction is complete. Freeze the collector, evaluator, model, and analysis code before invoking seeds. Do not inspect prediction metrics until all 20 games pass integrity.

## Registered outcomes and uncertainty

### Primary predictive endpoint

For each eligible state, form a 27-element binary vector indicating whether each physical token type `A`–`Z` or `?` occurs at least once in the opponent rack. Score predicted marginal inclusion probabilities using the mean Brier score across the 27 types. The uniform-control probability for token type with `c` copies among `N` unseen and opponent rack size `k` is `1 - choose(N-c,k)/choose(N,k)` (zero when `k=0`); the posterior probability is the normalized weighted particle mass containing that token. Average state scores within game first. The paired improvement is **uniform Brier minus posterior Brier**, so positive favors the posterior. Report the paired game-cluster t interval, two-sided 95% interval, and one-sided 95% lower bound.

The advancement gate requires the one-sided 95% lower bound to exceed zero. Report tile-frequency reliability bins, Brier by bag phase, posterior MAP full-rack accuracy among completed updates, exact-rack probability, mean/median/p95 inference wall time, total per-game inference time, posterior ESS, update coverage, and fallback rate as secondary diagnostics; do not tune on these results.

### Decision-value bridge

Before opening labels, select the first four eligible states in chronological order from each complete game (or all eligible states if fewer than four). At each, independently run uniform-rack and candidate SearchAgent decisions from the identical public view, with the registered 12/8/6,000 ms search settings. Both agents receive `seed=game_seed` and `decision_index` equal to the zero-based chronological Mitsake decision index in that game; all other search settings are identical. Supply only that state's public history to the candidate. Do not supply the true rack during either decision. Record chosen actions before unsealing the rack label.

Score both chosen actions on the true hidden rack using 32 preregistered deterministic bag/reply scenarios shared by action, with the existing native depth-two diagnostic, `legacy` transition, and its `equity_softmax_all` reply policy. Scenario seeds are the first 64 bits of SHA-256 over `M922|value|master-seed|game-seed|search-decision-turn|scenario-index`. For each game, average posterior-minus-uniform chosen-action value across selected states. Report the two-sided 95% paired game-cluster t interval and one-sided 95% lower bound. This is a narrow one-reply decision-value bridge, not a full-game oracle. The bridge must pass integrity and have a positive mean; a positive mean with an interval crossing zero remains inconclusive and cannot advance the candidate.

### Cost and stop rules

The treatment's cumulative inference wall time is measured on the same Cloud host and reported both per eligible state and per complete game. The 500 ms per-update cap is hard; report all deadline partials/fallbacks. Stop on the first game/configuration/integrity failure, host loss, or two-hour collection wall cap. Retire invoked and uninvoked seeds as specified; no retries, replacements, interim score checks, or result-driven parameter changes. The action-value stage has a separate one-hour cap and stops on its first integrity failure. If its runtime cap is reached, report partial diagnostics as invalid and do not analyze a subset.

## Advancement decision

Advance to a separately preregistered competitive screen only if all 20 games and the decision-value stage pass integrity, the primary Brier one-sided 95% lower bound is above zero, the decision-value one-sided 95% lower bound is above zero, no fallback/label leakage defect is found, and treatment inference time is within the registered 500 ms/update bound. Any such advancement still requires a fresh matched game-strength and per-game thinking-time comparison against frozen uniform control under NWL23, identical hardware/rules, fresh seeds, and game-cluster uncertainty. No change to champion/defaults is authorized here.

## Integrity and provenance

The pre-invocation freeze must include source/test/script hashes; native extension and Macondo executable/helper/KLV2/KWG hashes; NWL23 count; seed/master-seed hashes; exact settings; Python/Rust/Go versions; host CPU/memory; and the clean 20-seed reservation. No analysis is allowed until 20/20 complete games pass all checks. Postgame rack telemetry is evaluation-only and is never an input to online decisions. Preserve all raw outputs, retire the complete block on a first integrity failure, and publish all analysis code and diagnostics with the results.

**Promotion:** false by design. **No NWL23 data transfer, source copying, parameter fitting, or default/champion change is permitted in M922.**
