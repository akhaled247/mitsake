# M1356 preregistration — fixed-width leave-family support action screen

## Question and hypothesis

M1355 found at least two repeated retained-rack families in 11/20 native E4+S8 supports and a near-value distinct-family omitted alternative in 16/20. Test whether deterministic replacement of redundant leave-family roots changes native depth-two decisions on fresh public states while holding each root's support width fixed.

## Frozen support construction

For each view, obtain the native `equity4_score8` support at configured width 12, plus the top 32 native equity-ranked legal actions. Compute each physical leave as a sorted multiset of remaining rack tile tokens, with blanks represented as `?`; compute static equity using the existing evaluator.

Protect static rank one and the global highest-score support root. Also protect any support root whose immediate score differs by at least 10 points from the highest-score action in its own leave family; this preserves a materially distinct board/score opportunity even when leaves match. Visit all other support slots from lowest to highest static rank. If a slot's leave family still has another representative, replace that slot with the highest-ranked omitted action from the top-32 pool whose leave family is absent from current support and whose static equity is at most 2.0 points below the removed action. Update family counts after each replacement. Keep the original candidate width exactly; if no admissible replacement remains, leave the slot unchanged. No sampling order or trial budget is changed.

This deterministic procedure is frozen before the holdout. Stable native equity rank resolves ties; no outcome or later search value is used to construct support.

## Fresh action cohort and calls

Use 20 fresh player-0 public roots, one per max-score self-play game, seeds 13560201–13560224, first eligible view with at least 10 board tiles and bag count 20–45. Stop if fewer than 20 eligible roots exist. No M1355 census root or M1350–M1354 root/outcome may be used.

Compare native `equity4_score8` support with the diverse support on each same view. Both calls use 8 base trials, depth two, 1,200 ms depth-two cap, 2,000 ms total decision cap, 20 ms reserve, spread/legacy objective, uniform rack sampling, max-score replies, current score guard, flat clock policy, and cooperative move generation. Keep actual support width per root fixed and use independent, deterministic root/policy RNG streams. Counterbalance call order by root hash. Record support identities, action, full/fallback calls, visits, cap hits, wall and process CPU.

## Advance gates

Advance to terminal evaluation only if at least 4/20 root actions change and at least 3 changed-root diverse actions select a replacement family introduced by the diversity procedure. Evaluate both actions on six fresh paired physical rack/bag worlds per changed root with the frozen M1328 Macondo v1.0.8 continuation and independent replay. Unchanged roots contribute exact zero; W/D/L match points are primary, spread secondary. A local value signal requires positive all-root paired MP and a 95% seed-cluster bootstrap lower bound above zero. A pass authorizes one fresh fair external match only; it does not permit a default change. Failure closes without strength inference. No official match seeds are used.
