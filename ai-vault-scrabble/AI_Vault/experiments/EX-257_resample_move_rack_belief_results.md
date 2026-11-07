# EX-257 results — resample-move public rack posterior

**Status:** fidelity failure; exploration only. Rung 13 remains blocked.  
**Git revision recorded by panel:** `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the worktree was dirty, so this revision does not contain the EX-257 implementation.  
**Panel artifact:** `bench-external/EX-257_treatment_scrun_20265046_5games.json`  
**Timeline artifact:** `traces/EX-257-treatment-seed-block.jsonl` (121 turns, all five seeds)

## Result

Treatment seeds `20265046–20265050` finished all five games in 1,087.4 seconds. Mitsake scored 2 wins and 3 losses (score rate `0.40`); mean spread was **−2.0** with **95% CI [−93.3, +89.3]**. This screen does not promote a rung.

The preregistered fidelity gate failed: resample-move completed rejuvenation on **11/57 eligible updates (19.3%)**, below 80%. Therefore the conditional control, treatment/control exploration confirms, and guardrail were not run. The mean spread is descriptive only; this is not a crushed classification under the five-game strength rule.

## Compute and inference diagnostics

- Search decisions: `62`; depth-2 cap hits: `52` (`0.8387`).
- Mean measured Mitsake compute: `8,398.9 ms/decision`; inference consumed `219.89 s` total, about `3.86 s` per eligible update against a `4,000 ms` inference deadline.
- Effective rollout cap: median `1,981 ms`, p90 `2,826 ms` after inference time was subtracted from the `6,000 ms` decision allowance.
- Posterior fallbacks: `5`, all `no_previous_action` at the first decision of each game; all 57 observed-play updates produced a posterior.
- Resample-move proposals: `4,449` attempted, `1,789` accepted (`40.2%`). Mean unique rack count fell from `72.0` before rejuvenation to `54.3` after. Mean ESS rose from `82.7` to `93.2`.
- Exact tile accounting and public-only inference passed focused tests. Tiny-bag exhaustive edge-flow tests verified detailed balance. Full pytest passed: `478 passed, 1 skipped`; Rust release tests passed `45/45`; `maturin develop --release` succeeded.

The dominant fidelity issue is compute: nearly every update reached the 4-second limit before all proposals and posterior refill transitions finished. The MH step increased ESS modestly but did not restore unique rack diversity. Total observed compute also exceeded the nominal decision allowance despite reducing the rollout cap; this is an explicit compute-for-inference cost, not an official-court strength result.

## Forensic patterns

Same-seed timelines can diverge from live panel outcomes because both agents are time-budgeted; the live JSON remains authoritative.

1. Opponent high-score turns repeatedly reversed or widened deficits in the replay: seed `20265046` plays `STUcCOES` for 80 and `OVERTASK` for 98; seed `20265047` `FLORINs` for 106; seed `20265048` `RANSACK` for 88, `BELCHER` for 93, and `ARIsTAe` for 83; seed `20265049` `RESAWED` for 80 and `ANTiQUED` for 124.
2. EX-257 inference consumed about four seconds on most search turns, leaving a median rollout cap near two seconds. Depth-2 cap hits remained high at 83.9%, and the screen did not establish that the added inference catches the opponent's bingo turns.
3. The one positive live result at `20265050` (+128) did not offset losses at `20265047` (−121) and `20265048` (−85); the complete screen mean stayed −2.0 with a wide CI.
4. Rejuvenation was incomplete on 46 of 57 eligible updates. In completed and partial updates, unique rack count declined after resampling/moves, so the implemented swap did not deliver the intended diversity improvement within the deadline.

## Decision and seed disposition

EX-257 is closed for fidelity failure. Do not promote or tune this result. Retire the unused EX-257 control (`20265051–20265055`), treatment confirm (`20265056–20265075`), control confirm (`20265076–20265095`), and guardrail (`20265096–20265100`) reservations; none may be recycled. The next fresh seed starts at `20265101`.

The next experiment must replace the expensive prior-plus-MH pipeline with a distinct proposal mechanism. Formal rung promotion still requires a locked package and a fresh EX-182 confirm with mean spread at least `+8` and 95% CI lower bound above `0`.
