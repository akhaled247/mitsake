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
| EX-125 | formal rung 2 `macondo-no-leave`, equity-static court | `20262771` | 10 (`20262771`–`20262780`) |
| EX-126 | rung 2 confirm (post EX-125 ambiguous) | `20262781` | 10 (`20262781`–`20262790`) |
| EX-128 | formal rung 4 `macondo-level1-common`, equity-static court | `20262801` | 10 (`20262801`–`20262810`) |
| EX-129 | formal rung 5 `macondo-level2-common` | `20262811` | 10 (`20262811`–`20262820`) |
| EX-130 | formal rung 6 `macondo-level3-common` | `20262821` | 10 (`20262821`–`20262830`) |
| EX-131 | formal rung 7 `macondo-level4-common` | `20262831` | 10 (`20262831`–`20262840`) |
| EX-132 | formal rung 8 `macondo-level1-prob` | `20262841` | 10 (`20262841`–`20262850`) |
| EX-133 | formal rung 9 `macondo-level2-prob` | `20262851` | 10 (`20262851`–`20262860`) |
| EX-134 | formal rung 10 `macondo-level3-prob` | `20262861` | 10 (`20262861`–`20262870`) |
| EX-135 | formal rung 11 `macondo-level4-prob` | `20262871` | 10 (`20262871`–`20262880`) |
| EX-136 | formal rung 12 `macondo-level5-prob` | `20262881` | 10 (`20262881`–`20262890`) |
| EX-137 | rung 11 confirm `macondo-level4-prob` | `20262891` | 10 (`20262891`–`20262900`) |
| EX-138 | rung 12 confirm `macondo-level5-prob` | `20262901` | 10 (`20262901`–`20262910`) |
| EX-139 | rung 12 second confirm | `20262911` | 10 (`20262911`–`20262920`) |
| EX-140 | rung 12 improvement dual pool + equity-static | `20262921` | 10 (`20262921`–`20262930`) |
| EX-141 | rung 12 champion rollout (no equity floor) | `20262931` | 10 (`20262931`–`20262940`) |
| EX-142 | rung 12 main 20g equity-static | `20262941` | 20 (`20262941`–`20262960`) |
| EX-143 | rung 12 main 20g `equity_score_union`, equity-static court | `20262961` | 20 (`20262961`–`20262980`) |
| EX-144 | rung 12 improvement `search_candidates=8`, equity-static court | `20262981` | 10 (`20262981`–`20262990`) |
| EX-145 | rung 12 main 20g `search_candidates=8`, equity-static court | `20262991` | 20 (`20262991`–`20263010`) |
| EX-146 | rung 12 level-5 court amend (union + k=8) 20g | `20263011` | 20 (`20263011`–`20263030`) |
| EX-148 | rung 12 depth-2 @ 1200 ms, no equity floor vs `macondo-level5-prob` | `20263051` | 10 (`20263051`–`20263060`) |
| EX-149 | EX-148 main extension (if ambiguous) | `20263061` | 20 (`20263061`–`20263080`) |
| EX-150 | level5_mix reply rollout vs level5-prob | `20263081` | 10 (`20263081`–`20263090`) |
| EX-151 | depth-2 @ 1200 ms + candidates=8 vs level5-prob | `20263091` | 10 (`20263091`–`20263100`) |
| EX-152 | EX-151 confirm | `20263101` | 10 (`20263101`–`20263110`) |
| EX-153 | rung 13 `macondo-simming`, EX-151 court | `20263111` | 10 (`20263111`–`20263120`); SC-RUN `20263111`–`20263114` |
| EX-154 | rung 14 `macondo-simming-no-eg` | `20263121` | 10 (`20263121`–`20263130`) |
| EX-155 | rung 15 `macondo-simming-infer` | `20263131` | 10 (`20263131`–`20263140`) |
| EX-156 | rung 16 `macondo-simming-infer-no-eg` | `20263141` | 10 (`20263141`–`20263150`) |
| EX-157 | rung 17 `macondo-fast-ml` | `20263151` | 10 (`20263151`–`20263160`) |
| EX-158 | rung 18 `macondo-elite` | `20263161` | 10 (`20263161`–`20263170`); confirm block `20263171+` if prereg allows |
| EX-159 | rung 13 improve: ms cap 1800 vs `macondo-simming` | `20263171` | SC-RUN only (crushed); prefix **not run** |
| EX-160 | rung 13 improve: trials=8 vs `macondo-simming` | `20263181` | SC-RUN only (crushed **−50.3**) |
| EX-161 | `level5_mix` vs simming | — | **HALTED** (depth-2 incompatible) |
| EX-162 | rung 13 improve: union pool vs simming | `20263201` | SC-RUN `20263201`–`20263204`; prefix `20263201`–`20263210` |
| EX-163 | rung 13 confirm: EX-162 union court vs simming | `20263211` | 10 (`20263211`–`20263220`); SC-RUN `20263211`–`20263214` |
| EX-164 | rung 13 package: depth-1 + `level5_mix` vs simming | `20263221` | 10 (`20263221`–`20263230`); SC-RUN `20263221`–`20263224` |
| EX-165 | union + `ms_cap` 1800 vs simming | `20263231` | SC-RUN `20263231`–`20263234`; prefix `20263231`–`20263240` if SC-RUN PASS |
| EX-166 | union + `trials=8` vs simming | `20263241` | SC-RUN `20263241`–`20263244`; prefix `20263241`–`20263250` if SC-RUN PASS |
| EX-167 | union + `candidates=12` vs simming | `20263251` | SC-RUN `20263251`–`20263254`; prefix `20263251`–`20263260` if SC-RUN PASS |
| EX-168 | union + `ms_cap` 1500 vs simming | `20263261` | SC-RUN `20263261`–`20263264`; prefix `20263261`–`20263270` if SC-RUN PASS |
| EX-169 | depth-1 union baseline (no depth-2) vs simming | `20263271` | SC-RUN `20263271`–`20263274`; prefix `20263271`–`20263280` if SC-RUN PASS |
| EX-170 | union + `trials=6` vs simming | `20263281` | SC-RUN `20263281`–`20263284`; prefix `20263281`–`20263290` if SC-RUN PASS |
| EX-171 | confirm EX-166 (union + trials=8) vs simming | `20263301` | SC-RUN `20263301`–`20263304`; confirm 10 (`20263301`–`20263310`) if SC-RUN PASS |
| EX-172 | EX-171 main 20g (ambiguous branch only) | `20263311` | 20 (`20263311`–`20263330`) |
| EX-173 | backup confirm EX-165 (ms 1800) vs simming | `20263331` | SC-RUN `20263331`–`20263334`; confirm 10 (`20263331`–`20263340`) if SC-RUN PASS |
| EX-174 | optional: union + trials=6 probe (M-56) | `20263341` | SC-RUN `20263341`–`20263344` only if contingency tree reaches M-56 |
| EX-178 | rust union depth-2 SC-RUN vs simming | `20263351` | SC-RUN `20263351`–`20263354` |
| EX-179 | union + trials=12 SC-RUN vs simming | `20263361` | SC-RUN `20263361`–`20263364` |
| EX-178 | rust union confirm + main | `20263351` / `20263371` | confirm 10 (`20263351`–`20263360`); main 20 (`20263371`–`20263390`) if ambiguous |
| EX-180 | rust union confirm retry (EX-178 court) | `20263391` | SC-RUN `20263391`–`20263394`; confirm 10 (`20263391`–`20263400`) if SC-RUN mean **> −40** |
| EX-181 | rust union + ms cap **1800** (iso-wall POMDP) | `20263401` | SC-RUN `20263401`–`20263404`; confirm 10 if SC-RUN mean **> −40** |
| EX-182 | rust union + candidates **12** | `20263411` | SC-RUN `20263411`–`20263414`; confirm 10 if SC-RUN mean **> −40** |
| EX-184 | EX-182 court main 20g vs simming | `20263421` | main 20 (`20263421`–`20263440`) — frozen EX-182 kwargs |
| EX-185 | EX-182 court + `level5_mix` reply (depth-2 package) | `20263451` | SC-RUN `20263451`–`20263454` only (M-93) |
| EX-186 | EX-182 court + ms cap **1500** | `20263461` | SC-RUN `20263461`–`20263464` (M-96) |
| EX-187 | EX-182 court vs `macondo-simming-infer` (diagnostic) | `20263471` | SC-RUN `20263471`–`20263474` (M-97) — register before panel |
| EX-188 | EX-182 + `depth2_equity_gap_max` (M-102) | `20263481` | SC-RUN `20263481`–`20263484` — prereg before panel |
| EX-189 | EX-185 court 10g confirm (owner-gated) | `20263491` | `20263491`–`20263500` — **no JSON until owner OK** (M-103) |
| EX-190 | EX-182 court + **`trials=10`** vs `macondo-hasty-cgp` (M-114) | `20263501` | SC-RUN 4g `20263501`–`20263504`; confirm 10 (`20263501`–`20263510`) if SC-RUN mean **> −40** — `EX-190_nwl23_hasty_cgp_trials10_preregistration.md` |
| EX-190-D | Engine core v2 — simming diagnostic (optional M-115) | `20263511` | SC-RUN 4g `20263511`–`20263514` vs `macondo-simming` only if non-simming SC-RUN not crushed |
| EX-191 | EX-182 + rust **`depth2_equity_gap_max=10.0`** vs `macondo-simming` (M-125) | `20263521` | SC-RUN 4g `20263521`–`20263524`; confirm 10 (`20263521`–`20263530`) if SC-RUN mean **> −40** — prereg before panel |
| EX-192 | EX-182 + **`level5_mix`** reply on rust depth-2 vs simming (M-126) | `20263531` | SC-RUN 4g `20263531`–`20263534`; confirm 10 (`20263531`–`20263540`) if SC-RUN mean **> −40** — only if M-122 **go** |
| M-128 | EX-182 guardrail vs `macondo-hasty-cgp` (no adoption) | `20263541` | 4g `20263541`–`20263544` — `M-128_hasty_cgp_guardrail_preregistration.md` |
| EX-194 | EX-185 court + ms cap **2000** vs `macondo-simming` (owner diagnostic) | `20263551` | 4g `20263551`–`20263554` — `EX-194_ex185_ms2000_owner_diagnostic_preregistration.md` |
| EX-195 | EX-182 rust court + ms cap **2000** vs `macondo-simming` (owner diagnostic) | `20263561` | 4g `20263561`–`20263564` — `EX-195_ex182_ms2000_owner_diagnostic_preregistration.md` |
| EX-196 | Post–slice C **EX-182** rust vs `macondo-simming` (M-134/M-135) | `20263571` | SC-RUN **5g** `20263571`–`20263575`; confirm 10 (`20263571`–`20263580`) if SC-RUN mean **> −40** — `EX-196_nwl23_ex182_throughput_scrun_preregistration.md` |
| M-136 | EX-182 guardrail vs `macondo-hasty-cgp` post–slice C (M-136) | `20263576` | **5g** `20263576`–`20263580` — `M-136_hasty_cgp_guardrail_preregistration.md` |
| EX-197 | EX-182 rust + M-99 fit **`depth2_equity_gap_max=8.0`** vs `macondo-simming` (M-141) | `20263581` | SC-RUN **5g** `20263581`–`20263585`; confirm 10 (`20263581`–`20263590`) if SC-RUN mean **> −40** — `EX-197_nwl23_m99_gap8_scrun_preregistration.md` |
| EX-198 | EX-182 rust + **match-margin rollout bias** (`search_match_margin_weight`) vs `macondo-simming` (M-164) | `20263591` | SC-RUN **5g** `20263591`–`20263595`; confirm 10 (`20263591`–`20263600`) if SC-RUN mean **> −40** — prereg in M-164 |
| EX-199 | EX-182 + EX-198 engineering + **`search_depth2_trial_rebalance_top_k`** vs `macondo-simming` (M-166) | `20263601` | SC-RUN **5g** `20263601`–`20263605`; confirm 10 (`20263601`–`20263610`) if SC-RUN mean **> −40** — prereg in M-166 |
| M-168 | EX-182 guardrail vs `macondo-hasty-cgp` post Tier B engineering (S-TIER-B-SEARCH) | `20263611` | **5g** `20263611`–`20263615` — `M-168_hasty_cgp_guardrail_preregistration.md` |
| EX-200 | EX-182 + **belief / reply** package from M-172–M-175 vs `macondo-simming` (S-TIER-B-POMDP-CORE) | `20263621` | SC-RUN **5g** `20263621`–`20263625`; confirm 10 (`20263621`–`20263630`) if SC-RUN mean **> −40** — prereg in M-181 |
| EX-201 | EX-200 engineering + **PV / progressive deepening** from M-177 vs `macondo-simming` | `20263631` | SC-RUN **5g** `20263631`–`20263635`; confirm 10 (`20263631`–`20263640`) if SC-RUN mean **> −40** — prereg in M-183 |
| EX-202 | (Optional) **late-game EG diagnostic** vs simming (M-179 green) | `20263641` | Diagnostic **3g** `20263641`–`20263643` — no adoption |
| M-185 | EX-182 guardrail vs `macondo-hasty-cgp` post POMDP-core engineering | `20263651` | **5g** `20263651`–`20263655` — prereg in M-185 |
| EX-203 | EX-182 + **one** M-201 offline-fit knob vs `macondo-simming` (S-RUNG13-SIMMING-CLOSE) | `20263661` | SC-RUN **5g** `20263661`–`20263665`; confirm 10 (`20263661`–`20263670`) if SC-RUN mean **> −40** — prereg in M-202 |
| EX-204 | EX-182 + **one** `search_depth2_macondo_reply_weight` (M-192; M-205 owner reopen) vs `macondo-simming` | `20263671` | SC-RUN **5g** `20263671`–`20263675`; confirm 10 (`20263671`–`20263680`) if SC-RUN mean **> −40** — prereg **M-212**; **no** leave-weight |
| M-207 cal train | v2b harvest only (`S-SEARCH-CORE-REPLY-CAL`) | `20263571`–`20263574` | Train JSONL — not strength |
| M-208 cal hold-out | v2b reply metric only | `20263575` | No knob tuning |
| EX-205 (owner diag) | EX-178 court ms-cap sweep vs `macondo-simming` | `20263681` / `20263691` / `20263701` | Arms A 2500 / B 5000 / C 10000, 10g each — measure-only; prereg `EX-205_ex178_ms_sweep_owner_diagnostic_preregistration.md` |
| EX-206 | EX-182 court + **`search_depth2_inner_eval=static_equity`** vs `macondo-simming` (S-BELIEF-SEARCH-CORE, M-219) | `20263711` | SC-RUN **5g** `20263711`–`20263715`; confirm 10 (`20263711`–`20263720`) if SC-RUN mean **> −40** |
| M-221 | EX-206 court guardrail vs `macondo-hasty-cgp` (knob on, no adoption) | `20263721` | **5g** `20263721`–`20263725` |
| EX-207 | EX-182 court + `search_depth2_inner_eval=equity_select` (selection-only isolation) vs `macondo-simming` | `20263731` | SC-RUN **5g** `20263731`–`20263735`; confirm 10 (`20263731`–`20263740`) if SC-RUN mean **> −40** |
| EX-208 | EX-182 court + `search_depth2_inner_eval=equity_charge` (charge-only isolation) vs `macondo-simming` | `20263741` | SC-RUN **5g** `20263741`–`20263745`; confirm 10 (`20263741`–`20263750`) if SC-RUN mean **> −40** |
| EX-209 | EX-182 court + `search_depth2_sequential_halving` (effort allocation) vs `macondo-simming` | `20263751` | SC-RUN **5g** `20263751`–`20263755`; confirm 10 (`20263751`–`20263760`) if SC-RUN mean **> −40** |
| EX-210 | EX-182 court + `search_depth2_peg1_worlds` (one-in-bag enumerator) vs `macondo-simming` | `20263761` | SC-RUN **5g** `20263761`–`20263765`; confirm 10 (`20263761`–`20263770`) if SC-RUN mean **> −40** |
| EX-211 | EX-182 court with **`search_rollout_depth=4`, trials=4** vs `macondo-simming` | `20263771` | SC-RUN **5g** `20263771`–`20263775`; confirm 10 (`20263771`–`20263780`) if SC-RUN mean **> −40** |
| EX-212 | **depth-4, trials=8** (wall-parity with depth-2 court) vs `macondo-simming` | `20263781` | SC-RUN **5g** `20263781`–`20263785`; confirm 10 (`20263781`–`20263790`) if SC-RUN mean **> −40** |
| EX-213 | **depth-4, trials=4 + `search_depth2_inner_eval=equity_select`** (Macondo inner model at 4 plies) vs `macondo-simming` | `20263791` | SC-RUN **5g** `20263791`–`20263795`; confirm 10 (`20263791`–`20263800`) if SC-RUN mean **> −40** |
| EX-214 | **Stop99-lite** wide-root adaptive early-stopping depth-2 court (k≈100, batch UCB/LCB stop) vs `macondo-simming` | `20263801` | SC-RUN **5g** `20263801`–`20263805`; confirm 10 (`20263801`–`20263810`) if SC-RUN mean **> −40** |
| EX-215 | EX-182 court + **stochastic top-K equity reply** (`search_depth2_reply_topk=4, tau=10`) vs `macondo-simming` | `20263811` | SC-RUN **5g** `20263811`–`20263815`; confirm 10 (`20263811`–`20263820`) if SC-RUN mean **> −40** |
| M-115 / EX-217 | Frozen EX-182 court **20g widen** vs `macondo-simming` | `20263821` | **20g** `20263821`–`20263840` — prereg `EX-217_ex182_widen20_preregistration.md` |
| EX-216 | EX-182 + **uniform top-4 score reply** (`reply_topk=4`, `reply_score_uniform`) vs `macondo-simming` | `20263841` | SC-RUN **5g** `20263841`–`20263845`; confirm 10 (`20263841`–`20263850`) if SC-RUN mean **> −40** |
| EX-218 | EX-182 + **`search_consider_exchanges`** vs `macondo-simming` | `20263851` | SC-RUN **5g** `20263851`–`20263855`; confirm 10 (`20263851`–`20263860`) if SC-RUN mean **> −40** |
| EX-219 | EX-182 + **pure depth-2 trials** (no depth-1 values mixed in after the cap) vs `macondo-simming` | `20263861` | SC-RUN **5g** `20263861`–`20263865`; confirm 10 (`20263861`–`20263870`) if SC-RUN mean **> −40** |
| EX-220 | EX-182 + **paired complete rollout worlds** (same opponent rack and residual draw order per candidate) vs `macondo-simming` | `20263871` | SC-RUN **5g** `20263871`–`20263875`; confirm 10 (`20263871`–`20263880`) for classification; same-seed 10g timelines |
| EX-221 | EX-182 + **expanded exact empty-bag endgame** (solve when total known rack tiles ≤10; baseline threshold 6) vs `macondo-simming` | `20263881` | SC-RUN **5g** `20263881`–`20263885`; preregistered **20g confirm** `20263881`–`20263900` if SC-RUN is not crushed; 20g same-seed timelines |
| EX-222 | EX-182 + **public-play-conditioned opponent rack posterior** (likelihood-weighted rack particles propagated through observed refills) vs `macondo-simming` | `20263901` | SC-RUN **5g** `20263901`–`20263905`; preregistered **20g confirm** `20263901`–`20263920` if SC-RUN is not crushed; same-seed timelines; prereg `EX-222_observed_play_rack_posterior_preregistration.md` |
| EX-220 guardrail | EX-220 paired complete-world court vs `macondo-hasty-cgp` | `20263921` | **5g** `20263921`–`20263925`; post-change regression guardrail |
| EX-221 guardrail | EX-221 threshold-10 exact-endgame court vs `macondo-hasty-cgp` | `20263926` | **Attempted, incomplete** `20263926`–`20263930`; stopped in first exact solve near 3.7 GB; no panel artifact/classification; block consumed and never reuse |
| EX-222 guardrail | EX-222 public-play-conditioned opponent rack posterior vs `macondo-hasty-cgp` | `20263931` | **5g** `20263931`–`20263935`; post-change regression guardrail |
| EX-223 attempt 1 | EX-182 + **`search_depth2_objective=win_prob`** vs `macondo-simming` | `20263936` | **Aborted, no JSON.** Game 1 seed `20263936` finished spread +65; game 2 hit a 1200s Macondo subprocess timeout while a full pytest shared the machine. Block consumed. Not a strength result. |
| EX-223 | Same court, replacement screen after the operational abort | `20263961` | SC-RUN **5g** `20263961`–`20263965`; preregistered **20g confirm** `20263961`–`20263980` if SC-RUN is not crushed; same-seed timelines; prereg `EX-223_depth2_win_prob_preregistration.md` |
| EX-223 guardrail | EX-223 win-probability court vs `macondo-hasty-cgp` | `20263956` | **5g** `20263956`–`20263960`; post-change regression guardrail |
| Rule | New block per probe / improvement re-test; do not reuse `20261901`–`20261940` for adoption claims |
| Opponent | `--macondo-opponent` from `LADDER_ORDER` in `benchmark-opponents.md` |
| Spec | `docs/spec/strength-phase-s4-macondo-ladder.md` |
