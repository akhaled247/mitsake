# EX-271 results — rack-point control variate

**Disposition:** treatment crushed; no exploration confirm, hasty guardrail, or rung promotion. Retire the conditional EX-271 follow-up blocks unused. The fixed rack-point correction increased measured per-candidate variance and did not meet the matched-compute gate. Formal promotion remains frozen to EX-182.

## Paired screens

Treatment and control ran serially against pinned Macondo v0.13.8 on seeds `20265826–20265830`. Both used Rust, depth 2, 12 candidates, 64 trials/candidate, four workers, `equity_score_union`, max-score replies, spread objective, threshold-6 exact endgame, a 5,750ms internal cap, a 6,000ms total deadline, and a 250ms reserve. Treatment enabled only `--search-rack-point-control-variate`. The working tree was dirty; both JSON files identify git revision `24f491e0f00b1419b2217c6eb2da1fdd974bd466`.

| Arm | Game spreads | Mean spread (95% CI) | Score rate | Search compute / decision | Panel wall |
|---|---|---:|---:|---:|---:|
| Treatment | −97, −103, −68, +50, −14 | **−46.4** (−102.82, +10.02) | 0.20 (1–4) | 2,580.6ms | 2,032.4s |
| Raw-value control | −67, +87, −68, +99, −14 | +7.4 (−63.82, +78.62) | 0.40 (2–3) | 2,169.7ms | 1,210.7s |

Treatment meets the preregistered crushed screen (`mean <= −40`). Treatment-minus-control seedwise differences were `−30, −190, 0, −49, 0`, mean **−53.8** (95% paired t CI, df=4: **−151.81 to +44.21**). This is diagnostic only. Mean actual search compute was **18.9% higher** in treatment, outside the preregistered ±5% matched-compute gate. No confirm was eligible.

## Estimator, compute, and clock diagnostics

The intervention applied `Y_cv = Y + rack_points − E[rack_points]` with fixed coefficient −1 in the preregistered notation. The exact unseen-pool mean and tiny-bag exhaustive centering checks passed.

| Diagnostic | Treatment | Raw-value control |
|---|---:|---:|
| Search decisions | 61 | 63 |
| Mean measured search time / decision | 2,580.6ms | 2,169.7ms |
| Actual search return p50 / p99 / max | 2,412.3 / 5,832.1 / 5,832.1ms | 1,900.9 / 5,833.3 / 5,833.3ms |
| Search returns >6,100ms in turn trace | 0/61 | 0/63 |
| Depth-2 cap-hit fraction | 0.0984 | 0.0317 |
| Fallback depth-1 trials | 1,616 | 1,604 |
| Completed parallel jobs | 63,600 | 61,820 |
| Exact endgame solves / nodes | 3 / 7,984 | 3 / 92 |

Treatment control-variate samples: 65,216. Mean raw per-candidate sample variance was **677.043**; adjusted variance was **698.894**; covariance of raw values with centered rack points was **+2.415**; adjusted/raw variance ratio was **1.0323**. The intervention increased variance by about 3.2%, falsifying the preregistered variance-reduction hypothesis on this screen. The coefficient is not retuned.

## Replay and loss patterns

All ten completed games were replayed with the corresponding court. Replay remained noisy, as in earlier time-budgeted panels:

| Arm | Panel spreads | Replay spreads | Mean absolute spread difference | Sign disagreements |
|---|---|---|---:|---:|
| Treatment | −97, −103, −68, +50, −14 | −27, −99, −76, +99, +6 | 30.2 | 1/5 |
| Raw-value control | −67, +87, −68, +99, −14 | −14, −103, −76, +99, +86 | 70.2 | 2/5 |

Observed patterns from the actual panel traces:

- Treatment seed `20265826` lost by 97 after Macondo played `rEALISM` for 83, `HAZIN` for 57, and `OUTrATE` for 79.
- Treatment seed `20265827` lost by 103 after opponent bingos `ESOPHAG` 78 and `QUENElL` 82 early, followed by `INVECTE` 72.
- Treatment seed `20265828` lost by 68 despite opening with `WHEEN` 30; Macondo answered with `OvARIES` 89, `TENSION` 90, and `ETALOID` 86.
- Treatment seed `20265829` was the only treatment win (+50); Macondo still played `AERATIN` 82 and `ROASTER` 67, but the game ended with Mitsake ahead.
- Treatment seed `20265830` lost by 14 after Macondo's `EFOGgER` 72 and later `PELting` 70; the paired raw-value control had the same final spread on this seed.

Opponent bingo exposure remained high, and the rack-point adjustment did not improve its handling. Replay divergence is material and does not replace the panel outcomes.

## Commands and artifacts

The exact treatment/control invocations are in the preregistration. They used identical court flags and seed blocks; the control omitted only the control-variate flag. The screen JSONs and actual turn timelines are `bench-external/EX-271_treatment-screen_20265826_5games.json`, `bench-external/EX-271_control-screen_20265826_5games.json`, `traces/EX-271_treatment-screen_20265826.jsonl`, and `traces/EX-271_control-screen_20265826.jsonl`. Reconstructed timelines are `traces/EX-271-treatment-replay.jsonl` and `traces/EX-271-control-replay.jsonl`.

Validation before and after implementation: `maturin develop --release` succeeded; the Rust control-variate unit test passed; focused Rust/Python integration, panel, and replay checks passed (26 passed); full pytest after the change passed (**505 passed, 1 skipped**). No panel overlapped pytest.

Seeds `20265826–20265830` are consumed. Conditional confirms `20265831–20265850` and hasty guardrail `20265851–20265855` were not run and are retired unused because the treatment was crushed and failed compute matching. Next fresh seed remains `20265856`.
