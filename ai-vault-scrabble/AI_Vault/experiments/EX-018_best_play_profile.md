# EX-018 profile gate — 2026-10-13

Mechanism experiment (HY-019). Depth-2 treatment uses `generate_plays_best` for simulated reply and counter. No strength match under EX-018.

## Identity

- HEAD `5365d37c90b3f7c6a443c2c637227797fca8c586`, dirty tree.
- Baseline snapshot unchanged: `research_snapshot_EX-017_pre_impl_2026-10-13/`.
- Fixtures, seed 0, candidates 6, trials 4, cap 2500 ms on treatment.
- Script: `scripts/profile_search_three_positions.py`.

| Arm | Backend | JSON |
| --- | --- | --- |
| Control depth 1 | Python | `profile_EX-018_depth1_control_2026-10-13_python.json` |
| Treatment depth 2 | Python | `profile_EX-018_depth2_treatment_2026-10-13_python.json` |
| Control depth 1 | Native | `profile_EX-018_depth1_control_2026-10-13_native.json` |
| Treatment depth 2 | Native | `profile_EX-018_depth2_treatment_2026-10-13_native.json` |

## Per decision (native treatment vs EX-017)

| Fixture | EX-017 treatment wall s | EX-018 treatment wall s | cap | full | fallback |
| --- | --- | --- | --- | --- | --- |
| opening | 4.757 | 2.864 | yes | 8 | 16 |
| crowded | 2.568 | 1.473 | no | 24 | 0 |
| empty-bag | 0.056 | 0.048 | no | 24 | 0 |

Crowded and empty-bag complete 24/24 depth-2 trials with native best-play (reply/counter gens = 24 each). Opening still hits the soft cap.

## Wall ratio (§G analog, threshold 2.05)

| Backend | Σ control | Σ treatment | Ratio | Gate |
| --- | --- | --- | --- | --- |
| Python | 4.484 s | 4.406 s | 0.983 | informational |
| Native | 4.279 s | 4.386 s | **1.025** | **pass** |

EX-017 native ratio was 3.878 on the same fixture set.

## Runtime estimate (§K analog, ceiling 1200 s)

Anchor: EX-016 / prereg depth-1 control **501.83 s** (unchanged).

- Treatment arm ≈ 501.83 × 1.025 ≈ **514 s**
- Combined ≈ 501.83 + 514 ≈ **1016 s** (**pass** vs 1200 s)

Sensitivity (half anchor heuristic): combined ≈ **758 + 257 ≈ 1015 s**.

## Match

**Not run.** EX-018 preregistration limits this id to mechanism + profile gates. A spread trial needs a new preregistration even though both gates passed.
