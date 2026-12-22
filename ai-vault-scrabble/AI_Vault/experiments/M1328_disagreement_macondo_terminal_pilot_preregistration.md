# M1328 â€” policy-disagreement terminal pilot against Macondo

## Question

On fresh public states, does the current Mitsake 6Ã—4 depth-one root action outperform static score rank one when each action is continued to terminal under the same pinned serious Macondo opponent and paired public-information-consistent hidden worlds? This tests a specific local counterfactual value mechanism. It is not a whole-game external strength comparison.

## Root cohort and frozen actions

- Generate 16 fresh local max-score self-play games with development seeds `13280001â€“13280016`. Use the first player-0 public state with bag count 20â€“45 and at least 10 placed tiles. Do not screen by outcome or later by terminal value.
- At each state, obtain the current SearchAgent 6 candidates Ã— 4 trials, equity pool, depth-one action under a 2,000 ms decision clock. The comparator is the highest-scoring legal native move, with existing tie order. Use the complete current native legal list. Keep all 16 roots, including ties.
- If fewer than four roots disagree, stop before hidden-world simulation.

## Paired terminal worlds

For each changed root, draw four independent hidden opponent-rack/bag assignments from that public view's unseen multiset using `SHA256("M13280210:<root-seed>:<world-index>")`. Never use the true hidden rack or future bag. For each assignment, run both root actions to terminal from identical world state. After the forced root, Mitsake continues with the same 6Ã—4 SearchAgent and Macondo v1.0.8 `go auto` continues as the opponent. Both engines receive 2,000 ms per decision; Macondo uses four SIU threads and Mitsake uses its frozen production depth-one path. Reinitialize both agents from frozen world-derived seeds for each paired arm, with the same per-world/turn seed in both arms. If actions diverge, later tile draws naturally follow each arm's game state.

Replay every public action from the same root and physical assignment; require legal transitions, score agreement, tile conservation, and terminal completion for every arm before reading outcome fields. Any integrity failure closes the run with no aggregate inference. Unchanged roots contribute exact zero to the all-root estimate.

## Gate and analysis

Primary measure is actor W/D/L match points. Report paired win/draw/loss transitions, spread, changed-root prevalence, root-cluster bootstrap 95% CI for the all-root mean, per-changed-root paired results, total terminal games, and actual runtime. The pilot has a local value signal only if at least 4/16 roots change, all replays pass, the all-root mean match-point delta is positive, and its root-cluster bootstrap 95% lower bound is above zero. Otherwise close with no candidate, no threshold changes, and no opponent strength claim. A pass authorizes only an independent fair-clock Macondo match on fresh reserved seeds.

## Adapter and integrity

Use the installed local Macondo v1.0.8 NWL23 SIU adapter and pinned Macondo-TF model; no service or cloud transfer. Keep root views, hidden assignments, and word-bearing traces local and out of committed artifacts. Persist only aggregate outcomes/runtime, replay status, and source/binary hashes. M1297 quarantined holdout data and M1311 historical outcomes are not inputs; all root states and hidden worlds are fresh.

## Rationale

M1311 found a positive but inconclusive external signal and 16/43 shared-state action changes; M1314's random eight-root pilot was mostly structural ties. This prospectively enriches for observable disagreements while retaining all roots in the prevalence-weighted estimate. M1297's quarantined outcomes remain excluded. The paired-world counterfactual is intended to distinguish action-value signal from rack luck under a pinned serious continuation.

## Fresh cohort and runner correction

This is a new pilot after M1327 was retired for a post-replay summary assembly defect. It uses only root seeds 13280001–13280016 and world namespace M13280210; the M1327 cohort and its in-memory results are excluded. Policies, public root eligibility, clocks, four-world pairing, minimum activation, outcome gate, and bootstrap method are unchanged. The runner indexes timing metrics through each sample's pair object. This correction is prospective and does not change an outcome criterion.

