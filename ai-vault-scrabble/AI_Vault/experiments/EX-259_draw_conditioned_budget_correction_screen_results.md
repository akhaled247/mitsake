# EX-259 screen results — budget-corrected draw-conditioned filter

**Status:** treatment and matched-control screens complete; discovery evidence only. Rung 13 remains blocked.  
**Panel revision:** `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; worktree dirty, so the hash does not include EX-259.  
**Timelines:** `traces/EX-259-treatment-seed-block.jsonl` (133 turns), `traces/EX-259-control-seed-block.jsonl` (113 turns).

## Five-game screens

| Arm | Seeds | Wins–losses | Mean spread | 95% CI | Score rate | Wall time |
|---|---|---:|---:|---:|---:|---:|
| Draw-conditioned treatment | `20265156–20265160` | 3–2 | +51.2 | −60.3 to +162.7 | 0.60 | 1,392.9s |
| Uniform-rack control | `20265161–20265165` | 1–4 | +6.8 | −83.1 to +96.7 | 0.20 | 669.2s |

Treatment minus control was **+44.4 points**, with an approximate normal-Welch 95% CI of **−98.8 to +187.6**. Both screens are uncertain; neither clears any rung. The treatment screen passed its registered full-particle gate: **48/50 eligible updates (96.0%)** returned all 128 current-rack particles. No hidden rack information is used.

## Compute diagnostics

- Treatment: 58 decisions, 34 cap hits (`58.6%`), posterior inference `99.66s` total (`1.99s` per eligible update), effective rollout cap median `4,172ms`, p90 `6,000ms`, and measured total compute `6,604.5ms/decision`.
- Control: 61 decisions, 22 cap hits (`36.1%`), no posterior inference, measured total compute `5,271.7ms/decision`.
- The corrected cap wiring reduced the median rollout allowance by posterior time. Mean treatment compute still ran `10.1%` over the configured 6,000ms, and treatment used about `25.3%` more measured compute per decision than control because of timing overshoot and different cap-hit rates. Treat this as an explicit compute-for-strength comparison; it is not a clean equal-actual-compute result.

## Timeline patterns

Replay outcomes differ from live scores under time-budget nondeterminism; live panel JSON is authoritative.

1. Treatment seed `20265156` replay ended −15 after opponent `UNARChED` for 140; live panel was +117.
2. Treatment seed `20265159` replay ended −20 after opponent `AUGITES` 70, `CISTERN` 75, `CHORINES` 86, and `GOITERED` 74; live panel was −136.
3. Treatment seed `20265160` replay ended +8, though the opponent scored `CAnDIDS` for 100; live panel was −21.
4. Control seeds `20265162` and `20265163` replayed losses of −95 and −49 after opponent `NEOLOGIC` for 86 and `RODNEYS` for 120; live spreads were −45 and −71.
5. Control seed `20265165` replay ended +120, with `TuRNKEY` for 93; live spread was +186.

These traces show that large opponent plays remain common in both arms, and single-game replay signs often differ from live results. The five-game screen does not identify whether the posterior improves bingo defense; the registered 20-game arms will provide more discovery evidence.

## Decision

Both screens completed; treatment is not crushed and passes the registered particle-fidelity gate. Continue to the registered exploration confirms on treatment seeds `20265166–20265185` and control seeds `20265186–20265205`, run serially within their combined four-hour cap. Keep actual compute differences visible in the results. These confirms cannot promote the rung.
