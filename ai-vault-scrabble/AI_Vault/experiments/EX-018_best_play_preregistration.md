# EX-018 — Best-play generation (HY-019)

Status: **implemented session 22.** Profile gates pass (native ratio 1.025). No strength match under this id. See `EX-018_best_play_results.md`.

## Hypothesis

EX-017's native wall ratio was 3.878 because depth-2 reply and counter call Python `generate_plays`, while depth-1 calls native `generate_plays_max_score` (`PlaySearchSummary` only: max score and count). A generator that returns the same play as `max(plays, key=(score, tie_key))` without a full Python move list will bring a later depth-2 profile under the old 2.05 native wall ratio.

If that generator is not several times cheaper than Python `generate_plays` on the crowded fixture, stop. Do not run a 40-game match.

## Control and treatment

- Control: today's `generate_plays` plus `generate_plays_max_score` on the three EX-017 fixtures (opening, crowded, empty-bag above the exact cap), seed 0, 6 candidates, 4 trials, native and Python.
- Treatment: a new best-play function used for the simulated reply and the counter only. Root generation stays Python `generate_plays`. Depth-1 utility stays legacy. `rollout_depth` default stays 1.
- The best play must match Python on `(score, tie_key)` for the fixtures and for the blank tests already in the suite. A score-only native summary is not enough, because depth-2 has to place the tiles.

## Gates before any match

1. Pytest Python and native exit 0.
2. Best-play parity with Python `generate_plays` on the three fixtures and the existing blank fixtures: same score, same `tie_key`.
3. Re-profile depth-2 with the new generator. Native three-fixture wall ratio ≤ **2.05** against depth-1 on the same run. If it fails, **reject this treatment**. Do not edit the 2.05 number after the run.
4. A new runtime estimate for 40+40 games. If it exceeds **1200 s**, do not match.

No CRN. No `isolated_trial_sampling`. No default change. No overwrite of EX-014–017 artifacts.

## Out of scope

A spread match. That would be a new id after these gates pass. ENABLE is still not CSW24.

## License

Do not port Quackle or Macondo generators. Extend this repo's own walker or the existing native max-score walker. Check the native crate's license before copying outside code.
