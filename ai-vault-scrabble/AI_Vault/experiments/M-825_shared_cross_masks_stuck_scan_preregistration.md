# M825 preregistration: reuse board cross masks in conservation leaves

**Status:** preregistered before M825 implementation or state capture. Default-off research route.

## Motivation and falsifiable hypothesis

M824 preserved same-depth action/value parity on all seven same-depth pairs and produced one additional treatment depth, but the cross-set early exit's geometric paired CPU ratio was 0.9687, short of its <=0.90 gate. Post-run root checks found the singleton-playability sufficient condition on seven of eight states. The leaf currently generates legal actions for the player on turn, constructing packed board cross masks, then the conservation fraction path scans the unchanged board and constructs those board-only masks again.

Hypothesis: passing the already computed board cross masks from greedy-leaf legal-action generation into the treatment's cross-set scan preserves exact search values while lowering geometric paired process CPU to <=0.90 on a fresh cohort. Median completed depth may not fall and fallbacks may not increase. Same-depth action/value mismatches or any exact stuck-fraction error falsify correctness; failure of the runtime/depth/fallback gate rejects this optimization at these settings.

## Frozen treatment

- Keep M824 control: conservation enabled with exact full opponent-rack legal-placement generation.
- Treatment: conservation plus cross-set fast scan, but compute packed cross masks once per greedy-leaf state and reuse that immutable board mask vector for (a) current-player legal-action generation and (b) the opponent singleton-playability scan. If any positive-score opponent face lacks a singleton legal placement, retain the existing exact full-rack move-generation fallback. Continue caching exact stuck/total score pairs by the decision-scoped StateKey, capped at 65,536 entries.
- Do not add persistent/global mask caches, alter the conservation formula, change move ordering, or modify search depth/candidates/time caps.
- Correctness fixtures verify legal-action parity between ordinary and supplied-mask generation, cross-set fraction parity vs exhaustive full-rack placements, empty-board handling, both orientations, duplicate faces/blanks, and the multi-tile-only fallback case. Existing cache/penalty fixtures remain.

## Frozen cohort and gates

- Capture exactly eight eligible legal bag-empty states with 7-10 combined rack tiles from fresh local seeds `8250101-8250120`; no reuse of M822/M823/M824/M816/M819/M821 data. Capture cap 300s; no replacements or seed expansion.
- Run control and treatment at width24, conservation enabled, one worker, same per-pair SearchAgent seed, candidate pool, and 6,000ms cap; alternate order. No Macondo calls.
- Require eight complete legal pairs. Record action, native value, depth, nodes, fallback, wall/CPU, and same-depth action/value parity. Gates remain: exact same-depth parity; geometric paired CPU ratio <=0.90; median treatment depth no lower; fallbacks no higher. No p-value, strength inference, tuning, or cohort reuse.
- M825 collector preflight must assert the bagless value telemetry exists and instantiate both configurations before capture. Release build and focused native/Python tests must pass.

## Resource and promotion boundaries

Local Windows only; <=20 capture seeds/300s, <=16 Mitsake decisions x 6s, <=600s total. No official seed, cloud, full game, Macondo call, champion/default change, or promotion. M796 full-panel host stop and M815 cloud/NWL23 rights boundary remain.

Source mechanism reference: [pinned Macondo `heuristics.go`](https://github.com/domino14/macondo/blob/8a2a24b89445e52162b37ff850e2c1f944fca797/endgame/negamax/heuristics.go). Reimplement independently; do not copy GPL-3.0 code.

Reproduce from `mitsake/`: `scripts/m825_shared_cross_masks_stuck_scan.py --preflight`, then run that script once. Refuse overwrite; artifacts go under `AI_Vault/external_runs/M825/`.
