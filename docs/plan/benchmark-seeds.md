# Benchmark seed registry

Strength panels use `match_eval` convention: game *i* uses `seed = base_seed + i` for `i` in `0 … games-1`.

## Rules

- Do **not** claim champion promotion or SC-1 success on **forbidden** seeds below.
- New `EX-###` preregistrations must name a **held-out** `base_seed` from this file or register a new block here first.
- Document `base_seed`, `games`, lexicon, and git `HEAD` in every match JSON / results md.

## Primary held-out panel (P0 baseline)

| Field | Value |
| --- | --- |
| `base_seed` | `20261601` |
| `games` | `40` |
| Game seeds | `20261601` … `20261640` |
| Lexicon | ENABLE (default) |
| Agents | `search` vs `heuristic` (champion defaults) |

## Forbidden / overfit seeds

Do not use these for **new** adoption or held-out strength claims (vault history).

| Seed or range | Reason |
| --- | --- |
| `20261010` | HY-001, EX-011–EX-016, EX-019 control; do not rerun for HY-016 |
| `20261050` | EX-020 timing probe |
| `20261120` | EX-021 / EX-026 audit |
| `20261160` | EX-022 lead floor; do not refit `T` on related seeds |
| `20261130`, `20261150` | EX-022 family — do not refit |
| `20261210` – `20261260` | EX-023 / EX-025 flip experiments |
| `20261310` | EX-027 runtime gate |
| `20261431` – `20261448` | EX-031; do not reuse |

Add new blocks below as panels are registered (e.g. `20261641` for the next 40-game panel).

## Reserved next block

| `base_seed` | `games` | Notes |
| --- | --- | --- |
| `20261641` | `40` | Reserved for EX-036+ treatment panels after P0 baseline |

## EX-042 OSS panel (Macondo / SC-2)

| Field | Value |
| --- | --- |
| `base_seed` | `20261681` |
| `games` | `20` |
| Game seeds | `20261681` … `20261700` |
| Prefix kill | First 10 games (`20261681`–`20261690`): stop if mean spread ≤ 0 vs external |
| Lexicon | ENABLE (`enable1`) |
| Prereg | `AI_Vault/experiments/EX-042_oss_macondo_preregistration.md` |

## EX-043 CGP protocol smoke + prefix

| Field | Value |
| --- | --- |
| Smoke `base_seed` | `20261701` (`20261701`–`20261703`) |
| Prefix `base_seed` | `20261711` (`20261711`–`20261720`) |
| Prereg | `EX-043_macondo_cgp_protocol_preregistration.md` |

## EX-044 simulation budget (heuristic panel / SC-INT)

| Field | Value |
| --- | --- |
| `base_seed` | `20261721` |
| Runtime probe | 4 games (`20261721`–`20261724`) |
| Prefix | 10 games (`20261721`–`20261730`) |
| Main | 40 games (`20261721`–`20261760`) |
| Lexicon | ENABLE |
| Agents | `search` vs `heuristic`; control 6×4 vs treatment 8×6 + `pair_trial_samples` |
| Prereg | `AI_Vault/experiments/EX-044_simulation_budget_preregistration.md` |

## EX-045 depth-2 rust (SC1-close / HY-045)

| Field | Value |
| --- | --- |
| `base_seed` | `20261761` |
| Profile | Three fixtures (`profile_search_three_positions.py`); no match seeds |
| Runtime probe | 4 games (`20261761`–`20261764`) |
| Prefix | 10 games (`20261761`–`20261770`) |
| Main | 40 games (`20261761`–`20261800`) |
| Lexicon | ENABLE |
| Agents | `search` vs `heuristic`; control depth 1 vs treatment depth 2 (champion budget 6×4) |
| Engine | `SCRABBLE_ENGINE=rust` required |
| Prereg | `AI_Vault/experiments/EX-045_depth2_rust_preregistration.md` |

## EX-047 depth-2 lowered cap (treatment only / P1-resume)

| Field | Value |
| --- | --- |
| `base_seed` | `20261801` |
| Runtime probe | 4 games (`20261801`–`20261804`) |
| Prefix | 10 games (`20261801`–`20261810`) |
| Main | 40 games (`20261801`–`20261840`) |
| Lexicon | ENABLE |
| Agents | `search` vs `heuristic`; control depth 1 @ 2500 ms vs treatment depth 2 @ **1200 ms** cap |
| Engine | `SCRABBLE_ENGINE=rust` required |
| Prereg | `AI_Vault/experiments/EX-047_depth2_cap_rust_preregistration.md` |

## EX-048 OSS baseline remeasure (rust champion)

| Field | Value |
| --- | --- |
| Prefix `base_seed` | `20261851` (`20261851`–`20261860`) |
| Opponent | Macondo HASTY (EX-043 protocol) |
| Main `base_seed` | `20261871` (`20261871`–`20261890`) |
| Prereg | `AI_Vault/experiments/EX-048_oss_baseline_rust_preregistration.md` |

## EX-049 Macondo confirmation (S3-MAC)

| Field | Value |
| --- | --- |
| `base_seed` | `20261901` |
| `games` | 40 |
| Game seeds | `20261901` … `20261940` |
| Opponent | Macondo HASTY (EX-043 protocol) |
| Engine | `SCRABBLE_ENGINE=rust` |
| Prereg | `AI_Vault/experiments/EX-049_macondo_confirm_preregistration.md` |

## S4 Macondo ladder panels (post EX-049)

| Field | Value |
| --- | --- |
| First probe `base_seed` | `20261941` (`20261941` … `20261950` for 10-game prefix) |
| EX-052 level1 common | `20261951` (`20261951` … `20261960` for 10-game prefix) |
| EX-053 level2 common | `20261961` … `20261970` |
| EX-054 level3 common | `20261971` … `20261980` |
| EX-055 level4 common | `20261981` … `20261990` |
| EX-056 level1 prob | `20261991` … `20262000` |
| EX-057 level2 prob | `20262001` … `20262010` |
| EX-058 level3 prob | `20262011` … `20262020` |
| EX-059 level4 prob | `20262021` … `20262030` |
| EX-060 level5 prob | `20262031` … `20262040` |
| EX-061 simming | `20262041` … `20262050` |
| EX-062 simming no-eg | `20262051` … `20262060` |
| EX-063 simming infer | `20262061` … `20262070` |
| EX-064 simming infer no-eg | `20262071` … `20262080` |
| EX-065 fast-ml (S4-TOP) | `20262081` … `20262090` |
| EX-050 depth-2 SC-RUN probe | `20262101` … `20262104` (4-game timing) |
| EX-068 level5 re-probe (trials=8) | `20262091` … `20262100` |
| EX-050 prefix (heuristic) | `20262111` … `20262120` |
| EX-069 level5 depth-2 re-probe | `20262121` … `20262130` |
| EX-070 P0 rust remeasure | `20261601` … `20261640` (confirmatory; same block as P0) |
| EX-071 trials=8 vs 4 (heuristic panel) | probe `20262131`–`20262134`; prefix 10 / main 40 from `base_seed` `20262131` (`20262131`–`20262170`) |
| EX-072 depth-2 knob (reserved) | `20262171` … `20262180` (register before prereg; after EX-071 block) |
| EX-070 Macondo level5 stress (P2 E-8) | `20262181` … `20262190` |
| EX-080 MITSAKE depth compare (level5-prob) | `20262191` … `20262200` (paired d1/d2 prefix) |
| MITSAKE-STRONGEST simming+ ladder | `20262201` … (reserve +10 per EX-081+) |
| NWL23 ladder / EX-090+ (post infra) | Block starts `20262231`; +10 games between registered EX panels (see rows below) |

## NWL23 P0 guardrail (EX-090)

| Field | Value |
| --- | --- |
| `base_seed` | `20262231` |
| `games` | `40` |
| Game seeds | `20262231` … `20262270` |
| Lexicon | NWL23 (`lexicons/nwl23.txt`, default) |
| Agents | `search` vs `heuristic` (champion defaults, rust) |
| Prereg | `AI_Vault/experiments/EX-090_nwl23_p0_guardrail_preregistration.md` |

## NWL23 depth compare (EX-091)

| Field | Value |
| --- | --- |
| `base_seed` | `20262271` |
| `games` | `10` (paired d1/d2) |
| Game seeds | `20262271` … `20262280` |
| Opponent | `macondo-level5-prob` |
| Prereg | `AI_Vault/experiments/EX-091_nwl23_depth_compare_preregistration.md` |

## NWL23 S4 fast ladder (EX-092–EX-096)

| EX | Opponent | `base_seed` | Prefix games |
| --- | --- | --- | --- |
| EX-092 | `macondo-hasty` | `20262281` | 10 (`20262281`–`20262290`) |
| EX-093 | `macondo-no-leave` | `20262291` | 10 |
| EX-094 | `macondo-level1-common` | `20262301` | 10 |
| EX-094 | `macondo-level2-common` | `20262311` | 10 |
| EX-094 | `macondo-level3-common` | `20262321` | 10 |
| EX-094 | `macondo-level4-common` | `20262331` | 10 |
| EX-095 | `macondo-level1-prob` | `20262341` | 10 |
| EX-095 | `macondo-level2-prob` | `20262351` | 10 |
| EX-095 | `macondo-level3-prob` | `20262361` | 10 |
| EX-095 | `macondo-level4-prob` | `20262371` | 10 |
| EX-096 | `macondo-level5-prob` | `20262381` | 10 (`20262381`–`20262390`) |
| EX-097 | `macondo-hasty` re-probe | `20262391` | 10 (`20262391`–`20262400`) |
| EX-098 | `macondo-hasty` depth-2 improve | `20262401` | 10 (`20262401`–`20262410`) |
| EX-099 | `macondo-hasty-cgp` formal rung 1 (D-NWL23-HASTY-ORACLE B) | `20262411` | 10 (`20262411`–`20262420`) |
| EX-100 | `macondo-hasty-cgp` Track B trials=8 re-probe (post EX-099) | `20262421` | 10 (`20262421`–`20262430`) |
| EX-101 | `macondo-hasty-cgp` rollout `equity_minus_reply_score` (post EX-100) | `20262431` | 10 (`20262431`–`20262440`) |
| EX-102 | `macondo-hasty-cgp` reply `max_equity` (post EX-101) | `20262441` | 10 (`20262441`–`20262450`) |
| EX-103 | `macondo-hasty-cgp` reply `max_equity` confirm prefix | `20262451` | 10 (`20262451`–`20262460`) |
| EX-104 | `macondo-hasty-cgp` reply `max_equity` main (20 games) | `20262461` | 20 (`20262461`–`20262480`) |
| EX-105 | `macondo-hasty-cgp` klv2-aligned rollout (post leave-table fix) | `20262481` | 10 (`20262481`–`20262490`) |
| EX-106 | `macondo-hasty-cgp` depth-2 @ 1200 ms (klv2 Python rollout) | `20262491` | 10 (`20262491`–`20262500`) |
| EX-112 | `macondo-hasty-cgp` Rust klv2 champion re-probe | `20262601` | 10 (`20262601`–`20262610`) |
| EX-113 | `macondo-hasty-cgp` `max_equity` + Rust klv2 | `20262611` | 10 (`20262611`–`20262620`) |
| EX-114 | `macondo-hasty-cgp` NWL23 no-exposure equity alignment | `20262621` | 10 (`20262621`–`20262630`) |
| EX-115 | `macondo-hasty-cgp` `max_equity` post EX-114 | `20262631` | 10 (`20262631`–`20262640`) |
| EX-121 | dual candidate pool `equity_score_union` | `20262721` | 10 (`20262721`–`20262730`) |
| EX-122 | equity-static `equity_lead_floor=1e9` (rung 1 clear) | `20262731` | 10 (`20262731`–`20262740`) |
| EX-123 | equity-static confirm | `20262741` | 10 (`20262741`–`20262750`) |
| EX-124 | equity-static 20-game main | `20262751` | 20 (`20262751`–`20262770`) |
| Rule | New block per probe / improvement re-test; do not reuse `20261901`–`20261940` for adoption claims |
| Opponent | `--macondo-opponent` from `LADDER_ORDER` in `benchmark-opponents.md` |
| Spec | `docs/spec/strength-phase-s4-macondo-ladder.md` |
