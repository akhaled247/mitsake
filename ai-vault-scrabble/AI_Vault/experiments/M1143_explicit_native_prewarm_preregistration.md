# M1143 explicit native trie/KLV prewarm feasibility

Status: preregistered before the paired prewarm replay. M1142 provides a one-view mechanism lead; M1143 reuses eight previously frozen public views to measure whether moving `_ensure_trie` before the first decision returns most of that time.

## Cohort and paired procedure

Use the eight historical-slow public views frozen in M1140. For each view launch two fresh sequential subprocesses with the same source/native build, NWL23 lexicon, view, seed, and SearchAgent config (6 candidates, 4 trials, depth 2, max-score reply, equity pool, 2,000 ms rollout and decision caps, exact threshold 6, score-sacrifice guard, cooperative movegen deadline).

Cold arm: call `SearchAgent.choose` without preparation. Prewarm arm: call `native_bridge._ensure_trie(view.lexicon)` before starting the decision timer, then call `SearchAgent.choose`. The first call in each child is measured; no additional warmup. Record preparation wall/CPU, decision wall/CPU, total preparation+decision wall, chosen action, legality, full SearchStats, binary/source hashes, and child startup wall. Order cold then prewarm for each frozen view. No game outcomes or hidden tiles are used.

## Gates

Mechanism passes if 8/8 paired calls complete with legal actions and 24 full trials, at least 7/8 actions match, and median cold-minus-prewarmed decision wall >=500 ms. Separately report median preparation time and cold decision wall versus prewarm+decision wall. If the time is only shifted from decision to preparation, describe it as a clock-boundary change and make no total-compute efficiency claim. A production integration is not authorized by this screen; adoption must preserve transparent startup timing and the fair clock semantics of each benchmark route.

## Limits

Single-view repeated pairs are not strength evidence. No source, default, official seed, or match changes. Stop on the first missing result or legality failure; retain partial rows without inference.
