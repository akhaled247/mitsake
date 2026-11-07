# EX-255 results — bound-guided DESPOT policy expansion

**Status:** treatment and matched-control screens complete; treatment passed the preregistered exploration continuation gate. The matched exploration confirms are authorized by EX-255 but cannot promote rung 13. The control screen was crushed. No rung promotion.

**Preregistration:** [EX-255](EX-255_bound_guided_despot_preregistration.md), with the pre-panel return-envelope amendment dated 2026-11-02.  
**Survey:** [M-270](M-270_despot_bound_guidance_survey.md).

## Code, quality gates, and court

The panel ran on dirty worktree HEAD `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the EX-255 implementation and range-envelope amendment are not represented by this commit. The full project suite passed **471 passed, 1 skipped** in 530.40 seconds after implementation. Rust release tests passed **41/41** with `PYO3_PYTHON` and `PYTHONHOME` pointed to the project venv/base interpreter. `maturin develop --release` succeeded.

Both arms used Rust, NWL23, macondo-simming, depth 2, 12 candidates, 64 scenarios, equity_score_union, 6,000 ms per decision, exact-endgame threshold 6, uniform racks, max-score replies, legacy rollout utility, flat clock, and the score-sacrifice guard. Treatment used `search_depth2_objective=despot_bound`; control used `spread`. The five-game screens ran serially; no pytest process overlapped either panel.

## Five-game screens

| Arm | Seeds | Mean spread | 95% CI | Score rate | Cap hits | Full / fallback trials | Wall |
|---|---:|---:|---:|---:|---:|---:|---:|
| DESPOT-bound treatment | 20264976–20264980 | −7.6 | −61.6 to +46.4 | 0.20 (1–4) | 38/57 (0.6667) | 39,151 / 5 | 1,425.2 s |
| Spread control | 20264981–20264985 | −81.6 | −127.8 to −35.4 | 0.00 (0–5) | 34/54 (0.6296) | 42,557 / 16,963 | 2,113.3 s |

The treatment minus control difference is **+74.0 spread**, with an approximate independent-arm Welch 95% CI of **−9.6 to +157.6** (SE 36.3, df 7.8). This is discovery evidence from two five-game screens and does not clear rung 13. The treatment meets the preregistered continuation thresholds: mean above −40, score rate above .15, and bound-coverage fidelity in 50/55 policy decisions (90.9%). It had zero invalid bound returns. The control screen meets the preregistered crushed definition (mean ≤−40 and score rate ≤.15); the protocol conditions continuation on treatment performance and fidelity, so the separate 10-game exploration confirms remain eligible.

Treatment bound diagnostics: 39,151 expansions, 2,239 updates, zero prunes, zero invalid returns; mean lower/upper/gap `−77,267.912 / +78,473.841 / 155,741.753`. The very wide intervals did not prune any candidate. This limits evidence that the registered pruning mechanism engaged; the paired confirms will show whether its cap-time ordering still helps. Treatment policy fidelity was present on 50/55 DESPOT policy decisions; two or more candidates each had at least 16 complete scenarios on those decisions.

## Panel JSON and exact commands

- Treatment: `bench-external/EX-255_treatment_screen_20264976_5games.json`
- Control: `bench-external/EX-255_control_screen_20264981_5games.json`
- Treatment command: `python scripts/ex043_macondo_panel.py --experiment-id EX-255 --macondo-opponent macondo-simming --base-seed 20264976 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union --search-depth2-objective despot_bound --search-exact-endgame-tile-threshold 6 --search-opponent-rack-model uniform --search-reply-eval max_score --search-rollout-utility legacy --json-out ../ai-vault-scrabble/AI_Vault/experiments/bench-external/EX-255_treatment_screen_20264976_5games.json --overwrite`
- Control command: same, with `--base-seed 20264981`, `--search-depth2-objective spread`, and output `EX-255_control_screen_20264981_5games.json`.

## Ten-game exploration confirms

| Arm | Seeds | Mean spread | 95% CI | Score rate | Cap hits | Full / fallback trials | Wall |
|---|---:|---:|---:|---:|---:|---:|---:|
| DESPOT-bound treatment | 20264986–20264995 | −90.8 | −140.4 to −41.2 | 0.10 (1–9) | 73/114 (0.640) | 87,307 / 7 | 3,780.1 s |
| Spread control | 20264996–20265005 | +10.1 | −71.3 to +91.5 | 0.50 (5–5) | 78/122 (0.639) | 94,600 / 36,664 | 3,011.7 s |

Treatment minus control is **−100.9 spread**, with approximate independent-arm Welch 95% CI **−204.5 to +2.7** (SE 48.6, df 14.9). The treatment is a significant loss against macondo-simming on this exploration confirm because its arm CI upper bound is below zero; it does not clear rung 13. The matched treatment-control interval is wide and includes zero, so the screen's apparent +74.0 gap did not replicate. Bound diagnostics over the treatment confirm: 87,307 expansions, 5,008 updates, zero prunes, zero invalid returns; mean lower/upper/gap `−73,311.398 / +74,227.980 / 147,539.378`. The confidence bounds remained too wide to prune. Fidelity coverage passed on 104/111 policy decisions (93.7%).

## Hasty guardrail

The registered hasty-cgp diagnostic on seeds 20265006–20265010 completed 2–3: mean spread **+6.6** (95% CI **−116.9 to +130.1**), score rate **0.40**, cap hits **26/56 (0.464)**, with 46,550 full trials and 3 fallbacks. It shows no collapse on this five-game diagnostic block. The guardrail does not offset the significant loss to macondo-simming.

## Same-seed replay forensics

Replayed all 35 completed games with mirrored objective/court settings; no replay was run alongside pytest. Timeline JSONL files:

- `traces/EX-255-treatment-screen.jsonl` — 111 turns, 5 games.
- `traces/EX-255-control-screen.jsonl` — 107 turns, 5 games.
- `traces/EX-255-treatment-confirm.jsonl` — 234 turns, 10 games.
- `traces/EX-255-control-confirm.jsonl` — 228 turns, 10 games.
- `traces/EX-255-hasty-guardrail.jsonl` — 118 turns, 5 games.

Replay versus live spread was exact on 2/5 treatment-screen, 1/5 control-screen, 2/10 treatment-confirm, 0/10 control-confirm, and 3/5 guardrail games. Mean absolute spread divergence was 37.6, 37.4, 53.5, 89.1, and 2.2 points respectively. Replays are diagnostic only; the live panel outcomes above remain authoritative. This confirms substantial Macondo wall-clock nondeterminism on `macondo-simming`, with closer replay agreement on hasty-cgp.

Loss patterns visible in the treatment-confirm timelines:

1. Early large scoring concessions occurred in several losses. In seed 20264986, the replayed opponent scored 98 with `DIVINERS` on turn 1 and 57 with `VOX` on turn 3; the replay ended −248 versus live −143.
2. Some losses came from repeated high-scoring replies rather than one terminal mistake. Seed 20264987 (live and replay both −213) conceded 75 (`BROIEST`), 84 (`POLYnYi`), 63 (`NANOWATT`), and 110 (`UNJOINTS`) over the game.
3. Midgame scoring continued after early damage. In seed 20264990, the replayed opponent scored 81, 70, and 70 early, then 80 with five tiles left; replay ended −185 versus live −128.
4. A few game-level outcomes moved substantially between live and replay. Seed 20264994 was −26 live and −166 on replay, with replayed opponent scores 94, 76, and 82. Seed 20264991 moved from −174 live to −93 replay. These examples should not be treated as move-for-move explanations of the live spreads.

The mechanism did not prune a candidate on any treatment decision: 87,307 expansions, 5,008 updates, zero prunes, zero invalid returns. Its mean confidence gap remained about 147,539 points in the confirm. Cap hits were 73/114 (0.640), close to the control's 78/122 (0.639). Thus the registered Hoeffding bound was valid but too loose at this sample budget to drive pruning or materially reduce cap pressure. Do not retune the bound from these outcomes; reject this package as a primary strength mechanism.

## Exact replay commands

All commands used the project venv with `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, and `PYTHONUNBUFFERED=1`:

```text
python scripts/game_timeline_replay.py --panel-json <panel-json> --timeline-id <timeline-id> --jsonl-out <timeline-jsonl> --max-games <5-or-10> --rollout-depth 2 --trials 64 --candidates 12 --ms-cap 6000 --exact-endgame-tile-threshold 6 --depth2-objective <despot_bound-or-spread> --opponent-rack-model uniform --overwrite
```

Each panel JSON path, timeline ID, and output path are listed above. The hasty guardrail replay used `EX-255_hasty_guardrail_20265006_5games.json`, timeline ID `EX-255-hasty-guardrail`, and the treatment objective.

The next fresh seed remains 20265011; no seed block has been reused.
