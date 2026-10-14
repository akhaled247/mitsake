# EX-017 profile gate — 2026-10-13

No match. Production defaults unchanged (`rollout_depth=1`).

## Identity

- HEAD `5365d37c90b3f7c6a443c2c637227797fca8c586`, dirty tree.
- Pre-change snapshot: `research_snapshot_EX-017_pre_impl_2026-10-13/` (`agents.py` sha256 `ff577f1ed45c49d44d73b3bb4d8c58898ad6570cdd28c00c040afd56220c9d62`).
- Profile `agents_py_sha256` prefix `fd22f6dc9627` (same hash on all four JSON files).
- Fixtures, seed 0, candidates 6, trials 4, cap 2500 ms on the treatment arm.
- Script: `scripts/profile_search_three_positions.py`.

| Arm | Backend | JSON |
| --- | --- | --- |
| Control depth 1 | Python | `profile_EX-017_depth1_control_2026-10-13_python.json` |
| Treatment depth 2 | Python | `profile_EX-017_depth2_treatment_2026-10-13_python.json` |
| Control depth 1 | Native | `profile_EX-017_depth1_control_2026-10-13_native.json` |
| Treatment depth 2 | Native | `profile_EX-017_depth2_treatment_2026-10-13_native.json` |

## Per decision

`full + fallback = 24` on every treatment fixture. Control: `opponent_reply_max_score_calls = 24`, `root_generations = 1`, play gens = 0, counter gens = 0, `depth2_trials_full = 0`. None of the three fixtures were exact-endgame eligible.

| Fixture | Arm | Backend | Wall s | max_score calls | reply plays | counter | full | fallback | cap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| opening | control | Python | 2.207 | 24 | 0 | 0 | 0 | 0 | no |
| crowded | control | Python | 5.655 | 24 | 0 | 0 | 0 | 0 | no |
| empty-bag | control | Python | 0.028 | 24 | 0 | 0 | 0 | 0 | no |
| opening | treatment | Python | 4.239 | 13 | 12 | 11 | 11 | 13 | yes |
| crowded | treatment | Python | 4.952 | 17 | 8 | 7 | 7 | 17 | yes |
| empty-bag | treatment | Python | 0.055 | 0 | 24 | 24 | 24 | 0 | no |
| opening | control | Native | 1.556 | 24 | 0 | 0 | 0 | 0 | no |
| crowded | control | Native | 0.337 | 24 | 0 | 0 | 0 | 0 | no |
| empty-bag | control | Native | 0.010 | 24 | 0 | 0 | 0 | 0 | no |
| opening | treatment | Native | 4.757 | 13 | 12 | 11 | 11 | 13 | yes |
| crowded | treatment | Native | 2.568 | 14 | 11 | 10 | 10 | 14 | yes |
| empty-bag | treatment | Native | 0.056 | 0 | 24 | 24 | 24 | 0 | no |

Empty-bag (cap not hit): reply plays = counter = full = 24. Opening and crowded: cap hit. Reply-play counts exceed full counts by the one partial opponent generation discarded at the cap checkpoint. Soft cap overrun is visible (opening treatment 4.24 s Python, 4.76 s native, both above 2.5 s).

## Wall ratio (§G.3)

Native sums: treatment **7.381 s**, control **1.904 s**. Ratio **3.878**. Gate is ≤ **2.05**. **Fail.**

Python sums: treatment 9.245 s, control 7.890 s, ratio 1.172. Not the adoption backend. Crowded Python treatment is slightly faster than its control because the cap cuts work; that does not rescue the native gate.

## Runtime estimate (§K)

EX-016 native arms (depth-1 isolated, not this control): 501.83 s and 449.86 s, combined 951.68 s. EX-017 control is legacy depth-1, so 501.83 s is the preregistered depth-1 anchor, not a legacy measurement.

Point estimate: scale that anchor by today's native profile ratio.

- Treatment arm ≈ 501.83 × 3.878 ≈ **1946 s**
- Combined ≈ 501.83 + 1946 ≈ **2448 s**

Sensitivity if half of the anchor is heuristic time that does not slow down: treatment arm ≈ 0.5×501.83×3.878 + 0.5×501.83 ≈ 1224 s, combined ≈ **1726 s**.

Both figures are above **1200 s**. **Fail.** Match not started. Thresholds not revised.

## Mechanism

Native control is fast because replies use `generate_plays_max_score`. Depth-2 reply and counter use Python `generate_plays`. Crowded native control 0.337 s vs treatment 2.568 s is that gap, not extra sampling. Empty-bag completes 24/24 depth-2 trials because those generations are cheap, which shows the rollout runs when the cap allows it.
