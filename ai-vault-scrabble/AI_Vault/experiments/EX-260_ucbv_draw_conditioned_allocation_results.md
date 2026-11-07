# EX-260 results — UCB-V allocation over draw-conditioned racks

**Disposition:** No promotion. UCB-V treatment significantly lost to `macondo-simming`, while the matched uniform-allocation control was ambiguous. Treatment minus control was also ambiguous and negative. The exploration package is not adopted; rung 13 remains blocked.

## Preregistration and court

EX-260 tested one intervention: UCB-V root allocation versus stable `uniform_total` allocation over the fixed EX-259 draw-conditioned opponent-rack model. Both arms used Rust depth 2, top 12 `equity_score_union` roots, 48 requested trials, a 5,000ms rollout cap, and a 6,000ms maximum decision allowance. Reply evaluation, utility, transition, objective, exact endgame threshold, score-safety guard, rack likelihood, and particle budget were held fixed. This was an exploration comparison, not an EX-182 promotion trial.

The preregistration is [EX-260](EX-260_ucbv_draw_conditioned_allocation_preregistration.md). The implementation is independently adapted from the UCB-V method of Audibert, Munos, and Szepesvári; see the [primary paper](https://sites.ualberta.ca/~szepesva/papers/ucbtuned-journal.pdf). No source code or data tables were copied.

## Panels

| Arm | Seeds | Games | Record | Mean spread | 95% CI | Score rate | Wall time |
|---|---:|---:|---:|---:|---:|---:|---:|
| UCB-V treatment screen | 20265211–20265215 | 5 | 2–3 | −17.8 | −87.48 to +51.88 | .40 | 843s |
| Uniform control screen | 20265216–20265220 | 5 | 2–3 | +13.4 | −104.32 to +131.12 | .40 | 480s |
| UCB-V treatment confirm | 20265221–20265240 | 20 | 4–16 | −48.75 | −88.96 to −8.54 | .20 | 4,007s |
| Uniform control confirm | 20265241–20265260 | 20 | 6–14 | −22.95 | −61.37 to +15.47 | .30 | 4,617s |

Treatment minus control on the 20-game confirms was **−25.8 spread** (approximate Welch 95% CI **−81.41 to +29.81**). The two confirms ran serially in 8,624 seconds (2h24m), within the preregistered four-hour combined panel cap. No game was truncated. The worst single live panel game took 943.4 seconds; the Macondo helper timeout remained 1,200 seconds.

The treatment meets the preregistered significant-loss rule against Macondo (mean ≤ −8 and CI upper < 0). The control is ambiguous. The treatment-control interval includes zero, so this experiment does not establish that UCB-V allocation itself caused the treatment’s loss. Neither exploration arm clears rung 13.

## Compute and fidelity

| Arm | Mean Mitsake search time / decision | Cap-hit fraction | Draw-conditioned full updates | Inference time | Mean ESS / update | Full depth-2 trials |
|---|---:|---:|---:|---:|---:|---:|
| Treatment screen | 2,386ms | 0.000 | 47/51 (92.16%) | 106.3s | 101.1 | 2,688 |
| Control screen | 2,192ms | 0.000 | 54/56 (96.43%) | 110.5s | 97.6 | 2,784 |
| Treatment confirm | 2,356ms | 0.0252 | 204/217 (94.01%) | 430.7s | 100.6 | 10,942 |
| Control confirm | 2,131ms | 0.000 | 209/219 (95.43%) | 428.5s | 100.2 | 11,184 |

Both confirm arms passed the preregistered 90% particle-completion gate and stayed below the 6,000ms mean decision budget. The panel reports Mitsake compute but does not expose opponent per-move CPU. No opponent timeout or truncated game was recorded. The UCB-V arm used slightly more compute than its matched control; this difference was small relative to the configured allowance.

## Replay and loss audit

All 40 confirm games were replayed with the registered court settings:

- Treatment: 466 timeline turns; live/replay final spreads agreed exactly in 6/20 games. Mean absolute divergence was 52.9 points (median 31).
- Control: 497 timeline turns; exact agreement in 7/20 games. Mean absolute divergence was 47.2 points (median 26).
- Replays are diagnostic only. The divergence is large enough that individual reconstructed games cannot be treated as the original search trajectory.

Observed patterns in the treatment replay and live panel details:

1. Large opposing plays appeared early in several severe live losses. Seed 20265224 lost 208 points live; its replay first crossed −100 in the midgame and included four opponent turns scoring at least 50, including an 82-point opening play (`12G WASTERS`).
2. Some of the deepest losses were stable under replay: seed 20265232 was −150 both live and replayed, with four opponent plays scoring at least 50; its first ≤−100 point came late.
3. Other losses changed sign under replay: seeds 20265223 and 20265230 were −133 and −140 live but +58 and +75 on replay. This is evidence of harness/search nondeterminism, not a repeatable rescued line.
4. Across the treatment replay, opponent plays scoring at least 50 occurred on 54 of 235 opponent turns, including 15 opening-phase instances. Such a score threshold is a high-score proxy, not an authoritative bingo label.
5. The control replay showed the same pattern: 49 of 251 opponent turns scored at least 50, including 15 in the opening. Therefore these traces do not isolate an opponent-threat advantage from root allocation.

The replay files are [treatment trace](traces/EX-260-treatment-confirm.jsonl) and [control trace](traces/EX-260-control-confirm.jsonl). Panel JSONs are `bench-external/EX-260_treatment_confirm_20265221_20games.json` and `bench-external/EX-260_control_confirm_20265241_20games.json`.

## Gate and next step

The registered `macondo-hasty-cgp` guardrail was conditional on treatment not being clearly harmful. Since treatment met the significant-loss rule, that gate was not met and seeds 20265261–20265265 were not used. They remain reserved to the guardrail; the next fresh seed after the EX-260 registration remains 20265266.

EX-260 is closed as an ambiguous treatment-versus-control exploration with a significant loss against the target opponent. Keep UCB-V out of the champion. Continue with a newly surveyed mechanism under [`RESEARCH-EXPLORATION-POLICY.md`](../../../docs/spec/RESEARCH-EXPLORATION-POLICY.md): integrated exploration packages and the relaxed compute/time caps are allowed, while any rung clear still requires a separately preregistered significant-win confirm on the frozen EX-182 court.

## Reproducibility

- Source revision reported by all panel JSONs: `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the worktree had the ongoing uncommitted exploration implementation.
- Rust release tests passed 47/47; `maturin develop --release` succeeded; focused EX-260 tests passed 3/3; full pytest passed 484, 1 skipped. These gates ran before the panels, with no test/panel overlap.
- Exact panel commands and registered arm settings are in the preregistration. Timeline replays mirrored the arm allocator and search kwargs.
