# EX-242 results: information-set MCTS with hidden-rack responses

**Disposition:** treatment screen crushed; no exploration confirm; rung 13 remains blocked. The package is rejected for this search family. The hasty-cgp guardrail was non-collapsing, but it does not offset the treatment result.

## Preregistered design and implementation

EX-242 tested a shared information-set MCTS response tree with uniformly sampled opponent racks, availability-adjusted UCB (`c=0.7`), a root play → rack-legal opponent reply → root counter line, up to 512 iterations under a 6,000 ms decision cap, and the existing spread rollout utility. The feature remained default-off. The matched control was the EX-182 Rust court at 6,000 ms, 12 candidates, 64 requested trials, and `equity_score_union`. The promotion court remains frozen at EX-182 (1,200 ms, 8 requested trials).

The implementation followed the preregistered ISMCTS mechanism from Cowling, Powley, and Whitehouse (2012). A hidden-rack non-leak regression caught rack-order leakage in the expanded unseen pool; sorting that helper's pool removed the leakage. The full quality gate then passed: **452 passed, 1 skipped**. The release native build succeeded; focused ISMCTS Rust tests passed 2/2, focused Python tests passed 2/2, and `tests/test_depth2_rollout.py` passed 28/28.

## Exploration panels

| Arm | Seeds | Games | Mean spread | 95% CI | Score rate | Record | Wall time |
|---|---:|---:|---:|---:|---:|---:|---:|
| ISMCTS treatment vs simming | 20264451–55 | 5 | **−50.8** | [−175.79, +74.19] | 0.30 | 1–1–3 | 679.5 s |
| Matched EX-182 control vs simming | 20264456–60 | 5 | **−6.4** | [−48.02, +35.22] | 0.40 | 2–0–3 | 1574.1 s |
| ISMCTS guardrail vs hasty-cgp | 20264481–85 | 5 | **−0.4** | [−57.52, +56.72] | 0.60 | 3–0–2 | 316.0 s |

The treatment's five-game mean crossed the preregistered crushed boundary (mean ≤ −40), so neither registered 10-game confirm arm was run. The treatment-control screen difference is −44.4 points, descriptive only; it is not a confirm comparison. The control screen is ambiguous. No exploration result clears a ladder rung.

## Search diagnostics

| Diagnostic | Treatment | Matched control | Guardrail treatment |
|---|---:|---:|---:|
| Search decisions | 60 | 59 | 60 |
| Depth-2 cap hits | 42 (0.700) | 33 (0.559) | 49 (0.817) |
| Mean measured search time / decision | 5298 ms | 7569 ms | 5187 ms |
| ISMCTS iterations | 18,882 | 0 | 14,851 |
| ISMCTS information sets | 696 | 0 | 660 |
| Response availability counts | 79,905 | 0 | 63,090 |
| Sampled rack worlds | 14,716 | 0 | 10,691 |
| Mean root-visit entropy | 2.341 | 0 | 2.305 |
| Exact endgame solves / nodes | 2 / 1,050 | 0 / 0 | 5 / 13,008 |

The exploration treatment averaged about 343 completed iterations per strategy decision, below the 512-iteration ceiling because the time cap bound the work. The high root-visit entropy shows the search continued to distribute visits broadly among the 12 roots. The matched control's measured mean search time exceeded its nominal 6,000 ms cap; report this timing caveat when interpreting the screen difference. Treatment and guardrail search time also ran slightly over the nominal cap on average due to measurement overhead and decisions that enter through endgame/fallback paths.

## Same-seed timeline audit

All 15 games were replayed with their panel options mirrored. Replay-minus-panel final-spread differences were:

| Timeline | Turns | Replay MAE | Signed replay-minus-panel mean |
|---|---:|---:|---:|
| Treatment screen | 123 | 81.0 | −1.8 |
| Matched control screen | 122 | 63.6 | +38.8 |
| Hasty guardrail | 125 | 16.6 | +1.8 |

The five games contain high-variance single-turn swings. Examples include opponent bingoes `QUIRE` (+78) after treatment had built a lead on seed 20264453; `DEMOTION` (+74) on seed 20264455; and `INCEPTED` (+98) against treatment on guardrail seed 20264481. Endgame tile-outs also dominate late losses: treatment seed 20264451 fell 99 points on `SILESIA` at bag 0, and seed 20264452 fell 125 on `CONVERSO` at bag 0. A control replay showed `OVERHELD` (+214) on seed 20264458. These replays are diagnostics; the panel JSON remains the strength record. Replay divergence is large for the two simming arms and should not be treated as a move-for-move reconstruction.

## Commands and provenance

All panel commands ran from `mitsake/` with `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, and `PYTHONUNBUFFERED=1`. The treatment command was:

```powershell
python scripts/ex043_macondo_panel.py --experiment-id EX-242 --macondo-opponent macondo-simming --base-seed 20264451 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union --search-depth2-ismcts-rack-response --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-242_treatment_screen_20264451_5games.json --overwrite
```

The control used the same command without `--search-depth2-ismcts-rack-response`, base seed `20264456`, opponent `macondo-simming`, and output `EX-242_control_screen_20264456_5games.json`. The guardrail used the treatment flag, base seed `20264481`, opponent `macondo-hasty-cgp`, and output `EX-242_treatment_guardrail_20264481_5games.json`. Timeline commands replayed five games from each JSON with matching `--rollout-depth 2 --trials 64 --candidates 12 --ms-cap 6000`; the treatment and guardrail replay included `--search-depth2-ismcts-rack-response`.

Panel JSON records `git_revision=24f491e0f00b1419b2217c6eb2da1fdd974bd466`. The implementation and other workspace changes were dirty and uncommitted at that revision; the hash does not contain the experimental code. No code was committed.

## Decision

Reject EX-242: its treatment screen is crushed, while the same-budget control is merely ambiguous. Keep ISMCTS default-off. Do not run either confirm arm and do not promote. The hasty guardrail is only a non-collapse diagnostic. Continue the rung-13 search under the owner-approved exploration lane, registering new seeds and testing a different mechanism. Source: Cowling, Powley, and Whitehouse, [*Information Set Monte Carlo Tree Search* (2012)](https://eprints.whiterose.ac.uk/id/eprint/75048/1/CowlingPowleyWhitehouse2012.pdf).
