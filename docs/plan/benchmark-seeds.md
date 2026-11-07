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
| EX-224 | EX-182 + deterministic counter-search reply vs `macondo-simming` | `20263981` | SC-RUN **5g** `20263981`–`20263985`; confirm **20g** `20263981`–`20264000` if not crushed; same-seed timelines |
| EX-224 guardrail | Counter-search reply vs `macondo-hasty-cgp` | `20264001` | **5g** `20264001`–`20264005`; diagnostic non-collapse guardrail |
| EX-225 | Rules-correct sampled legal-state transitions vs `macondo-simming` | `20264006` | SC-RUN **5g** `20264006`–`20264010`; confirm **20g** `20264006`–`20264025` only if not crushed; same-seed timelines; prereg required before implementation |
| EX-225 guardrail | Same legal-state transition court vs `macondo-hasty-cgp` | `20264026` | **5g** `20264026`–`20264030`; diagnostic non-collapse guardrail |
| EX-226 | Bingo-stratified opponent rack sampling vs `macondo-simming` | `20264031` | SC-RUN **5g** `20264031`–`20264035`; confirm **20g** `20264031`–`20264050` only if not crushed; same-seed timelines |
| EX-226 guardrail | Bingo-stratified rack sampling vs `macondo-hasty-cgp` | `20264051` | **5g** `20264051`–`20264055`; diagnostic non-collapse guardrail |
| EX-227 | Chess-derived branch-complexity time allocation vs `macondo-simming` | `20264056` | SC-RUN **5g** `20264056`–`20264060`; confirm **20g** `20264056`–`20264075` only if not crushed; same-seed timelines |
| EX-227 guardrail | Branch-complexity time allocation vs `macondo-hasty-cgp` | `20264076` | **5g** `20264076`–`20264080`; diagnostic non-collapse guardrail |
| EX-228 | Root PUCT allocation of depth-2 rollout trials vs `macondo-simming` | `20264081` | SC-RUN **5g** `20264081`–`20264085`; confirm **20g** `20264081`–`20264100` only if not crushed; same-seed timelines |
| EX-228 guardrail | Root PUCT trial allocation vs `macondo-hasty-cgp` | `20264101` | **5g** `20264101`–`20264105`; diagnostic non-collapse guardrail |
| EX-229 | Corrected root PUCT: truncate equity-score union to 12 roots, hard cap 96 depth-2 trials vs `macondo-simming` | `20264106` | SC-RUN **5g** `20264106`–`20264110`; confirm **20g** `20264106`–`20264125` if not crushed; same-seed timelines; PUCT algorithm and constants unchanged from EX-228, fixing its over-budget union root |
| EX-229 guardrail | Corrected root PUCT court vs `macondo-hasty-cgp` | `20264126` | **5g** `20264126`–`20264130`; diagnostic non-collapse guardrail |
| EX-230 | Counterfactual move-choice rack belief: infer racks by how well the observed move ranks against legal alternatives, vs `macondo-simming` | `20264131` | SC-RUN **5g** `20264131`–`20264135`; confirm **20g** `20264131`–`20264150` if eligible; same-seed timelines; prereg before implementation |
| EX-230 guardrail | Counterfactual move-choice belief vs `macondo-hasty-cgp` | `20264151` | **5g** `20264151`–`20264155`; diagnostic non-collapse guardrail |
| Rule | New block per probe / improvement re-test; do not reuse `20261901`–`20261940` for adoption claims |
| Opponent | `--macondo-opponent` from `LADDER_ORDER` in `benchmark-opponents.md` |
| Spec | `docs/spec/strength-phase-s4-macondo-ladder.md` |
| EX-231 | Chess quiescence transfer: extend depth-2 trial to depth 4 only after sampled opponent uses all seven tiles in a bingo vs `macondo-simming` | `20264156` | SC-RUN **5g** `20264156`–`20264160`; confirm **20g** `20264156`–`20264175` only if not crushed; matching timelines; prereg before implementation |
| EX-231 guardrail | Bingo quiescence extension vs `macondo-hasty-cgp` | `20264176` | **5g** `20264176`–`20264180`; diagnostic non-collapse guardrail |
| EX-232 | Incremental Rust cross-mask maintenance inside sampled depth-2 trials vs `macondo-simming` | `20264181` | SC-RUN **5g** `20264181`–`20264185`; confirm **20g** `20264181`–`20264200` only if not crushed; matching timelines; prereg before implementation |
| EX-232 guardrail | Incremental cross-mask court vs `macondo-hasty-cgp` | `20264201` | **5g** `20264201`–`20264205`; diagnostic non-collapse guardrail |
| EX-233 | Go-derived progressive widening of depth-2 root candidates vs `macondo-simming` | `20264206` | SC-RUN **5g** `20264206`–`20264210`; confirm **20g** `20264206`–`20264225` only if not crushed; same-seed timelines; prereg before implementation |
| EX-233 guardrail | Progressive-widening court vs `macondo-hasty-cgp` | `20264226` | **5g** `20264226`–`20264230`; diagnostic guardrail |
| EX-234 | Board-conditioned bingo-threat prior for progressive-widening rollout allocation vs `macondo-simming` | `20264231` | SC-RUN **5g** `20264231`–`20264235`; confirm **20g** `20264231`–`20264250` if not crushed; same-seed timelines; prereg before implementation |
| EX-234 guardrail | Board-conditioned bingo-threat prior vs `macondo-hasty-cgp` | `20264251` | **5g** `20264251`–`20264255`; diagnostic non-collapse guardrail |
| EX-235 | Chess-derived bound-aware transposition-table entries for exact endgame alpha-beta vs `macondo-simming` | `20264256` | SC-RUN **5g** `20264256`–`20264260`; confirm **20g** `20264256`–`20264275` if not crushed; same-seed timelines; prereg before implementation |
| EX-235 guardrail | Bound-aware exact endgame alpha-beta vs `macondo-hasty-cgp` | `20264276` | **5g** `20264276`–`20264280`; diagnostic non-collapse guardrail |
| EX-236 | Chess history-heuristic ordering of exact-endgame alpha-beta actions vs `macondo-simming` | `20264281` | SC-RUN **5g** `20264281`–`20264285`; confirm **20g** `20264281`–`20264300` if not crushed; same-seed timelines; prereg before implementation |
| EX-236 guardrail | History-ordered exact endgame vs `macondo-hasty-cgp` | `20264301` | **5g** `20264301`–`20264305`; diagnostic non-collapse guardrail |
| EX-237 | Go-derived RAVE pooling of depth-2 outcomes across candidates with identical rack leaves vs `macondo-simming` | `20264306` | SC-RUN **5g** `20264306`–`20264310`; confirm **20g** `20264306`–`20264325` if not crushed; same-seed timelines; prereg before implementation |
| EX-237 guardrail | Same rack-leave RAVE court vs `macondo-hasty-cgp` | `20264326` | **5g** `20264326`–`20264330`; diagnostic non-collapse guardrail |
| EX-238 | Go-derived independent root-parallel depth-2 rollouts vs `macondo-simming` | `20264331` | SC-RUN **5g** `20264331`–`20264335`; confirm **20g** `20264331`–`20264350` if not crushed; same-seed timelines; prereg before implementation |
| EX-238 guardrail | Root-parallel rollout court vs `macondo-hasty-cgp` | `20264351` | **5g** `20264351`–`20264355`; diagnostic non-collapse guardrail |
| EX-239 | Antithetic without-replacement opponent-rack pairs within each candidate's eight rollout trials vs `macondo-simming` | `20264356` | SC-RUN **5g** `20264356`–`20264360`; confirm **20g** `20264356`–`20264375` if not crushed; same-seed timelines; prereg before implementation |
| EX-239 guardrail | Antithetic opponent-rack sampling vs `macondo-hasty-cgp` | `20264376` | **5g** `20264376`–`20264380`; diagnostic non-collapse guardrail |
| EX-240 treatment screen | Full-game rollout package vs `macondo-simming` at matched 6000 ms exploration budget | `20264381` | SC-RUN **5g** `20264381`–`20264385`; same-seed timelines |
| EX-240 control screen | EX-182 depth-2 reference at matched 6000 ms exploration budget vs `macondo-simming` | `20264386` | **5g** `20264386`–`20264390`; same-seed timelines |
| EX-240 treatment confirm | Full-game rollout package vs `macondo-simming` | `20264391` | **10g** `20264391`–`20264400` if screen comparison merits continuation; same-seed timelines |
| EX-240 control confirm | EX-182 depth-2 reference at matched 6000 ms exploration budget vs `macondo-simming` | `20264401` | **10g** `20264401`–`20264410` if screen comparison merits continuation; same-seed timelines |
| EX-240 guardrail | Full-game rollout package vs `macondo-hasty-cgp` | `20264411` | **5g** `20264411`–`20264415`; diagnostic non-collapse guardrail |
| EX-241 treatment screen | MCCFR hidden-rack response search vs `macondo-simming` | `20264416` | **5g** `20264416`–`20264420`; same-seed timelines; prereg below |
| EX-241 control screen | EX-182 reference at matched 6000 ms vs `macondo-simming` | `20264421` | **5g** `20264421`–`20264425`; same-seed timelines |
| EX-241 treatment confirm | MCCFR hidden-rack response search vs `macondo-simming` | `20264426` | **10g** `20264426`–`20264435` if eligible; same-seed timelines |
| EX-241 control confirm | EX-182 reference at matched 6000 ms vs `macondo-simming` | `20264436` | **10g** `20264436`–`20264445` if eligible; same-seed timelines |
| EX-241 guardrail | MCCFR hidden-rack response search vs `macondo-hasty-cgp` | `20264446` | **5g** `20264446`–`20264450`; diagnostic non-collapse guardrail |
| EX-242 treatment screen | Information-set MCTS with hidden-rack determinizations vs `macondo-simming` | `20264451` | **5g** `20264451`–`20264455`; same-seed timelines; prereg follows this reservation |
| EX-242 control screen | EX-182 reference at matched 6000 ms vs `macondo-simming` | `20264456` | **5g** `20264456`–`20264460`; same-seed timelines |
| EX-242 treatment confirm | Information-set MCTS with hidden-rack determinizations vs `macondo-simming` | `20264461` | **10g** `20264461`–`20264470` if eligible; same-seed timelines |
| EX-242 control confirm | EX-182 reference at matched 6000 ms vs `macondo-simming` | `20264471` | **10g** `20264471`–`20264480` if eligible; same-seed timelines |
| EX-242 guardrail | Information-set MCTS package vs `macondo-hasty-cgp` | `20264481` | **5g** `20264481`–`20264485`; diagnostic non-collapse guardrail |
| EX-243 SMC treatment screen | Persistent history-conditioned opponent-rack particle filter vs `macondo-simming` | `20264486` | **5g** `20264486`–`20264490`; same-cap exploration screen; same-seed timelines |
| EX-243 SMC control screen | EX-182 reference at matched 6000 ms vs `macondo-simming` | `20264491` | **5g** `20264491`–`20264495`; same-seed timelines |
| EX-243 SMC treatment exploration confirm | Persistent history-conditioned opponent-rack particle filter vs `macondo-simming` | `20264496` | **10g** `20264496`–`20264505` if eligible; same-seed timelines |
| EX-243 SMC control exploration confirm | EX-182 reference at matched 6000 ms vs `macondo-simming` | `20264506` | **10g** `20264506`–`20264515` if eligible; same-seed timelines |
| EX-243 SMC guardrail | Persistent history-conditioned opponent-rack particle filter vs `macondo-hasty-cgp` | `20264516` | **5g** `20264516`–`20264520`; diagnostic non-collapse guardrail |
| EX-244 action-conditioned SMC treatment screen | Guided rack-particle proposal conditioned on observed opponent plays vs `macondo-simming` | `20264521` | **5g** `20264521`–`20264525`; exploration screen under owner-approved policy |
| EX-244 matched control screen | EX-182 search architecture at matched 6000 ms exploration budget vs `macondo-simming` | `20264526` | **5g** `20264526`–`20264530` |
| EX-244 treatment exploration confirm | Guided action-conditioned rack-particle proposal vs `macondo-simming` | `20264531` | **10g** `20264531`–`20264540` if eligible; paired with matched control confirm for a combined 20-game exploration confirm |
| EX-244 matched control exploration confirm | EX-182 search architecture at matched 6000 ms exploration budget vs `macondo-simming` | `20264541` | **10g** `20264541`–`20264550` if eligible; paired with treatment confirm |
| EX-244 guardrail | Guided action-conditioned rack-particle proposal vs `macondo-hasty-cgp` | `20264551` | **5g** `20264551`–`20264555`; diagnostic non-collapse guardrail |
| EX-244 amendment-2 treatment screen | Joint action-and-own-draw guided refill proposal vs `macondo-simming` | `20264556` | **5g** `20264556`–`20264560`; fresh retry after EX-244 v1 incomplete screen |
| EX-244 amendment-2 control screen | EX-182 reference at matched 6000 ms exploration budget vs `macondo-simming` | `20264561` | **5g** `20264561`–`20264565`; matched to amendment-2 treatment |
| EX-244 amendment-2 treatment exploration confirm | Joint action-and-own-draw guided refill proposal vs `macondo-simming` | `20264566` | **10g** `20264566`–`20264575` if eligible |
| EX-244 amendment-2 control exploration confirm | EX-182 reference at matched 6000 ms exploration budget vs `macondo-simming` | `20264576` | **10g** `20264576`–`20264585` if eligible; combined treatment/control confirm capped at 4 hours |
| EX-244 amendment-2 guardrail | Joint action-and-own-draw guided refill proposal vs `macondo-hasty-cgp` | `20264586` | **5g** `20264586`–`20264590`; diagnostic only |

**EX-244 disposition (session 135):** `20264521`–`20264525` consumed/incomplete (treatment stalled without panel JSON); `20264526`–`20264530` consumed (matched control completed); `20264531`–`20264590` reserved but unused and unavailable for recycling. Amendment 2 strength panels were withheld after the local multi-turn support-fidelity gate failed. Any follow-up needs a new experiment ID and fresh registered blocks.

| EX-245 treatment screen | Cached board-derived lane/anchor context for repeated depth-2 reply generation vs `macondo-simming` | `20264591` | **5g** `20264591`–`20264595`; 6,000 ms exploration lane; same-seed timelines |
| EX-245 matched control screen | Uniform-rack depth-2 reference at matched 6,000 ms vs `macondo-simming` | `20264596` | **5g** `20264596`–`20264600`; same-seed timelines |
| EX-245 treatment exploration confirm | Cached board-derived lane/anchor context vs `macondo-simming` | `20264601` | **10g** `20264601`–`20264610` if eligible; paired with matched control for a combined 20-game confirm capped at 4 hours |
| EX-245 matched control exploration confirm | Uniform-rack depth-2 reference at matched 6,000 ms vs `macondo-simming` | `20264611` | **10g** `20264611`–`20264620` if eligible; paired with treatment confirm |
| EX-245 guardrail | Cached board-derived lane/anchor context vs `macondo-hasty-cgp` | `20264621` | **5g** `20264621`–`20264625`; diagnostic non-collapse guardrail |

**EX-245 disposition (session 136):** treatment screen `20264591`–`20264595` and matched-control screen `20264596`–`20264600` consumed. Treatment hit the preregistered crushed threshold and the context-counter telemetry gate failed; no confirm or guardrail was run. Confirm reservations `20264601`–`20264620` and guardrail `20264621`–`20264625` remain unused and unavailable for recycling. The incomplete two-game replay on seeds `20264591`–`20264592` is diagnostic only. Register fresh blocks above `20264625` for the next experiment.

| EX-246 treatment screen | Outcome-based one-bag pre-endgame search: enumerate each possible final bag draw, then bounded endgame continuation | `20264626` | **5g** `20264626`–`20264630`; 6,000 ms exploration lane; mirrored control |
| EX-246 matched control screen | EX-182 depth-2 architecture at matched 6,000 ms exploration budget | `20264631` | **5g** `20264631`–`20264635` |
| EX-246 treatment exploration confirm | Outcome-based one-bag pre-endgame search | `20264636` | **10g** `20264636`–`20264645` if screen and fidelity gates merit continuation |
| EX-246 matched control exploration confirm | EX-182 depth-2 architecture at matched 6,000 ms | `20264646` | **10g** `20264646`–`20264655`; combined treatment/control confirm capped at 4 hours |
| EX-246 guardrail | Outcome-based one-bag pre-endgame search vs `macondo-hasty-cgp` | `20264656` | **5g** `20264656`–`20264660`; diagnostic only |
| EX-246 replacement treatment screen | Outcome-based one-bag pre-endgame search after the original completed panel failed during JSON merge | `20264661` | **5g** `20264661`–`20264665`; replacement screen, 6,000 ms exploration lane |

**EX-246 panel recovery reservation:** original treatment screen seeds `20264626`–`20264630` were fully played, but the report merger raised `TypeError` before writing JSON. All five seeds are consumed with no usable panel artifact. Replacement treatment screen `20264661`–`20264665` is registered before amending the EX-246 preregistration. Original matched control `20264631`–`20264635`, exploration confirms `20264636`–`20264655`, and guardrail `20264656`–`20264660` remain reserved and unavailable for recycling.

**EX-246 disposition:** replacement treatment screen `20264661`–`20264665` consumed; mean −67.8 (95% CI −153.54..+17.94), score rate .20, 1–4, crushed. PEG refinement reached four finalists once but completed zero worlds and fell back once. No control screen, confirm, or guardrail was run under the preregistered stop rule. The replay on the five completed panel seeds was stopped when the Macondo helper reached 4.36 GB and stalled; the trace file is empty. Original treatment `20264626`–`20264630` is also consumed without JSON after the report-merger failure. Control screen `20264631`–`20264635`, confirms `20264636`–`20264655`, and guardrail `20264656`–`20264660` are unused and unavailable for recycling. Register fresh seeds above `20264665` for the next experiment.

| EX-247 treatment screen | Chess-derived transposition-table-backed iterative deepening for bounded one-bag known-rack continuation | `20264666` | **5g** `20264666`–`20264670`; 6,000 ms exploration lane |
| EX-247 matched-control screen | EX-182 depth-2 policy at matched 6,000 ms, without PEG refinement | `20264671` | **5g** `20264671`–`20264675` |
| EX-247 treatment exploration confirm | TT-backed iterative-deepening continuation | `20264676` | **10g** `20264676`–`20264685` if screen/fidelity gates merit it |
| EX-247 matched-control exploration confirm | EX-182 depth-2 policy at matched 6,000 ms | `20264686` | **10g** `20264686`–`20264695`; combined confirm capped at 4 hours |
| EX-247 guardrail | TT-backed iterative-deepening continuation vs `macondo-hasty-cgp` | `20264696` | **5g** `20264696`–`20264700`; diagnostic only |

**EX-247 disposition:** treatment screen `20264666`–`20264670` consumed; mean −54.8 (95% CI −141.48..+31.88), score rate .40, 2–3, crushed. Four PEG activations completed the balanced two-world stage zero but no finalist completed all eight worlds at depth three; five stage-one worlds completed in aggregate. TT diagnostics: 3,114 probes, zero hits/cutoffs. No control screen, confirm, or guardrail under the stop rule. Same-seed replay was withheld because the EX-246 replay on the same court stalled with Macondo at 4.36 GB, beyond the documented helper hazard. EX-247 control `20264671`–`20264675`, confirms `20264676`–`20264695`, and guardrail `20264696`–`20264700` are unused and unavailable for recycling. Register fresh seeds above `20264700` for the next experiment.

| EX-248 treatment screen | Chess-derived late-move reductions in bounded one-bag PEG continuation search, with full-depth re-search for moves challenging alpha/beta | `20264701` | **5g** `20264701`-`20264705`; 6,000 ms exploration lane |
| EX-248 matched-control screen | EX-182 depth-2 policy at matched 6,000 ms exploration budget, without PEG/LMR | `20264706` | **5g** `20264706`-`20264710`; same-seed positions as treatment |
| EX-248 treatment exploration confirm | LMR PEG package vs `macondo-simming` | `20264711` | **10g** `20264711`-`20264720` if screen and fidelity merit continuation |
| EX-248 matched-control exploration confirm | EX-182 policy at matched 6,000 ms vs `macondo-simming` | `20264721` | **10g** `20264721`-`20264730`; combined exploration confirm capped at 4 hours |
| EX-248 guardrail | LMR PEG package vs `macondo-hasty-cgp` | `20264731` | **5g** `20264731`-`20264735`; diagnostic only |

These blocks are registered before EX-248 preregistration and implementation. Unused blocks remain unavailable for recycling.

**EX-248 allocation clarification:** treatment and control use independent seed blocks; the earlier phrase “same seed positions as treatment” in the control-screen row was inaccurate. No seeds overlap. Analyze arm differences as unpaired; no seed assignment or result changed.

| EX-249 treatment screen | Chess-derived aspiration windows around the prior completed PEG search iteration, with widening on fail-low/fail-high | `20264736` | **5g** `20264736`–`20264740`; 6,000 ms exploration lane |
| EX-249 matched-control screen | EX-182 depth-2 policy at matched 6,000 ms exploration budget, without PEG aspiration search | `20264741` | **5g** `20264741`–`20264745`; independent arm |
| EX-249 treatment exploration confirm | Aspiration-window PEG package vs `macondo-simming` | `20264746` | **10g** `20264746`–`20264755` if screen and activation/fidelity gates warrant continuation |
| EX-249 matched-control exploration confirm | EX-182 policy at matched 6,000 ms vs `macondo-simming` | `20264756` | **10g** `20264756`–`20264765`; combined confirm capped at 4 hours |
| EX-249 guardrail | Aspiration-window PEG package vs `macondo-hasty-cgp` | `20264766` | **5g** `20264766`–`20264770`; diagnostic only |

These EX-249 blocks are reserved before its preregistration and implementation. Arms are independent and will be analyzed as unpaired; unused seeds are not recyclable.

| EX-249 replacement treatment screen | Aspiration PEG treatment after the first launch failed before game 1 on a missing helper argument | `20264771` | **5g** `20264771`–`20264775`; replacement treatment screen only |

**EX-249 recovery note:** treatment block `20264736`–`20264740` is consumed because the preregistered panel command was launched, although the helper raised `TypeError` before game 1 and no JSON was written. Amendment 1 replaces only the treatment screen with `20264771`–`20264775`; all other EX-249 blocks remain unchanged and independent.

**EX-249 control interruption:** the registered control command using `20264741`–`20264745` was interrupted by the owner after a prolonged run without a completed-game line or JSON. Treat the entire block as consumed and unavailable for reuse. The aspiration treatment screen is already fidelity-inconclusive (zero completed finalist worlds), so no replacement control or confirm block is registered.

| EX-250 treatment screen | Chess-derived principal-variation search (PVS) in one-bag PEG: full-window first action, zero-window scout for later actions, re-search when a scout beats alpha/beta | `20264776` | **5g** `20264776`–`20264780`; 6,000 ms exploration lane |
| EX-250 matched-control screen | EX-182 depth-2 policy at matched 6,000 ms exploration budget, without PEG/PVS | `20264781` | **5g** `20264781`–`20264785`; independent arm |
| EX-250 treatment exploration confirm | PVS PEG package vs `macondo-simming` | `20264786` | **10g** `20264786`–`20264795` if screen/fidelity gates pass |
| EX-250 matched-control exploration confirm | EX-182 policy at matched 6,000 ms vs `macondo-simming` | `20264796` | **10g** `20264796`–`20264805`; combined confirm capped at 4 hours |
| EX-250 guardrail | PVS PEG package vs `macondo-hasty-cgp` | `20264806` | **5g** `20264806`–`20264810`; diagnostic only |

These EX-250 blocks were registered before its preregistration and implementation. Arms are independent and unpaired; unused seeds are not recyclable.

| EX-250 replacement treatment screen | PVS PEG treatment after owner interruption of the original screen before a completed-game line or JSON | `20264811` | **5g** `20264811`–`20264815`; replacement treatment screen only |

**EX-250 interruption record:** treatment block `20264776`–`20264780` was launched and then interrupted by the owner before any completed-game line or JSON was produced. Mark the entire block consumed. Amendment 1 replaces only that treatment screen with `20264811`–`20264815`; the other registered EX-250 blocks are unchanged and remain independent.

**EX-250 disposition record (2026-11-01):** treatment replacement screen `20264811`–`20264815` and matched control screen `20264781`–`20264785` completed and are consumed. Treatment failed the preregistered activation/fidelity gate (8 PEG finalists, 0 physical worlds, 2 fallbacks); neither exploration confirm (`20264786`–`20264795`, `20264796`–`20264805`) nor guardrail (`20264806`–`20264810`) ran. Unused blocks remain unavailable for recycling. The original treatment `20264776`–`20264780` was already consumed at interruption. See `EX-250_pvs_peg_results.md`.

| EX-251 treatment screen | Scrabble/Maven-inspired B*-style anytime PEG: expand the finalist/world branch whose conservative root interval can most change the selected move | `20264816` | **5g** `20264816`–`20264820`; 6,000 ms exploration lane |
| EX-251 matched-control screen | EX-182 depth-2 court at matched 6,000 ms without best-first PEG | `20264821` | **5g** `20264821`–`20264825`; independent arm |
| EX-251 treatment exploration confirm | Best-first B* PEG package vs `macondo-simming` | `20264826` | **10g** `20264826`–`20264835` only if screen and activation/fidelity gates pass |
| EX-251 matched-control exploration confirm | EX-182 policy at matched 6,000 ms vs `macondo-simming` | `20264836` | **10g** `20264836`–`20264845`; combined confirm capped at 4 hours |
| EX-251 guardrail | Best-first B* PEG package vs `macondo-hasty-cgp` | `20264846` | **5g** `20264846`–`20264850`; diagnostic only |

These EX-251 blocks are registered before preregistration and implementation. The treatment and control arms are independent; unused seeds are not recyclable.

**EX-251 disposition record (2026-11-01):** treatment `20264816`–`20264820` and control `20264821`–`20264825` screens completed and are consumed. Treatment was crushed (mean −59.0) and failed B* activation/fidelity (0 PEG worlds, 0 proof terminations, 2 fallbacks); no confirm or guardrail ran. Registered conditional confirms `20264826`–`20264845` and guardrail `20264846`–`20264850` remain unavailable for recycling. See `EX-251_bstar_peg_results.md`.

| EX-252 treatment screen | Shared, bag-aware endgame transposition table across one-bag PEG worlds and finalists | `20264851` | **5g** `20264851`–`20264855`; 6,000 ms exploration lane |
| EX-252 matched-control screen | EX-182 depth-2 policy at matched 6,000 ms without cross-world PEG table reuse | `20264856` | **5g** `20264856`–`20264860`; independent arm |
| EX-252 treatment exploration confirm | Shared cross-world TT package vs `macondo-simming` | `20264861` | **10g** `20264861`–`20264870` only if screen/fidelity gates pass |
| EX-252 matched-control exploration confirm | EX-182 policy at matched 6,000 ms vs `macondo-simming` | `20264871` | **10g** `20264871`–`20264880`; combined confirm capped at 4 hours |
| EX-252 guardrail | Shared cross-world TT package vs `macondo-hasty-cgp` | `20264881` | **5g** `20264881`–`20264885`; diagnostic only |

These EX-252 blocks are registered before preregistration and implementation. Arms are independent and unpaired; unused seeds are not recyclable. EX-251 blocks are consumed or unavailable as documented above.

**EX-252 runner-wiring failure:** treatment command on `20264851`–`20264855` exited during runner argument dispatch before game 1 because `play_search_vs_macondo` lacked the new shared-TT keyword. Treat the launched block as consumed; no JSON exists and these seeds cannot be reused. Amendment 1 replaces only the treatment screen with `20264886`–`20264890`. All other EX-252 blocks remain unchanged and independent.

| EX-252 replacement treatment screen | Shared PEG TT treatment after the initial runner failed before game 1 on an unsupported keyword | `20264886` | **5g** `20264886`–`20264890`; replacement treatment screen only |

**EX-252 JSON-serialization failure:** treatment `20264886`–`20264890` completed all five games but failed before writing the panel JSON because `merge_external_scores` did not accept the new feature-flag keyword. Treat the entire block as consumed; the completed game lines lack the preregistered JSON report. Amendment 2 replaces only the treatment screen with `20264891`–`20264895`.

| EX-252 second replacement treatment screen | Shared PEG TT treatment after all games completed but final report serialization rejected the new flag | `20264891` | **5g** `20264891`–`20264895`; second treatment replacement only |

**EX-252 timeout record:** treatment `20264891`–`20264895` completed games on `20264891` (+? unavailable as panel JSON) and `20264892` (−118) before Macondo timed out on seed `20264893` at 1,200 seconds. No panel JSON was produced; consume the entire block. Amendment 3 replaces only the treatment screen with `20264896`–`20264900`.

| EX-252 third replacement treatment screen | Shared PEG TT treatment after a Macondo per-simulation timeout aborted the panel before JSON | `20264896` | **5g** `20264896`–`20264900`; third treatment replacement only |

**EX-252 disposition record (2026-11-02):** Treatment replacement `20264896-20264900` completed with valid JSON, mean `-27.0` (95% CI `-138.5..+84.5`), score rate `.40`; zero physical PEG worlds and zero cross-world TT hits failed the activation/fidelity gate. No confirm ran. Control `20264856-20264860` completed four games (`-23,-122,-49,-166`) and timed out on game five at the 1,200-second helper limit; no JSON exists, so it is incomplete and the block is consumed. Conditional confirms `20264861-20264880` and guardrail `20264881-20264885` did not run and remain unavailable for recycling. See `EX-252_shared_peg_tt_results.md` and session143.

| EX-253 CVaR screen | Empirical lower-quartile conditional value at risk over complete depth-2 candidate trial values at 6,000 ms | `20264901` | **5g** `20264901`-`20264905`; treatment screen |
| EX-253 matched-control screen | EX-182 spread-mean selection at matched 6,000 ms and 64 trials | `20264906` | **5g** `20264906`-`20264910`; independent control |
| EX-253 treatment exploration confirm | CVaR-25 root selection at matched exploration budget vs `macondo-simming` | `20264911` | **10g** `20264911`-`20264920`; only if screen and sample-coverage gates pass |
| EX-253 control exploration confirm | Spread-mean selection at matched exploration budget vs `macondo-simming` | `20264921` | **10g** `20264921`-`20264930`; only if screen and sample-coverage gates pass; combined confirm cap 4h |
| EX-253 guardrail | CVaR-25 root selection vs `macondo-hasty-cgp` | `20264931` | **5g** `20264931`-`20264935`; diagnostic only |

These EX-253 blocks were registered before the preregistration and implementation. Treatment/control screens are serial and independent; unused seeds are not recyclable. Each five-game screen is capped at 2h wall time; the two 10-game exploration confirms together are capped at 4h.

| EX-254 treatment screen | DESPOT-lite sparse scenario policy search, Rust depth-2 base, 6,000 ms exploration court | `20264936` | **5g** `20264936`-`20264940`; treatment screen |
| EX-254 matched-control screen | Spread-mean depth-2 control at matched 6,000 ms / 64 trials | `20264941` | **5g** `20264941`-`20264945`; independent control |
| EX-254 treatment exploration confirm | DESPOT-lite scenario policy treatment vs `macondo-simming` | `20264946` | **10g** `20264946`-`20264955`; only if treatment screen is not crushed and mechanism fidelity gates pass |
| EX-254 control exploration confirm | Spread-mean control vs `macondo-simming` at matched budget | `20264956` | **10g** `20264956`-`20264965`; only if treatment continuation gates pass; combined confirm cap 4h |
| EX-254 guardrail | DESPOT-lite scenario policy vs `macondo-hasty-cgp` | `20264966` | **5g** `20264966`-`20264970`; diagnostic only |

These EX-254 blocks were registered before preregistration and implementation. Treatment/control screens are serial and independent; all registered EX-254 screens, confirms, and guardrail were run. Each five-game screen has a two-hour wall cap; the two 10-game exploration confirms together have a four-hour cap. A timed-out block is consumed in full.

| EX-254 original treatment screen abort | DESPOT-lite; panel launched but exited on a native-bridge telemetry exception before producing JSON | 20264936 | 5g 20264936-20264940; consumed, no strength result, do not reuse |
| EX-254 replacement treatment screen | Same preregistered DESPOT-lite treatment and court; replacement registered after the implementation abort | 20264971 | 5g 20264971-20264975; treatment screen |

The first EX-254 treatment launch is consumed as an aborted block: it entered the game loop, failed before completing a game, and wrote no JSON. The replacement block was registered before the retry. All registered control, confirm, and guardrail blocks were run. No seed from these blocks may be reused.

| EX-255 treatment screen | Bound-guided anytime DESPOT policy expansion; preserve EX-254 branch penalty/scenario count | `20264976` | **5g** `20264976`-`20264980`; treatment screen |
| EX-255 matched-control screen | Spread-mean depth-2 at matched 6,000 ms / 64 trials | `20264981` | **5g** `20264981`-`20264985`; independent control |
| EX-255 treatment exploration confirm | Bound-guided anytime policy search vs `macondo-simming` | `20264986` | **10g** `20264986`-`20264995`; only if screen is not crushed and fidelity gate passes |
| EX-255 control exploration confirm | Spread-mean control vs `macondo-simming` at matched budget | `20264996` | **10g** `20264996`-`20265005`; only if treatment continuation gate passes; combined confirm cap 4h |
| EX-255 guardrail | Bound-guided anytime policy search vs `macondo-hasty-cgp` | `20265006` | **5g** `20265006`-`20265010`; diagnostic only |

These EX-255 blocks were registered on 2026-11-02 before preregistration or implementation. Run treatment and control screens serially. Each five-game screen is capped at 2h; the paired ten-game exploration confirms have a combined 4h cap. Timed-out blocks are consumed in full. Next fresh seed after these reservations: `20265011`.

| EX-256 treatment screen | Separate implicit-minimax heuristic backup blended with legacy depth-2 sample mean (fixed alpha 0.25) | `20265011` | **5g** `20265011`-`20265015`; treatment screen |
| EX-256 matched-control screen | Legacy spread-mean depth-2 at matched 6,000 ms / 64 trials | `20265016` | **5g** `20265016`-`20265020`; independent control |
| EX-256 treatment exploration confirm | Implicit-minimax backup treatment vs `macondo-simming` | `20265021` | **10g** `20265021`-`20265030`; only if treatment screen is not crushed and activation/fidelity gate passes |
| EX-256 control exploration confirm | Spread-mean control vs `macondo-simming` | `20265031` | **10g** `20265031`-`20265040`; only if treatment continuation gate passes; combined confirm cap 4h |
| EX-256 guardrail | Implicit-minimax backup treatment vs `macondo-hasty-cgp` | `20265041` | **5g** `20265041`-`20265045`; diagnostic only |

These EX-256 blocks were registered on 2026-11-02 before preregistration and implementation. Screens are serial and each is capped at 2h; paired confirms share a 4h cap. The post-EX-239 exploration court remains capped at 6,000 ms/decision and 8h effort. Timed-out blocks are consumed in full. Next fresh seed after these reservations: `20265046`.

**EX-256 disposition (2026-11-03):** The treatment launched on seeds `20265011` and `20265012` and was stopped after two harmful live results (-22, -170; mean -96; 0-2). This was an incomplete early-stop screen, not a formal five-game crushed classification. The runner produced no panel JSON. No matched control, confirm, or guardrail ran. All reservations `20265011`-`20265045`, including unlaunched seeds, are retired and unavailable for reuse. Next fresh seed: `20265046`.

| EX-257 treatment screen | Chronology-correct public-play rack posterior with posterior-invariant resample-move rejuvenation; 128 particles, one tile-swap proposal, 4,000 ms inference sub-budget within 6,000 ms total exploration court | `20265046` | **5g** `20265046`-`20265050`; treatment screen |
| EX-257 matched-control screen | EX-182 spread-mean search at matched 6,000 ms / 64 trials | `20265051` | **5g** `20265051`-`20265055`; conditional control screen |
| EX-257 treatment exploration confirm | Resample-move rack belief vs `macondo-simming` | `20265056` | **20g** `20265056`-`20265075`; only if treatment screen and inference-fidelity gates pass |
| EX-257 control exploration confirm | EX-182 spread-mean control at matched budget | `20265076` | **20g** `20265076`-`20265095`; only if treatment continuation gates pass; treatment/control confirms share 4h cap |
| EX-257 guardrail | Resample-move rack belief vs `macondo-hasty-cgp` | `20265096` | **5g** `20265096`-`20265100`; diagnostic only |

These EX-257 blocks were registered on 2026-11-03 after the M-272 survey and before preregistration or implementation. Run treatment then conditional control screens serially; each 5-game screen is capped at 2h. The 20-game confirms share a 4h wall cap. The package may use a 4,000 ms inference sub-budget and must reserve the remaining time for rollouts within a total cap of 6,000 ms per Mitsake decision and an 8h effort budget. Timed-out or outcome-stopped reservations cannot be reused. Next fresh seed after these reservations: `20265101`.

**EX-257 disposition:** Treatment screen `20265046–20265050` completed with valid JSON: mean `−2.0` (95% CI `−93.3..+89.3`), score rate `.40`. The 19.3% resample-move completion fraction failed the preregistered 80% fidelity gate. No control, confirm, or guardrail ran. Retire all unused EX-257 reservations `20265051–20265100`; none may be reused. Next fresh seed: `20265101`.

| EX-258 treatment screen | Exact hypergeometric old-rack proposal conditioned jointly on observed opponent play tiles and known own refill; action likelihood only in weights, 128 particles, 3,000 ms inference ceiling within 6,000 ms total | `20265101` | **5g** `20265101`-`20265105`; treatment screen |
| EX-258 matched-control screen | Spread-mean depth-2 control at matched 6,000 ms / 64 trials | `20265106` | **5g** `20265106`-`20265110`; conditional control screen |
| EX-258 treatment exploration confirm | Draw-conditioned rack proposal vs `macondo-simming` | `20265111` | **20g** `20265111`-`20265130`; only if treatment screen clears fidelity and is not clearly harmful |
| EX-258 control exploration confirm | Spread-mean control at matched exploration budget | `20265131` | **20g** `20265131`-`20265150`; only if treatment continuation gates pass; combined confirm cap 4h |
| EX-258 guardrail | Draw-conditioned rack proposal vs `macondo-hasty-cgp` | `20265151` | **5g** `20265151`-`20265155`; diagnostic only |

EX-258 seeds registered on 2026-11-03 after M-273 survey and before preregistration or implementation. Treatment and conditional control screens run serially, each with a 2h cap. The two 20-game exploration confirms share a 4h cap. Any timed-out or outcome-stopped block is consumed in full. Next fresh seed after these reservations: `20265156`.

**EX-258 disposition:** Treatment screen `20265101–20265105` completed with mean spread `−65.2` (95% CI `−127.0..−3.4`), score rate `.20`, and 42/49 full 128-particle updates (`85.7%`). The five-game screen is crushed; inference fidelity also missed its 90% gate. The runner did not subtract inference time from the rollout cap: effective cap stayed 6,000ms and mean compute was 7,701ms/decision. No control/confirm/guardrail ran. Retire unused EX-258 reservations `20265106–20265155`; none may be reused. Next fresh seed: `20265156`.

| EX-259 corrected treatment screen | EX-258 draw-conditioned proposal with inference time charged to rollout cap; 128 particles, 3,500ms inference ceiling, 6,000ms total budget | `20265156` | **5g** `20265156`-`20265160`; treatment screen |
| EX-259 matched-control screen | Spread-mean depth-2 control at matched 6,000ms / 64 trials | `20265161` | **5g** `20265161`-`20265165`; conditional control screen |
| EX-259 treatment exploration confirm | Corrected draw-conditioned proposal vs `macondo-simming` | `20265166` | **20g** `20265166`-`20265185`; only if treatment screen clears fidelity and is not crushed |
| EX-259 control exploration confirm | Spread-mean control at matched exploration budget | `20265186` | **20g** `20265186`-`20265205`; only if treatment continuation gates pass; combined confirm cap 4h |
| EX-259 guardrail | Corrected draw-conditioned proposal vs `macondo-hasty-cgp` | `20265206` | **5g** `20265206`-`20265210`; diagnostic only |

EX-259 seeds registered on 2026-11-03 after the EX-258 disposition and before correction or panel. Treatment and conditional control screens run serially, each with a 2h cap; the confirms share a 4h cap. Timed-out or outcome-stopped blocks are consumed in full. Next fresh seed after these reservations: `20265211`.

**EX-259 disposition (2026-11-03):** Treatment screen `20265156–20265160` completed at +51.2 (95% CI −60.3..+162.7), score rate .60, and 48/50 full updates (96%). Control screen `20265161–20265165` was +6.8 (−83.1..+96.7), score rate .20. Both registered 20-game exploration confirms completed within the combined four-hour cap: treatment `20265166–20265185` was −12.5 (−50.18..+25.18), score rate .30; control `20265186–20265205` was −68.0 (−106.88..−29.12), score rate .10; treatment-minus-control +55.5 (approx. Welch 95% CI −0.4..+111.4). No promotion. Hasty guardrail `20265206–20265210` was +55.2 (−20.19..+130.59), score rate .80. All 45 games were replayed. All EX-259 reservations are consumed. Next fresh seed: `20265211`.

| EX-260 UCB-V treatment screen | UCB-V root allocation with the EX-259 draw-conditioned rack model; 12 roots, 48 trials, 5,000ms rollout cap | `20265211` | **5g** `20265211`–`20265215`; treatment screen |
| EX-260 matched control screen | Uniform root allocation with the same EX-259 draw-conditioned model, candidate limit, 48 trials, and cap | `20265216` | **5g** `20265216`–`20265220`; conditional matched screen |
| EX-260 treatment exploration confirm | UCB-V root allocation plus draw-conditioned racks vs `macondo-simming` | `20265221` | **20g** `20265221`–`20265240`; only if treatment screen passes continuation gates |
| EX-260 control exploration confirm | Uniform allocation plus draw-conditioned racks vs `macondo-simming` | `20265241` | **20g** `20265241`–`20265260`; only if both screens pass continuation gates; paired confirm cap 4h |
| EX-260 guardrail | UCB-V treatment vs `macondo-hasty-cgp` | `20265261` | **5g** `20265261`–`20265265`; diagnostic only |

EX-260 blocks registered on 2026-11-03 after the EX-259 disposition and M-274 mechanism survey, before preregistration, implementation, and panels. Run screen arms serially, each within the two-hour cap. If eligible, run confirms serially within the combined four-hour cap. All trial outcomes are consumed even if an early stop or timeout occurs. Next fresh seed after these reservations: `20265266`.

**EX-260 disposition (2026-11-03):** Treatment screen `20265211–20265215` was −17.8 (95% CI −87.48..+51.88), score rate .40, with 47/51 full draw-conditioned updates. Control screen `20265216–20265220` was +13.4 (−104.32..+131.12), score rate .40, with 54/56 full updates. The serial 20-game confirms completed in 8,624 seconds total (within the four-hour cap): UCB-V treatment `20265221–20265240` was −48.75 (−88.96..−8.54), score rate .20; uniform control `20265241–20265260` was −22.95 (−61.37..+15.47), score rate .30; treatment-control −25.8 (approx. Welch CI −81.41..+29.81). Treatment met the significant-loss rule against Macondo, but its comparison with control was ambiguous. All 50 panel games were replayed. Conditional guardrail `20265261–20265265` was not run because the preregistered treatment-harm gate fired; it remains reserved and unused. Next fresh seed remains `20265266`.

| EX-261 predictive bingo-threat treatment screen | Draw-conditioned 128-particle rack model with one predictive bingo-threat extension; 12 roots, 48 trials, 6,000ms cap | `20265266` | **5g** `20265266`–`20265270`; treatment screen |
| EX-261 matched control screen | Same draw-conditioned court with tactical extension disabled | `20265271` | **5g** `20265271`–`20265275`; conditional control screen |
| EX-261 treatment exploration confirm | Predictive bingo-threat extension vs `macondo-simming` | `20265276` | **20g** `20265276`–`20265295`; only if treatment screen passes continuation gates |
| EX-261 matched-control exploration confirm | Same court with predictive extension disabled | `20265296` | **20g** `20265296`–`20265315`; only if both screens pass; combined confirm cap 4h |
| EX-261 hasty guardrail | Treatment vs `macondo-hasty-cgp` | `20265316` | **5g** `20265316`–`20265320`; conditional diagnostic only |

EX-261 seeds registered on 2026-11-03 after M-276 survey and before preregistration or implementation. Treatment and control screens run serially, each within 2h; if eligible, both confirms run serially within a combined 4h cap. All started blocks are consumed in full, including on timeout. Next fresh seed after these reservations: `20265321`.

**EX-261 amended seed registration (2026-11-03):** The initial treatment panel started but failed on the opening decision because the new native court rejected the valid no-history rack prior. No game completed and no JSON was produced. Retire the full initial treatment screen block `20265266`â€“`20265270` as consumed; retire the remaining original EX-261 reservations through `20265320` unused and do not reuse them. Before the corrected panel launch, register these fresh blocks:

| EX-261 amended treatment screen | Predictive bingo-threat extension over draw-conditioned racks; 12 roots, 48 trials, 6,000ms cap | `20265321` | **5g** `20265321`â€“`20265325`; treatment screen |
| EX-261 amended matched-control screen | Same draw-conditioned court with extension disabled | `20265326` | **5g** `20265326`â€“`20265330`; conditional control screen |
| EX-261 amended treatment exploration confirm | Predictive bingo-threat extension vs `macondo-simming` | `20265331` | **20g** `20265331`â€“`20265350`; only if treatment screen passes |
| EX-261 amended matched-control confirm | Same court with extension disabled | `20265351` | **20g** `20265351`â€“`20265370`; only if both screens pass; combined confirm cap 4h |
| EX-261 amended hasty guardrail | Treatment vs `macondo-hasty-cgp` | `20265371` | **5g** `20265371`â€“`20265375`; conditional diagnostic only |

Run amended screens serially, each within 2h; eligible confirms serially within a combined 4h. All amended started blocks are consumed in full, including on timeout. Next fresh seed: `20265376`.

**EX-261 second amendment (2026-11-03):** The relaunch on treatment seed `20265321` again failed before any game completed and produced no JSON. The court compared the effective cap after charging inference to exactly 6,000ms, while the preregistered configured decision cap is 6,000ms and the effective rollout cap is correctly lower after inference. Retire the full second treatment screen block `20265321`â€“`20265325` as consumed and retire remaining second-amendment reservations through `20265375` unused. Before the next launch, register fresh blocks:

| EX-261 final treatment screen | Predictive bingo-threat extension over draw-conditioned racks; 12 roots, 48 trials, 6,000ms configured cap | `20265376` | **5g** `20265376`â€“`20265380`; treatment screen |
| EX-261 final matched-control screen | Same draw-conditioned court with extension disabled | `20265381` | **5g** `20265381`â€“`20265385`; conditional control screen |
| EX-261 final treatment exploration confirm | Predictive bingo-threat extension vs `macondo-simming` | `20265386` | **20g** `20265386`â€“`20265405`; only if treatment screen passes |
| EX-261 final matched-control confirm | Same court with extension disabled | `20265406` | **20g** `20265406`â€“`20265425`; only if both screens pass; combined confirm cap 4h |
| EX-261 final hasty guardrail | Treatment vs `macondo-hasty-cgp` | `20265426` | **5g** `20265426`â€“`20265430`; conditional diagnostic only |

Run these fresh screens serially within 2h per arm and eligible confirms serially within 4h combined. All started final blocks are consumed in full, including on timeout. Next fresh seed: `20265431`.

**EX-261 disposition:** Final treatment screen `20265376`â€“`20265380` completed in 717s with mean spread −40.8 (95% CI −102.39..+20.79), score rate .40, 2–3, no truncations. The mean crossed the preregistered crushed threshold, so control screen `20265381`â€“`20265385`, both confirms, and guardrail `20265426`â€“`20265430` were not run; all are retired unused. All five treatment games were replayed. Next fresh seed remains `20265431`.

| EX-262 treatment screen | Multi-feature strategic action abstraction over a broad legal-move pool; Rust exploration court, up to 6,000ms/decision | `20265431` | **5g** `20265431`-`20265435`; treatment screen |
| EX-262 matched-control screen | Current `equity_score_union` candidate selection at matched 6,000ms exploration budget | `20265436` | **5g** `20265436`-`20265440`; run if treatment is not stopped for correctness or clearly harmful evidence |
| EX-262 treatment exploration confirm | Strategic action abstraction vs `macondo-simming` | `20265441` | **20g** `20265441`-`20265460`; only if screens and fidelity gates justify continuation |
| EX-262 matched-control exploration confirm | Current candidate selection at matched compute | `20265461` | **20g** `20265461`-`20265480`; only if both screens justify continuation; paired confirms capped at 4h total |
| EX-262 hasty guardrail | Strategic action abstraction vs `macondo-hasty-cgp` | `20265481` | **5g** `20265481`-`20265485`; conditional diagnostic only |

These fresh EX-262 blocks were registered on 2026-11-03 before preregistration or implementation, following the M-278 survey. The hypothesis uses a broad candidate pool clustered into strategic action classes, then searches one representative per class at a fixed total rollout budget; the matched control uses the current candidate ranking at the same budget. Treatment and control screens are serial and each has a 2h wall cap. If eligible, paired 20-game confirms run serially within a combined 4h cap. All started blocks are consumed on timeout or early stop. Next fresh seed: `20265486`.

**EX-262 disposition (2026-11-04):** Treatment screen `20265431–20265435`: mean +54.8 (95% CI −40.92..+150.52), 3–2. Control screen `20265436–20265440`: −83.8 (−193.92..+26.32), 2–3. Treatment confirm `20265441–20265460`: −26.35 (−71.74..+19.04), 6–14. Control confirm `20265461–20265480`: +16.25 (−30.06..+62.56), 12–8. Treatment-minus-control −42.60 (approximate Welch 95% CI −109.6..+24.4); no promotion. All 40 confirm games were replayed (478 treatment turns, 473 control turns). Treatment mean search compute was 7,074.7ms/decision versus 5,494.4ms control, so the intended 6,000ms compute match did not hold. Conditional hasty guardrail `20265481–20265485` was not run and is retired. All EX-262 seeds `20265431–20265485` are consumed or retired; next fresh seed: `20265486`.

| EX-263 live telemetry collection | EX-182 frozen Rust court with panel-only actual-turn event logging; diagnostic data collection, no treatment or strength claim | `20265486` | **5g** `20265486`-`20265490`; M-280 telemetry completeness/alignment audit |

EX-263 seeds were registered on 2026-11-04 before its telemetry preregistration or implementation. This is an observational instrumentation screen, not a strength comparison: use the frozen EX-182 court (depth 2, 1,200ms, 12 candidates, 8 trials, equity-score union, threshold 6), cap the panel at 2h, and evaluate event completeness, seat/turn alignment, public-state safety, and consistency with actual game transitions. No 20-game confirm or rung inference is planned for EX-263. Next fresh seed after this data-collection block: `20265491`.

| EX-264 live reply-exposure data panel | Current `equity_score_union` policy, Rust depth 2, 48 requested trials, 12 candidates, 6,000ms/decision; actual replies logged, observational only | `20265491` | **20g** `20265491`-`20265510`; M-281 live opponent-exposure audit |

EX-264 seeds were registered on 2026-11-04 before its preregistration or panel. The 20-game diagnostic panel uses the post-EX-239 exploration budget and a four-hour wall cap to collect a larger actual reply sample; it is not a treatment/control strength comparison and cannot clear a rung. Use EX-263's validated opt-in telemetry, retain the current `equity_score_union` policy, and replay completed games with mirrored search kwargs for diagnostics. Next fresh seed after this block: `20265511`.

**EX-264 disposition (2026-11-04):** All 20 games `20265491–20265510` completed in 3,570.2s with no truncations. Mean spread was −18.8 (95% CI −54.54..+16.94), score rate .35 (7–13); observational only. Live log integrity passed for 516 turns, with 255 Mitsake decisions and 251 following Macondo replies. Reply score mean/median were 32.77/26; 33/251 replies scored ≥70 and 69/251 crossed the search-relative lead through zero. Same-seed replay completed all 20 games (500 turns), but move agreement was 23.6%, matched-turn spread MAE 29.00, final spread MAE 51.45, and outcome sign mismatches 5/20. Replay is diagnostic only. No promotion. See [EX-264 results](../ai-vault-scrabble/AI_Vault/experiments/EX-264_live_reply_exposure_results.md). Next fresh seed: `20265511`.

| EX-265 treatment screen | Candidate-level counterplay package; details to be frozen in preregistration after M-282 survey; matched 6,000ms/decision exploration budget | `20265511` | **5g** `20265511`–`20265515`; treatment screen, 2h cap |
| EX-265 matched-control screen | EX-182 search policy at matched 6,000ms/decision budget | `20265516` | **5g** `20265516`–`20265520`; control screen, 2h cap |
| EX-265 treatment exploration confirm | Treatment vs `macondo-simming` | `20265521` | **20g** `20265521`–`20265540`; only if continuation gates pass |
| EX-265 matched-control exploration confirm | Matched control vs `macondo-simming` | `20265541` | **20g** `20265541`–`20265560`; only if both screens justify continuation; paired cap 4h |
| EX-265 guardrail | Treatment vs `macondo-hasty-cgp` | `20265561` | **5g** `20265561`–`20265565`; conditional diagnostic only |

EX-265 seeds were registered after EX-264's completed observational audit and before the M-282 survey, preregistration, or code. The two screen arms ran serially; if continuation gates passed, both 20-game arms ran serially under a combined four-hour cap. All started blocks are consumed on timeout or early stop. Next fresh seed after these reservations: `20265566`.

**EX-265 disposition (2026-11-04):** Treatment screen `20265511–20265515` was +19.0 (95% CI −22.77..+60.77), .60 score rate; control screen `20265516–20265520` was +32.2 (−29.33..+93.73), .60. Both were non-crushed, so confirms ran. Treatment confirm `20265521–20265540` was −27.50 (−80.18..+25.18), .40 (8–12); control confirm `20265541–20265560` was −7.45 (−46.29..+31.39), .45 (9–11); independent treatment-control difference −20.05 (approx. 95% CI −85.50..+45.40). No promotion. Confirm panel wall was 9,205.4 seconds combined, within four hours. Timelines completed for all 50 games; treatment extension counts were 8,418 screen and 20,946 confirm; disabled controls were zero. Reserved guardrail `20265561–20265565` remains unused because the ambiguous negative-mean treatment did not provide the preregistered substantive signal. See [EX-265 results](../ai-vault-scrabble/AI_Vault/experiments/EX-265_lead_flip_extension_results.md). Next fresh seed: `20265566`.

| EX-266 Gumbel treatment screen | 16-move equity-score pool; Gumbel-Top-12 without replacement, uniform allocation (64 configured trials per selected root), 6,000ms ceiling | `20265566` | **5g** `20265566–20265570`; treatment screen, 2h cap |
| EX-266 matched-control screen | Top-12 static rank, uniform allocation (64 configured trials per root), 6,000ms ceiling | `20265571` | **5g** `20265571–20265575`; control screen, 2h cap |
| EX-266 treatment exploration confirm | Gumbel root policy vs `macondo-simming` | `20265576` | **20g** `20265576–20265595`; only if both screens pass continuation gates |
| EX-266 matched-control exploration confirm | Static top-12 control vs `macondo-simming` | `20265596` | **20g** `20265596–20265615`; only if both screens pass; paired cap 4h |
| EX-266 guardrail | Gumbel treatment vs `macondo-hasty-cgp` | `20265616` | **5g** `20265616–20265620`; conditional diagnostic only |

EX-266 seeds were registered on 2026-11-04 after the M-283 survey and before preregistration or code. Treatment screen `20265566-20265570` was crushed (-62.4; score rate .40), so confirms and guardrail were not run. Unused confirm and guardrail blocks remain reserved and cannot be reassigned. The earlier sequential halving label was incorrect: code used existing uniform allocation, with 64 configured trials per selected root. See [EX-266 results](../ai-vault-scrabble/AI_Vault/experiments/EX-266_gumbel_root_policy_results.md). Next fresh seed: `20265621`.

| EX-267 draw-conditioned deadline replication treatment screen | EX-259 128-particle draw-conditioned rack model; hard 6,000ms total Mitsake decision deadline with inference time deducted from rollout budget | `20265621` | **5g** `20265621-20265625`; treatment screen, 2h cap |
| EX-267 uniform-rack deadline control screen | Uniform rack model, same Rust depth-2 court and hard 6,000ms total decision deadline | `20265626` | **5g** `20265626-20265630`; control screen, 2h cap |
| EX-267 treatment exploration confirm | Draw-conditioned treatment vs `macondo-simming` | `20265631` | **20g** `20265631-20265650`; only after screen/fidelity gates |
| EX-267 control exploration confirm | Uniform-rack control vs `macondo-simming` | `20265651` | **20g** `20265651-20265670`; paired with treatment under 4h cap |
| EX-267 guardrail | Treatment vs `macondo-hasty-cgp` | `20265671` | **5g** `20265671-20265675`; conditional non-collapse diagnostic |

EX-267 blocks were registered on 2026-11-04 before its preregistration or code. Screens run serially under the 2h-per-arm cap. Confirms run only if the treatment screen is not crushed and particle-fidelity gates pass, serially under the combined 4h cap. Guardrail is conditional. Any started block is consumed in full. Next fresh seed after these reservations: `20265676`.

**EX-267 disposition (2026-11-04):** Treatment screen `20265621-20265625` was -62.0 (95% CI -211.89..+87.89; score rate .20), crushed. Control screen `20265626-20265630` was -34.6 (-143.84..+74.64; score rate .60). Treatment completed 51/52 full particle updates (98.08%), but the hard-deadline/compute-matching gate failed: panel mean measured search was 7,599.6ms/decision for treatment and 6,877.0ms for control. Same-seed replays recorded >100ms overruns on 42/57 and 38/63 decisions respectively, with maxima 8,658ms and 9,096ms. All 10 completed games were replayed. No confirms or guardrail ran. Retire conditional reservations `20265631-20265675` unused; they cannot be reassigned. See [EX-267 results](../ai-vault-scrabble/AI_Vault/experiments/EX-267_draw_conditioned_deadline_results.md). Next fresh seed: `20265676`.

EX-268 blocks were registered on 2026-11-04 after EX-267 disposition and M-287 survey, before preregistration or implementation. Run treatment and control screens serially, each within 2h; run paired 20-game exploration confirms only if both screens pass the deadline/correctness gates and treatment is not crushed, within a combined 4h cap. Any started block is consumed in full.

| EX-268 cooperative-deadline treatment screen (startup failure, retired) | Rust depth-2 with cooperative deadline checks inside root/reply GADDAG traversals, total 6,000ms decision cap | `20265676` | **5g** `20265676-20265680`; attempted panel failed before game setup, consumed by the registered any-start rule |
| EX-268 non-cooperative matched control screen | Current Rust depth-2 deadline wrapper at the same 6,000ms configured cap | `20265681` | **5g** `20265681-20265685`; control screen, 2h cap |
| EX-268 cooperative-deadline exploration confirm | Treatment vs `macondo-simming` | `20265686` | **20g** `20265686-20265705`; only if both screens pass continuation gates |
| EX-268 matched-control exploration confirm | Existing non-cooperative control vs `macondo-simming` | `20265706` | **20g** `20265706-20265725`; paired with treatment under 4h cap |
| EX-268 guardrail | Treatment vs `macondo-hasty-cgp` | `20265726` | **5g** `20265726-20265730`; conditional diagnostic only |

Next fresh seed after EX-268 reservations: `20265731`.

EX-268 treatment screen replacement registered 2026-11-04 after the first panel attempt failed before game setup due to a Python keyword mismatch. Per the preregistered rule that any started block is consumed, do not reuse `20265676-20265680`.

| EX-268 replacement cooperative-deadline treatment screen | Same preregistered Rust depth-2 treatment, total 6,000ms decision cap | `20265731` | **5g** `20265731-20265735`; treatment screen, 2h cap |

Next fresh seed after EX-268 replacement reservation: `20265736`.

EX-269 soft/hard decision-deadline reserve screens and conditional exploration blocks registered 2026-11-04 after EX-268 disposition and M-290's mechanism survey, before preregistration or implementation. Run arms serially; both retain a 6,000ms end-to-end decision budget. Treatment uses cooperative GADDAG interruption and reserves 250ms for returning the legal move; control uses the EX-268 treatment configuration with no finalization reserve. Screens are diagnostic; confirms are conditional on correctness, treatment deadline, and screen gates.

| EX-269 cooperative deadline + 250ms response reserve treatment screen | Rust depth-2, 5,750ms internal search cap under a 6,000ms choose deadline | `20265736` | **5g** `20265736-20265740`; treatment screen, 2h cap |
| EX-269 cooperative deadline, no reserve control screen | EX-268 cooperative treatment, full 6,000ms internal cap | `20265741` | **5g** `20265741-20265745`; control screen, 2h cap |
| EX-269 treatment exploration confirm | Treatment vs `macondo-simming` | `20265746` | **20g** `20265746-20265765`; conditional under the preregistered gates |
| EX-269 matched control exploration confirm | Cooperative no-reserve control vs `macondo-simming` | `20265766` | **20g** `20265766-20265785`; pair only if eligible, combined 4h cap |
| EX-269 hasty guardrail | Treatment vs `macondo-hasty-cgp` | `20265786` | **5g** `20265786-20265790`; conditional non-collapse diagnostic |

Next fresh seed after EX-269 reservations: `20265791`.

**EX-269 disposition (2026-11-04):** Treatment `20265736-20265740` was crushed: mean −73.4 (95% CI −96.41..−50.39), score rate 0.00, 0-5. Its 250ms reserve passed the deadline gate (0/52 decisions >100ms late; p99 6089.8ms). Cooperative no-reserve control `20265741-20265745` was +43.6 (95% CI −44.83..+132.03), score rate .60, 3-2; it had 3/61 decisions >100ms late and p99 6116.3ms. Difference −117.0 (approximate independent-normal 95% CI −208.3..−25.7) is unpaired screen diagnostics only. Replayed all ten games; clocks caused divergence. No confirms or guardrail. Retire conditional confirms `20265746-20265785` and guardrail `20265786-20265790` unused; screen blocks are consumed. The initial malformed control launch failed before Python/game setup, so it did not consume or replace the registered control block. See [EX-269 results](../ai-vault-scrabble/AI_Vault/experiments/EX-269_soft_hard_deadline_reserve_results.md). Next fresh seed remains `20265791`.

EX-270 integrated high-throughput bingo-stratified search blocks reserved 2026-11-04 after EX-269 disposition and the M-292 mechanism survey, before preregistration or code. Both arms use cooperative movegen, a shared 250ms finalization reserve (5,750ms internal / 6,000ms end-to-end), and four-worker independent rollout evaluation with 64 trials per candidate. Treatment additionally uses exact candidate-board-conditioned bingo rack strata; control samples opponent racks uniformly. Screens and confirms reuse the same seed blocks between treatment/control intentionally for within-EX pairing; these seeds are not reused outside EX-270. Run screens serially under 2h per arm. Confirms require a complete, non-crushed treatment screen, estimator fidelity, correctness, and acceptable matched compute; paired 20-game confirms have a 4h combined cap. An earlier disjoint control-screen reservation `20265796-20265800` was withdrawn before preregistration, code, or panels and is not consumed.

| EX-270 four-worker 64-trial board-bingo-stratified treatment screen | Candidate-board exact bingo vs non-bingo rack strata; 12 candidates, 64 trials | `20265791` | **5g** `20265791-20265795`; treatment screen, 2h cap |
| EX-270 four-worker 64-trial uniform-rack control screen | Same court and compute settings, uniform opponent racks | `20265791` | **5g** `20265791-20265795`; paired control screen, 2h cap |
| EX-270 treatment exploration confirm | Board-bingo-stratified treatment vs `macondo-simming` | `20265801` | **20g** `20265801-20265820`; conditional on preregistered gates |
| EX-270 matched control exploration confirm | Uniform-rack control vs `macondo-simming` | `20265801` | **20g** `20265801-20265820`; paired seed block, combined 4h cap |
| EX-270 hasty guardrail | Treatment vs `macondo-hasty-cgp` | `20265821` | **5g** `20265821-20265825`; conditional non-collapse diagnostic |

Next fresh seed after EX-270 reservations: `20265826`.

**EX-270 disposition (2026-11-05):** Treatment and uniform-control paired screens `20265791-20265795` are consumed. Treatment was crushed (mean −58.4; 95% CI −141.24..+24.44; score rate .20) and failed the compute/deadline gate (7,441.9ms mean search vs 2,895.1ms control; 39/60 decisions >100ms late). Retire conditional treatment/control confirms `20265801-20265820` and guardrail `20265821-20265825` unused; do not reassign them. See [EX-270 results](../ai-vault-scrabble/AI_Vault/experiments/EX-270_parallel_board_bingo_results.md). Next fresh seed remains `20265826` for registration before the next preregistration and code.

EX-271 rack-point control-variate screens and conditional follow-ups were registered after EX-270 disposition and the M-294 literature survey, before preregistration or implementation. Treatment and control use the same Rust four-worker, 64-trial uniform-rack court, 5,750ms internal / 6,000ms end-to-end deadline, and 250ms finalization reserve. The treatment applies a fixed-coefficient, mean-corrected rack-point control variate; the control uses raw uniform-rollout values. Screens are paired on the same seeds and run serially. Confirms require a complete, non-crushed treatment screen, estimator correctness/fidelity, and matched compute/deadline gates. All EX-270 follow-up blocks are retired and remain unavailable.

| EX-271 four-worker uniform-rack control-variate treatment screen | 64 uniform racks/candidate; adjust each trial by observed opponent-rack tile-point sum minus its exact unseen-pool expectation | `20265826` | **5g** `20265826-20265830`; treatment screen, 2h cap |
| EX-271 matched raw-value control screen | Same court, same 64 uniform racks/candidate, no control-variate correction | `20265826` | **5g** `20265826-20265830`; paired control screen, 2h cap |
| EX-271 treatment exploration confirm | Rack-point control-variate treatment vs `macondo-simming` | `20265831` | **20g** `20265831-20265850`; conditional on preregistered gates |
| EX-271 matched control exploration confirm | Raw uniform-rollout control vs `macondo-simming` | `20265831` | **20g** `20265831-20265850`; paired block, combined 4h cap |
| EX-271 hasty guardrail | Treatment vs `macondo-hasty-cgp` | `20265851` | **5g** `20265851-20265855`; conditional non-collapse diagnostic |

Next fresh seed after EX-271 reservations: `20265856`.

EX-272 initial WU-UCT screens used registered seeds `20265856-20265860`. Post-run audit found that `equity_score_union` can return more roots than the requested 12: WU-UCT capped work at 768 jobs, but fixed control assigned 64 jobs to every returned root (63,859 vs 46,080 completed jobs total). The initial screens are consumed diagnostic runs; their compute comparison is invalid. Retire conditional blocks `20265861-20265885` unused. Before correcting implementation, register a fresh paired re-screen block `20265886-20265890`, conditional paired exploration confirms `20265891-20265910`, and conditional guardrail `20265911-20265915`. The corrected implementation caps the candidate pool at exactly 12 roots in both arms, preserving the registered 768-job budget and 128 pre-sampled worlds/root. Run arms serially with the shared 250ms reserve (5,750ms internal / 6,000ms total). These replacement blocks are paired within EX-272 only and do not reuse the initial panel seeds.

| EX-272 corrected dynamic parallel WU-UCT treatment screen | Exactly 12 root candidates, 768 total jobs, 8 minimum and 128 maximum trials/root | `20265886` | **5g** `20265886-20265890`; replacement treatment screen, 2h cap |
| EX-272 corrected fixed parallel control screen | Same 12-root court and 768 total trial jobs; fixed 64/root, same pre-sampled 128-rack pools | `20265886` | **5g** `20265886-20265890`; paired control screen, 2h cap |
| EX-272 corrected dynamic parallel WU-UCT exploration confirm | Treatment vs `macondo-simming` | `20265891` | **20g** `20265891-20265910`; conditional paired confirm, combined 4h cap |
| EX-272 corrected fixed parallel control exploration confirm | Control vs `macondo-simming` | `20265891` | **20g** `20265891-20265910`; conditional paired confirm, combined 4h cap |
| EX-272 hasty guardrail | Corrected treatment vs `macondo-hasty-cgp` | `20265911` | **5g** `20265911-20265915`; conditional non-collapse diagnostic |

Next fresh seed after EX-272 reservations: `20265916`.

**EX-272 initial screen audit (2026-11-05):** Treatment/control screen seeds `20265856-20265860` are consumed. The WU-UCT arm completed 46,080 jobs across 60 decisions; fixed control completed 63,859 across 58 decisions because `equity_score_union` returned more than the requested 12 candidates and the fixed arm dispatched 64 for every root. Means were treatment −34.6 (95% CI −94.54..+25.34; 1 win, 1 draw, 3 losses) and control +18.2 (95% CI −12.32..+48.72; 3–2). Mean search compute differed by 37.4% (1,628.5 vs 2,601.3ms/decision), and the control exceeded the >100ms-late threshold on 3/58 decisions. The paired compute gate is invalid; do not claim a strength comparison. All ten completed games were replayed (treatment 120 turns, control 125). Retire conditional blocks `20265861-20265885` unused.

**EX-272 corrected screen disposition (2026-11-05):** Replacement treatment started on seed `20265886` after the parallel courts were capped to 12 roots and the 768-job accounting test passed. Stop after three completed losses (−171, −16, −64; partial mean −83.7, 0–3) as clearly harmful under the exploration policy's early-stop allowance; the panel also began seed `20265889` and wrote six incomplete turns. This is not a complete 5-game screen, has no 95% CI, and is not an official `crushed` classification or promotion result. The paired fixed control was not run. Consume paired screen block `20265886-20265890`; retire conditional confirms `20265891-20265910` and guardrail `20265911-20265915` unused. Preserve the partial actual turn trace; next fresh seed remains `20265916`.

**M-299 teacher-data pilot registration and disposition (2026-11-05):** Seeds `20265916-20265920` were used for a five-game collection-only pilot (not a strength panel). All five games completed. The 59 decision rows remain a collection cohort: they may join a future training split only, and are barred from validation, test, model selection, strength panels, and promotion. No treatment/control panel or confirmation block was registered. Integrity passed; the cohort is too small for model fitting or held-out evaluation. See [M-299 results](../ai-vault-scrabble/AI_Vault/experiments/M-299_teacher_data_pilot_results.md). Next fresh seed: `20265921`.

**M-300 teacher-data corpus registration (2026-11-05):** Reserve fresh games `20265921-20265955` for a frozen-teacher collection cohort, in serial batches of at most five games and at most 2h per batch, within the 8h hypothesis effort cap. This is data collection, not a strength screen; no result from these games can clear a rung. Keep whole games in a preregistered split: training seeds `20265921-20265939` (19 games; combine with the M-299 pilot's 5 training-only games), validation seeds `20265940-20265947` (8 games), and untouched test seeds `20265948-20265955` (8 games). Do not inspect validation/test labels for model fitting or tune on test. No model panel or promotion seeds are reserved by this registration. Next fresh seed after M-300: `20265956`.

**M-300 test-holdout replacement registration (2026-11-05):** During the post-collection audit, aggregate label and latency counts from the reserved test split `20265948-20265955` were read before a model/config was frozen. No model was trained or selected from these values, but this test split is no longer eligible as an untouched final test. Retire the entire original test split from all model fitting, selection, and evaluation. Reserve fresh whole-game replacement test seeds `20265956-20265963` (8 games) for the same frozen M-300 teacher and test protocol; collect in serial batches `20265956-20265960` and `20265961-20265963`, each capped at 2h, under an 8h total cap. Keep replacement outputs unopened until the model, preprocessing, training procedure, and evaluation code are frozen. These are collection-only seeds, not strength-panel seeds. Next fresh seed: `20265964`.

**M-301 replacement held-out collection disposition (2026-11-05):** Seeds `20265956-20265963` completed in two batches (8/8 complete games, 96 decision records; 1,205.583s combined). Their JSONL contents remain sealed; only batch completion summaries and SHA-256 hashes are recorded in [M-301 results](../ai-vault-scrabble/AI_Vault/experiments/M-301_teacher_test_replacement_results.md). These seeds are reserved solely as the final held-out test split after model/configuration freeze; do not train, tune, or strength-test on them. Next fresh seed remains `20265964`.

**EX-273 fixed-budget Top-Two Thompson allocation registration (2026-11-05):** Reserve seeds before preregistration or code. Compare an EX-273 treatment (24 root candidates; 768 total rollout jobs allocated by fixed-budget Top-Two Thompson sampling; minimum 8/root; 6,000ms decision ceiling) against a matched fixed control (12 roots × 64 jobs = 768; same decision ceiling). Run both arms serially on paired seed blocks, with identical lexicon, game rules, candidate ordering prefix, rollout transition, utility, rack sampling, and reply policy. Screens: `20265964-20265968` (5 games per arm; each screen capped at 2h). Conditional paired exploration confirms: `20265969-20265988` (20 games per arm; combined wall cap 4h). Conditional treatment hasty guardrail: `20265989-20265993` (5 games; 2h cap). Do not run confirms unless both screens complete and the treatment is not clearly harmful, compute-matched within ±5%, and correct. Retire unused conditional blocks rather than recycling them. This is discovery evidence only; formal promotion remains on EX-182 with fresh seeds. Next fresh seed after reservations: `20265994`.

**EX-273 disposition (2026-11-05):** Paired screens `20265964-20265968` were completed and replayed for both treatment and control. The measured mean search time differed by 21.9%, outside the preregistered ±5% compute-match gate; paired screen mean was -3.4 (95% CI -129.7 to +122.9). No exploration confirm or guardrail was run. Retire all conditional reservations `20265969-20265993`; do not reuse. Next fresh seed remains `20265994`.

**EX-274 parallel anchor move-generation registration (2026-11-05):** For a new treatment/control screen, reserve paired seeds `20265994-20265998`; conditionally reserve paired exploration confirms `20265999-20266018` and treatment hasty guardrail `20266019-20266023`. This is discovery-only, subject to the post-EX-239 policy. Confirm and guardrail blocks are conditional; retire unused blocks rather than recycle them. Seed registration precedes EX-274 preregistration and implementation. Next fresh seed after reservations: `20266024`.

**EX-274 disposition (2026-11-05):** Paired treatment/control screens `20265994-20265998` completed and all ten games were replayed. Treatment was crushed (mean -93.4, 95% CI -174.45 to -12.35; rate .20) and failed the 20% root-generation speed gate (median 1,726ms treatment vs 1,641ms control, 5.2% slower). No confirms or guardrail were run. Retire conditional reservations `20265999-20266023`; do not reuse. Next fresh seed remains `20266024`.

**EX-275 empirical win-rate objective registration (2026-11-06):** Reserve paired treatment/control screen seeds `20266024-20266028`, conditional paired exploration confirm seeds `20266029-20266048`, and conditional treatment hasty guardrail seeds `20266049-20266053`. This compares direct empirical trial win-rate selection with mean-spread selection under identical 12×64 trial budgets and a 6,000ms decision cap. It is discovery-only; confirmation and guardrail are conditional, unused blocks are retired, and promotion remains on EX-182. Seeds registered before EX-275 preregistration and implementation. Next fresh seed after reservations: `20266054`.

**EX-275 interrupted-confirm replacement registration (2026-11-06):** The treatment exploration confirm on `20266029-20266048` was externally interrupted after game 1 completed and game 2 (`20266030`) left a partial timeline; no confirm JSON was produced. Consume the entire original confirm block `20266029-20266048`; do not reuse or combine its partial outcomes with a later block. Retire the unused conditional hasty guardrail `20266049-20266053`. Reserve fresh paired replacement exploration-confirm seeds `20266054-20266073` and conditional treatment hasty guardrail seeds `20266074-20266078`. The replacement is still discovery-only and uses the frozen EX-275 treatment/control settings. Next fresh seed: `20266079`.

**EX-275 disposition (2026-11-06):** Screen seeds `20266024-20266028`, replacement confirm seeds `20266054-20266073`, and hasty guardrail `20266074-20266078` are consumed. The 5-game screen was not crushed, but the paired 20-game confirm was ambiguous: treatment -5.70 (95% CI -58.98..+47.58), control -35.35 (-89.80..+19.10), paired mean +29.65 (-25.21..+84.51). Treatment used 12.85% more measured search time than control, failing the registered ±5% matched-compute gate. All completed games were replayed; replay moves diverged materially. Retire the interrupted original confirm block `20266029-20266048` and guardrail `20266049-20266053` as already amended; do not reuse. See [EX-275 results](../ai-vault-scrabble/AI_Vault/experiments/EX-275_empirical_win_rate_results.md). Next fresh seed remains `20266079`.

**EX-276 integrated bingo-aware empirical-WDL package registration (2026-11-06):** Reserve paired treatment/control screen seeds `20266079-20266083`, conditional paired exploration confirm seeds `20266084-20266103`, and conditional treatment hasty guardrail seeds `20266104-20266108`. Treatment combines candidate-board-conditioned bingo/non-bingo rack strata with a correctly hypergeometric-weighted empirical WDL root objective; control is the EX-182-like uniform-rack spread objective at the same 6,000ms exploration cap. This is one integrated discovery package, not promotion evidence. Confirm requires completed, non-crushed treatment and compute match within ±5%; retire unused blocks rather than recycling them. Register seeds before EX-276 preregistration and implementation. Next fresh seed after reservation: `20266109`.

**EX-276 disposition (2026-11-06):** Paired screen seeds `20266079-20266083` are consumed. Treatment mean was +35.4 (95% CI −57.05..+127.85), control −17.2 (−46.43..+12.03), and paired mean +52.6 (−80.86..+186.06), but treatment used 73.90% more measured search time and failed the preregistered ±5% compute-match gate. The screen was not crushed; no confirm or hasty guardrail was eligible. Replay completed for all ten games. Retire conditional confirm seeds `20266084-20266103` and guardrail seeds `20266104-20266108` unused. See [EX-276 results](../ai-vault-scrabble/AI_Vault/experiments/EX-276_bingo_aware_empirical_win_results.md). Next fresh seed remains `20266109`.

**EX-277 chess move-instability clock registration (2026-11-06):** Reserve paired treatment/control screen seeds `20266109-20266113`, conditional paired exploration-confirm seeds `20266114-20266133`, and conditional treatment hasty guardrail seeds `20266134-20266138`. Treatment will stop or extend rollout search based on temporal stability of the root leader, up to the 6,000ms exploration cap; control uses the flat spread court at the same cap. This is discovery-only; no confirm is eligible unless treatment is complete, not crushed, correct, and within ±5% measured compute of control. Registered after M-308's source survey and before EX-277 preregistration or implementation. Next fresh seed after reservations: `20266139`.

**EX-277 disposition (2026-11-06):** Paired screen seeds `20266109-20266113` were completed in both arms and all ten games replayed. Treatment was not crushed: +9.0 (95% CI -64.41..+82.41, score rate .60); control +59.8 (-24.01..+143.61, score rate .70); paired mean -50.8 (95% paired CI -193.33..+91.73). Treatment averaged 4,374.144ms/search decision versus 6,015.112ms for control (-27.28%), failing the preregistered ±5% compute-match gate. No confirm or guardrail ran. Retire conditional confirms `20266114-20266133` and guardrail `20266134-20266138` unused. See [EX-277 results](../ai-vault-scrabble/AI_Vault/experiments/EX-277_move_instability_clock_results.md). Next fresh strength seed remains `20266139`.

**EX-278 registration (2026-11-06):** Reserve paired treatment/control exploration screens `20266139-20266143`, conditional paired 20-game exploration confirm `20266144-20266163`, and conditional treatment hasty guardrail `20266164-20266168`. The proposed integrated package combines the frozen EX-222 observed-play rack posterior (no likelihood or temperature changes) with EX-242 information-set response search, replacing its uniform determinization source with posterior-weighted particles. Control is the flat 6,000ms 12×64 EX-182-like spread court. This is discovery only; confirm is eligible only after a complete, non-crushed screen, focused correctness/parity/release gates, and treatment/control measured compute within ±5%. Register before preregistration and implementation; if the hypothesis is rejected before panel use, retire all blocks. Next fresh seed after reservations: `20266169`.

**EX-278 retirement (2026-11-06, M-309 scope change):** The posterior-weighted ISMCTS survey and preregistration were written and partial Rust scaffolding was briefly started; the live forensic audit superseded the strategy trial before a completed implementation, release build, or panel. The incomplete scaffolding was removed. Retire screen `20266139-20266143`, conditional confirm `20266144-20266163`, and guardrail `20266164-20266168` unused; do not reassign these seeds. M-309 recommends M-310 live-data design before selecting a strategy hypothesis. Next fresh strength seed remains `20266169`.

**M-310 observational live-data collection registration (2026-11-06):** Reserve 20 independent observation seeds `20266169-20266188` on the named EX-264 live-reply court (Rust depth 2, cap 6,000ms, 12 `equity_score_union` candidates, 48 trials, uniform rack model, spread objective, max-score reply, legacy utility/transition, exact threshold 6). This is not a treatment, strength panel, or promotion confirm. The preregistered collection will add only the Mitsake acting seat's own rack and canonical selected action identity to live turn telemetry; it will not log Macondo's rack, unseen particles, or bag order. Candidate-level values will be generated offline on a deterministic subset using equal per-candidate trials and common public-consistent rack/refill worlds. One 20-game collection is capped at 4 hours, run serially; no pytest or replay runs concurrently. These seeds are reserved before the M-310 preregistration and any instrumentation. Next fresh strength seed after this diagnostic reservation: `20266189`.

**EX-271 disposition (2026-11-05):** Paired screens `20265826-20265830` are consumed. Treatment was crushed (mean −46.4; 95% CI −102.82..+10.02; score rate .20) and failed matched compute (2,580.6ms/search decision vs 2,169.7ms control; +18.9%). The exact-mean estimator passed tiny-bag correctness checks, but adjusted/raw variance ratio was 1.0323. Retire conditional paired confirms `20265831-20265850` and guardrail `20265851-20265855` unused; do not reassign them. See [EX-271 results](../ai-vault-scrabble/AI_Vault/experiments/EX-271_rack_point_control_variate_results.md). Next fresh seed remains `20265856` for registration before the next preregistration and code.
