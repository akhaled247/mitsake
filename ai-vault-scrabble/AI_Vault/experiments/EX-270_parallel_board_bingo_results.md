# EX-270 results — parallel candidate-board bingo strata

**Disposition:** treatment crushed; no exploration confirm, guardrail, or rung promotion. The treatment also failed the preregistered matched-compute/deadline gate. Retire all conditional EX-270 blocks. Continue the ladder under the post-EX-239 exploration policy; formal promotion stays frozen on EX-182.

## Panel outcomes

Both arms ran five games on seeds `20265791`–`20265795`, serially, against pinned `macondo-simming` v0.13.8. Both used Rust, 12 candidates, 64 trials, four parallel workers, depth 2, 5,750ms internal cap, 6,000ms end-to-end deadline, 250ms reserve, and threshold-6 exact endgame. Treatment added `board_bingo_stratified`; control used uniform rack samples. The working tree was dirty; the panel JSON records git revision `24f491e0f00b1419b2217c6eb2da1fdd974bd466`.

| Arm | Game spreads | Mean spread (95% CI) | Score rate | Total wall |
|---|---|---:|---:|---:|
| Treatment | −122, +97, −64, −58, −145 | −58.4 (−141.24, +24.44) | 0.20 (1–4) | 1,110.4s |
| Uniform control | −203, −149, +82, −25, −249 | −108.8 (−227.68, +10.08) | 0.20 (1–4) | 671.1s |

Treatment meets the preregistered crushed screen (`mean <= −40`). The unpromoted paired treatment-minus-control differences are `+81, +246, −146, −33, +104`, mean `+50.4`, 95% t interval (`n=5`, df=4) `−133.32` to `+234.12`. This is diagnostic only: the arms were not compute matched and both five-game screens are noisy.

## Compute, strata, and clock

| Diagnostic | Treatment | Uniform control |
|---|---:|---:|
| Search decisions | 60 | 60 |
| Mean search time per decision | 7,441.9ms | 2,895.1ms |
| Search-decision p50 / p99 / max | 6,334.5 / 15,194.7 / 16,181.8ms | 2,767.9 / 5,858.0 / 5,867.3ms |
| Decisions >100ms late | 39/60 (65.0%) | 0/60 |
| Depth-2 cap-hit fraction | 55/60 (0.9167) | 7/60 (0.1167) |
| Movegen deadline interruptions | 55 | 7 |
| Completed parallel jobs | 2,560 | 60,005 |
| Exact endgame solves | 3 | 5 |

Treatment violates both confirm eligibility limits: its p99 exceeds 6,100ms and 65% of search decisions are more than 100ms late; its mean search compute is about 2.57 times control. It completed 2,560 parallel jobs across the panel, while 62,848 trial evaluations fell back to depth 1. Control completed 60,005 parallel jobs and had 3,035 depth-1 fallbacks. Treatment reported 1,578 board-bingo support fallbacks and 11,072 stratum trials; its candidate-board bingo-probability means were concentrated near zero, with the largest reported mean 0.134. The treatment's cost prevented it from completing the intended trial budget on most decisions.

## Loss patterns from actual panel traces

The panel turn JSONL is authoritative for actual games. It shows the same bingo pressure the package targeted, despite the added strata:

1. In game 0, Mitsake opened a bingo (`HABITUAL`, 66, ply 6), then Macondo answered with `INMAtES` (77, ply 11) and later `SATINET` (69, ply 19); final spread −122.
2. In game 4, Mitsake opened `STAGILY` (80), but Macondo made four bingos (`SEATRAI`, `SCENdER`, `FRONDOs`, `SPINDLE`, 68–98 points); Mitsake's later `THRILLER` (74) did not recover the game; final spread −145.
3. Game 3 traded bingos early (`BLEARES` 74, `zESTIER` 89, `JEHAD` 63, `SADIRON` 71) and ended −58. Board-conditioned sampling did not prevent the opponent from repeatedly finding high-value bingo replies.
4. The clock/fallback path dominated: 55/60 decisions hit the cap, 55 were interrupted during move generation, only 2,560 parallel jobs completed, and 39 decisions exceeded the 100ms-late allowance.

## Replay and fidelity

Replayed all five games per arm with the panel knobs mirrored. Treatment replay spreads were `−27, +99, +69, +5, −88`; mean absolute difference from actual outcomes was 70.0 points/game, with sign disagreement in 2/5 games. Control replay spreads were `−203, −149, −35, −52, −209`; mean absolute difference was 36.8 points/game, with sign disagreement in 1/5. Replay divergence limits move-level causal claims; the loss patterns above use the actual panel turn JSONL, not replay reconstruction.

Artifacts:

- Treatment JSON: `bench-external/EX-270_treatment-screen_20265791_5games.json`
- Control JSON: `bench-external/EX-270_control-screen_20265791_5games.json`
- Actual treatment/control turn traces: `traces/EX-270_treatment-screen_20265791.jsonl`, `traces/EX-270-control-screen_20265791.jsonl`
- Replayed treatment/control timelines: `traces/EX-270-treatment-replay.jsonl`, `traces/EX-270-control-replay.jsonl`
- Final code/test gate: release extension built; focused integration test passed; Rust bingo sampling tests 3 passed; full pytest **504 passed, 1 skipped** in 422.36s.

The EX-270 combined mechanism is closed. Do not promote or run the retired confirm/guardrail blocks. Next fresh strength seed is `20265826`.
