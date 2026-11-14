# M561 preregistration: Macondo reply score-regret audit

**Date:** 2026-11-13. **Class:** fresh opponent-policy diagnostic; not a strength panel.

## Question and hypothesis

M-215 reported 0% exact-move agreement for the max-score reply proxy, but only 22 replayable training rows and four held-out rows were available. Exact notation disagreement may be harmless when several replies score similarly. M561 asks whether the proxy's move disagreement corresponds to a material immediate-score gap when the true Macondo rack and board are known to the offline evaluator.

Hypothesis: most Macondo SIMMING_BOT replies are within three points of the true-rack maximum-score play; therefore exact move mismatch overstates immediate-score error. A secondary falsifiable alternative is material point mismatch: at least 25% of replies trail the legal max-score play by 15 or more points.

## Frozen collection and measurement

- Collect 20 fresh NWL23 games against Macondo v0.13.9 `SIMMING_BOT` on seeds 20269738-20269757. Mitsake uses frozen EX-182 settings; Macondo has a 6-second context to contain the previously observed endgame timeout. One thread, pinned helper/data/lexicon, no retries/replacements, 3,600-second total cap.
- Add opt-in telemetry that snapshots the actual acting rack into a local observer variable on Macondo turns only and emits that field after the opponent chooses. The snapshot is never passed to Mitsake's `PublicView`, move selector, or rollout. Preserve the default telemetry schema when the flag is off.
- Replay each logged public board and true rack with Mitsake's NWL23 move generator. Verify the recorded Macondo move is legal and its recomputed score matches the transcript. Compute `max_score_regret = best_legal_score - actual_macondo_score`; exact notation agreement and the rank of the actual reply under Mitsake's static equity are secondary descriptors only.
- Primary summaries: mean and median max-score regret, and fraction with regret >=15, each with game-cluster bootstrap 95% intervals. Stratify descriptively by bag count (opening >40; middle 8-40; late <8). Minimum feasibility: 15 complete games and 200 legal opponent replies; otherwise classify feasibility failure and do not replace games/seeds.

## Decision rules and falsification

- Proxy point threat is adequate on this cohort if the upper 95% game-cluster bound for the fraction with regret >=15 is below 25% and median regret is <=3.
- Material point mismatch is supported if the lower 95% bound for that fraction exceeds 25% and median regret is >=5.
- All other outcomes are inconclusive. This measures immediate-score conservatism only. It does not say that Macondo's action is strategically optimal, evaluate full-turn value regret, validate `max_equity`, or justify a policy change.
- Any rack leakage into the agent's view, invalid transcript replay, illegal selected reply, rack-conservation mismatch, or seed/version/helper mismatch invalidates the affected cohort. Do not inspect full-game spread as an algorithm outcome.

## Provenance and limits

The design tests one component of the 2007 opponent-modeling mechanism: the paper conditions simulation on opponent tile likelihood inferred from play choice. M561 measures immediate reply-score differences with actual racks; it does not reproduce or copy that algorithm. Existing M552/M553 development states are excluded. No tuning, strength claim, default change, champion change, or EX-182 promotion follows from this diagnostic.

Primary source: Richards and Amir, [Opponent Modeling in Scrabble, IJCAI 2007](https://ijcai.org/proceedings/2007/239).
