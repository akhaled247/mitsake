# M-396 ? fresh-position protected-incumbent diagnostic

## Hypothesis

M-389 found no evidence that simply widening sequential halving to 48 candidates helps at a fixed 96-call budget. M-392 established a process-level hard timeout for this workload, with 9/10 roots completing and one pathological root isolated. M-396 tests a protected incumbent on fresh positions: first identify a strong move among the existing 12-core shortlist, preserve it, and spend a bounded allocation on eight adjacent outside-pool challengers.

## Fresh observation cohort

Reserve seeds `20266940-20266979` for 40 serial balanced-seat games against unchanged M-357 `macondo-simming`. This is public-position collection only. M-310 must pass all 40 games with no exclusions or privacy violations before candidate extraction. From the public trace, select the earliest eligible decision/game with bag 1?20 and combined rack size 14. Require at least 30 roots; no substitutions or replacements. Never read panel scores/winners or opponent hidden racks for method choice or regret analysis.

## Equal-budget arms

Build 48 `equity_score_union` candidates, with the first 12 as the core and ranks 13?20 as challengers. Both arms receive exactly 96 discovery candidate-world calls using the legacy fixed-world depth-2 evaluator.

- Narrow baseline: paired sequential schedule active `(12,6,3,2)`, rounds `(2,4,8,12)`.
- Protected scouting: sample each core candidate on four shared worlds (48 calls); sample each challenger on three shared worlds (24 calls); preserve the best core as incumbent; take the best three challengers; compare those four finalists on six new shared worlds (24 calls). Select by final-stage means.
- Holdout: score all 48 candidates on 64 fresh shared worlds. Both selected moves are compared with the same finite holdout oracle.

Primary is protected minus narrow mean holdout simple regret. Root-bootstrap 10,000 resamples, seed `3960001`; signal requires mean ? ?1 point and the 95% upper endpoint < 0. Require exact candidate parity/legality, 96 calls per arm, 64 holdout worlds, finite values, independent discovery/holdout stream labels, and valid worker artifacts.

## Compute and interpretation

The observation collector runs in an isolated process tree with a 1,200-second per-game hard cap, kill/reap within five seconds, and 14,400-second whole-run cap. If any game times out, kill the complete tree and retire the full block; no retries. Analysis uses a separate process per root with a hard 120-second timeout and a two-hour total cap. M-392 observed 52?89 seconds for nine complete roots and one kill, so 40 roots should fit if the timeout rate remains similar. If fewer than 30 roots complete, report inconclusive.

This is fresh-position move-regret evidence, not game strength. The observation games' outcomes and hidden racks are not inputs. A positive result needs a separate competitive screen, with fair compute and unchanged EX-182 advancement thresholds. No default/champion/promotion changes.

## Freeze and collection

Freeze collector settings and analysis/worker code before collection. Run M-310 first. After M-310 passes, record SHA-256 for trace and audit, freeze those inputs, and only then begin native root evaluation.


M-394 was invalidated before audit after an unbounded engine-search stall during data acquisition. M-395 validated the process-tree timeout on a fresh one-game probe. M-396 is the new fresh-position replication; any watchdog timeout invalidates the cohort and retires all registered seeds.
