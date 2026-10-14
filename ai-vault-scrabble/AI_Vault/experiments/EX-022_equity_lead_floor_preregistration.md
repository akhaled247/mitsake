# EX-022 — Equity lead floor (one-ply)

Preregistered after EX-021 branch 1 and **before** any lead sample or match. Default search stays `equity_lead_floor=None`.

## Policy

After the usual 6×4 legacy rollout, let `lead` be the mean trial value of the rollout pick minus the mean trial value of equity rank 1. If the pick is not equity rank 1 and `lead` < `T`, play equity rank 1. Exact endgame is unchanged. Depth 2 cannot set this floor.

## How T is frozen

On **4** games, seed base **20261130**, native, same seating as EX-021, with the floor **off**, collect `lead` on rollout decisions where the search notation differs from equity rank 1.

`T` = `statistics.median` of those leads (average of the two middle values when the count is even).

If that list is empty, stop. No match.

Write `T` into `EX-022_lead_calibration_2026-10-13.json` before any match JSON.

## Prefix and match

Floor **on** at that frozen `T` versus floor **off**. Both arms: search vs heuristic, native, 6×4, legacy, max_score, exact endgame on.

- Prefix: **4** games, seed **20261150**. Estimate = (control wall + treatment wall) × 10. If that exceeds **1200 s**, no 40-game match.
- Match, only if the prefix passes: **40** games, seed **20261160**.

Artifacts:

- `EX-022_timing_probe_control_2026-10-13.json`
- `EX-022_timing_probe_treatment_2026-10-13.json`
- `EX-022_search_vs_heuristic_control_2026-10-13.json`
- `EX-022_search_vs_heuristic_treatment_2026-10-13.json`

## Adoption

Treatment mean `spread_a` ≥ **+8** and 95% CI lower **> 0**, combined wall ≤ **1200 s**, pytest exit 0 on both backends. Opt-in only. The default floor stays off unless that bar is met. A miss does not authorize a second `T` on these seeds.

## Non-goals

Candidate cap. Depth-2. Leave retune. Seeds 20261010, 20261050, 20261120.
