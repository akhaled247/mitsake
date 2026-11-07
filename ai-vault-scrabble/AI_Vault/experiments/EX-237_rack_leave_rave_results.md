# EX-237 results: RAVE sharing across identical rack leaves

## Disposition

**Ambiguous confirm; no promotion. Rung 13 remains uncleared.** The registered 20-game panel mean was **−42.2 spread** (95% CI **[−86.76, +2.36]**), score rate **0.30** (6–14). It fails the significant-win gate (mean at least +8 and CI lower above zero) and does not meet the significant-loss rule because the CI upper bound is positive. The five-game screen was not crushed, so the preregistered confirm and diagnostic guardrail were run. Do not advance the ladder or retune the frozen RAVE coefficient.

## Intervention and quality gates

The sole intervention was `--search-depth2-rave-rack-leave`: share rollout evidence among sibling root candidates with the same physical 27-count rack-leave signature, using the preregistered RAVE blend only for final candidate ranking. Direct totals, trial allocation, candidate generation, reply evaluation, clock and exact-endgame threshold remained fixed. The flag remains opt-in and default-off.

Before implementation, full pytest passed **444 passed, 1 skipped (387.74s)**. Rust tests passed **20/20**; `maturin develop --release` succeeded; focused Python tests passed **46/46**; post-change full pytest passed **445 passed, 1 skipped (386.29s)**. A subsequent clean pre-change gate for the next slice passed **445 passed, 1 skipped (428.95s)**. No quality floor changed.

## Panels

| Panel | Games | Mean spread (95% CI) | W–L | Score rate | Cap hit | Full trials / depth-1 fallbacks | Shared roots / samples | Mean absolute RAVE adjustment | Exact solves / nodes / seconds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Simming screen, 20264306–10 | 5 | −19.8 [−120.98, +81.38] | 3–2 | .60 | .4262 | 7,238 / 1,042 | 581 / 13,120 | 4.9245 | 3 / 3,098 / .193 |
| Simming confirm, 20264306–25 | 20 | −42.2 [−86.76, +2.36] | 6–14 | .30 | .3117 | 28,488 / 4,512 | 2,168 / 44,784 | 5.0217 | 17 / 58,779 / 2.935 |
| Hasty diagnostic guardrail, 20264326–30 | 5 | +47.6 [−16.54, +111.74] | 3–2 | .60 | .3115 | 7,087 / 929 | 551 / 11,072 | 5.5019 | 4 / 10,183 / .673 |

The screen was eligible for confirmation because its mean was above −40 and score rate above .15. The guardrail showed no collapse; its small sample is diagnostic only. Confirm search made 247 decisions and used the 1200 ms cap on most decisions. RAVE adjusted the final candidate value by about five points on average, but this did not translate to a rung win.

## Timelines and loss patterns

Timelines contain **114 turns / 5 games** for the screen, **514 turns / 20 games** for the confirm, and **127 turns / 5 games** for the guardrail. Replay was intentionally run serially after each panel with the RAVE flag and matching court settings.

Clocked same-seed replays diverged substantially from panel results: mean absolute per-game final-spread difference was **152.0** on the screen (maximum 282), **69.5** on the confirm (maximum 175), and **55.2** on the guardrail (maximum 128). Only 4/20 confirm replays were within 20 points of their corresponding panel result. This is consistent with the harness's clock-sensitive Macondo/search nondeterminism. The panel JSON is authoritative; timelines are used to identify recurring move patterns, not to replace panel scores.

Confirm replay loss examples:

- Seed **20264324** was −232 in the panel (−57 on replay). The replay showed four opponent scoring turns that each reduced spread by at least 50: `EX` (−51, opening), `HABITED` (−76), `ERMINES` (−65), and `JEWELINg` (−68, late). Repeated opponent scoring pressure, rather than one endgame solve, dominated this trajectory.
- Seed **20264313** was −193 in the panel (−85 on replay); replay opponent plays `PREOWNED` (−70) and `SAUCepAN` (−122) caused two early large swings.
- Seed **20264323** was −134 in the panel (−123 on replay); opponent plays `PACIESt` (−87) and `PYRANOiD` (−86) caused consecutive midgame swings.
- Seed **20264306** was −123 in the panel (−29 on replay); replay showed opponent `AERATION` (−59), `ENISLES` (−71), then two late large turns. The replay's weaker final loss illustrates why panel/replay agreement cannot be assumed.
- Seed **20264318** was −200 in the panel (−66 on replay); replay's first opponent response, `GODDAMNS`, shifted spread by −76. Strong isolated shared rack-leave estimates did not model the hidden opponent rack or the opponent's tactical board response.

These high-scoring words are not labeled as bingos: the timeline records notation and score, not placed-tile count. The data supports the broader observation that several losses came from repeated 70–120 point opponent turns, but does not establish that every such turn was a bingo.

## Artifacts and reproduction

- Preregistration: [`EX-237_rack_leave_rave_preregistration.md`](EX-237_rack_leave_rave_preregistration.md)
- Screen JSON: `bench-external/EX-237_scrun_20264306_5games.json`
- Confirm JSON: `bench-external/EX-237_confirm_20264306_20games.json`
- Guardrail JSON: `bench-external/EX-237_guardrail_20264326_5games.json`
- Timelines: `traces/EX-237-screen.jsonl`, `traces/EX-237-confirm.jsonl`, `traces/EX-237-guardrail.jsonl`
- Source panel JSONs report git revision `24f491e0f00b1419b2217c6eb2da1fdd974bd466` (`24f491e`); the working tree was dirty and the revision does not contain the EX-237 implementation. No commit was made.
- Screen, confirm, and guardrail all used Rust, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, `PYTHONUNBUFFERED=1`, depth 2, 1200 ms cap, 12 candidates, 8 trials, `equity_score_union`, and `--search-depth2-rave-rack-leave`. The confirm and guardrail used the matching preregistered opponents and seed blocks.

## Next action

Close this RAVE family as an unsuccessful primary mechanism. Preserve its opt-in implementation for later analysis, but do not adjust the beta, search for a favorable seed subset, or use a screen as clearance. Register fresh seeds and move to an independent Go-derived root-parallel rollout package, targeting the confirm's 0.3117 cap-hit fraction by increasing completed independent rollout throughput under the same hard per-decision cap.
