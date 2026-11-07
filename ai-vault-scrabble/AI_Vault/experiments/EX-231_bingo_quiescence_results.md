# EX-231 results: bingo quiescence extension

## Disposition

**Ambiguous confirm; no rung advancement.** The 20-game confirm mean was **−34.35** points (95% CI **−78.40 to +9.70**), score rate **0.30** (6–14). It does not meet significant-win or significant-loss gates. Rung 13 remains blocked.

The registered screen on seeds 20264156–20264160 was not crushed: mean **+24.6** (95% CI **−61.43 to +110.63**), score rate **0.40** (2–3). Per preregistration, this required the full confirm. Screen, confirm, and guardrail seed blocks are consumed.

## Court and intervention

The EX-182 court stayed fixed: Rust, depth 2, 1200 ms cap, 12 candidates, 8 trials, `equity_score_union`, spread objective, legacy transition, uniform rack model and allocator, exact endgame threshold 6, and score-sacrifice guard enabled. The sole intervention was `search_bingo_quiescence_extension=true`.

A trial started at depth 2. When the sampled opponent's first reply used all seven tiles while the bag remained nonempty, that trial extended through one additional opponent/our move pair. The extension did not recurse. All other lines stayed at depth 2.

## Panel results

| Seed | Screen spread | Confirm spread |
|---:|---:|---:|
| 20264156 | +132 | −17 |
| 20264157 | +127 | −138 |
| 20264158 | −24 | −46 |
| 20264159 | −32 | −126 |
| 20264160 | −80 | +116 |
| 20264161 | — | −151 |
| 20264162 | — | −32 |
| 20264163 | — | +21 |
| 20264164 | — | +106 |
| 20264165 | — | −64 |
| 20264166 | — | +62 |
| 20264167 | — | −90 |
| 20264168 | — | +172 |
| 20264169 | — | −50 |
| 20264170 | — | −106 |
| 20264171 | — | +109 |
| 20264172 | — | −50 |
| 20264173 | — | −151 |
| 20264174 | — | −148 |
| 20264175 | — | −104 |

- Screen: mean **+24.6**, standard error 43.89, 95% CI **[−61.43, +110.63]**; score rate **0.40**.
- Confirm: mean **−34.35**, standard error 22.47, 95% CI **[−78.40, +9.70]**; score rate **0.30**.
- Confirm total wall time 5,261.88 s; mean game time 263.09 s.
- Screen cap-hit fraction **0.386** (27/70 decisions); confirm cap-hit fraction **0.426** (104/244 decisions).
- Screen extension count: **892** trials across 70 decisions. Confirm extension count: **3,565** trials across 244 decisions.
- Mean search time per decision: 955.61 ms screen; 1,085.01 ms confirm.
- Full depth-2 trials / depth-1 fallback trials: screen 8,183 / 1,121; confirm 28,613 / 5,379.

The tactical extension activates regularly, but its gains did not survive confirmation. The confirm mean is negative, and the upper CI is above zero, so classify it ambiguous. There is no basis to promote it.

## Timeline forensics

Screen timeline replay completed 120 turns. Its final search spreads were +75, −74, +74, −49, and +43, versus panel spreads +132, +127, −24, −32, and −80. Confirm replay completed all 481 turns; replayed final spreads by seed were +79, +107, +74, −228, +227, −112, −24, −144, +133, −64, −10, −90, −16, −143, −42, −24, −13, −129, −81, and +24. These frequently diverge from the corresponding panel spreads in the results table, including sign changes, consistent with the known nondeterminism of the Macondo simming helper. The panel JSON remains authoritative for strength; replay rows are used only for move-pattern analysis.

The confirm loss replays show the opponent repeatedly converting seven-tile turns into large spread swings. Examples include seed 20264163's JACOBInS (88) and STEElIE (74), seed 20264169's CYCLINGS (107), and seed 20264170's dOGFISH (111). Several losses also include multiple such turns: seed 20264161's SATIRIZE (89) and SPORULE (84), and seed 20264174's POLYGENE (95) and FEINTEd (73). The added four-ply search did not reliably prevent these lines or recover after them.

The hasty-cgp guardrail completed on seeds 20264176–20264180: mean **+46.4** (95% CI **[−55.22, +148.02]**), score rate **0.80** (4–1), 60 decisions, and cap-hit **0.2667** (16/60). It did not show non-collapse. Replay completed 116 turns and ended at +176, +47, +4, +122, and −106. Replay divergence is also present here; one salient opponent bingo was EYEHOLES (95) on seed 20264177. Screen, confirm, and guardrail timelines are complete; EX-231 is closed as ambiguous with no promotion.

## Reproduction and provenance

Screen command:

```powershell
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
$env:PYTHONUNBUFFERED='1'
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-231 --macondo-opponent macondo-simming --base-seed 20264156 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --search-bingo-quiescence-extension --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-231_scrun_20264156_5games.json --overwrite
```

Confirm used the same command with `--games 20` and output path `EX-231_confirm_20264156_20games.json`. Guardrail used the same court flags with `--macondo-opponent macondo-hasty-cgp --base-seed 20264176 --games 5` and output path `EX-231_guardrail_20264176_5games.json`. Timelines: `experiments/traces/EX-231-screen-timeline.jsonl`, `EX-231-confirm-timeline.jsonl`, and `EX-231-guardrail-timeline.jsonl`, all replayed with the corresponding panel court and seeds.

JSON revision: `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the working tree was dirty, so this hash does not include EX-231. Pre-change full pytest: **438 passed, 1 skipped in 378.42s**. Post-change full pytest: **439 passed, 1 skipped in 378.92s**. Focused Python posterior/search tests passed; Rust release build succeeded; native Rust suite: **12 passed**.

Formatting note: repository-wide `cargo fmt --check` reports pre-existing formatting differences across unrelated Rust modules; no whole-crate formatting was applied.

Mechanism source: Don F. Beal, [*A Generalised Quiescence Search Algorithm*](https://doi.org/10.1016/0004-3702(90)90072-8). The Scrabble bingo trigger and one-cycle extension are original; no source code or data tables were copied.
