# M1416 preregistration — fresh-seed pre-endgame evaluation screen with prospective 2,100 ms audit ceiling

## Background

M1415 was stopped by its preregistered integrity gate before any outcome analysis: one control-arm Macondo decision measured 2,053.166 ms against its 2,050 ms audit ceiling. This is a fresh independent experiment with the same opt-in pre-endgame mechanism on a fresh seed block. M1415 seeds and outputs are excluded and not reused.

## Mechanism

`SearchAgent(pre_endgame_aware_eval=True)` for the default Rust depth-1 6-candidate, 4-trial legacy equity court. It is active only when `bag_before = unseen_total - opponent_rack_size > 0`.

- Fixed independently fitted table `T = [0.0, 7.8, 3.9, 0.5, -2.7, -5.7, -4.7, 2.3, 5.8, 1.9, 0.1, -1.6, 0.0]`.
- Root play adjustment: `idx = bag_before - tiles_played + 7`; `T[idx]` if `0 <= idx <= 12`, else 0.
- Top-6 equity candidate ranking uses `KLV2_equity + adjustment`; each depth-1 trial leaf value adds the same adjustment to `root_score - best_reply_score + KLV2_leave`.
- Score guard, exact-endgame dispatch, M1414 endgame flag (off in both arms), and all other defaults are unchanged. Default behavior when the flag is false is unchanged.
- Fit derivation and limitation: `M1415_preendgame_fit_result.json` and `mitsake/scripts/m1415_preendgame_fit.py`; the table was fixed before M1415 and is unchanged here.

## Conditions and arms

- Opponent: pinned local Macondo Zig v1.0.8 SIU `go auto`, NWL23/WESPA, local data/model. Four workers each side, 2,000 ms per-decision actor clock, 20 ms reserve, cooperative move generation.
- Arms: control = champion defaults; candidate = same plus `--search-pre-endgame-aware-eval`.
- Fresh cohort: smoke seed `20303462` (one seat-swapped cluster, two games per arm, blind integrity only); main block `20303442-20303461` (20 fresh NWL23/WESPA clusters, two seat-swapped games per arm; 40 games/arm, 80 total). Rows are reserved before any run; main row is set to `INVOKED_RETIRED` before the first arm and `CONSUMED` only after both arms, both audits and paired summary succeed.

## Clock policy and audits

Both engines request 2,000 ms per decision. Because M1415 recorded a 3.166 ms Macondo adapter exceedance on a 2,000 ms request, this fresh experiment prospectively audits decision and turn clocks against a **2,100 ms** per-decision ceiling (5% transport/scheduler tolerance). The 2,000 ms actor cap is unchanged; report raw max decisions and counts above 2,000/2,050/2,100 ms for each actor so conclusions can be conditioned on actual clocks. Both arms must pass independent outcome-excluding legality, deal and 2,100 ms clock audits. No outcome analysis before both pass.

## Analysis and screen gate

Primary is paired seed-cluster match points (win=1, draw=0.5, loss=0), candidate minus control, averaged over seat-swapped games per cluster. Supporting: W/D/L, mean paired spread delta, per-actor game-total decision wall, legality/clock audits. Use 20,000 paired-cluster bootstrap resamples, seeds `14160101` (MP) and `14160102` (spread). Advance to an independent fresh-seed confirmation only if both audits pass, candidate-minus-control mean paired MP delta is at least +0.02, and mean paired spread delta is positive. No champion default change or adoption claim follows from this screen.

## Integrity and limits

Source, native extension, lexicon, local assets and preregistration are frozen before smoke. No M1415 or prior outcomes are reused; no post-result criterion changes or seed reuse. Twenty clusters give wide uncertainty; the pre-endgame table fit is observational and modest on held-out validation.
