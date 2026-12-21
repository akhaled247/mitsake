# M1101 selective early depth-four policy screen

Status: prospective public-view diagnostic only. No games, match seeds, or default changes are authorized by this registration.

## Question and candidate

M1100 found a possible within-root W/D ranking signal for early depth-four search, but did not clear its control gate. M1101 tests one selective policy on disjoint, actor-only early decision views from the integrity-audited M1094 Quackle Toronto panel. The source outcomes define loss/control strata only; they do not determine actions or hypothetical worlds.

The champion action is the current production depth-one `SearchAgent` choice (`candidates=6`, `trials=4`, Rust, default objective/config). Challenger support is the same champion's six equity roots plus the recorded action if absent. Select a challenger among the non-champion roots by mean W/D points over 64 discovery worlds using the existing native four-ply legacy/max-score continuation; tie-break by mean spread, then frozen equity order. If no distinct challenger exists, retain champion.

On a second independent set of 128 public-unseen worlds, compare the chosen challenger with the champion using paired four-ply continuation in which the opponent selects its reply by static equity. Activate the challenger only if the paired W/D-point difference's normal 95% lower confidence bound is strictly above 0.00. Otherwise retain champion. This threshold is fixed before outcomes. A later independent evaluation uses 128 fresh worlds and six-ply continuation with static-equity opponent replies. This deeper continuation is a distinct, stronger reference policy than M1100's greedy max-score continuation; it remains a model, not a full-game oracle.

## Frozen cohort and split

Use one legal early Mitsake decision from each of 12 complete, independently audited M1094 clusters. Loss clusters (both seat-swapped games lost): 20301805, 20301810, 20301812, 20301814, 20301817, 20301820. Controls are five clusters where both games were won (20301806, 20301808, 20301815, 20301816, 20301823) plus mixed cluster 20301807; select its winning game. Select the second Mitsake decision with bag count >45, or the first eligible decision if fewer than two. Exactly one decision per cluster. Development: first three listed clusters within each stratum. Held-out: last three within each stratum. No M1100 source event or hypothetical-world stream may be reused.

Before sampling worlds, freeze source trace/game IDs, actor-only public views, observed actions, champion actions, legal root support, and hashes. Remove clock fields from the serialized search view; reject hidden/future fields and verify unseen-tile conservation. Use independent seed ranges from M1099/M1100: M1101 base 110110001, with nonoverlapping per-position blocks for discovery, gate, and evaluation.

## Screen and limits

Primary held-out screen applies the selective rule unchanged. Require (a) mean paired W/D-point delta >0 across the three held-out loss clusters, (b) positive delta on at least two of those three, and (c) nonnegative mean delta across the three held-out controls. Report cluster-bootstrap uncertainty, gate activation and fallback counts, action changes, root coverage, legality, and end-to-end per-view selection+gate+evaluation wall. Also report development separately. A selective result is supported only if all three conditions hold and every integrity check passes. Do not tune the guard or gates after scoring.

If supported and the policy fits a practical bounded per-decision budget with legal champion fallback, write a separate fresh-seed equal-clock match preregistration before any game. Otherwise stop without seeds. Position-level outcomes are not competitive strength evidence. Preserve M1094, M1099, M1100 and M1038 records.


## Preflight correction

The seedless preflight stopped before any native matrix was evaluated because the runner parsed frozen letter symbols as integers. It sampled two hypothetical racks only from preflight RNG seed 110119001; this preflight seed is retired. The main M1101 world block was untouched. The runner now maps letters through the fixed tile alphabet and uses preflight seed 110119002. Cohort, treatment, confidence guard, evaluation worlds and all screens remain unchanged. The stop and source freeze are retained as M1101_preflight_integrity_stop.json and M1101_source_freeze_preflight_root_key_failure.json.
