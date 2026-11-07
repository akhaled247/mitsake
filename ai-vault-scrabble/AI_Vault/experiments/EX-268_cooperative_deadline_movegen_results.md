# EX-268 results — cooperative deadline-aware move generation

**Disposition:** treatment deadline gate failed; no exploration confirms, guardrail, adoption, or rung promotion. Rung 13 remains blocked. **Date:** 2026-11-04.

## Registered design and runs

EX-268 tested optional deadline checks in native GADDAG root and reply traversal. The 5-game screens used Rust, NWL23 `macondo-simming`, depth 2, 12 candidates, 64 trials, `equity_score_union`, max-score replies, spread objective, uniform rack allocation, a 6,000 ms decision budget, and exact endgame threshold 6. The treatment alone enabled `--search-cooperative-movegen-deadline`.

The first treatment launch failed before game setup because the wrapper passed the wrong Python keyword. No game or JSON was produced. Its attempted seed block `20265676-20265680` was retired under the preregistered rule that any started block is consumed. A replacement block `20265731-20265735` was registered before retrying. The control used `20265681-20265685`.

| Arm | Games / result | Mean spread (95% CI) | Score rate | Wall time | Search time / decision |
|---|---:|---:|---:|---:|---:|
| Treatment, cooperative | 3–2 | +40.2 (−24.21, +104.61) | 0.60 | 2,115.4 s | 5,478.2 ms |
| Control, no cooperative traversal | 2–3 | −6.2 (−173.04, +160.64) | 0.40 | 1,516.6 s | 6,209.9 ms |

Treatment minus control was +46.4 points, approximate independent-normal 95% interval [−132.4, +225.2]. This is not a valid strength comparison: the control failed the same compute deadline by a much larger amount.

## Deadline and search diagnostics

| Metric | Treatment | Control |
|---|---:|---:|
| Search decisions | 55 | 62 |
| Cooperative movegen interruptions | 46 | 0 |
| Depth-2 cap hits | 46 (83.6%) | 37 (59.7%) |
| Full trials / depth-1 fallback trials | 31,755 / 29,429 | 47,605 / 17,291 |
| Decisions >100 ms over the 6,000 ms choose deadline | 6/55 (10.9%) | 37/62 (59.7%) |
| End-to-end decision p50 / p90 / p99 / max | 6,052 / 6,103 / 6,155 / 6,155 ms | 7,137 / 10,162 / 21,193 / 21,193 ms |
| Maximum overrun | 155.1 ms | 15,192.9 ms |

The treatment reduced search time and cut large overruns relative to the non-cooperative control. It still missed the preregistered gate: more than 1% of decisions exceeded 100 ms late, and its p99 was above 6,100 ms. The treatment screen was not crushed by spread or score rate, but a failed deadline gate blocks confirms. The control’s compute mismatch independently prevents a matched-strength claim.

## Replay and loss patterns

All five games in both arms were replayed with the panel settings and treatment flag mirrored. Replay is diagnostic; elapsed-time limits and random trial completion cause divergence.

- Treatment: 115 replay turns versus 110 live turns; 108 turn keys aligned. On 54 aligned search moves, 11 (20.4%) matched after normalizing transposed coordinate notation. Spread-after-move MAE was 31.0.
- Control: 113 replay turns versus 123 live turns; 113 turn keys aligned. On 56 aligned search moves, 7 (12.5%) matched after coordinate normalization. Spread-after-move MAE was 87.3.
- Treatment seed `20265732` lost 36 points after opponent seven-letter plays `MATERNA` (70), `OUTRIDE` (71), and `RITISES` (119), on turns 2, 8, and 20. Seed `20265733` faced `STARVER` for 92 and `bENCHES` for 71, and finished −12.
- Control seed `20265683` finished −260 after opponent `rEBAITE` (90), `RESCUIN` (84), and `CINEOLE` (83). Across the five control games, spreads ranged from −260 to +254, showing substantial seed variance.

## Provenance and disposition

- Panel JSON: `bench-external/EX-268_treatment-screen_20265731_5games.json` and `bench-external/EX-268_control-screen_20265681_5games.json`.
- Live turn logs: `traces/EX-268_treatment-screen_20265731.jsonl` and `traces/EX-268_control-screen_20265681.jsonl`.
- Replays: `traces/EX-268-treatment-screen-20265731-replay.jsonl` (115 turns) and `traces/EX-268-control-screen-20265681-replay.jsonl` (113 turns).
- HEAD was `24f491e`; the working tree was dirty, so that revision does not contain the uncommitted EX-268 implementation.
- Conditional confirms and guardrail `20265686-20265730` are retired unused. The failed-start treatment block `20265676-20265680`, control screen `20265681-20265685`, and replacement treatment screen `20265731-20265735` are consumed. Next fresh seed: `20265736`.
- No champion defaults changed. The formal rung-13 gate remains frozen at EX-182.
