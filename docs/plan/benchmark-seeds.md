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

**EX-279 normalized live-choice rack posterior registration (2026-11-06):** Reserve paired treatment/control screen seeds `20266189-20266193`, conditional paired 20-game exploration confirm seeds `20266194-20266213`, and conditional treatment hasty guardrail seeds `20266214-20266218`. Treatment is an opt-in Rust posterior update using a normalized softmax over all legal observed-play alternatives, temperature 3 and 64 particles; control is the uniform rack model at the same 6,000ms per-decision exploration budget. M-314's leave-one-game-out live reply-likelihood result motivates this package but is not strength evidence. Before any panel require focused correctness, Rust/Python likelihood parity, release build, per-decision timing <=6,000ms, and compute match within ±5%. Confirm only after complete non-crushed screen and all gates; retire unused seeds. These seeds were reserved after M-314 results and before EX-279 preregistration or implementation. Next fresh strength seed after reservations: `20266219`.

**EX-271 disposition (2026-11-05):** Paired screens `20265826-20265830` are consumed. Treatment was crushed (mean −46.4; 95% CI −102.82..+10.02; score rate .20) and failed matched compute (2,580.6ms/search decision vs 2,169.7ms control; +18.9%). The exact-mean estimator passed tiny-bag correctness checks, but adjusted/raw variance ratio was 1.0323. Retire conditional paired confirms `20265831-20265850` and guardrail `20265851-20265855` unused; do not reassign them. See [EX-271 results](../ai-vault-scrabble/AI_Vault/experiments/EX-271_rack_point_control_variate_results.md). Next fresh seed remains `20265856` for registration before the next preregistration and code.

**EX-279 disposition (2026-11-07):** Screen seeds `20266189-20266193` consumed. Uniform control mean +19.8, softmax treatment +44.0, paired mean +24.2 (approximate 95% t interval [-78.6,+127.0]); treatment search compute was 13.65% above control (the timer already includes posterior inference), failing the frozen +/-5% gate. Both arms were replayed; fresh replay terminal spreads differed from original panel outcomes and are not confirmation. Retire conditional confirm `20266194-20266213` and hasty guardrail `20266214-20266218`; never recycle. See [EX-279 results](../ai-vault-scrabble/AI_Vault/experiments/EX-279_normalized_live_choice_posterior_results.md). Next fresh strength seed remains `20266219`.

**EX-280 batched normalized posterior registration (2026-11-07):** Reserve paired five-game exploration screens `20266219-20266223`, conditional paired 20-game exploration confirm `20266224-20266243`, and conditional treatment hasty guardrail `20266244-20266248`. Treatment is the EX-279 public-only normalized all-legal-action posterior (`tau=3`, 64 particles) routed through M316's exact-output batched Rust implementation; control is uniform opponent-rack sampling. Court: Rust, depth 2, 12 `equity_score_union` candidates, 48 requested trials, 6,000ms end-to-end deadline, 250ms reserve, spread objective, max-score reply, legacy utility/transition, exact threshold 6. The screen uses new seeds after EX-279's compute mismatch; all correctness/parity/release gates must pass first. Confirm only after a complete non-crushed screen and actual mean search compute within +/-5%; no result changes champion defaults. Registered after M-316 timing/parity passed and before EX-280 preregistration or panel. Next fresh strength seed after these reservations: `20266249`.

**EX-280 disposition (2026-11-07):** Screen seeds `20266219-20266223` consumed. Uniform control mean -25.8, batched posterior treatment -8.2, paired mean +17.6 (approximate paired t 95% interval [-100.2,+135.4]); treatment search compute was 9.90% above control (the timer already includes posterior inference), failing the frozen +/-5% gate. All games completed and both five-game panels were replayed. Retire conditional confirm `20266224-20266243` and guardrail `20266244-20266248`; never recycle. See [EX-280 results](../ai-vault-scrabble/AI_Vault/experiments/EX-280_batched_normalized_posterior_results.md). Next fresh strength seed remains `20266249`.


**Compute-timer audit (2026-11-07):** Source inspection of `SearchAgent._choose_impl` shows it backdates the search timer by posterior inference duration. Therefore `mean_search_ms_per_decision` already includes inference; the temporary EX279 +31.36% and EX280 +15.49% calculations double-counted it and were removed. The registered compute comparisons remain EX279 +13.65% and EX280 +9.90%, both outside +/-5%; no confirm became eligible. See the EX279/EX280 results for method and evidence.

**EX-281 wide-GADDAG posterior screen registration (2026-11-07):** Reserve paired five-game exploration screens on shared seed block `20266249-20266253` before preregistration or implementation. Treatment is EX-280's public-only normalized observed-play posterior, tau=3 and 64 particles, routed through M-331's exact wide-GADDAG native move generator; control remains uniform-rack sampling. Preserve EX-280's NWL23/Rust/depth-2/12-candidate/48-trial/6,000ms end-to-end/250ms reserve/`equity_score_union`/spread/max-score reply/legacy transition and utility/exact-endgame-6/score-sacrifice-guard court. Compare actual mean search compute within the frozen +/-5% gate and apply the existing five-game non-crushed screen criteria. Each arm has a 2h cap and runs serially. No confirm or guardrail seeds are reserved in advance; if eligible, register fresh conditional blocks after screen results. Do not reuse EX-280's retired seeds `20266224-20266248`. No production default or champion change follows from the screen. Next fresh strength seed after this reservation: `20266254`.


**EX-281 disposition (2026-11-07):** Treatment screen `20266249-20266253` completed and was crushed: 0/5 wins, mean spread -71.8 (approximate 95% interval [-133.3,-10.3]), score rate 0.00. Uniform control completed two games (-67,+43) then was interrupted during a computationally expensive Macondo response on seed `20266251`; its third game was incomplete and the panel/child were terminated before the configured 1,200-second helper timeout. No control summary, paired estimate, or compute comparison exists. Treat the partial control as incomplete, not a harness timeout failure; retire the full screen block and do not recycle. No conditional confirms/guardrails were allocated. See [EX-281 results](../ai-vault-scrabble/AI_Vault/experiments/EX-281_wide_gaddag_posterior_results.md). Next fresh strength seed: `20266254`.

**EX-282 adaptive posterior strength screen registration (2026-11-07):** Reserve one paired three-arm five-game screen on shared seeds `20266254-20266258`. Arms: (A) M-333 ESS-adaptive GADDAG posterior (64 initial, 16-world batches, ESS threshold 45, maximum 128); (B) fixed 64-world GADDAG posterior; (C) uniform rack control. Compare A primarily with C under the unchanged EX-280/281 exploration court: NWL23/Rust/`macondo-simming`, depth 2, 12 `equity_score_union` candidates, 48 trials, 6,000ms end-to-end deadline, 250ms reserve, spread objective, max-score reply, legacy utility/transition, exact-endgame threshold 6, and score-sacrifice guard. B is a mechanism control for the incremental adaptive policy. Run all arms serially, shared initial game seeds and runner seat schedule, within one 2-hour cap. Set helper timeout explicitly to 600 seconds (seconds, not milliseconds); any timeout or incomplete game makes the panel incomplete. Report paired spread, WDL, compute, root-generation cost, posterior inference cost, particle budgets, ESS/fallbacks, cap hits, and timeouts. No confirm or guardrail blocks are pre-reserved; if eligible, reserve fresh seeds after the screen. Screen eligibility requires all games complete, treatment not crushed (mean > -40 and score rate > .15), and treatment mean search compute within +/-5% of uniform control. No champion/default changes; EX-182 promotion unchanged. Seeds registered after M-333 held-out mechanism screen and before EX-282 preregistration/panel. Next fresh strength seed: `20266259`.

**EX-282 disposition (2026-11-07):** All three arms completed on `20266254-20266258`, no truncations/timeouts. Adaptive treatment was 1-4, mean -43.4 (95% interval [-107.3,+20.5]), score rate .20; fixed64 was 3-2, +1.0 ([-88.9,+90.9]); uniform control was 1-4, -73.4 ([-147.7,+0.9]). Adaptive compute was 1.98% below uniform (passes +/-5%), but treatment missed the frozen non-crushed gate (mean must exceed -40) by 3.4 points; no confirm/guardrail is eligible. Descriptive paired adaptive-uniform mean was +30.0 (approx. interval [-26.6,+86.6]), but Macondo response RNG is unseeded, so this is uncertain and not common-random-number evidence. Retire all seeds; do not recycle. No champion/default change; EX-182 remains frozen. See [EX-282 results](../ai-vault-scrabble/AI_Vault/experiments/EX-282_adaptive_posterior_results.md). Next fresh strength seed: `20266259`.

**M-352 observational collection registration (2026-11-07):** Reserve 20 fresh observation seeds `20266259-20266278` on the unchanged M-310 live-reply court. This is a trace collection only, not a strength panel or treatment. The harness logs public game actions plus only Mitsake's acting rack on its own turns; no Macondo rack, hidden particles, or bag order. Run serially, four-hour cap, no reruns/substitutions, any-start consumes. Preregistered before collection in [M-352](../ai-vault-scrabble/AI_Vault/experiments/M-352_fresh_reply_observation_collection_preregistration.md). Next fresh strength seed after this observation block: `20266279`.

**M-352 initial block disposition (2026-11-07):** Attempted seed `20266259` failed at the first search call because the installed native extension lagged the Python bridge (63 arguments passed; extension accepted at most 61). The panel had started; `20266259` is consumed under the any-start rule. Preserve the empty trace artifact; retire `20266260-20266278` unused and do not recycle. Rebuilt and installed the release wheel into the preregistered Python environment and verified the loaded signature. Reserve replacement observation block `20266279-20266298` under the unchanged collection procedure. No strength panel was run. Next fresh strength seed after replacement reservation: `20266299`.

**M-352 replacement disposition (2026-11-07):** Observation collection completed on `20266279-20266298`, 20/20 games without truncations. These seeds are consumed and retired; do not reuse them for strength panels or another fit cohort. Trace integrity passed (456 rows, 225 own-search turns, 225 unseen checks, zero privacy violations). No strength claim. See [M-352 results](../ai-vault-scrabble/AI_Vault/experiments/M-352_fresh_reply_observation_collection_results.md). Next fresh strength seed remains `20266299`.

**M-357 independent exposure-replication registration (2026-11-07):** Reserve fresh observation seeds `20266299-20266318` for 20 games of the unchanged M-352/M-310 baseline. This is a fresh public-action/own-rack trace cohort, not a strength panel or intervention. Freeze M-355's public-rack exposure algorithm and primary measure (selected mean opponent max raw score vs next Macondo raw placement points), with a game-cluster bootstrap CI. No hidden Macondo rack is logged or used. Run serially with a four-hour wall cap, any-start consumes, no reruns/substitutions; retain all partial outputs on failure. Preregistered in [M-357](../ai-vault-scrabble/AI_Vault/experiments/M-357_fresh_exposure_replication_preregistration.md) before collection. Next fresh strength seed after this observation block: `20266319`.

**M-357 disposition (2026-11-07):** Observation seeds `20266299-20266318` completed 20/20 games with zero truncations and passed the M-310 integrity/privacy audit. The block is consumed and must not be reused. No strength treatment was tested. See [M-357 results](../ai-vault-scrabble/AI_Vault/experiments/M-357_fresh_exposure_replication_results.md). Next fresh strength seed remains `20266319`.

**M-363 independent endgame-position collection registration (2026-11-07):** Reserve fresh observation seeds `20266319-20266358` for 40 games on the unchanged M-357 baseline. Collect only public actions and Mitsake's own acting racks; no opponent rack, hidden particles, or bag order. The analysis will select empty-bag positions with 7–8 combined rack tiles and compare ordinary PEG1 depth-3-only continuation with the M-362 last-completed-iteration salvage using exact minimax oracles. This is a diagnostic collection, not a strength panel. Run serially under a four-hour cap, any-start consumes the block, no substitutions/retries; preserve partial artifacts on failure. Preregistered before collection. Next fresh strength seed after this block: `20266359`.


**M-363 disposition (2026-11-07):** Observation seeds `20266319-20266358` completed 40/40 games and passed M-310 integrity/privacy checks (485 search turns; zero privacy violations). Eleven eligible positions were analyzed, with one exact-root timeout. No strength panel ran. The block is consumed. See [M-363 results](../ai-vault-scrabble/AI_Vault/experiments/M-363_independent_endgame_salvage_results.md).

**M-366 full-legal shared-root observation registration (2026-11-07):** Reserve fresh observation seeds `20266359-20266398` for 40 games on the unchanged M-357 baseline, balanced seats and serial execution, four-hour cap, no substitutions/retries. Trace only public actions and Mitsake acting racks. Apply M-310 privacy/integrity audit before extracting empty-bag states with 7/8 combined rack tiles. This is diagnostic observation data, not a strength panel. The seed block is recorded before implementation or collection. Any-start consumes the block; preserve partial artifacts. Next fresh strength seed after this observation block is `20266399`.


**M-366 disposition (2026-11-07):** Seeds `20266359-20266398` were started and are consumed. The 40-game trace/panel completed, but the runner used `macondo-hasty` instead of the preregistered unchanged M-357 `macondo-simming` opponent. The M-310 validator rejected all 40 games for seat/agent mismatch. Preserve panel, trace, and failing audit as protocol-failure artifacts; no M-366 position analysis or confirmatory claim. No retries or substitutions on this block.

**M-367 corrected full-legal shared-root observation registration (2026-11-07):** Reserve fresh observation seeds `20266399-20266438` for 40 games using the exact M-357 `macondo-simming` baseline, balanced seats, serial execution, four-hour cap, no substitutions/retries. Record public actions and only Mitsake's acting rack. Run the M-310 validator before selecting empty-bag 7/8-tile positions. This is diagnostic only, not a strength panel. The block is registered after M-366's protocol failure and before the corrected preregistration/collection. Next fresh strength seed after the observation block: `20266439`.

**M-367 disposition (2026-11-08):** The corrected 40-game block completed and passed M-310: 470 valid search turns and unseen-multiset checks, zero privacy violations. Twelve eligible positions were analyzed; two exact-root solves timed out, leaving 10 paired states. Full-legal root search raised exact-best coverage from 90% to 100% among solved roots but only improved paired mean regret by 0.2 points (treatment minus control -0.2, cluster 95% CI [-0.6, 0.0]); preregistered quality and CI gates failed. No strength test or promotion change. Preserve artifacts and do not tune on this cohort.

**M-368 broad-screen/deep-narrow observation registration (2026-11-08):** Reserve seeds `20266439-20266478` for exactly 40 serial diagnostic games on the unchanged M-357 `macondo-simming` baseline, balanced seats, four-hour cap, no retries/substitutions. Apply M-310 before analyzing every empty-bag 7/8-tile state. M-368 tests full-list depth-one root screening followed by deepening only the eight highest returned PEG values, under the same capped clock as top-eight-plus-observed control. M-367 positions are not reused. Diagnostic only, not strength evidence. Next unused strength seed after this registered observation block is `20266479`.

**M-368 disposition (2026-11-08):** All 40 seeds completed and M-310 passed (479 unseen checks, zero privacy violations). Nine states were eligible, eight paired exact-evaluable; treatment-minus-control regret was `+0.25` (game-cluster 95% CI `[0.0, 0.75]`), failing the frozen continuation gate. Retire this candidate as tested; do not tune on this cohort. Seeds `20266439-20266478` are consumed. Next unused strength seed remains `20266479`. See [M-368 results](../../ai-vault-scrabble/AI_Vault/experiments/M-368_broad_screen_deep_narrow_results.md).

**M-369 protected broad-screen registration and disposition (2026-11-08):** Seeds `20266479-20266518` were registered for 40 serial diagnostic games against M-357 `macondo-simming`, but M-369 was closed incomplete before collection because the remaining 8-hour hypothesis window could not accommodate the comparable 40-game collection plus M-310 and analysis. Zero games/seeds were used; the no-retry seed block is retired unused. The candidate and its provenance checks were implemented and verified, but the playing-strength/exact-regret hypothesis is **not tested**. The next fresh strength seed remains `20266519`. See [M-369 results](../../ai-vault-scrabble/AI_Vault/experiments/M-369_protected_broad_screen_results.md) and [preregistration](../../ai-vault-scrabble/AI_Vault/experiments/M-369_protected_broad_screen_preregistration.md).

**M-373 live paired-return covariance observation registration (2026-11-08):** Reserve seeds `20266519-20266558` for 40 serial games against the unchanged M-357 `macondo-simming` baseline, balanced seats, four-hour cap, no substitution/retry. Run M-310 and require exact seed/index mapping, balanced seats and trace coverage before root extraction. Analyze all fresh empty-bag search roots with seven/eight combined rack tiles; score the same 12 legal actions on each of 64 independent legal opponent-rack worlds using the existing fixed-world native `legal_state` diagnostic. This is a mechanism audit only, not a strength panel or confidence-sequence test. The preregistration/analyzer are frozen before collection. Next fresh strength seed after the observation block: `20266559`.


**M-374 bag-positive covariance observation (registered 2026-11-08):** Reserve seeds `20266559-20266598` for 40 serial, balanced-seat M-357 `macondo-simming` diagnostic games; four-hour collection cap, no substitutions/retries. Run M-310 before analysis. The next fresh seed after the registered block is `20266599`. This is a mechanism diagnostic, not a strength panel.

**M-374 disposition (2026-11-08):** User-paused during collection. Preserve partial trace `M-374_paired_covariance_observation_20266559.jsonl` (644 rows; indices 0-27; seeds `20266559-20266586`). Cohort incomplete; no M-310 or analysis. Retire full reserved no-retry block `20266559-20266598`; next fresh seed `20266599`, requiring a new preregistration before resumed collection.


**M-375 fresh replication reservation (2026-11-08):** Reserve seeds `20266599-20266638` for 40 serial balanced-seat M-357 `macondo-simming` diagnostic games. Four-hour wall cap; no retries/substitutions. This is an independent fresh replication of the M-374 bag-positive shared-world covariance diagnostic after M-374 was interrupted before audit or analysis. M-374 partial data and outputs are excluded. Run M-310 before root extraction; no strength or promotion inference. Next fresh seed after reservation: `20266639`.


**M-376 fresh corrected covariance cohort reservation (2026-11-08):** Reserve seeds `20266639-20266678` for 40 serial balanced-seat M-357 `macondo-simming` diagnostic games, four-hour ceiling, no substitutions/retries. M-375 passed M-310 but its inherited combined-rack-size 7/8 eligibility yielded zero roots; post-audit feasibility counts show bag-positive full-rack (combined size 14) roots in all 40 M-375 games. M-375 covariance was not analyzed. M-376 will preregister the corrected full-rack eligibility and use this wholly fresh block. Next fresh seed after reservation: `20266679`.

**M-377 disposition and M-378 seed reservation (2026-11-08):** M-377 consumed seeds `20266679-20266718`, passed M-310, and met its paired-sequential selection-regret signal on 36 complete roots. Reserve fresh seed pairs `20266719-20266723` for the M-378 five-game screen and `20266724-20266743` for a possible 20-game exploration confirm. Each seed is intentionally run once per arm (uniform control and budget-matched paired-sequential treatment) so seed is the pairing block; treatment/control seat assignment must be counterbalanced and logged. The confirm block is held out from the screen and may be used only if the frozen screen continuation rule passes. No promotion seeds are included. Next unreserved seed after M-378: `20266744`.


**M-378 disposition (2026-11-09):** Screen seeds `20266719-20266723` were consumed by both arms. Both M-310 audits passed, but control searched an untruncated equity-score union while treatment truncated to 12 roots; completed trial counters differed 30.94%, failing the frozen 5% parity gate. The analyzer candidate/trial field names also did not match runner output. This cohort is an evaluation failure and provides no strength evidence. Retire conditional confirm seeds `20266724-20266743` unused. Next fresh seed: `20266744` for a newly registered, corrected experiment.


**M-379 reservation (2026-11-09):** Register fresh paired screen seeds `20266744-20266748` and conditional 20-pair confirm seeds `20266749-20266768` for a corrected fixed-root sequential-allocation test. The confirm is usable only after the screen's exact per-decision root/evaluation accounting and M-310 gates pass. M-378 confirm seeds `20266724-20266743` remain retired. Next unreserved seed after M-379: `20266769`.

**M-379 disposition and M-380 reservation (2026-11-09):** M-379 control consumed all five screen seeds `20266744-20266748`; its M-310 audit passed 54/54 unseen checks, but the panel merge dropped every `depth2_decision_budget_records` entry, so treatment did not run and no strength comparison exists. Retire unmatched seeds `20266745-20266748` and conditional confirm `20266749-20266768`; no retries. Register M-380 fresh paired screen seeds `20266769-20266773`, with conditional 20-pair confirm `20266774-20266793`. Next unreserved seed: `20266794`.

**M-380 disposition (2026-11-09):** Both fresh five-game arms consumed seeds `20266769-20266773`. M-310 passed both arms (64/64 control and 58/58 treatment unseen checks; zero privacy violations/exclusions); per-decision telemetry survived the merge and all 116 eligible decisions passed exact 12-root/96-call, zero-fallback, zero-cap gates. The paired mean spread delta was −57.6, failing the registered screen continuation threshold `> -40`; no confirm or strength inference. Retire conditional confirm seeds `20266774-20266793` unused; no retries. Next fresh seed `20266794`. See [M-380 results](../../ai-vault-scrabble/AI_Vault/experiments/M-380_fixed_root_telemetry_survival_results.md).

**M-381 disposition (2026-11-09):** Paired screen seeds `20266794-20266798` were consumed by both arms. Both M-310 audits passed; control passed 57/57 eligible 96-call records. Treatment had one cap/fallback record at 143/144 (57/58 exact). The registered compute formula double-counted root generation; source-level full-decision ratio was 1.346 (post-hoc interpretation), and no valid matched-compute comparison exists. Paired mean delta `-37.0` is not strength evidence. Retire conditional confirm seeds `20266799-20266818` unused. Next fresh seed: `20266819`. See [M-381 results](../../ai-vault-scrabble/AI_Vault/experiments/M-381_screen_results.md).

**M-381 registration (2026-11-09):** Reserve fresh paired screen seeds `20266794-20266798` for `uniform_fixed12` (96 calls/eligible decision) versus `paired_sequential_halving` (144 calls), with M-357 `macondo-simming`. Conditional confirm seeds `20266799-20266818` are held out and may be used only if the exact root/call/schedule, both M-310, elapsed-compute ratio `[0.90,1.10]`, cap gap, and screen spread `> -40` gates all pass. No retries or substitutions; both arms consume each seed. Next unreserved seed: `20266819`. Preregistered before implementation in [M-381](../../ai-vault-scrabble/AI_Vault/experiments/M-381_elapsed_compute_matched_paired_sequential_preregistration.md).

**M-386 registration (2026-11-09):** Reserve fresh seeds `20266819-20266858` for 40 serial, balanced-seat M-357 `macondo-simming` observation games to obtain public positions for an independent low-budget paired-racing diagnostic. M-310 must pass before any root extraction; no retries, substitutions, or replacements. This is not a strength panel. M-386 tests the same four 96-call allocation methods and unchanged M-385 regret gate on new roots, with separate discovery/holdout worlds. Next unreserved seed after the block: `20266859`. See [M-386 preregistration](../../ai-vault-scrabble/AI_Vault/experiments/M-386_fresh_position_paired_racing_preregistration.md).

**M-386 disposition (2026-11-09):** All 40 registered games completed; M-310 passed 40/40 with 477 unseen checks and zero exclusions/privacy violations. All 40 eligible roots completed the frozen four-arm analysis, exactly 96 calls/arm/root, no timeouts. Paired-sequential minus independent-uniform holdout regret was `−3.196` (root-bootstrap 95% CI `[−4.957, −1.534]`), passing the unchanged gate. This is fresh-position move-identification evidence only. Retire the full seed block `20266819-20266858` as consumed; next seed `20266859`. See [M-386 results](../../ai-vault-scrabble/AI_Vault/experiments/M-386_fresh_position_paired_racing_results.md).


**M-387 disposition (2026-11-09):** No game seeds used. On 31/40 reused M-386 public roots, legacy paired-racing regret met its frozen gate (?3.847, bootstrap 95% CI [?6.318, ?1.633]); nine roots timed out under the frozen cap. No strength inference. Next unreserved seed remains `20266859`. See [M-387 results](../../ai-vault-scrabble/AI_Vault/experiments/M-387_transition_robustness_results.md).


**M-392 disposition and M-393 reservation (2026-11-09):** M-392 used no game seeds and passed its watchdog feasibility rule: 9/10 roots completed; one hard-killed/reaped. Reserve fresh seeds `20266859-20266898` for 40 serial, balanced-seat M-357 `macondo-simming` public-position observations for M-393. M-310 must pass before root extraction. Outcomes are not used in the move-regret hypothesis. No replacements/retries. Next unreserved seed after the block: `20266899`. See [M-393 preregistration](../../ai-vault-scrabble/AI_Vault/experiments/M-393_fresh_protected_incumbent_preregistration.md).


**M-393 reservation (2026-11-09):** Reserve fresh seeds `20266859-20266898` for 40 serial, balanced-seat M-357 `macondo-simming` public-position observations. This is data acquisition, not a strength panel. M-310 must pass before analysis root extraction; outcomes/hidden racks remain forbidden method inputs. No substitutions/retries. Next unreserved seed after the block: `20266899`. Full protocol: [M-393 preregistration](../../ai-vault-scrabble/AI_Vault/experiments/M-393_fresh_protected_incumbent_preregistration.md).


**M-393 disposition (2026-11-09):** Invalid before M-310 because the implementation freeze had not been written before collection began. The stopped run left five trace rows from seed `20266859`, game index 0; no complete panel, audit, root selection, or analysis. Retire the entire reserved block `20266859-20266898`; no retries or replacements. Next unreserved seed is `20266899`. See [M-393 disposition](../../ai-vault-scrabble/AI_Vault/experiments/M-393_fresh_protected_incumbent_results.md).


**M-394 reservation (2026-11-09):** Reserve fresh seeds `20266899-20266938` for 40 serial, balanced-seat M-357 `macondo-simming` public-position observations. This is data acquisition, not a strength panel. M-310 must pass before root extraction; outcomes/hidden racks remain forbidden method inputs. No substitutions/retries. Next unreserved seed: `20266939`. M-394 is a fresh-seed replication of the preregistered protected-incumbent diagnostic after M-393 was invalidated before audit. Full protocol: [M-394 preregistration](../../ai-vault-scrabble/AI_Vault/experiments/M-394_fresh_protected_incumbent_preregistration.md).


**M-394 disposition (2026-11-09):** Collection invalidated for runtime stall after 47 trace rows across the first two games; no complete panel, M-310 audit, root extraction, or evaluator analysis. Retire the full reserved block `20266899-20266938`; no retries or replacements. Next unreserved seed is `20266939`. The frozen collector lacked a per-game hard watchdog and spent roughly ten minutes in an unflushed engine search. This is feasibility evidence only. See [M-394 disposition](../../ai-vault-scrabble/AI_Vault/experiments/M-394_fresh_protected_incumbent_results.md).


**M-395 reservation (2026-11-09):** Reserve seed `20266939` for a single M-357 `macondo-simming` public-position collector feasibility probe using the unchanged M-394 settings, wrapped in a 1,200-second process-tree watchdog (five-second kill/reap, 1,500-second total cap). This is not a strength panel; no outcomes/hidden racks, M-310 audit, or root analysis. No retry/replacement; seed retired after either completion or timeout. Next unreserved seed: `20266940`. Protocol: [M-395 preregistration](../../ai-vault-scrabble/AI_Vault/experiments/M-395_bounded_panel_probe_preregistration.md).


**M-395 disposition and M-396 reservation (2026-11-09):** M-395 watchdog feasibility passed on seed `20266939`: one game completed in 144.8s, 24 trace rows, expected completion signal, process reaped. Consume/retire the probe seed; no retries. Reserve fresh seeds `20266940-20266979` for 40 serial balanced-seat M-357 `macondo-simming` public-position observations under the tested process-tree watchdog (1,200s per game, 5s kill/reap, 14,400s whole-run cap). Any timeout invalidates and retires the full block; no replacements. M-310 must pass 40/40 before root extraction. Next unreserved seed after block: `20266980`. See [M-395 results](../../ai-vault-scrabble/AI_Vault/experiments/M-395_bounded_panel_probe_results.md) and [M-396 preregistration](../../ai-vault-scrabble/AI_Vault/experiments/M-396_fresh_protected_incumbent_preregistration.md).


**M-398 disposition and M-399 reservation (2026-11-09):** M-398 completed its reused-M-396 diagnostic with 34/40 roots; six hit the 120s cap, zero errors. The six-world paired displacement gate selected no challengers and did not meet its preregistered signal (gated minus unconditional protected regret ?1.405, root-bootstrap 95% CI [?3.662,+0.657]). No strength inference. Reserve fresh seeds `20266980-20267019` for 40 serial balanced-seat M-357 `macondo-simming` observations for M-399. Any collector timeout retires the full block; no replacement/retry. M-310 must pass before extracting roots. Next fresh seed: `20267020`. M-399 tests a two-finalist, 12-common-world evidence schedule at the same 96-call discovery budget, with a frozen narrow12 control and independent 64-world holdout.


**M-399 disposition and M-400 reservation (2026-11-09):** M-399 collection started on `20266980-20267019` but failed on the first Mitsake move because global site-packages loaded a stale `scrabble_native` extension without `last_depth2_root_movegen_ms`. Zero games completed; trace is empty; no M-310 or analysis. Retire all 40 seeds; no retries/substitutions. The validated fix is to use the new `mitsake/.venv` and `maturin develop --release`; its extension exposes the required symbol and four focused tests pass. Reserve fresh seeds `20267020-20267059` for M-400 using the same two-finalist/12-shared-world preregistered algorithm, with the venv interpreter for collection and M-310. Next unreserved seed: `20267060`. Any collection/runtime failure retires the new block; do not reuse M-399 seeds.


**M-400 disposition and M-401 reservation (2026-11-09):** M-400 completed all 40 observation games in 8,209s; M-310 passed 40/40 (zero exclusions/privacy violations; 469 unseen checks). Root analysis was invalid: 37 complete, two timed out, one position had 32 legal candidates, so the frozen exactly-48 pool requirement failed. Post-failure candidate-generation-only audit found native/Python parity and narrow12 prefix intact; no evaluator calls on that root. No primary statistic, no strength inference; consume block `20267020-20267059`. Reserve fresh `20267060-20267099` for M-401, which accepts actual ranked candidate cardinalities 20?48 and uses the actual count for each root's holdout oracle; below-20 roots are preregistered ineligible before evaluator calls. Use the verified Mitsake venv and no retries. Next unreserved seed: `20267100`.

**M-401 disposition and M-402 reservation (2026-11-10):** M-401 used fresh seeds `20267060-20267099`; M-310 passed 40/40. The variable-cardinality analysis completed 31/40 roots, with nine frozen 120s timeouts, no ineligible roots or integrity errors. Gated-minus-static protected regret was -1.239 (root-bootstrap 95% CI [-2.360,-0.326]), missing its preregistered -2 mean criterion; gated regret was +1.995 versus narrow12. No strength inference. Retire the protected scout/displacement gate family; no threshold tuning. Reserve fresh paired screen seeds `20267100-20267104` for M-402, a preregistered repeat of EX-279 using the exact-output M-316 batched normalized tau=3 posterior path. Conditional confirm `20267105-20267124` and guardrail `20267125-20267129` are reserved only if the frozen five-game screen gates pass; retire unused blocks without substitution. Next unreserved seed after reservations: `20267130`.

**M-402 disposition (2026-11-10):** Both arms completed the five-game matched screen on seeds `20267100-20267104`; M-310 passed both (59/59 control and 66/66 treatment unseen checks; no exclusions/privacy violations). Treatment mean spread -64.8 failed the >-40 non-crushing rule. Full-decision compute 4,901ms vs 5,780ms control (-15.2%) failed +/-5%; paired mean spread difference -9.2, 95% t CI [-180.3,+161.9], inconclusive. Do not run confirm `20267105-20267124` or guardrail `20267125-20267129`; retire both blocks unused, no replacements. Next unreserved seed: `20267130`. Next diagnostic is M-403 identical-held-state compute measurement; reserve seeds only if it is followed by a new panel and preregistration.


**M-413/M-414 disposition (2026-11-10):** M-413's fresh seeds `20267135-20267144` passed M310 but the analysis stopped at six of 30 roots under its 180s/root cap; no algorithm statistic, no retries. M-414 used fresh seeds `20267145-20267154`; all ten Macondo games completed, M310 passed 10/10, and all 30 preregistered roots completed under the 240s/root cap. The independent-start KG treatment was adverse (+2.710 regret vs common-start KG, game-cluster bootstrap 95% [+1.281,+4.214]); no strength inference. Both blocks are retired. Next unreserved seed: `20267155`.


**M-415 reservation (2026-11-10):** Reserve fresh seeds `20267155-20267164` for ten serial balanced-seat NWL23 public-position games against Macondo v0.13.8 `macondo-simming`, under the unchanged M-386 configuration. This supplies the registered M-415 Top-Two Probability move-identification study, not a strength panel. Any collection or M-310 integrity failure retires all ten seeds; no retries, substitutions or replacements. M-310 must pass 10/10 before root evaluation. Next unreserved seed after reservation: `20267165`. Freeze: [M-415 preregistration](../../ai-vault-scrabble/AI_Vault/experiments/M-415_top_two_probability_sampling_preregistration.md).


**M-415 disposition (2026-11-11):** Fresh seeds `20267155-20267164` completed all ten games with zero truncations; M-310 passed 10/10 (121 unseen checks, no exclusions/privacy violations). TTP minus paired-sequential regret was +0.350, game-cluster bootstrap 95% [-1.579,+2.153]; registered improvement gate failed, interval inconclusive, no strength inference. Retire the full block. Next unreserved seed: `20267165`.

**M-417 reservation (2026-11-11):** Reserve fresh seeds `20267165-20267224` for 60 training games, `20267225-20267239` for 15 validation games, and `20267240-20267254` for 15 sealed test games. This is project-owned data collection only using the frozen M-300 teacher and NWL23 Macondo v0.13.8 `macondo-simming`; it is not a strength panel. No retries/substitutions. The entire 90-seed cohort is retired if any registered batch fails or the 8-hour collection cap is reached. Do not inspect the new test traces/manifests before a separate evaluation protocol is frozen; M-301 remains sealed. Preregistration and source/runtime freeze: [M-417](../../ai-vault-scrabble/AI_Vault/experiments/M-417_project_owned_spatial_corpus_preregistration.md). Next unreserved seed after reservation: `20267255`.

**M-432 reservation (2026-11-11):** Reserve fresh seeds `20267255-20267259` for five training games and `20267260-20267264` for five validation games to replicate the opt-in M431 exact-endgame incumbent mechanism on independent game groups. No test split, strength panel, retries, or replacements. Use a preregistered M417-derived collector with a 3,600-second cap per five-game batch and 7,200-second whole-run cap; freeze clone/runtime before collection. If any batch fails or the cap is reached, retire the full block. Preregistration: [M-432](../../ai-vault-scrabble/AI_Vault/experiments/M-432_anytime_endgame_fresh_groups_preregistration.md). Next unreserved seed: `20267265`.

**M-433 reservation (2026-11-11):** Reserve fresh seeds `20267265-20267269` for five training games and `20267270-20267284` for fifteen validation games to test M431 on public exact-endgame rows with at least 16 legal candidates. This is a move-regret diagnostic, not a strength panel. No test split, retries, or substitutions. Use a frozen M432-derived collector with a 3,600-second cap per five-game batch and 14,400-second whole-run cap; freeze collector/runtime before collection. Any batch failure or cap retires the full block. Preregistration: [M-433](../../ai-vault-scrabble/AI_Vault/experiments/M-433_high-branching_endgame_incumbent_preregistration.md). Next unreserved seed: `20267285`.

**M-434 reservation (2026-11-11):** Reserve fresh seeds `20267285-20267289` for five training games and `20267290-20267379` for ninety validation games to estimate feasibility of the unchanged M433 public complexity stratum. M433's two qualifying groups among fifteen validation games informed sample size only; no validation move-level values were opened. No test split, retries, replacements, or strength panel. Use 19 fixed five-game batches, each capped at 3,600 seconds and the full run at 14,400 seconds; freeze collector/runtime before collection. Any batch failure or cap retires the full block. Preregistration: [M-434](../../ai-vault-scrabble/AI_Vault/experiments/M-434_high-branching_cohort_sizing_preregistration.md). Next unreserved seed: `20267380`.

**M-435 reservation (2026-11-11):** Reserve fresh seeds `20267380-20267384` for five training games and `20267385-20267474` for ninety validation games. This repeats the unchanged M433 public eligibility/outcome protocol after M434's collection cap failure, adding an outer process-tree watchdog and Windows idle-sleep prevention. No test split, retries, replacements, or strength panel. Nineteen five-game batches; 3,600-second cooperative batch cap and 14,400-second supervised total cap. Freeze collector, audit, supervisor, and runtime before collection; any batch/cap failure retires the full block. Preregistration: [M-435](../../ai-vault-scrabble/AI_Vault/experiments/M-435_supervised_high-branching_replication_preregistration.md). Next unreserved seed: `20267475`.

**M-436 reservation (2026-11-12):** Reserve fresh seeds `20267475-20267489` for 15 training-only games against Macondo-hasty to estimate eligibility in the unchanged empty-bag/combined-rack<=6/candidate-slate>=16 public stratum. No validation/test split, retries, replacements, strength panel, or treatment analysis. Three fixed five-game batches, hard 900-second per-batch process-tree caps and a 3,600-second whole-run cap. Freeze M436-specific collector, supervisor, audit, and runtime before collection. Any batch/whole-run failure retires the block. Preregistration: [M-436](../../ai-vault-scrabble/AI_Vault/experiments/M-436_fast-source_cohort_pilot_preregistration.md). Next unreserved seed: `20267490`.

**M-437 reservation (2026-11-12):** Reserve fresh common seeds `20267490-20267494` for three paired five-game self-play source policies: greedy score, static equity, and lexicographic frontier-seeking. Training-only public feasibility screen; no validation/test split, move values/actions, score outcomes, or strength panel. Each policy plays both seats; the same five starting bag seeds are used across policies. Hard 900-second per-policy batch and 2,700-second whole-run external process-tree caps. Any failure retires the full block; no retry or replacement. Preregistration: [M-437](../../ai-vault-scrabble/AI_Vault/experiments/M-437_endgame_generator_illumination_preregistration.md). Next unreserved seed: `20267495`.

**M-437 disposition (2026-11-12):** Invalid launch before implementation freeze: `--help` invoked a supervisor without CLI parsing and started workers. Process tree terminated; no public audit or data analysis. Keep all generated M437 traces/manifests unopened and retire the complete seed block `20267490-20267494` without retry. The preregistered mechanism comparison was not run validly. Next unreserved seed: `20267495`.

**M-438 reservation (2026-11-12):** Reserve fresh common seeds `20267495-20267499` for the same three paired source-policy mechanisms (greedy score, static equity, frontier-seeking) after M437's invalid pre-freeze launch. M437 outputs remain unopened and are not reused. This is a training-only source-feasibility pilot, not a strength evaluation; no move/action values, outcomes, validation, or test access. Five games per policy, 900-second per-policy watchdog, 2,700-second total watchdog, no retries. Preregistration: [M-438](../../ai-vault-scrabble/AI_Vault/experiments/M-438_endgame_generator_illumination_preregistration.md). Next unreserved seed: `20267500`.

**M-439 reservation (2026-11-12):** Reserve 30 fresh common seeds `20267500-20267529` for an independent M438 frontier-source replication against greedy and static-equity self-play. Training-only public group eligibility; no action/value/outcome analysis or validation/test access. Apply paired exact McNemar tests to the two comparisons with Holm correction at familywise alpha 0.05; require frontier >=12/30 groups and corrected significance versus both controls for source confirmation. Three policy batches, 900-second each and 2,700-second total external watchdog; no retries. Preregistration: [M-439](../../ai-vault-scrabble/AI_Vault/experiments/M-439_frontier_source_replication_preregistration.md). Next unreserved seed: `20267530`.

**M-445 reservation (2026-11-12):** Reserve fresh common seeds `20267530-20267534` for five training/source-feasibility games per policy: greedy, static equity, and count-only rack mobility. This is a public phenotype feasibility pilot only; no actions, move values, scores/outcomes, validation/test access, or strength panel. Hard 1,800-second per-policy cap and 4,500-second whole-run process-tree cap; no retries or substitutions. Any policy failure retires the entire block. Freeze collector, auditor, supervisor, native runtime, and preregistration before launch. Preregistration: [M-445](../../ai-vault-scrabble/AI_Vault/experiments/M-445_rack_mobility_source_feasibility_preregistration.md). Next unreserved seed: `20267535`.

**M-446 reservation (2026-11-12):** Reserve 30 fresh common seeds `20267535-20267564` for independent confirmation of greedy, static-equity, and count-only rack-mobility source policies. Preserve M439's unchanged source-confirmation gate: mobility must reach at least 12/30 qualifying game groups and beat both controls by paired exact one-sided McNemar tests with Holm adjustment at familywise alpha .05. Public summaries only; no action/value/outcome analysis, M431 evaluation, or validation/test access. Three fixed policy batches; 900-second per-policy and 2,700-second whole-run process-tree caps; no retries/substitutions. Any failure retires the whole seed block. Freeze all sources and runtimes before collection. Preregistration: [M-446](../../ai-vault-scrabble/AI_Vault/experiments/M-446_rack_mobility_source_confirmation_preregistration.md). Next unreserved seed: `20267565`.

**M-447 reservation (2026-11-12):** Reserve five training seeds `20267565-20267569` and fifteen validation seeds `20267570-20267584` for fresh mobility-policy self-play public-state collection. M448 validation regret analysis is conditional on the public-only audit finding at least five eligible validation game groups. No retries or replacements; each fixed five-game batch capped at 3,600 seconds, total external process-tree cap 14,400 seconds. No actions, candidate values, game outcomes, private racks, or test data in collected traces. Preregistrations: [M-447](../../ai-vault-scrabble/AI_Vault/experiments/M-447_mobility_m431_cohort_preregistration.md), [M-448](../../ai-vault-scrabble/AI_Vault/experiments/M-448_m431_fresh_cohort_regret_preregistration.md). Next unreserved seed: `20267585`.

**M-450 reservation (2026-11-12):** Reserve fresh held-out mobility-policy public-state games on seeds `20267585-20267599`, in three fixed five-game validation batches. Collect public states and slate widths only; exact-complexity analysis is conditional on the public audit finding at least eight qualifying game groups. No retries/replacements; 3,600 seconds per batch and 10,800 seconds total. Preregistration: [M-450](../../ai-vault-scrabble/AI_Vault/experiments/M-450_heldout_complexity_diagnostic_preregistration.md). Next unreserved seed: `20267600`.

**M-453 reservation (2026-11-12):** Reserve ten fresh mobility-policy development games on seeds `20267600-20267609`, in two fixed five-game training batches. Public-state collection only; exact internal-order analysis follows a passing integrity/privacy audit. No retries/replacements; 3,600 seconds per batch and 7,200 seconds total. Preregistration: [M-453](../../ai-vault-scrabble/AI_Vault/experiments/M-453_internal_move_ordering_preregistration.md). Next unreserved seed: `20267610`.

**M-454 reservation (2026-11-12):** Reserve fresh held-out mobility-policy public-state games on seeds `20267610-20267624`, in three fixed five-game validation batches. Record public states/slate widths only; exact-order comparison requires at least eight eligible validation game groups. No retries/replacements; 3,600 seconds per batch and 10,800 seconds total. Preregistration: [M-454](../../ai-vault-scrabble/AI_Vault/experiments/M-454_inverted_internal_order_confirmation_preregistration.md). Next unreserved seed: `20267625`.

**M-455 reservation (2026-11-12):** Reserve ten fresh mobility-policy development games on seeds `20267625-20267634`, in two fixed five-game training batches. Public-state collection only, followed by paired exact ordering analysis. No retries/replacements; 3,600 seconds per batch and 7,200 seconds total. Preregistration: [M-455](../../ai-vault-scrabble/AI_Vault/experiments/M-455_two_ply_root_ordering_preregistration.md). Next unreserved seed: `20267635`.

**M-456 reservation (2026-11-12):** Reserve ten fresh mobility-policy development games on seeds `20267635-20267644`, in two fixed five-game training batches. Public-state collection only, followed by paired exact ordering analysis for baseline, full two-ply, and bounded K=8/16/32. No retries/replacements; 3,600 seconds per batch and 7,200 seconds total. Preregistration: [M-456](../../ai-vault-scrabble/AI_Vault/experiments/M-456_bounded_two_ply_ordering_preregistration.md). Next unreserved seed: `20267645`.

**M-457 reservation (2026-11-12):** Reserve twenty fresh mobility-policy development games on seeds `20267645-20267664`, in four fixed five-game training batches. Public-state collection only; bounded two-ply exact-order comparison requires a passing audit and at least eight eligible game groups. No retries/replacements; 3,600 seconds per batch and 14,400 seconds total; analysis cap 1,800 seconds. Preregistration: [M-457](../../ai-vault-scrabble/AI_Vault/experiments/M-457_bounded_two_ply_coverage_replication_preregistration.md). Next unreserved seed: `20267665`.

**M-457 reservation (2026-11-12):** Reserve twenty fresh mobility-policy development games on seeds `20267645-20267664`, in four fixed five-game batches. Public-state collection only; bounded two-ply exact-order comparison requires at least eight eligible game groups. No retries/replacements; 3,600 seconds per batch and 14,400 seconds total; analysis cap 1,800 seconds. Preregistration: [M-457](../../ai-vault-scrabble/AI_Vault/experiments/M-457_bounded_two_ply_coverage_replication_preregistration.md). Outcome: implementation-invalid before collection; copied supervisor invoked M456 worker and output guard rejected existing trace files. No M457 games collected. Freeze, incomplete manifest, and scripts preserved. Seeds remain reserved. Next unreserved seed: `20267665`.

**M-458 reservation (2026-11-12):** Reserve twenty fresh mobility-policy development games on seeds `20267665-20267684`, in four fixed five-game training batches. Public-state collection only; exact comparison requires a passing audit and at least eight eligible game groups. No retries/replacements; 3,600 seconds per batch, 14,400 seconds total, 1,800-second analysis cap. Preregistration: [M-458](../../ai-vault-scrabble/AI_Vault/experiments/M-458_bounded_two_ply_coverage_replication_preregistration.md). Next unreserved seed: `20267685`.

**M-463 reservation (2026-11-12):** Reserve twenty fresh mobility-policy validation games on seeds `20267685-20267704`, in four fixed five-game batches. Public states/slate widths only; exact comparison requires passing audit and at least eight eligible game groups. No retries/replacements; 3,600 seconds per batch, 14,400 seconds total, 1,200-second analysis cap. Preregistration: [M-463](../../ai-vault-scrabble/AI_Vault/experiments/M-463_root_pvs_validation_preregistration.md). Next unreserved seed: `20267705`.

**M-465 reservation (2026-11-12):** Reserve 60 fresh mobility-policy validation games on seeds `20267705-20267764`, in twelve fixed five-game batches. Public-state collection only; bounded PVS analysis requires a passing audit and at least 25 eligible validation game groups. No retries/replacements; 3,600 seconds/batch, 14,400 seconds total, 3,600-second analysis cap. Preregistration: [M-465](../../ai-vault-scrabble/AI_Vault/experiments/M-465_bounded_pvs_validation_preregistration.md). Next unreserved seed: `20267765`.
**M-466 reservation (2026-11-12):** Reserve 360 fresh mobility-policy validation games on seeds `20267765-20268124`, in 72 fixed five-game batches. Public-state collection only; bounded PVS analysis requires a passing audit and at least 200 eligible validation game groups. No retries/replacements; 3,600 seconds/batch, 14,400 seconds total, 3,600-second analysis cap. Preregistration: [M-466](../../ai-vault-scrabble/AI_Vault/experiments/M-466_bounded_pvs_replication_preregistration.md). Next unreserved seed: `20268125`.


**M-482 reservation (2026-11-12):** Reserve five fresh uniform-control public-state games on seeds `20268178-20268182` against pinned NWL23 Macondo v0.13.8 `macondo-simming`. These follow M476 retired conditional seeds `20268153-20268177`. This is a data/decision-leverage screen, not a strength panel. Capture public transitions and the acting Mitsake rack only; no opponent hidden rack may enter the engine or analysis. One 7,200-second batch, no retries, substitutions, or replacements. Next unreserved seed: `20268183`. Preregistration: [M482](../../ai-vault-scrabble/AI_Vault/experiments/M-482_decision_leverage_pilot_preregistration.md).


**M484 reservation (2026-11-12):** Reserve five fresh public-state games on seeds `20268183-20268187` against pinned NWL23 Macondo v0.13.8 `macondo-simming`, uniform Mitsake control configuration. This is a full-depth-2 decision-value diagnostic, not a strength panel. Capture public transitions and acting Mitsake racks only; do not expose opponent hidden racks. One 3,600-second collection cap and 3,600-second analysis cap; no retries, substitutions, or replacements. Next unreserved seed: `20268188`. Preregistration follows this reservation.

**M484 disposition (2026-11-12):** All five games on `20268183-20268187` completed; seeds consumed. Full-depth-2 decision-regret screen gate failed (mean -0.153, only 2/5 groups positive; cluster interval spans zero). No confirmation. Next fresh seed: `20268188`. See [M484 results](../../ai-vault-scrabble/AI_Vault/experiments/M-484_full_depth2_posterior_regret_results.md).

**M485 reservation (2026-11-12):** Reserve five fresh NWL23 Macondo v0.13.9 `FAST_ML_BOT` frontier-screen games on seeds `20268188-20268192`, using the bundled `macondo-tf` model and CPU ONNX Runtime 1.29.1. Mitsake uses the frozen EX-182 court; this is a separate exploratory opponent track, not the official v0.13.8 ladder or promotion court. One 7,200-second cap, no retries or substitutions. Record per-decision wall time for both seats. Preregistration: [M485](../../ai-vault-scrabble/AI_Vault/experiments/M-485_macondo_tf_frontier_screen_preregistration.md). Next unreserved seed: `20268193`.

**M485 disposition (2026-11-12):** All five games on `20268188-20268192` completed legally in 108.9 seconds with no truncation. Mitsake won 3/5; mean spread +110.6, t95 interval [-22.4,+243.6]. Screen was not crushed, but the interval is inconclusive and does not support a strength claim. Seeds consumed. See [M485 results](../../ai-vault-scrabble/AI_Vault/experiments/M-485_macondo_tf_frontier_screen_results.md).

**M486 reservation (2026-11-12):** Reserve twenty fresh NWL23 characterization games on seeds `20268193-20268212` against Macondo v0.13.9 `FAST_ML_BOT` using the `macondo-tf` model, with the same EX-182 Mitsake court and frozen CPU/runtime configuration as M485. One 14,400-second cap, no retries, substitutions, or replacements. This is an exploratory frontier confirmation, not the official ladder or promotion court. Preregistration: [M486](../../ai-vault-scrabble/AI_Vault/experiments/M-486_macondo_tf_frontier_confirm_preregistration.md). Next unreserved seed: `20268213`.

**M486 disposition (2026-11-12):** All 20 games on `20268193-20268212` completed legally in 429.9 seconds with no truncations. Mitsake went 8-12; mean spread -19.95, preregistered t95 interval [-63.55,+23.65]. Both frontier advantage and disadvantage criteria failed; classify inconclusive. Seeds consumed. See [M486 results](../../ai-vault-scrabble/AI_Vault/experiments/M-486_macondo_tf_frontier_confirm_results.md).

**M487 reservation (2026-11-12):** Reserve ten fresh paired NWL23 game seeds `20268213-20268222`. Play both Macondo v0.13.9 `FAST_ML_BOT` models (`macondo-tf` and `macondo-tf-selfplay`) once on each seed, for 20 total games, with identical EX-182 Mitsake settings and alternating seats in each arm. This tests the opponent-specific model-transfer hypothesis using common tile seeds. One 14,400-second total cap, no retries, substitutions, or replacements. This is exploratory and not a ladder/promotion result. Preregistration: [M487](../../ai-vault-scrabble/AI_Vault/experiments/M-487_paired_macondo_transformer_models_preregistration.md). Next unreserved seed: `20268223`.

**M487 disposition (2026-11-12):** Both ten-game arms completed in a combined 408.6 seconds, with zero truncations. Paired `selfplay-default` Mitsake spread difference was -30.7, paired t95 interval [-84.68,+23.28]; model-identity effect is inconclusive. Seeds consumed. See [M487 results](../../ai-vault-scrabble/AI_Vault/experiments/M-487_paired_macondo_transformer_models_results.md).

**M488 reservation (2026-11-12):** Reserve five fresh NWL23 screen games on seeds `20268223-20268227` against Macondo v0.13.9 `SIMMING_INFER_BOT`, using the shipped rack-inference policy and one 1,200ms decision context cap, with the same EX-182 Mitsake court. One 7,200-second total screen cap; no retries, substitutions, or replacements. A diagnostic preflight on an already consumed public opening state may be used only to verify the wrapper budget, model loading, and move legality; it contributes no strength observation. This remains a separate exploratory frontier track. Preregistration: [M488](../../ai-vault-scrabble/AI_Vault/experiments/M-488_macondo_inference_simming_screen_preregistration.md). Next unreserved seed: `20268228`.

**M488 disposition (2026-11-12):** The consumed-state technical preflight returned a legal `SIMMING_INFER_BOT` opening move in 1,116ms under the 1.2s context. All five fresh games on `20268223-20268227` completed legally in 125.2s with no truncations. Mitsake went 3-2; mean spread +14.2, descriptive t95 interval [-118.4,+146.8]. Not crushed; screen inconclusive. Seeds consumed. See [M488 results](../../ai-vault-scrabble/AI_Vault/experiments/M-488_macondo_inference_simming_screen_results.md).

**M489 reservation (2026-11-12):** Reserve twenty fresh NWL23 characterization games on seeds `20268228-20268247` against the same Macondo v0.13.9 `SIMMING_INFER_BOT`, 1.2s per-decision context, one-thread cap, and seeded helper frozen in M488. Keep EX-182 Mitsake settings identical. One 14,400-second cap; no retries, substitutions, or replacements. This is an exploration confirm only, not the official v0.13.8 ladder or promotion court. Preregistration: [M489](../../ai-vault-scrabble/AI_Vault/experiments/M-489_macondo_inference_simming_confirm_preregistration.md). Next unreserved seed: `20268248`.


**M489 disposition (2026-11-12):** Seven games completed and seed 20268235 partially played; the Macondo v0.13.9 inference-simming helper hit its 1.2s context deadline in an endgame and panicked. The preregistered integrity rule retires the full block 20268228?20268247; partial traces are diagnostic only. Next fresh seed: 20268248. See [M489 failure report](../../ai-vault-scrabble/AI_Vault/experiments/M-489_macondo_inference_simming_confirm_results.md).

**M490 reservation (2026-11-12):** Reserve five fresh NWL23 frontier screen games on seeds 20268248?20268252 against Macondo v0.13.9 `SIMMING_INFER_BOT`, one simulation thread, with matched 3,000ms per-decision caps for Mitsake and Macondo. Keep EX-182 search architecture and all other flags fixed. One 7,200-second cap; no retries, substitutions, or replacements. This is a feasibility-aware exploratory screen, not the official v0.13.8 ladder or promotion court. Preregistration: [M490](../../ai-vault-scrabble/AI_Vault/experiments/M-490_macondo_inference_simming_3s_screen_preregistration.md). Next unreserved seed: 20268253.


**M490 disposition (2026-11-12):** All five games on 20268248?20268252 completed with no truncations in 243.5s. Mitsake went 2?3, mean spread +20.6, t95 df4 [-165.2,+206.4]; inconclusive, not crushed. Configured 3s contexts completed without Macondo panic. Wrapper elapsed times include process overhead (Macondo median 3,099ms, max 3,347ms). Seeds consumed. See [M490 results](../../ai-vault-scrabble/AI_Vault/experiments/M-490_macondo_inference_simming_3s_screen_results.md). Next fresh seed: 20268253.

**M491 reservation (2026-11-12):** Reserve 20 fresh characterization games on seeds 20268253?20268272 against Macondo v0.13.9 `SIMMING_INFER_BOT`, matched nominal 3,000ms contexts, same M490 helper/config and EX-182 except 3s cap. One 14,400s cap; no retries/replacements. Exploratory, not official ladder/promotion. Preregistration: [M491](../../ai-vault-scrabble/AI_Vault/experiments/M-491_macondo_inference_simming_3s_confirm_preregistration.md). Next fresh seed: 20268273.


**M491 disposition (2026-11-12):** All 20 games on 20268253?20268272 completed legally in 965.6s with no truncations. Mitsake went 8?12; mean spread +1.6, t95 df19 [-48.7,+51.9], inconclusive. Seeds consumed. See [M491 results](../../ai-vault-scrabble/AI_Vault/experiments/M-491_macondo_inference_simming_3s_confirm_results.md). Next fresh seed: 20268273.

**M492 reservation (2026-11-12):** Reserve 20 common fresh seeds 20268273?20268292 for paired Macondo v0.13.9 `SIMMING_BOT` vs `SIMMING_INFER_BOT` arms, both against identical EX-182 configuration with matched 3,000ms contexts; 40 games total. Same seed/seat schedule per pair. One 14,400s cap; no retries/replacements. Preregistration: [M492](../../ai-vault/scrabble/AI_Vault/experiments/M-492_paired_macondo_inference_ablation_preregistration.md). Next fresh seed: 20268293.


**M492 disposition (2026-11-12):** Plain `SIMMING_BOT` arm on paired seeds 20268273?20268292 stopped after nine complete games and one partial game (seed 20268281) when the 3s endgame context expired and Macondo panicked. Inference arm did not start; the full paired block is retired, with no pair analysis. See [M492 failure report](../../ai-vault-scrabble/AI_Vault/experiments/M-492_paired_macondo_inference_ablation_results.md). Next fresh seed: 20268293.

**M493 reservation (2026-11-12):** Reserve five common fresh seeds 20268293?20268297 for paired 10s feasibility checks against v0.13.9 `SIMMING_BOT` and `SIMMING_INFER_BOT` (10 games). Both engines receive nominal 10,000ms contexts. Feasibility only, no strength analysis; 7,200s cap, no retries/replacements. Preregistration: [M493](../../ai-vault-scrabble/AI_Vault/experiments/M-493_paired_macondo_inference_10s_feasibility_preregistration.md). Next fresh seed: 20268298.


**M493 disposition (2026-11-12):** Both Macondo modes completed all five common seeds 20268293?20268297 at 10s contexts (10/10 games, zero truncations/timeouts/panics); total wall time 1,275.0s. Feasibility only; no strength statistics. Seeds consumed. See [M493 results](../../ai-vault-scrabble/AI_Vault/experiments/M-493_paired_macondo_inference_10s_feasibility_results.md). Next fresh seed: 20268298.

**M494 reservation (2026-11-12):** Reserve 20 common seeds 20268298?20268317 for paired Macondo v0.13.9 `SIMMING_BOT` vs `SIMMING_INFER_BOT`, each against identical EX-182 and matched 10s contexts (40 games total), identical seats per pair. Total cap 14,400s; no replacements/retries. Exploratory paired ablation. Preregistration: [M494](../../ai-vault-scrabble/AI_Vault/experiments/M-494_paired_macondo_inference_10s_ablation_preregistration.md). Next fresh seed: 20268318.


**M494 disposition (2026-11-12):** All 40 games on common seeds 20268298?20268317 completed with no truncations/panics. Paired inference-minus-plain Mitsake spread +15.55, t95 df19 [-17.61,+48.71], inconclusive (7 positive, 2 negative, 11 ties). No strength/default/champion inference. Seeds consumed. See [M494 results](../../ai-vault-scrabble/AI_Vault/experiments/M-494_paired_macondo_inference_10s_ablation_results.md). Next fresh seed: 20268318.

**M495 reservation (2026-11-12):** Reserve 40 fresh common seeds 20268318?20268357 for paired Macondo v0.13.9 `SIMMING_BOT` vs `SIMMING_INFER_BOT`, both against EX-182 at matched 10s contexts (80 games total), identical seat assignment per pair. Total 14,400s; no retries/replacements. Primary is fresh paired mean difference; do not pool M494. Preregistration: [M495](../../ai-vault-scrabble/AI_Vault/experiments/M-495_paired_macondo_inference_10s_replication_preregistration.md). Next fresh seed: 20268358.


**M495 disposition (2026-11-12):** All 80 games on common seeds 20268318?20268357 completed with no truncations or panics. Fresh paired inference-minus-plain mean -15.50, t95 df39 [-43.54,+12.54], 10 negative, 11 positive, 19 ties; inconclusive. M494 is not pooled. Seeds consumed. See [M495 results](../../ai-vault-scrabble/AI_Vault/experiments/M-495_paired_macondo_inference_10s_replication_results.md). Next seed: 20268358.

**M496 reservation (2026-11-12):** Reserve 40 common fresh seeds 20268358?20268397 for paired Macondo v0.13.9 `FAST_ML_BOT` model comparison (`macondo-tf` vs `macondo-tf-selfplay`) against unchanged EX-182 at the M487 1.2s configuration (80 games). Same seed/seat schedule. Total cap 14,400s; no retries/replacements. Preregistration: [M496](../../ai-vault-scrabble/AI_Vault/experiments/M-496_paired_macondo_transformer_models_replication_preregistration.md). Next seed: 20268398.


**M496 disposition (2026-11-12):** M496 stopped during its first game after Mitsake's legal opening move on seed 20268358; Macondo could not load ONNX Runtime API v29 because `MACONDO_ONNX_RUNTIME_LIB` was missing. No game completed; retire the entire reserved block 20268358?20268397 under the integrity rule. Partial turn retained, no strength inference. Next fresh seed: 20268398.

**M497 reservation (2026-11-12):** Reserve 40 common fresh seeds 20268398?20268437 for paired Macondo v0.13.9 `FAST_ML_BOT` models (`macondo-tf` vs `macondo-tf-selfplay`) against unchanged EX-182 at 1.2s settings (80 games). Both invocations explicitly use frozen ONNX Runtime 1.29.1 via `MACONDO_ONNX_RUNTIME_LIB`. Same seed/seat schedule; 14,400s cap; no retries/replacements. Preregistration: [M497](../../ai-vault-scrabble/AI_Vault/experiments/M-497_paired_macondo_transformer_models_replication_preregistration.md). Next seed: 20268438.


**M497 disposition (2026-11-12):** M497 stopped on its first game after Mitsake's legal opening on seed 20268398; despite setting `MACONDO_ONNX_RUNTIME_LIB`, Macondo still used ORT 1.17.1 and rejected the model API. No game completed; retire seeds 20268398?20268437, preserve partial trace, no strength inference. Diagnose effective ORT path before another panel. Next fresh seed: 20268438 (unreserved).


**M498 reservation (2026-11-12):** Reserve 40 common fresh seeds 20268438?20268477 for paired Macondo v0.13.9 `FAST_ML_BOT` models (`macondo-tf` vs `macondo-tf-selfplay`) against unchanged EX-182 at M487 settings (80 games). Use verified `MACONDO_ONNXRUNTIME_LIB` for pinned ONNX Runtime 1.29.1. Same seats per seed; 14,400s cap; no retries/replacements. Preregistration: [M498](../../ai-vault-scrabble/AI_Vault/experiments/M-498_paired_macondo_transformer_models_runtime_corrected_preregistration.md). Next seed: 20268478.


**M498 disposition (2026-11-12):** All 80 games on common seeds 20268438?20268477 completed with zero truncations or runtime failures. Paired self-play-minus-default Mitsake spread +4.975, t95 df39 [-27.68,+37.63], inconclusive (17 negative, 20 positive, 3 ties). M487's 10-pair negative point estimate did not replicate in direction; no model superiority claim. Seeds consumed. See [M498 results](../../ai-vault-scrabble/AI_Vault/experiments/M-498_paired_macondo_transformer_models_results.md). Next seed: 20268478.

**M499 reservation (2026-11-12):** Reserve 100 common fresh seeds 20268478?20268577 for paired Macondo v0.13.9 `FAST_ML_BOT` models (`macondo-tf` vs `macondo-tf-selfplay`) against unchanged EX-182 (200 games). Same seats per seed; corrected `MACONDO_ONNXRUNTIME_LIB` binding; 14,400s cap; no retries/replacements. Primary estimate uses only this independent cohort. Preregistration: [M499](../../ai-vault/scrabble/AI_Vault/experiments/M-499_paired_macondo_transformer_models_100pair_preregistration.md). Next seed: 20268578.


**M499 disposition (2026-11-12):** All 200 games on common seeds 20268478?20268577 completed with no truncations. Selfplay-minus-default paired Mitsake spread +19.61, t95 df99 [+2.93,+36.29], 61 positive, 34 negative, 5 ties. Default transformer is measurably tougher for Mitsake EX-182 than self-play at this version/budget; M487's direction falsified in this domain. No general rating/promotion claim. Seeds consumed. See [M499 results](../../ai-vault-scrabble/AI_Vault/experiments/M-499_paired_macondo_transformer_models_100pair_results.md). Next seed: 20268578.

**M500 reservation (2026-11-12):** Reserve 200 fresh NWL23 games 20268578?20268777: EX-182 vs Macondo v0.13.9 `FAST_ML_BOT` using `macondo-tf`, 1.2s nominal budget, ONNX Runtime 1.29.1. Total cap 14,400s; no retries/replacements. Direct matchup characterization, not promotion. Preregistration: [M500](../../ai-vault-scrabble/AI_Vault/experiments/M-500_macondo_tf_200game_characterization_preregistration.md). Next seed: 20268778.

**M500 disposition (2026-11-12):** All 200 games on fresh seeds 20268578-20268777 completed, zero truncations. Mean Mitsake spread -7.73, t95 df199 [-20.71,+5.25], W/D/L 88/2/110; inconclusive under the frozen rule. Seat-stratified means were +9.78 as starter and -25.24 second; diagnostic only. Next seed 20268778 remains unassigned until a fresh M501 preregistration follows a source audit of seed/deal reproducibility under reversed seats. See [M500 results](../../ai-vault-scrabble/AI_Vault/experiments/M-500_macondo_tf_200game_characterization_results.md).

**M501 reservation (2026-11-12):** Reserve 100 paired seed blocks 20268778-20268877 (200 games): for each seed, adjacent game indices 0/1 reverse the EX-182 and Macondo seats while preserving the deterministic initial tile shuffle. This is a seat-asymmetry diagnostic, not a strength or promotion panel. Preregistration: [M501](../../ai-vault-scrabble/AI_Vault/experiments/M-501_seat_swap_diagnostic_preregistration.md); RNG audit: [seed/seat mapping](../../ai-vault-scrabble/AI_Vault/experiments/M-501_seed_swap_rng_audit.md). Next fresh seed after reservation: 20268878.

**M501 disposition (2026-11-12):** Retire the entire reserved seed block 20268778-20268877 after five complete games and one partial game; launch omitted `MACONDO_BOT_SIM_THREADS=1`, so the Macondo runtime did not match the frozen configuration. Preserve 140 partial turn rows; no analysis or strength inference. Do not reuse these seeds. See [failure report](../../ai-vault-scrabble/AI_Vault/experiments/M-501_seat_swap_diagnostic_failure.md). Next fresh seed: 20268878.

**M502 reservation (2026-11-12):** Reserve 100 fresh paired seeds 20268878-20268977 (200 games) for the same preregistered seat-swap diagnostic, with the helper's actual `MACONDO_BOT_SIM_THREADS=1` explicitly frozen. No pooling with M500/M501. Preregistration: [M502](../../ai-vault-scrabble/AI_Vault/experiments/M-502_seat_swap_diagnostic_preregistration.md). Next fresh seed: 20268978.

**M501 source/config correction:** In addition to omitting `MACONDO_BOT_SIM_THREADS=1`, M501 selected the default helper rather than the frozen cgo-1p2 helper; the timeout override was therefore not effective. Entire seed block 20268778-20268877 retired. No analysis. See M501 failure report.

**M502 disposition (2026-11-12):** Retire all seeds 20268878-20268977 after one complete and one partial game. The panel used default `macondo-cgp-bot.exe`, not the frozen cgo-1p2 helper; the decision timeout was ignored. Preserve 32 turn rows; no analysis. See [M502 failure report](../../ai-vault-scrabble/AI_Vault/experiments/M-502_seat_swap_diagnostic_failure.md). Next fresh seed: 20268978.

**M503 reservation (2026-11-12):** Reserve 100 fresh paired seeds 20268978-20269077 (200 games) for the same seat-swap diagnostic. Freeze and explicitly set `MACONDO_CGP_BOT_EXE` to `.tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe`, plus its 1.2s decision override and one-thread setting. Do not pool M500-M502. Preregistration: [M503](../../ai-vault-scrabble/AI_Vault/experiments/M-503_seat_swap_diagnostic_preregistration.md). Next fresh seed: 20269078.

**M503 disposition (2026-11-12):** Retire all seeds 20268978-20269077. The first game failed before completion because the helper inherited the user's v0.13.8 `data-path`; the launch omitted `MACONDO_DATA_PATH`, which is distinct from `MACONDO_DIR`. Preserve partial telemetry; no analysis. See [M503 failure report](../../ai-vault-scrabble/AI_Vault/experiments/M-503_seat_swap_diagnostic_failure.md). Next fresh seed: 20269078.

**M504 reservation (2026-11-12):** Reserve 100 paired seeds 20269078-20269177 (200 games). Explicitly set `MACONDO_DATA_PATH` to the frozen v0.13.9 data directory, the frozen cgo-1p2 helper executable, its 1.2s timeout override, and one simulation thread. Do not pool M500-M503. Preregistration: [M504](../../ai-vault-scrabble/AI_Vault/experiments/M-504_seat_swap_diagnostic_preregistration.md). Next fresh seed: 20269178.

**M504 disposition (2026-11-12):** All 100 seat-swap pairs on seeds 20269078-20269177 completed across two non-overlapping run segments; total wall 4,553s, within 14,400s. Primary start-minus-second spread delta +31.27, paired t95 df99 [-0.70,+63.24], so the lower-bound gate failed; INCONCLUSIVE. Pair-average spread -3.63 (95% CI [-15.89,+8.64]); W/D/L 94/0/106. No pooling with M500 or strength/promotion inference. See M504 result JSON/MD and continuation freeze. Next fresh seed: 20269178.

**M505 reservation (2026-11-12):** Reserve 200 fresh paired seeds 20269178-20269377 (400 games), in four sequential 50-pair segments. Same-deal seat assignment and EX-182/Macondo v0.13.9 configuration as M504; explicit cgo-1p2 helper, MACONDO_DATA_PATH, ONNX Runtime 1.29.1, 1.2s helper decision cap, and one simulation thread. Primary is 200-pair start-minus-second delta, paired t95 df199, lower endpoint >0 gate. No pooling. Preregistration: [M505](../../ai-vault-scrabble/AI_Vault/experiments/M-505_seat_assignment_confirmation_preregistration.md). Next fresh seed: 20269378.

**M505 disposition (2026-11-13):** All four segments completed: 200 fresh paired seeds / 400 games, zero truncations, total wall 8,736s of 14,400. Primary start-minus-second spread +26.66, paired t95 df199 [+4.79,+48.53]; the preregistered joint seat-assignment effect is supported in this cohort. Pair-average spread -3.45, 95% CI [-11.93,+5.04], so overall strength remains unresolved. W/D/L 179/1/220. No pooling with M500/M504 and no promotion/default change. Two deviations are archived: segment-1 summary exposure and raw v0.13.8 fallback label despite frozen v0.13.9 binaries. Next fresh seed 20269378.

**M506 reservation (2026-11-13):** Reserve 200 fresh paired seeds 20269378-20269577 (400 games), in four sequential 50-pair segments. Same EX-182/Macondo setup and search settings as M505, but paired games reverse seats while holding each named agent's initial rack fixed; initial rack/bag fingerprints are audited. Primary move-order contrast uses paired t95 df199, lower endpoint >0 gate. Secondary M505-minus-M506 effect decomposition uses Welch CI. Preregistration: [M506](../../ai-vault-scrabble/AI_Vault/experiments/M-506_move_order_vs_rack_assignment_preregistration.md). Next fresh seed: 20269578.

**M506 disposition (2026-11-13):** Segment 3's runner disappeared after 80 terminal games and one incomplete game in seed 20269518. Retire that pair without retry/replacement; continue the nine untouched registered seeds 20269519-20269527 in separate files. Final retained sample 199 pairs / 398 terminal games; all retained rack and ordered-bag fingerprints match, completed-run truncations 0, reported wall 6,927.1s. Attrition-aware diagnostic: held-rack start-minus-second +21.21, t95 df198 [+3.05,+39.36]; M505-minus-M506 component +5.45, Welch 95% [-22.88,+33.79]; pair-average -11.32, 95% [-22.15,-0.49]. The exact 200-pair preregistered gate was not completed; no strength/promotion inference. See interruption deviation and attrition report. Next unreserved seed remains 20269578.

**M510 reservation (2026-11-13):** Reserve five fresh common NWL23 seeds 20269578-20269582 for paired five-game arms: EX-182 inner score control vs opt-in counter_search_expected, each against Macondo v0.13.9 SIMMING_BOT under identical 1,200ms Mitsake / 3,000ms Macondo decision contexts (10 games total). Deterministic same-seed Macondo helper, one simulation thread; combined 7,200s cap; no retries/replacements. Exploratory screen only, no ladder/promotion. Preregistration: [M510](../../ai-vault-scrabble/AI_Vault/experiments/M-510_information_set_response_screen_preregistration.md). Seeds reserved; next fresh seed: 20269583.

**M510 disposition (2026-11-13):** Retire all reserved seeds 20269578-20269582 after setup failure before the first completed game: helper inherited MACONDO_DEFAULT_LEXICON=ENABLE1 and could not load that lexicon. Mitsake opening was legal; Macondo returned no move; no strength inference. Preserve partial artifacts under M510. Corrected isolated helper check passed with explicit NWL23. New fresh block reserved for M511; do not reuse M510 seeds.

**M511 reservation (2026-11-13):** Reserve five fresh common NWL23 seeds 20269583-20269587 for paired EX-182 inner score control vs opt-in counter_search_expected, five games per arm against Macondo v0.13.9 SIMMING_BOT; identical 1,200ms Mitsake / 3,000ms Macondo contexts, explicit MACONDO_DEFAULT_LEXICON=NWL23, one simulation thread and deterministic helper seeds. Combined 7,200s cap; no retries/replacements. Exploratory only. Preregistration: [M511](../../ai-vault-scrabble/AI_Vault/experiments/M-511_information_set_response_screen_preregistration.md). Next fresh seed: 20269588.

**M511 disposition (2026-11-13):** All five common seeds 20269583-20269587 completed legally in both arms (10 games, no truncation/timeout). Treatment-minus-control mean -55.8, paired t95 df4 [-164.6,+53.0], 0/5 positive pairs; registered positive-mean screen continuation rule failed, so no 20-game confirm. At similar median decision time (928ms vs 923ms), treatment completed 1,433 full depth-2 trials vs 6,123 control. Do not rerun unchanged. See M511 results. Next fresh benchmark seed: 20269588.

**M513 reservation (2026-11-13):** Reserve five common fresh NWL23 seeds 20269588-20269592 for paired EX-182 score control vs opt-in fixed-four-world counter_search_expected4, five games per arm against Macondo v0.13.9 SIMMING_BOT. Equal 1,200ms Mitsake / 3,000ms Macondo contexts, explicit NWL23 helper configuration, deterministic seed stream, one sim thread, 7,200s combined cap; no replacements. Exploratory only. Preregistration: [M513](../../ai-vault-scrabble/AI_Vault/experiments/M-513_four_world_response_screen_preregistration.md). Next fresh seed: 20269593.

**M513 disposition (2026-11-13):** All five common seeds 20269588-20269592 completed legally in both arms. Four-world-minus-score paired mean +88.4, t95 df4 [-52.0,+228.8], 4/5 positive; the registered positive-mean continuation rule passed, authorizing a fresh 20-pair exploration confirmation only. No significance/promotion claim. K4 completed 2,046 full depth2 trials (K8 M511 1,433; score control 6,506). Next fresh seed: 20269593.

**M514 reservation (2026-11-13):** Reserve 20 common fresh NWL23 seeds 20269593-20269612 for paired EX-182 score control vs opt-in counter_search_expected4, one game per arm per seed (40 games), same seat assignment within each pair. Macondo v0.13.9 SIMMING_BOT; equal 1,200ms Mitsake / 3,000ms Macondo contexts, explicit NWL23 helper, deterministic helper stream, one thread. Four-hour combined cap; no retries/replacements, no pooling with M513. Exploration confirmation only, not official rung/promotion. Preregistration: [M514](../../ai-vault-scrabble/AI_Vault/experiments/M-514_four_world_response_20pair_confirmation_preregistration.md). Next fresh seed: 20269613.

**M514 disposition (2026-11-13):** All 20 paired seeds 20269593-20269612 completed, no truncations/timeouts. K4-minus-score mean +42.5, paired t95 df19 [-18.7,+103.7], 12/20 positive; preregistered confirmation failed its CI lower-bound criterion. No promotion claim. K4 completed 8,733 full trials vs 26,945 score-only. One independent replication is preregistered; do not pool. Next fresh seed: 20269613.

**M515 reservation (2026-11-13):** Reserve 20 fresh common NWL23 seeds 20269613-20269632 for the single independent replication of M514: paired score control vs fixed-four-world counter_search_expected4, 40 total games against v0.13.9 SIMMING_BOT. Identical 1.2s Mitsake / 3s Macondo contexts, explicit NWL23, one thread and deterministic helper seed stream; cap 14,400s; no replacements/retries/pooling. Preregistration: [M515](../../ai-vault-scrabble/AI_Vault/experiments/M-515_four_world_response_independent_replication_preregistration.md). No further replication of unchanged package if the CI lower-bound gate fails. Next fresh seed: 20269633.


**M515 disposition (2026-11-13):** M515 completed all 20 paired seeds 20269613-20269632 (40 terminal games, zero truncations, 1,866.7s wall; all 40 frozen hashes matched). Four Mitsake decisions exceeded the frozen 1,200ms limit (3 control / 1 treatment), invalidating paired strength inference. Descriptive paired mean -51.4, nominal t95 df19 [-109.2,+6.4], 7/13 positive/negative; confirmation failed. No pooling, no promotion/default change, and no further unchanged K4 replication. Next external benchmark seed: 20269633. The next candidate is a fresh public-state mechanism-isolation diagnostic for selective allocation of response-search compute.


**M517 reservation (2026-11-13):** Reserve five fresh NWL23 common seeds 20269633-20269637 for paired EX-182 score control vs opt-in `counter_search_racing`, one game per arm per seed (10 games) against Macondo v0.13.9 SIMMING_BOT. Equal 1,200ms Mitsake / 3,000ms Macondo contexts, explicit NWL23, one thread; combined cap 7,200s; no retries/replacements/pooling. Screen integrity requires zero truncations/helper failures and zero Mitsake deadline overruns. No official rung/promotion. Preregistration: [M517](../../ai-vault-scrabble/AI_Vault/experiments/M-517_paired-world-racing_macondo_screen_preregistration.md). Next fresh seed: 20269638.


**M517 disposition (2026-11-13):** All five common seeds 20269633-20269637 completed in both arms (10 games, zero truncations, 462.49s). All freeze hashes matched. One racing-treatment decision exceeded 1,200ms (1,244.497ms at seed 20269637/game 4/turn 8), invalidating paired inference. Nominal mean -56.0, t95 df4 [-283.5,+171.5], 2/3 positive/negative; no confirmation/pooling. Next external seed: 20269638. No promotion/default change.


**M518 reservation (2026-11-13):** Reserve five fresh common NWL23 seeds 20269638-20269642 for paired EX-182 spread-objective control vs existing opt-in `win_prob` objective, one game per arm/seed (10 games) against Macondo v0.13.9 SIMMING_BOT. Identical 1,200ms Mitsake / 3,000ms Macondo contexts, explicit NWL23, one thread; 7,200s cap; no retries/replacements/pooling. Integrity requires zero truncations/helper failures and zero Mitsake deadline overruns. Preregistration: [M518](../../ai-vault-scrabble/AI_Vault/experiments/M-518_win_probability_objective_macondo_screen_preregistration.md). Next fresh seed: 20269643.


**M518 disposition (2026-11-13):** All five paired seeds 20269638-20269642 completed (10 games, zero truncations/overruns; 416.19s). All 41 frozen source/config and 20 Macondo data hashes matched. Win-prob-minus-spread paired mean -3.2, t95 df4 [-136.5,+130.1], 2/3 positive/negative; no confirmation or pooling. Next fresh benchmark seed 20269643. No default/champion change.


**M519 reservation (2026-11-13):** Reserve five fresh common NWL23 seeds 20269643-20269647 for paired EX-182 spread-objective control vs opt-in `empirical_win_prob`, one game per arm/seed (10 games) against Macondo v0.13.9 SIMMING_BOT. Equal 1,200ms Mitsake / 3,000ms Macondo contexts, explicit NWL23, one thread; combined cap 7,200s; no retries/replacements/pooling. Integrity requires zero truncations/helper failures and zero Mitsake decision overruns. Preregistration: [M519](../../ai-vault-scrabble/AI_Vault/experiments/M-519_empirical_win_probability_macondo_screen_preregistration.md). Next fresh seed: 20269648.


**M519 disposition (2026-11-13):** Five common seeds 20269643-20269647 completed all ten legal games in 468.27s, with zero truncations, helper failures, or deadline overruns. All 41 frozen files and 20 Macondo data hashes matched. Empirical-W/L-minus-spread paired mean -40.0, t95 df4 [-161.85,+81.85], 2/3 positive/negative; the preregistered continuation gate failed. Treatment completed 6,315 vs 7,135 full depth-2 trials. No confirmation/pooling/promotion. Next external seed remains 20269648. Next task: exact small information-set response-model counterexample; this diagnostic consumes no Macondo seeds.

**M524 reservation (2026-11-13):** Reserve 20 fresh common NWL23 seeds 20269648-20269667 for a paired Macondo v0.13.9 `SIMMING_BOT` decision-budget characterization. EX-182 Mitsake remains at 1,200ms in both arms; control Macondo context 3.0s, treatment 1.2s using the M523-verified helper override; same helper/model/data/thread and seat assignment within each pair. Forty games, one per arm/seed, no retries/replacements/pooling; 14,400s combined cap. This isolates opponent compute and is not a strength/promotion test. Preregistration: [M524](../../ai-vault-scrabble/AI_Vault/experiments/M-524_macondo_budget_matched_clock_characterization_preregistration.md). Next fresh external seed: 20269668.


**M524 disposition (2026-11-13):** Retire the full reserved block 20269648-20269667 without replacement. Control completed 20 games but had one Mitsake deadline overrun; 1.2s Macondo treatment failed at seed 20269655 during endgame (`context deadline exceeded`, `endGameBest` panic) after seven terminal games and one partial. Paired inference invalid; do not analyze/ pool. All 38 frozen hashes matched. Next fresh external seed: 20269668.

**M527 reservation (2026-11-13):** Reserve ten common fresh NWL23 seeds 20269668-20269677 for a paired EX-182 clock-budget screen: 1.2s control vs 3.0s treatment Mitsake decision allowance, with Macondo v0.13.9 `SIMMING_BOT` held at 3.0s in both arms. Twenty games, same seat assignment within pairs, explicit NWL23/helper/data, deterministic master seed, one simulation thread; 7,200s combined cap. No retries/replacements/pooling. Exploratory budget sensitivity only; a valid positive signal may authorize one independent confirmation but cannot promote. Preregistration: [M527](../../ai-vault-scrabble/AI_Vault/experiments/M-527_equal_3s_clock_characterization_preregistration.md). Next fresh seed: 20269678.

**M527 disposition (2026-11-13):** All ten paired seeds 20269668-20269677 completed both arms (20 terminal games), zero overruns/truncations/helper failures; all frozen hashes matched. Treatment-minus-control mean +23.4, paired t95 df9 [-56.52,+103.32], 5/10 positive. Registered positive-mean and 7/10-positive continuation rule failed; do not run the independent confirmation or pool. Both arms used Macondo 3s context; this is clock sensitivity only, not equal actual compute or a promotion result. Next fresh seed: 20269678.

**M530 reservation (2026-11-13):** Reserve 20 fresh NWL23 seeds 20269678-20269697 for a prospective rack-composition calibration replication against Macondo v0.13.9 `SIMMING_BOT` at 3s contexts. One Mitsake game per seed with frozen EX-182 at 3,000ms deadline/cap and 750ms reserve; explicit cgo-1p2 helper, NWL23 data, one simulation thread and deterministic master seed. No retries/replacements/pooling; combined collection+analysis cap 7,200s. Predictions compare softmax τ=3/6 with uniform unseen-tile proportions on exact replay; calibration only, not strength/promotion. Preregistration: [M530](../../ai-vault-scrabble/AI_Vault/experiments/M-530_fresh_rack_posterior_calibration_preregistration.md). Next fresh seed: 20269698.


**M530 disposition (2026-11-13):** All 20 fresh games completed in 976.2s; 20/20 exact replay, 230 eligible states, zero truncations/Mitsake deadline overruns, Macondo median decision 3,096.5ms. tau=6 game-equal Brier 0.003325 vs uniform 0.003313 (0.39% worse); tau=6 favored in 5/20 games; game-cluster bootstrap 95% CI for tau6-uniform [-0.000039,+0.000058]. Prospective calibration gate failed; temperature-only recalibration closed; no move-strength or promotion inference. Analysis first aborted on an incorrect terminal attribute before aggregate output; documented source-only correction retry1 completed with matching inherited inputs. Seeds spent, no reuse. Next fresh seed: 20269698.


**M542 reservation (2026-11-13):** Reserve five fresh NWL23 seeds 20269698-20269702 for collection of complete public histories against Macondo v0.13.9 `SIMMING_BOT`, using the M530 EX-182 3s/3s panel settings, explicit NWL23, cgo-1p2 helper, one thread and distinct deterministic master seed. Five games, no retries/replacements; 3,600s hard cap. This is inference-mechanism data collection, not a strength comparison. Preregistration: [M542](../../ai-vault-scrabble/AI_Vault/experiments/M-542_fresh_history_cohort_preregistration.md). Next fresh seed: 20269703.

**M542 disposition (2026-11-13):** Retire 20269698-20269702 without replacement after an unfrozen partial collection: freeze orchestration referenced a missing helper source, then the Macondo helper exited 3221225794 during the first game. Seven partial turn records retained; zero terminal games. No cohort or strength inference. Do not reuse. Next fresh seed: 20269703. See M542 failure record.


**M544 reservation (2026-11-13):** Reserve five fresh NWL23 seeds 20269703-20269707 for complete-history collection against Macondo v0.13.9 `SIMMING_BOT`, identical to M530 EX-182 3s/3s collection settings, explicit NWL23, M530-frozen cgo-1p2 helper, one thread and unique deterministic master seed. No retries/replacements/pooling; 3,600s cap. M542 seeds are retired. Discovery collection only. Preregistration: [M544](../../ai-vault-scrabble/AI_Vault/experiments/M-544_fresh_history_cohort_preregistration.md). Next fresh seed: 20269708.

**M544 disposition (2026-11-13):** Five games 20269703-20269707 completed in 234.3s; exact replay passed all 120 turn records, zero truncations/decision overruns/helper failures. Reserved seeds spent. Collection only; no strength inference. Next fresh seed: 20269708. See M544 results/audit.


**M546 reservation (2026-11-13):** Reserve ten fresh NWL23 seeds 20269708-20269717 for independent history-aware inference replication, using the fixed M530/M544 EX-182 3s panel settings against Macondo v0.13.9 SIMMING_BOT, explicit NWL23, M530-frozen cgo helper, one thread, unique deterministic master seed. No retries/replacements/pooling; 3,600s collection cap. Preregistration: [M546](../../ai-vault-scrabble/AI_Vault/experiments/M-546_independent_fresh_history_replication_preregistration.md). Next seed 20269718.

**M546 disposition (2026-11-13):** Retire 20269708-20269717 without replacement. Pre-run freeze passed; four terminal games plus one partial were recorded before Macondo v0.13.9 `endGameBest` hit `context deadline exceeded` and panicked on an empty move list. Collection gate 10/10 failed; partial cohort not analyzed. Next fresh seed 20269718. See M546 failure record.


**M547 reservation (2026-11-13):** Reserve ten fresh NWL23 seeds 20269718-20269727 for fresh public-history collection after M546's Macondo endgame deadline panic. Same M530 EX-182/Macondo v0.13.9 `SIMMING_BOT`, helper, one thread and all search settings; only Macondo decision allowance increases 3s->6s. No retries/replacements; 3,600s cap. Collection only, not strength comparison. Preregistration: [M547](../../ai-vault-scrabble/AI_Vault/experiments/M-547_six_second_macondo_history_cohort_preregistration.md). Next seed 20269728.

**M547 disposition (2026-11-13):** All ten games on seeds 20269718-20269727 completed in 764.2s at the registered Macondo 6s allowance. Exact replay passed 227 turns; zero truncations, helper failures, or Mitsake overruns. Collection only; no strength inference. Seeds spent. Next seed 20269728. See M547 results/audit.


**M553 reservation (2026-11-13):** Reserve ten fresh NWL23 seeds 20269728-20269737 for independent replication of M552's history-conditioned inference action-value diagnostic. Use Macondo v0.13.9 SIMMING_BOT at 6s for complete-history collection, identical EX-182 3s/3s panel settings, M530 cgo-1p2 helper, one thread, deterministic master seed; no retries/replacements/pooling, 3,600s collection cap. Analyze only after freeze and exact trace replay. M553 then selects first eligible state/game using the frozen M548 rule; treatment context-bound SIMMING_INFER_BOT budget10/3s versus same-state SIMMING_BOT 3s. Exact-rack immediate reply is post-choice oracle only. No strength/promotion claim. Next fresh seed: 20269738. Preregistration: [M553](../../ai-vault-scrabble/AI_Vault/experiments/M-553_fresh_action_value_replication_preregistration.md).


**M553 disposition (2026-11-13):** All ten reserved seeds 20269728-20269737 completed in 773.7s; 10/10 terminal, 237/237 exact trace replay, no truncations or decision overruns. First-eligible selector found nine states; exact parity passed 9/9. Fresh action-value replication failed: treatment proxy better 2/9 vs required >=70%, mean -25.78; own-score delta -19.44, reply-score delta +6.33. Seeds spent, no replacement/pooling. No strength inference. Next fresh seed 20269738. See M553 results and audits.

**M561 reservation (2026-11-13):** Reserve 20 fresh NWL23 seeds 20269738-20269757 for a telemetry-only reply score-regret audit against Macondo v0.13.9 SIMMING_BOT. Collect 20 games with the frozen EX-182 Mitsake settings and 6s Macondo context, one thread, pinned helper/data/lexicon, no retries/replacements, 3,600s cap. A new opt-in telemetry flag records the actual Macondo acting rack only after its policy chooses; this value is never passed to Mitsake. Analyze legal max-score regret on opponent turns; no game-outcome strength claim. Stop if hidden-rack isolation or transcript parity fails. Seeds are spent by this cohort. Preregistration: [M561](../../ai-vault-scrabble/AI_Vault/experiments/M-561_macondo_reply_score_regret_preregistration.md). Next fresh seed: 20269758.

**M561 disposition (2026-11-13):** The 20-seed block is spent; 17 complete games/215 replies met the registered minimum, with the partial final game excluded. Frozen transition replay uniquely recovered 200 legal plays and validated 15 exchanges. The registered material immediate-score mismatch rule was supported (median regret 9; 36.3% >=15, game-cluster 95% CI [26.7%,45.7%]). See M561 results and analysis amendment. No strength or promotion inference. Next fresh seed: 20269758.

**M562 reservation (2026-11-13):** Reserve 20 fresh NWL23 seeds 20269758-20269777 to test whether Mitsake's static-equity rank describes Macondo v0.13.9 SIMMING_BOT action choices better than immediate-score rank. Same EX-182 settings, 6s context, one thread, pinned helper/data/lexicon and rack-only post-choice telemetry; no replacements, 3,600s cap. Primary is paired per-turn percentile-rank shift, aggregated by game and tested with game-cluster bootstrap. No strength claim. Preregistration: [M562](../../ai-vault-scrabble/AI_Vault/experiments/M-562_static_equity_reply_rank_preregistration.md). Seeds are spent by this cohort; next fresh seed 20269778.

**M562 disposition (2026-11-13):** Retire the entire 20269758-20269777 block. Macondo v0.13.9 panicked on its six-second context at seed 20269764 after six complete games/76 replies; the minimum 15 games/200 plays was not met. No rank metrics were computed, no seeds replaced, all 27 freeze hashes matched. See M562 collection failure. Next seed 20269778.

**M563 reservation (2026-11-13):** Reserve 20 fresh NWL23 seeds 20269778-20269797 for a separate 12-second-context replication of M562's static-equity-versus-score action-rank test. All Mitsake settings, helper/version, rack telemetry, minimums, and analysis remain frozen; only Macondo context increases from 6s to 12s to address the observed endgame timeout. Do not pool with M561/M562. No retries/replacements; 3,600s cap. Preregistration: [M563](../../ai-vault-scrabble/AI_Vault/experiments/M-563_static_equity_reply_rank_replication_preregistration.md). Seeds are spent by this cohort; next fresh seed 20269798.

**M563 disposition (2026-11-13):** All 20 games completed at the registered 12-second context with 255 Macondo replies; 239 plays replayed uniquely and 16 exchanges validated. The mean static-equity minus score percentile shift was +0.0463, game-cluster 95% CI [+0.0321,+0.0620]. Positive direction, but registered +0.05 lower-bound material gate not met; M562 six-second data not pooled. See M563 results and metadata amendment. No strength inference. Next seed 20269798.

**M565 reservation (2026-11-13):** Reserve 20 fresh NWL23 seeds 20269798-20269817 to independently confirm M564's exploratory softmax action-likelihood result at Macondo v0.13.9 SIMMING_BOT, 12-second context. Compare fixed static-equity softmax (lambda=1, temperature=4) against fixed score-only softmax (lambda=0, temperature=8); no fitting or tuning on this cohort. Same EX-182 Mitsake settings, one thread, pinned binaries/lexicon, true-rack post-choice telemetry, no retries/replacements, 3,600s cap. Primary held-out per-play log-likelihood difference, game-cluster interval; no strength claim. Preregistration: [M565](../../ai-vault-scrabble/AI_Vault/experiments/M-565_softmax_reply_policy_confirmation_preregistration.md). Seeds are spent by this cohort; next fresh seed 20269818.

**M565 disposition (2026-11-13):** All 20 games at 12s completed; 237 plays/17 exchanges passed exact transition checks; all 28 frozen hashes matched. Fixed static-equity softmax gained +0.483 nats/play, game-cluster 95% CI [+0.301,+0.655], positive in 17/20 game clusters. This confirms action-choice likelihood only. See M565 results. Next seed 20269818.

**M566 reservation (2026-11-13):** Reserve 20 fresh NWL23 seeds 20269818-20269837 for direct hidden-rack composition Brier evaluation of the normalized static-equity choice posterior at temperature 4.0 versus the current 3.0 and uniform unseen-tile baseline. Use Macondo v0.13.9 SIMMING_BOT 12s, EX-182 Mitsake settings, post-choice Macondo-rack telemetry, no replacements, 3,600s cap. Select first preregistered eligible response state per game and replay hidden racks from seeds; one state/game, no rack leakage. Preregistration: [M566](../../ai-vault-scrabble/AI_Vault/experiments/M-566_calibrated_choice_likelihood_rack_brier_preregistration.md). Seed block spent by this cohort; next fresh seed 20269838.

**M566 disposition (2026-11-13):** All 20 fresh games completed; exact replay passed on 517 turn rows. Nineteen eligible states met the minimum. T4 improved Brier over T3 by 0.00009654 (game-bootstrap 95% CI [-0.00020887,-0.00001381]), but uniform remained better than T4 by 0.00004481. No strength inference. Cohort block is spent; next fresh seed 20269838. Results: [M566](../../ai-vault-scrabble/AI_Vault/experiments/M-566_calibrated_choice_likelihood_rack_brier_results.md).


**M567 reservation (2026-11-13):** Reserve 20 fresh NWL23 seeds 20269838-20269857 for held-out rack-composition calibration. Compare the raw normalized static-equity choice posterior at T4 with a fixed 50:50 blend of its tile-composition distribution and uniform unseen composition. Macondo v0.13.9 SIMMING_BOT 12s, EX-182 settings, one thread, pinned helper/data, post-choice rack telemetry; no retry/replacement, 3,600s cap. Select one first-eligible state/game using M566 rules; require 15. No strength claim. Preregistration: [M567](../../ai-vault-scrabble/AI_Vault/experiments/M-567_posterior_uniform_shrinkage_preregistration.md). Seed block spent by this cohort; next fresh seed 20269858.

**M567 disposition (2026-11-13):** 20/20 games completed; 495 transitions replayed; 20 eligible states. Half T4/half uniform blend vs T4 mean Brier -0.00007190, game-bootstrap 95% CI [-0.00020742,+0.00004705], inconclusive. No strength claim. Seeds spent; next fresh seed 20269858. See [M567 results](../../ai-vault-scrabble/AI_Vault/experiments/M-567_posterior_uniform_shrinkage_results.md).

**M568 reservation (2026-11-13):** Reserve 40 fresh NWL23 seeds 20269858-20269897 for an independent confirmation of the fixed 50:50 T4 posterior/uniform composition blend versus raw T4. Macondo v0.13.9 SIMMING_BOT 12s, EX-182 settings, one thread, pinned helper/data, true rack post-choice telemetry, no replacements, 3,600s cap. Require 30 eligible states; no pooling with M567. Preregistration: [M568](../../ai-vault-scrabble/AI_Vault/experiments/M-568_posterior_uniform_shrinkage_confirmation_preregistration.md). Seeds spent by this cohort; next fresh seed 20269898.

**M568 disposition (2026-11-13):** 40/40 games completed; 1,023 transitions replayed; 39 eligible states. Fixed half blend vs T4 mean Brier delta -0.00025412, 95% game bootstrap [-0.00033817,-0.00017342], gate passed. Uniform still better than blend by 0.00011476. No strength inference. Seeds spent; next fresh seed 20269898. See [M568 results](../../ai-vault-scrabble/AI_Vault/experiments/M-568_posterior_uniform_shrinkage_confirmation_results.md).

**M569 reservation (2026-11-13):** Reserve 40 fresh NWL23 seeds 20269898-20269937 to test the fixed 50:50 T4/uniform composition blend directly against uniform. Macondo v0.13.9 SIMMING_BOT 12s, EX-182 settings, one thread, pinned helper/data, post-choice rack telemetry; no replacements, 3,600s cap. Require 30 eligible states; no pooling with M566-M568. Preregistration: [M569](../../ai-vault-scrabble/AI_Vault/experiments/M-569_posterior_blend_vs_uniform_preregistration.md). Seeds spent by this cohort; next fresh seed 20269938.

**M569 disposition (2026-11-13):** 40/40 games completed; 1,013 transitions replayed; 40 eligible states. Blend-uniform mean Brier delta -0.00005800, 95% game bootstrap [-0.00019670,+0.00005468], inconclusive. Seeds spent; next fresh seed 20269938. See M569 posterior blend-versus-uniform results.

**M571 reservation (2026-11-13):** Reserve 40 fresh NWL23 seeds 20269938-20269977 for prospective validation of top-4 equity plus top-4 score reply-support coverage against top-4 equity alone. Macondo v0.13.9 SIMMING_BOT 12s, EX-182 settings, one thread, pinned helper/data, post-choice rack telemetry; no replacements, 3,600s cap. Preregistration requires >=30 games and >=400 valid plays. Next fresh seed 20269978.

**M571 disposition (2026-11-13):** Macondo v0.13.9 panicked after six complete games and 19 rows of the seventh; below 30-game/400-play minimum. No metrics or replacements; all 30 pre-run hashes matched. Seed block retired; next source audit before new cohort. Next fresh seed 20269978.


**M571 disposition (2026-11-13):** Seeds 20269938-20269977 are spent/retired after Macondo v0.13.9 panicked following six complete games and one partial game. The preregistered 30-game/400-play minimum was not met; no support or strength metric, no replacements. See M571 failure record and M572 source audit.


**M573 reservation (2026-11-13):** Reserve ten fresh NWL23 seeds 20269978-20269987 for a 24-second Macondo v0.13.9 SIMMING_BOT completion-feasibility probe. Same M571 helper/runtime, one thread, deterministic seed protocol, and EX-182 panel settings; only MACONDO_CGP_BOT_TIMEOUT_SIM changes from 12 to 24 seconds. Ten complete legal games, zero helper failures/panics/truncations/Mitsake deadline overruns, and <=3,600s are required. No retries, replacements, spread inference, or pooling. Preregistration: M573. Next unused seed after reservation: 20269988.

**M573 disposition (2026-11-13):** Ten games on 20269978-20269987 completed at the Macondo 24s cap, but the preregistered zero-Mitsake-overrun gate failed: 59/121 decisions exceeded 1,200ms. No strength/action metric analyzed; seeds spent. See M573 results. Next unused seed: 20269988.

**M574 reservation (2026-11-13):** Reserve ten fresh NWL23 seeds 20269988-20269997 to test the 300ms SearchAgent reserve after M573's 59/121 1,200ms deadline overruns. Keep Macondo v0.13.9 SIMMING_BOT at the frozen 24s cap and all other M573/M571 parameters fixed; warm native/trie before timing. Gate: 10/10 legal terminal games, zero truncations/helper failures/Mitsake overruns, <=3600s. Feasibility only, no outcome metrics or pooling. Preregistration M574. Next unused seed 20269998.

**M574 disposition (2026-11-13):** 10/10 games completed in 509.82s at Macondo 24s + Mitsake 300ms reserve. Zero truncations/helper failures/1200ms Mitsake overruns; max 1112.063ms; hashes 38/38. Feasibility only, no outcome metrics. Seeds 20269988-20269997 spent. Next unused seed 20269998.

**M575 reservation (2026-11-13):** Reserve 40 fresh NWL23 seeds 20269998-20270037 for Macondo v0.13.9 top4-equity versus top4-equity+top4-score action-support coverage. Use the M574-validated 24s Macondo cap and 300ms Mitsake reserve with frozen EX-182 settings, one thread, post-choice Macondo-rack telemetry; no retries or replacements, 3,600s cap. Require 40 complete games, zero failures/overruns/truncations, >=400 legal plays, exact replay and all hashes. Preregistration M575; analysis is support diagnostic only, no strength inference. Next fresh seed 20270038.

**M575 disposition (2026-11-13):** 40/40 games completed on 20269998-20270037, but zero-overrun gate failed (2/478 >1200ms, max 1286.336ms). No action-support or strength analysis. Seeds spent; no replacements. Next fresh seed 20270038.

**M584 reservation (2026-11-13):** Reserve ten fresh NWL23 seeds 20270038-20270047 to test a 400ms SearchAgent reserve for the 1,200ms decision ceiling. Use pinned Macondo v0.13.9 SIMMING_BOT, cgo-1p2 helper at 24s, one thread, deterministic master seed, warmup, frozen EX-182 settings, no retries/replacements, and 3,600s cap. Timing/integrity only; no spread, action-support, or strength analysis. Preregistration M584. Next unused seed 20270048.

**M584 disposition (2026-11-13):** Seeds 20270038-20270047 spent. Ten games completed in 488.38s; zero truncations/helper failures/1200ms overruns; 122 Mitsake decisions, maximum 959.686ms; 35/35 frozen hashes matched. Timing/integrity only, no support or strength analysis. Next fresh seed 20270048. See M584 results and integrity audit.

**M585 reservation (2026-11-13):** Reserve 40 fresh NWL23 seeds 20270048-20270087 for prospective equity-top4 versus equity/score-union-top4 action-support measurement. Use pinned Macondo v0.13.9 SIMMING_BOT at 24s, one thread, and Mitsake 400ms reserve with EX-182 structural settings; preserve post-choice Macondo rack telemetry, no retries/replacements, and 3,600s cap. Require 40/40 games, zero integrity/timing failures, >=400 valid plays, exact legal replay/rack conservation, then run the frozen 20,000-game-cluster bootstrap (seed 585). No strength inference. Next fresh seed 20270088.

**M586 reservation (2026-11-13):** Reserve ten fresh NWL23 seeds 20270088-20270097 for a Macondo v0.13.9/24s timing-feasibility test of cooperative movegen with the validated 400ms reserve. Enable only `--search-cooperative-movegen-deadline` relative to M584; retain one thread and EX-182 panel settings. No retries/replacements, 3,600s cap, no outcome/support/strength analysis. Preregistration M586. Next fresh seed 20270098.

**M585 disposition (2026-11-13):** Seeds 20270048-20270087 spent. All 40 games completed; strict timing gate failed on one Mitsake decision (1/483 >1200ms, max 1251.756ms) on seed 20270062. 37/37 hashes, zero truncations/helper failures, 1,876.30s. Action-support analyzer not run; no support or strength metrics. Next fresh seed 20270088.

**M586 disposition (2026-11-13):** Seeds 20270088-20270097 spent. Cooperative movegen feasibility passed: 10/10 terminal games, 0/126 >1200ms decisions (max 832.532ms), 88 cooperative movegen interruptions, 41/41 hashes, zero truncations/helper failures, 504.07s. Timing/integrity only; no strength or support analysis. Next fresh seed 20270098.

**M587 reservation (2026-11-13):** Reserve 40 fresh NWL23 seeds 20270098-20270137 for prospective equity-top4 versus equity/score-union-top4 action-support measurement under M586 cooperative movegen, 400ms Mitsake reserve, and pinned Macondo v0.13.9/24s cap. One thread, deterministic helper seed, post-choice Macondo rack telemetry; no retries/replacements, 3,600s cap. Require 40/40, zero timing/helper/truncation failures, >=400 legal plays, exact legal replay/rack conservation and all hashes before support analysis. Bootstrap 20,000 game resamples, seed 587, unchanged +0.05 lower-CI gate; no strength inference. Next fresh seed 20270138.

**M587 disposition (2026-11-13):** Seeds 20270098-20270137 spent. Integrity/replay passed: 40/40, zero truncations/helper failures/1200ms overruns, 495 Mitsake decisions (max 867.744ms), 329 cooperative interruptions, 46/46 hashes, 480 valid Macondo plays with legal move/score replay and rack conservation. Registered support gain +0.04979, game-cluster 95% CI [+0.02896,+0.07276]; positive interval but lower bound did not exceed +0.05, so material-gain criterion inconclusive. No strength inference. Next fresh seed 20270138.

**M588 reservation (2026-11-13):** Reserve 40 fresh NWL23 seeds 20270138-20270177 to compare E4+S8 support with E4+S4 under the M586 cooperative-movegen/400ms/24s setup. One thread, pinned deterministic Macondo helper, post-choice rack telemetry, no retries/replacements, 3,600s cap. Require 40/40, zero timing/helper/truncation failures, >=400 valid plays, exact replay/rack conservation and all hashes before analysis. Bootstrap 20,000 game resamples, seed 588; advancement lower CI >+0.02; no strength inference. Next fresh seed 20270178.

**M588 disposition (2026-11-13):** Seeds 20270138-20270177 spent. Integrity/replay passed: 40/40, 0/488 >1200ms decisions (max 861.360ms), 344 cooperative interruptions, 50/50 hashes, 467 valid Macondo plays with exact legal/score replay and rack conservation. E4+S8 minus E4+S4 coverage +0.04052, game-cluster CI [+0.02618,+0.05484]; registered +0.02 lower-bound gate passed. No playing-strength inference. Next fresh seed 20270178.

**M590 reservation (2026-11-13):** Reserve five fresh NWL23 seeds 20270178-20270182 as paired 5-game Macondo v0.13.9/24s exploratory panels: current `equity_score_union` control versus M589 `equity4_score8` treatment. Identical 1-thread helper, 1200ms decision/rollout cap, 400ms reserve, cooperative movegen enabled, EX-182 settings, paired seed block, no retries/replacements. Require 5/5 terminal games per arm and zero helper/truncation/illegal/1200ms overrun failures; if either arm fails, compute no spread comparison. Report actual work and timing. Screening only; no significance or promotion claim. Next fresh seed 20270183.

**M590 disposition (2026-11-13):** Seeds 20270178?20270182 spent and retired. Control completed, but treatment exited before completing a game because native Rust rejected `equity4_score8`; preregistered paired integrity gate failed. Do not inspect or compare control outcomes. No spread/support/strength analysis. Any repaired screen requires a new preregistration and fresh seeds starting 20270183.

**M592 reservation (2026-11-13):** Reserve 20 fresh paired NWL23 seeds 20270188?20270207 for an equal-clock exploration confirmation of fixed E4+S8 vs E12+S12 under pinned Macondo v0.13.9/24s. One thread; both arms 1200ms total/rollout caps, 400ms reserve, cooperative movegen, 8 trials, 12 configured roots, same paired seeds and EX-182 strategic settings. No retries/replacements. Four-hour combined cap, zero truncation/helper/illegal/overrun gate, frozen paired-bootstrap analyzer, no outcome analysis unless both arms pass. This is not the official EX-182 promotion court. See M592 prereg/freeze. Next fresh seed 20270208.

**M592 disposition (2026-11-13):** Seeds 20270188?20270207 spent. Both arms passed integrity. Paired mean spread delta +20.15, 95% paired bootstrap CI [?25.4,+63.0], 14/20 positive pairs; preregistered improvement gate not met. Control and treatment both 11?9. No strength or promotion claim. Actual treatment full depth-2 work was lower; investigate mechanism before any unchanged rerun. Next fresh seed 20270208.

**M593 reservation (2026-11-13):** Reserve fresh five-game NWL23 block 20270208?20270212 across three matched arms: `equity_score_union`, fixed `equity4_score8`, and candidate-aware `equity4_score8_budget96`. All same pinned Macondo v0.13.9/24s, one thread, base 8 trials, max 1200ms decision/rollout with 400ms reserve and cooperative movegen. Adaptive treatment requests ceil(96/N) trials/root for N E4+S8 roots. Mechanism gate: >=15% more completed full depth-2 trials/decision vs fixed E4+S8, higher median, exact roots/order parity, zero overruns. Descriptive screen only, no strength inference; all arms need full integrity before outcomes. 2-hour combined cap; no replacements. Preregistration M593. Next fresh seed 20270213.

**M593 disposition (2026-11-13):** Seeds 20270208?20270212 spent across three arms. All 15 games terminal; 19/19 hashes; zero truncation/helper/illegal/1200ms overrun events. Candidate order parity passed. Adaptive E4+S8 completed 74.95 full depth-2 trials/decision vs 61.86 fixed E4+S8 (+21.16%), passing registered +15% mechanism gate; no strength inference. Five-game means: control +45.4, fixed +11.6, adaptive +54.4 (descriptive only). Next fresh seed 20270213.

**M594 reservation (2026-11-13):** Reserve fresh 20-pair NWL23 seeds 20270213?20270232 across `equity_score_union`, fixed `equity4_score8`, and adaptive `equity4_score8_budget96`. Pinned Macondo v0.13.9/24s, one thread, 8 base trials, 12 candidates, matched 1200ms rollout/decision cap, 400ms reserve/cooperative movegen, same EX-182 strategic settings. Primary adaptive-vs-control; secondary adaptive-vs-fixed; paired bootstrap 20,000 reps seed594. 14,400s combined cap; zero truncation/helper/illegal/overrun gate; no retries; no analysis unless all three pass. Exploration confirmation only, not official promotion. See M594 prereg/freeze. Next fresh seed 20270233.

**M594 disposition (2026-11-14):** Seeds 20270213?20270232 spent. Three arms passed 60/60 terminal games, 19/19 hashes, zero truncation/helper/illegal/1200ms-overrun failures; total wall 2723.6s. Adaptive-minus-control +16.45, paired bootstrap CI [-17.75,+49.50], 13/20 positive; primary gate failed. Adaptive-minus-fixed +29.80, CI [-45.35,+91.25]; secondary gate failed. Adaptive absolute mean +50.90, panel CI [+4.29,+97.51] on altered timing setup, not official EX-182. Next fresh seed 20270233 for separately preregistered exact-court confirmation.

**M595 reservation (2026-11-14):** Reserve fresh paired NWL23 seeds 20270233?20270252 for the adaptive E4+S8 package on exact EX-182 court settings, paired with current `equity_score_union` control. 20 games/arm, pinned Macondo v0.13.9 SIMMING_BOT, 24s helper timeout, one thread. Both depth2/1200ms, k12/base trials8, max-score, legacy transition/utility, uniform rack/allocation, spread objective, endgame threshold6. No total-decision/reserve/cooperative override. Candidate official gate mean >=+8 and panel 95% CI lower >0. Four-hour combined cap; no retries/replacements; prereg M595. Next fresh seed 20270253.


**M595 disposition (2026-11-14):** Seeds 20270233?20270252 spent. Integrity passed (both arms 20/20 terminal, 16/16 frozen hashes, no truncation/helper/illegal/config failures; 1967.5s total). Treatment met the registered EX-182 absolute rung gate: +58.4, 95% CI [+11.33,+105.47], W?L 12?8. Control also passed at +85.25 [+24.36,+146.14], 13?7. Paired treatment-control mean -26.85 is descriptive only; no comparative interval/adoption rule was preregistered. Rung 13 clear for tested package; champion/default retained.

**M596 reservation (2026-11-14):** Reserve fresh paired NWL23 seeds 20270253?20270272 for 20 games/arm on exact EX-182: current `equity_score_union` control vs locked `equity4_score8_budget96` treatment; pinned Macondo v0.13.9 SIMMING_BOT, 24s helper, one thread. Preregistered primary is paired treatment-minus-control spread, two-sided paired t 95% CI (df=19). Adoption evidence requires mean >=+8 and lower endpoint >0; upper endpoint <0 counts against; otherwise inconclusive. Four-hour combined cap, no replacement, no pooling/tuning on M595, and no automatic champion change. See M596 preregistration and implementation freeze. Next fresh seed 20270273.

**M596 disposition (2026-11-14):** Seeds 20270253?20270272 spent. Integrity passed: 20/20 terminal games per arm, 17/17 frozen files, zero truncation/helper/illegal/config failures, 1907.1s panel time. Paired treatment-minus-control spread -40.30, t95 df=19 [-92.39,+11.79], 5 positive/14 negative/1 tie; relative-superiority criterion failed, but CI crosses zero, so inconclusive. No adoption/default change; no unchanged rerun. Next fresh seed 20270273 only after the shortlist/allocation diagnostic and preregistration.

**M597 reservation (2026-11-14):** Reserve five fresh paired NWL23 seeds 20270273?20270277 for the exact EX-182 mechanism screen: union control, fixed-96 E4+S8, and balanced cap-fill E4+S8. Pinned Macondo v0.13.9 SIMMING_BOT/24s, one thread, 1200ms rollout cap, no total deadline/reserve/cooperative override. Two-hour combined cap, no replacements. Mechanism gate and harmfulness screen are frozen in M597 preregistration. Do not launch until focused correctness/parity, release build, and pre-run hashes pass. Next fresh seed 20270278.


**M597 disposition (2026-11-14):** Seeds 20270273-20270277 spent. All 15 games were terminal on the exact shared seeds; 31/31 frozen hashes matched, and the corrected preregistered integrity audit passed. Cap-fill vs fixed96 completed 308.22 vs 94.78 full depth-2 trials/search decision (+225.2%) and used 1251.2 vs 814.1 mean search ms (+53.7%); median per-record visit range was 1. The 5-pair outcome is descriptive only (cap-fill minus union +84.0, 5/5 positive). Each of the 57 cap-hit telemetry records contained one accounted fallback; timing/overrun details are in M597 timing audit. No default change. The registered mechanism gate permits a separate fresh 20-pair relative confirmation.

**M598 reservation (2026-11-14):** Reserve fresh paired NWL23 seeds 20270278-20270297 for a 20-game/arm EX-182 comparison: current `equity_score_union` vs `equity4_score8_capfill`, pinned Macondo v0.13.9 SIMMING_BOT, 24s helper timeout, one thread. Paired t 95% interval (df=19); comparative adoption evidence requires mean >=+8 and lower endpoint >0. Candidate must separately pass the existing absolute `significant_win` criterion on this cohort to qualify for adoption review. Four-hour combined cap, no replacements/pooling, no automatic champion/default change. Preregister/freeze before launching; next fresh seed 20270298.


**M598 disposition (2026-11-14):** Seeds 20270278-20270297 spent. Integrity passed on 40/40 terminal games with the exact shared seed block, 39/39 frozen hashes, zero logged helper/illegal/court failures, and 2,236.5s panel wall. Capfill-minus-union paired mean +32.40, t95 df19 [-39.57,+104.37], 11/8/1 positive/negative/tied: inconclusive, not supported harm. Capfill absolute +95.45 [38.84,152.06], 15/1/4, passes the absolute significant-win gate; union also passes +63.05 [4.73,121.37]. No relative adoption/default change. See M598 results and resource audit; exact-endgame work differed materially by realized trajectory. The exact pre-M599 ledger is archived as M-598_benchmark_seed_ledger_snapshot.md and matches the frozen ledger hash.

**M599 reservation (2026-11-14):** Reserve five fresh paired NWL23 seeds 20270298-20270302 for a cross-opponent capfill harmfulness screen: `equity_score_union` control vs `equity4_score8_capfill` treatment against pinned Macondo v0.13.9 `macondo-level5-prob`, one helper thread/24s, exact EX-182 Rust search settings and 1200ms rollout cap. Five-pair outcomes are descriptive only; stop this branch if capfill loses all five and paired mean <= -40. Two-hour combined cap, no retries/replacements or pooling. Preregister and freeze before launch. Next fresh seed 20270303.


**M599 disposition (2026-11-14):** Seeds 20270298-20270302 spent. Integrity passed on all 10 terminal games, exact shared seed coverage, 46/46 frozen hashes, and no truncation/helper/illegal/court/log failures; combined panel wall 131.8s. Against `macondo-level5-prob`, capfill minus union was -17.0 (3 positive, 2 negative), descriptive only; the all-five-loss/mean <=-40 harmfulness stop did not trigger. Capfill completed 365.25 full trials/decision vs 112.43 and used 1210.9ms vs 830.2ms mean rollout time, without demonstrated strength gain. No adoption/default change.

**M600 reservation (2026-11-14):** Reserve five fresh paired NWL23 seeds 20270303-20270307 for a mechanism/harmfulness screen of `equity_score_union_capfill` vs current `equity_score_union` against pinned Macondo v0.13.9 SIMMING_BOT. Treatment preserves the current union candidate roots/order and only changes allocation to balanced deadline-fill rounds under the same EX-182 1200ms cap. Two-hour combined cap; no replacements or pooling. Preregister mechanism gates (>=20% full-trial gain, >=15% rollout-time increase, median visit-range <=1), correctness/parity, and a five-pair harmfulness stop before launch. Next fresh seed 20270308.

**M600 disposition (2026-11-14):** Seeds 20270303-20270307 spent. Integrity passed on all 10 terminal games with all 53 frozen hashes, exact shared seeds/settings, and clean logs. Union-root capfill passed the mechanism gates: 390.26 vs 113.28 full depth-2 trials/decision (3.445x), 1251.31 vs 1004.23ms rollout time/decision (+24.6%), and median root-visit range 1. Five-pair paired spread delta -18.4 (3 positive/2 negative), descriptive only; obvious-harm stop did not trigger. No strength/default claim. M601 preregisters fresh 20-pair relative confirmation.

**M601 reservation (2026-11-14):** Reserve fresh paired NWL23 seeds 20270308-20270327 for a 20-game/arm EX-182 comparison: current `equity_score_union` vs `equity_score_union_capfill`, pinned Macondo v0.13.9 SIMMING_BOT/24s/one thread. Primary paired t 95% interval (df=19); relative evidence requires mean >=+8 and lower endpoint >0. Four-hour combined cap, no replacements/pooling, no total-decision deadline/reserve/cooperative override. No automatic promotion/default change. See M601 preregistration. Next fresh seed 20270328.

**M602 reservation (2026-11-14):** Reserve five fresh paired NWL23 seeds 20270328-20270332 for an opt-in depth-2 reply-policy mechanism/harmfulness screen. Control retains current `max_score` reply; treatment samples from the full legal-play set using `softmax(static_equity/4)` conditional on playing, with no top-K truncation. Both use current union roots and exact EX-182 settings against pinned Macondo v0.13.9 SIMMING_BOT/24s/one thread. Two-hour cap; no replacement, pooling, significance claim, or default change. Preregister correctness/normalization/runtime and five-pair harmfulness gates before implementation/panel. Next fresh seed 20270333.

**M602 disposition (2026-11-14):** Seeds 20270328-20270332 spent. Integrity passed, with all five paired differences negative (-86,-14,-30,-58,-44), mean -46.4; the preregistered harmfulness boundary triggered. Retire this exact policy, with no general strength inference/default change. Treatment completed 68.49 vs 113.89 full trials/decision, mean rollout time 1822.6 vs 910.0ms/decision, and maximum decision wall 20.67 vs 2.28s. See M602 results report and raw data. Next fresh seed 20270333; diagnose reply-model calibration and full-support computation separately before a new panel.

**M605 reservation (2026-11-14):** Reserve 40 fresh NWL23 trajectory seeds 20270333-20270372 for a predictive-mechanism cohort comparing current T4 64-particle rack filtering with T4 resample-move 64 particles/one MH proposal under a 500ms inference budget. Macondo v0.13.9 SIMMING_BOT, 12-second context; EX-182 Mitsake settings, one thread, post-choice Macondo rack telemetry, no search-rack leakage. No replacements; 3,600-second cap. Offline predictive comparison only, no strength claim/default change. M605 preregistration required before collection. Next fresh seed 20270373.

**M605 disposition (2026-11-14):** Seeds 20270373-20270412 were spent by the corrected v0.13.9 cohort. The support/runtime gate failed (35 target plays; control/treatment/uniform support 42.9%/28.6%/48.6%; treatment median 526.3ms, 0/35 full updates). Likelihood remained unopened. No strength/default inference. Next unused fresh seed: 20270413.

**M608 reservation (2026-11-14):** Reserve 20 fresh NWL23 trajectory seeds 20270413-20270432 for held-out rack-predictive validation of context-bound Macondo inference at budget 2. Opponent is pinned Macondo v0.13.9 SIMMING_BOT; SearchAgent uses the EX-182 union-control 12-candidate/8-trial/depth-2/1200ms package. Capture search-seat acting racks only for post-move truth reconstruction; do not expose rack telemetry to decisions. Select one eligible Macondo-to-move state per game using the frozen public-history rule. Require 15 eligible game groups; no replacements. Two-phase frozen prediction/scoring, 20,000 game-cluster bootstrap resamples, 1,800s collection and 600s inference caps. Predictive confirmation only; no strength/promotion/default claim. See M608 preregistration. Next fresh seed 20270433.

**M608 invalid collection disposition (2026-11-14):** Seeds 20270413-20270432 are retired. The launch omitted the frozen helper timeout/seed environment; the partial 71-turn stream included a 344-second decision and no complete panel manifest. No outcomes or racks were analyzed. See M608 collection correction amendment and preserve the partial stream unchanged.

**M608 retry1 reservation (2026-11-14):** Reserve fresh seeds 20270433-20270452 for a separately frozen corrective collection under the unchanged M608 hypothesis and settings. Explicitly pin the complete M605 environment (`MACONDO_CGP_BOT_TIMEOUT_SIM=12`, one thread, v0.13.9 helper, master seed, NWL23, ONNX path, Rust engine) before launch. 20 games vs SIMMING_BOT, EX-182 union control, search-seat rack telemetry, no replacements; 1,800-second cap. Do not pool with retired M608 seeds. Next fresh seed 20270453.

**M608 invalid original block disposition (2026-11-14):** Seeds 20270413-20270432 retired after launch omitted the frozen helper timeout/seed environment; the partial stream had 71 turns, three started games, and one 344-second decision. No outcomes/racks analyzed.

**M608 retry1 disposition (2026-11-14):** Seeds 20270433-20270452 spent by the corrected, frozen 20-game collection. Integrity passed on 20 games/513 turns with exact replay and rack telemetry parity. Seed 20270439 target was exposed during fixture debugging and excluded before predictions; the remaining 19 states were label-blind frozen. Phase A/B replay failed (move parity 14/19; search-details parity 8/19); cost gate passed 15/19 vs 16 required. Do not use retry1 as valid predictive confirmation or rescore its opened labels. Next fresh seed remains 20270453.

**M611 reservation (2026-11-14):** Reserve fresh NWL23 trajectory seeds 20270453-20270472 for a prospective, inference-specific budget-2 rack-prediction confirmation. Repeat the corrected M608 collection/runtime and public-history state selector; no replacements or pooling. Three label-blind Phase A calls and three labelled score-only Phase B calls per state; move/search telemetry is excluded from parity gates. Require exact normalized inference-diagnostic parity, repeated true-leave score parity, at least 15 game groups, >=80% compute-feasible groups, and positive game-cluster 95% bootstrap lower endpoint. See M611 preregistration. Next fresh seed 20270473.

**M611 invalid initial collection disposition (2026-11-14):** Seeds 20270453-20270472 are retired. The global Windows Store Python loaded a stale native extension and the first game failed before any game result; the only turn output is a zero-byte file, with no panel manifest. No rack labels/outcomes were analyzed. See correction amendment.

**M611 retry1 reservation (2026-11-14):** Reserve fresh seeds 20270473-20270492 for the unchanged inference-specific budget-2 predictive confirmation. Pin `mitsake/.venv/Scripts/python.exe`, verify the native extension exposes `last_depth2_root_movegen_ms`, and freeze that executable and extension along with the runtime. Keep retry1 separate from retired seeds; no replacements. Next fresh seed 20270493.

**M611 failed initial-block disposition (2026-11-14):** Seeds 20270453-20270472 retired before any game result after the global interpreter loaded a stale extension; empty turn stream preserved.

**M611 retry1 disposition (2026-11-14):** Seeds 20270473-20270492 spent. Collection passed on 20 complete games/515 turns; all 20 selected states passed replay and acting-rack truth audit. Inference-specific integrity passed; 17/20 groups met compute. Mean LiftBits +0.0191; 95% game-cluster CI [-0.1556,+0.2001], predictive gate inconclusive. No strength inference and no replacements/pooling. Next fresh seed 20270493.

**M615 reservation (2026-11-14):** Reserve development seeds 20270493-20270512 for 20 fresh NWL23 games against pinned Macondo v0.13.9 SIMMING_BOT to test online Bayesian reply-policy type prediction. Confirmation seeds 20270513-20270532 are conditional and may be collected only if the frozen development rule passes. This is action-prediction research, not a competitive strength panel. Use M565's pinned 12-second context, EX-182 union-control configuration, one Macondo thread, and post-choice Macondo-only rack telemetry. No replacements, retries, or pooling; 3,600-second cap per stage. See M615 preregistration. Next unreserved fresh seed after the conditional block is 20270533.

**M615 disposition (2026-11-14):** Development seeds 20270493-20270512 spent on 20 complete games/509 turn rows. All 24 frozen hashes matched; zero truncations; 245 unique legal Macondo plays replayed, 12 exchanges excluded, and zero search-rack leaks. Adaptive-mixture gain over fixed T4 was +0.00979 nats/play (game-cluster bootstrap 95% CI [-0.05568,+0.09683]), below the +0.02 advancement point. Do not collect conditional confirmation seeds 20270513-20270532; retire them unused. No strength inference. Next unreserved fresh seed: 20270533.

**M616 reservation (2026-11-14):** Reserve fresh paired NWL23 seeds 20270533-20270552 for a 20-game-per-arm EX-182 relative objective comparison: current `equity_score_union` with spread objective vs the same search with `empirical_win_prob`. Pin Macondo v0.13.9 SIMMING_BOT, one helper thread/24s, Rust depth 2, 1200ms rollout cap, 12 candidates/8 base trials, max-score replies, legacy utility/transition, uniform rack/allocation, exact-endgame threshold 6. Paired spread gate and 4-hour cap are in M616 preregistration. No replacements, pooling, or automatic promotion. Next fresh seed: 20270553.

**M616 disposition (2026-11-14):** Seeds 20270533-20270552 spent in both arms, 20/20 terminal games each, zero truncations, integrity passed, and all frozen inputs matched. Paired B-A spread was -23.45 (95% paired t CI [-73.71,+26.81]); registered +8/lower-bound>0 gate inconclusive. A's outcomes were streamed to stdout before B completed, contrary to the preregistered no-inspection rule. Preserve the data but classify the comparison exploratory/non-confirmatory; no tuning or confirmation on these seeds and no objective/default/champion change. Next fresh seed: 20270553.

**M623 reservation (2026-11-14):** Reserve fresh paired NWL23 seeds 20270553-20270572 for a protocol-clean independent replication of M616's unchanged EX-182 spread-vs-`empirical_win_prob` objective comparison. A remains current `equity_score_union` with spread objective; B changes only `depth2_objective=empirical_win_prob`. Pin Macondo v0.13.9 SIMMING_BOT/24s/one thread, Rust depth 2, 1200ms rollout cap, 12 candidates/8 base trials, max-score replies, legacy rollout utility/transition, uniform rack/allocation, exact-endgame threshold 6. Preserve M616's paired t CI gate (mean >=+8 and lower endpoint >0), 4-hour combined cap, no replacements/pooling, and no automatic promotion. Capture arm output to files and do not inspect either arm's outcomes until both finish and frozen integrity passes. See M623 preregistration. Next fresh seed 20270573.

**M626 reservation (2026-11-14):** Reserve fresh paired NWL23 seeds 20270573-20270672 for a 100-game-per-arm independent replication of the unchanged `equity_score_union` spread-vs-`empirical_win_prob` comparison against pinned Macondo v0.13.9 SIMMING_BOT/24s/one thread. Preserve M623's EX-182 court settings and +8-point mean criterion; use the preregistered paired 99% t interval as the stricter research advancement rule and report 95% only as secondary compatibility output. Four-hour cap; no replacements, retries, pooling with M616/M623, or automatic promotion. Both arms' stdout/stderr remain captured until the paired block completes. Next fresh seed 20270673.

**M627 reservation (2026-11-14):** Reserve fresh NWL23 game seeds 20270673-20270692 for 20 paired seed blocks against Quackle Toronto strategy. Each seed block has two games with seats swapped, reinitializing both games from the same seed; this is seed pairing, not a claim of common-random-number coupling. Use the frozen M595 tested package at 1,000ms/decision vs Quackle commit `35e11bb21a3bf362c533541d0b5fe8ad92a0c08f` at a 1-second cap, one thread each, standard rules, temporary NWL23 dictionary generated from the repository list, and 14,400-second combined cap. Do not use these seeds for bridge smoke tests; no replacement seeds. The panel is conditional on preregistered lexicon, adapter, legality, replay, and clock feasibility gates. No Macondo ladder or champion claim.

**M627 clock amendment (2026-11-14, pre-implementation):** The initial 1-second text did not match total compute because M595's 1,200ms value caps only rollout work. Supersede that clock setting with a 2,000ms total decision envelope for both engines: Mitsake keeps M595's 1,200ms rollout cap and adds a 2,000ms total deadline/cooperative movegen; Quackle Toronto uses `secondsPerTurn=2` and a matching abort deadline where supported. Seeds, sample size, seat pairing, outcome metric, and decision criteria do not change. This is not an unchanged M595 court panel.

**M627 disposition (2026-11-14):** Feasibility failed before strength collection. Quackle's cooperative dispatch still allowed >2,100ms turns in all four fresh patched-profile smoke games (maximum 3,716.5ms); see `M-627_clock_feasibility_results.md`. Seeds 20270673-20270692 were never opened and are retired for this M627 panel with no replacements. They are not evidence or a partial panel.

**M628 reservation (2026-11-14):** Reserve fresh NWL23 state-discovery seeds 20270693-20270732 for the preregistered shared-history finite-subgame diagnostic. Seeds 20270693-20270712 are development; 20270713-20270732 are held-out and must remain unopened until the runner/analyzer and development analysis are frozen. These are not competitive-match seeds and do not contribute strength evidence. No replacements. See `M-628_shared_history_search_preregistration.md`.

**M628 disposition (2026-11-14):** M628 state-discovery seeds 20270693-20270732 are spent and retired. Held-out sensitivity was 3/20 eligible groups with three timeouts, below the registered 10/20 gate. Do not rerun, replace, tune, or reuse them.

**M629 reservation (2026-11-14):** Reserve fresh NWL23 game seeds 20270733-20270752 for development of the action-conditioned one-tile-leave posterior diagnostic. Reserve 20270753-20270772 conditionally for independent confirmation only if the frozen development advancement gate passes; otherwise retire them unused. Use the pinned M615 Macondo v0.13.9 SIMMING_BOT / 12-second helper / one thread / EX-182 union-control setup, but new seeds, a new collector identity, and a separately frozen scorer. Capture only Macondo's acting rack for offline labels; reconstruct the search-side rack from the game seed and legal move stream for the observer's visible rack. No replacements, retries, or pooling. No strength claim.

**M629 disposition (2026-11-14):** Development seeds 20270733-20270752 are spent. The frozen collection had 20 complete games, but only 6 eligible six-tile plays across 4 games, below the registered minimum. Do not rerun or reuse them. Conditional confirmation seeds 20270753-20270772 were not collected and are retired unused; no replacements.

**M630 reservation (2026-11-14):** Reserve fresh paired NWL23 game seeds 20270773-20270777 for a 5-game-per-arm screen of the preregistered score-state-conditioned tail-direction objective vs spread selection, against pinned Macondo v0.13.9 `SIMMING_BOT`, one helper thread. Conditionally reserve 20270778-20270787 for a 10-game-per-arm exploration confirmation only if the frozen screen and activation gates pass. Rust depth 2, 6,000ms rollout cap, 12 candidates, 64 requested trials, `equity_score_union`, uniform racks, max-score reply, legacy transition/utility, exact-endgame threshold 6. Two-hour screen and four-hour confirm caps; no replacements, retries, pooling, or tuning. Same-seed pairing is not asserted to be CRN. Exploration only; promotion remains on official EX-182. Preregistered before implementation; next fresh seed 20270788.

**M630 disposition (2026-11-14):** The frozen screen hit its 7,200-second combined cap during treatment. Control returned successfully; treatment remained incomplete. No arm outcomes were opened; the paired analyzer did not run. Retire all seeds 20270773-20270787, including the unused conditional confirmation block; preserve partial artifacts sealed and do not retry, replace, or pool. No strength inference. See `M-630_screen_feasibility_disposition.md`.

**M631 reservation (2026-11-14):** Reserve fresh paired NWL23 seeds 20270788-20270792 for a five-game-per-arm screen repeating M630's unchanged score-margin-conditioned tail utility versus spread selection. The only protocol correction is `MACONDO_CGP_BOT_TIMEOUT_SIM=12` seconds, matching the recent M626/M629 court. Preserve the 6,000ms rollout cap, 12 candidates, 64 trials, two-hour combined cap, all activation/compute/statistical gates, and output withholding. Conditionally reserve 20270793-20270802 for ten games per arm only if the frozen screen passes. No M630 seeds may be reused; no replacement, pooling, or tuning. Exploration only; no EX-182 or champion promotion. Next fresh seed: 20270803.

**M631 screen disposition (2026-11-14):** Seeds 20270788-20270792 completed in both arms; integrity passed. The frozen +17.6 paired mean and 95% CI [-158.43,+193.63] are descriptive. All preregistered continuation gates passed, including 100% tail activation on clear states and <=5% compute mismatch. Release the conditional fresh confirmation block 20270793-20270802; do not modify the mechanism, source, settings, or criteria. No strength confirmation or champion claim yet.

**M631 confirmation disposition (2026-11-14):** Conditional seeds 20270793-20270802 are retired after Arm A failed before the first game because the freeze selected global Python with a stale native extension missing a required export. Arm B was never launched; no panel or game outcome exists. Do not rerun, replace, pool, or analyze the block. No strength inference. Next fresh seed: 20270803.

**M632 reservation (2026-11-14):** Reserve seeds **20270803-20270842** for a 40-game NWL23 Macondo v0.13.9 `SIMMING_BOT` action-likelihood study. Use seeds 20270803-20270822 for training and 20270823-20270842 for one held-out validation, each 20 complete games; fixed candidate temperatures {2,3,4,6,8}, phases `bag_count_before >= 10` and `< 10`, baseline T4. Conditionally reserve **20270843-20270862** for independent 20-game confirmation only if the frozen validation gate passes; no refit. One helper thread, 12-second context, 7,200-second development cap, 3,600-second confirmation cap. Use `mitsake/.venv/Scripts/python.exe`; freeze executable and extension and preflight required native exports. No replacement, retry, pooling, or strength inference. See M632 preregistration. Next unreserved seed: 20270863.

**M632 development disposition (2026-11-14):** Seeds 20270803-20270842 spent on 40 complete games. Integrity and replay passed. Training selected T6/T4 for bag>=10/<10. Held-out validation on seeds 20270823-20270842: +0.1495 nats/play vs fixed T4, 95% game-cluster bootstrap CI [+0.0137,+0.3067]; all registered validation gates passed. Release the conditional fresh confirmation block 20270843-20270862. Freeze the map and criteria; no refit, replacement, or pooling. Prediction only, no strength inference.

**M632 confirmation disposition (2026-11-14):** Seeds 20270843-20270862 spent on 20 complete fresh games. Frozen T6/T4 phase map gained +0.1895 nats/play over fixed T4 (95% game-cluster CI [+0.0811,+0.3080]); all confirmation support and lower-bound gates passed. No strength inference. Next unreserved fresh seed remains 20270863; M633 seed reservation awaits its source-correctness and runtime gates.

**M633 disposition (2026-11-14):** No game seeds were used. Frozen sampler/bridge correctness passed, but the unchanged M603 T4 runtime gate failed at median ratio 0.76633 (23.37% reduction; required <=0.75 and >=8/12 faster fixtures). M634 stream-policy strength testing is not authorized. Next unreserved seed remains 20270863.

**M634 reservation/disposition (2026-11-14):** Seeds 20270863-20270882 were spent on 20 complete fresh games. Label-blind public replay passed, but high-phase coverage was 20/20 and low-phase coverage 14/20, below the frozen 15/15 minimum. Predictor stopped before posterior calls and rack-label access; no Brier metric. Classify cohort infeasible, preserve artifacts, and retire all seeds without replacements or pooling. Next fresh seed: 20270883.

**M635 reservation (2026-11-14):** Reserve exactly 40 fresh seeds **20270883-20270922** for the unchanged phase-conditioned action-likelihood rack-posterior diagnostic. Use pinned Macondo v0.13.9 `SIMMING_BOT` / NWL23, 12-second context, one thread, EX-182 control, repository venv, and a 7,200-second hard cap. Select first eligible state per game in each pre-move public-bag phase, with the same M634 selector; require at least 20 distinct groups/states in both phases before prediction/label scoring. Compare T3 with frozen M632 T6/T4 using identical 64-particle proposals and 500ms caps; preserve equal phase weighting, 20,000 game-cluster bootstrap, -0.00001 upper-CI gate, phase and uniform guardrails. No M634 games, labels, seeds, or outcomes may be reused. No replacements, retries, conditional block, pooling, strength inference, or production change. See M635 slate and preregistration. Next fresh seed: 20270923.

**M635 failure disposition (2026-11-14):** Seeds 20270883-20270922 are spent and retired. The frozen collector stopped at 425.78s during seed 20270897 after 14 complete games; Macondo v0.13.9 `SIMMING_BOT` hit the 12-second context deadline and panicked in `endGameBest`. Preserve the partial 373-row turn stream and helper log. No panel JSON, label-blind prediction, posterior call, rack-label scoring, or outcome analysis was produced. Do not retry, replace, or pool. No strength inference. Next fresh seed: 20270923.

**M636 synthetic seed disposition (2026-11-15):** Initial simulation block 6360001-6360009 is spent and retired after the runner's metric loop overwrote the cell key; no raw file or outcome summaries were produced or inspected. Under the recorded integrity-correction amendment, fresh block 6360010-6360018 was spent on the unchanged nine-cell 100,000-replicate synthetic diagnostic. All cells completed, raw hash verified, and the independent 9-check audit passed. Do not reuse either block. These are simulation seeds, not Macondo/game seeds; next fresh Macondo seed remains 20270923.

**M637 local diagnostic reservation (2026-11-15):** Reserve self-play state-generation seeds 63710001-63710032 under the frozen four-policy rotation, plus per-state/world rack and evaluator seed derivations rooted at 63720001 and 63740001, exactly as specified in `M-637_legal_state_paired_world_covariance_preregistration.md`. These are local diagnostic seeds, not Macondo court seeds. No M635/M636 game or simulation outcomes are inputs. State selection is frozen at >=12 states, >=8 distinct games, >=5 per bag phase before native value evaluation; no replacement states/seeds. No Macondo seed is consumed; next fresh Macondo seed remains 20270923.

**M637 disposition (2026-11-15):** Local self-play seeds 63710001-63710032 are spent and retired. The frozen selector found zero eligible public states across all 32 completed games, so no root values or covariance were evaluated. Derived rack/evaluator/bootstrap seeds rooted at 63720001/63740001/63750001 were not called and are retired with M637; do not reassign. No official Macondo seed was used; next fresh Macondo seed remains 20270923.

**M638 reservation (2026-11-15):** Reserve exactly 40 fresh NWL23 Macondo v0.13.9 `SIMMING_BOT` seeds **20270923-20270962** for the preregistered early high-phase rack-posterior diagnostic. Use max 16 plies/game, 12-second helper context, one thread, repository venv, pinned runtime/helper/master seed, and 7,200-second hard cap. First eligible high-bag state per game only; require >=30 distinct games before posterior calls. Freeze public predictions before rack-label scoring. At the first helper timeout/panic, stop and retire all seeds; no retry, replacement, conditional block, or pooling. No M635 data/labels/seeds may be reused. Next fresh Macondo seed after this block: 20270963.

**M638 disposition (2026-11-15):** Seeds **20270923-20270962** are spent and retired. All 40 NWL23 Macondo v0.13.9 `SIMMING_BOT` games reached the 16-ply cap within 760.01 seconds; no helper failure. Label-blind replay selected 39/40 groups and froze predictions before labels. Rack-label replay passed; T6-T3 Brier was -0.00023637 (game-cluster 95% CI [-0.00034647,-0.00013222]), with compute and uniform guardrails passing. No strength or promotion claim. M639 may reserve from **20270963** after preregistration; do not reuse M638 results as strength evidence.


**M639 reservation (2026-11-15):** Reserve 20 paired NWL23 Macondo v0.13.9 `SIMMING_BOT` game seeds **20270963-20270982** for the preregistered phase-aware posterior versus fixed T3 screen. Both arms use identical seeds, seat assignments, helper context (1200 seconds), 2500ms total per-decision deadline, EX-182 move-search settings, repository venv and pinned Macondo master seed. 20 games per arm; 7,200-second hard cap per arm. At the first failure retire the complete block; no retries or replacement. Next fresh seed after this block: 20270983.

**M639 disposition (2026-11-15):** Seeds **20270963-20270982** are spent and retired. The frozen control arm hit its 7,200-second cap after eight complete games and one partial; the treatment arm did not start. No partial scoring, retries, replacements, or strength inference. Next fresh Macondo seed: **20270983**.

**M640 reservation (2026-11-15):** Reserve development seeds **20270983-20271042** for 60 NWL23 Macondo v0.13.9 games at the preregistered 16-ply cap and 12-second helper context; first 30 games train the one leave-value coefficient and final 30 are held-out validation. Confirmation seeds **20271043-20271062** are conditional on all frozen advancement gates and retire unused otherwise. No M638/M639 data or labels may be reused. No replacements, retries, or pooling. Next fresh seed after the full reserved block: **20271063**.

**M640 disposition (2026-11-15):** All development and confirmation seeds **20270983-20271062** are spent and retired. Development selected gamma=1.25 and passed its registered validation gate (+0.04678 nats/play; 95% game-cluster CI [+0.00531,+0.09572]). Independent confirmation was +0.02369 nats/play (95% game-cluster CI [-0.01139,+0.06283]); lower-bound gate failed, so result is inconclusive and is not falsified. No replacement seeds, pooling, refitting, or strength inference. Next fresh Macondo seed: **20271063**.

**M641 reservation (2026-11-15):** Reserve exactly 80 fresh NWL23 Macondo v0.13.9 `SIMMING_BOT` games, seeds **20271063-20271142**, for the fixed-gamma=1.25 independent action-likelihood replication. Use the preregistered 16-ply cap, 12-second helper context, one thread, and M640 search context; 7,200-second collection cap. No refit, interim scoring, retries, replacements, or pooling with M640. Any helper/runtime failure retires the full block. Next fresh Macondo seed: **20271143**.

**M641 disposition (2026-11-15):** Seeds **20271063-20271142** are spent and retired. All 80 games reached 16 plies in 1,437.28 seconds. The fixed gamma=1.25 action likelihood replicated with +0.02613 nats/play and a 95% game-cluster CI of [+0.00133,+0.05306] over 587 eligible choices from 80 games; all registered prediction and integrity gates passed. No rack-inference/strength claim and no pooling with M640. Next fresh seed: **20271143**.

**M642 reservation (2026-11-15):** Reserve 80 fresh NWL23 Macondo v0.13.9 `SIMMING_BOT` games, seeds **20271143-20271222**, for the preregistered fixed gamma=1.0 vs gamma=1.25 high-bag rack-posterior prediction comparison. Use the 16-ply cap, 12-second helper context, one thread, M640/M641 search context, and 7,200-second collection cap. Before collection, pass frozen legality/probability parity and 64-particle 500ms runtime gates; if they fail, retire the block unused. Require >=60 label-blind eligible game groups before posterior calls. No retries, replacements, or pooling. Next fresh seed after the reservation: **20271223**.

**M642 disposition (2026-11-15):** Seeds **20271143-20271222** are spent and retired. All 80 games reached 16 plies in 1,485.66 seconds; public replay passed 1,280 turns and selected 78 groups. Treatment-control rack-composition Brier was -0.00000393 (95% game-cluster CI [-0.0000492,+0.0000272]); primary improvement criterion inconclusive and treatment-vs-uniform guardrail failed at +0.00012394. Integrity passed; no strength inference or tuning. Original manifest and prelabel metadata sidecar are preserved. No retries, replacement, pooling, or same-seed retest. Next unreserved Macondo seed: **20271223**.

**M643 local diagnostic reservation (2026-11-15):** Reserve self-play state-generation seeds **64310001-64310064**, per-state public-unseen opponent-rack world streams derived from root **64320001** (eight worlds/state), and whole-game bootstrap seed **64350001** for the preregistered protected-core Pareto-fringe candidate-support diagnostic. This is local NWL23 self-play, not Macondo. Freeze state selector, candidate construction, full-action one-reply oracle, and sources before oracle values. Require >=24 eligible states from 24 distinct generated games before any oracle evaluation; if infeasible, retire the local block unused. Do not use M642 streams, predictions, labels, or results to tune the candidate mechanism. No retries, replacements, or pooling. No official Macondo seed consumed; next fresh Macondo seed remains **20271223**.

**M643 disposition (2026-11-15):** All 64 local state seeds 64310001-64310064 are spent and retired; no retry, replacement, pooling, or same-seed rerun. Public cohort passed (64 states/64 games; 64,502 legal root actions). Only the first state completed its eight-world full-action oracle (386 actions, 81.21s). The frozen cohort projects to 516,016 reply evaluations and 13,573.6s at the observed rate, above the 1,800s cap. Its partial values are preserved and intentionally not analyzed. M643 is a compute-infeasible diagnostic, not a mechanism result. No Macondo seed used; next external seed remains 20271223.

**M644 local infrastructure reservation (2026-11-15):** Reserve fresh legal fixture seeds **64410001-64410012** and rack-sampling root **64420001** for exact native rank-one equity reply parity/runtime audit. This is infrastructure-only, not a strength panel. Freeze 12 fixture board/rack pairs and sources before measuring. No M643 outcomes or seeds may be used. No retries, replacement, pooling, or Macondo seeds. M643 hypothesis remains unadjudicated pending a fresh preregistered candidate-support study if M644 exact parity and >=5x median speed gates pass. Next external Macondo seed remains **20271223**.

**M644 disposition (2026-11-15):** Seeds 64410001-64410012 and rack stream root 64420001 are spent and retired. Exact Python/Rust full-legal identity and native rank-one action/equity parity passed on all 12 fixtures. Median speedup was 1.213x, below the preregistered 5x gate. No retries or fixture reuse. M643 remains unadjudicated. No Macondo seed used; next external seed remains 20271223.

**M645 local infrastructure reservation (2026-11-15):** Reserve fresh legal fixture seeds **64510001-64510012** and rack-sampling root **64520001** for parity/runtime audit of native streaming best-static-equity reply selection against full legal Python equity argmax. Freeze fixtures and sources before measurements. Require exact parity on all fixtures and >=5x median speedup; 900-second hard cap, no retry/replacement/pooling. Do not use M643/M644 outcomes or seeds. Infrastructure-only; no Macondo seed used, next external seed remains **20271223**.

**M645 disposition (2026-11-15):** All fixture seeds **64510001-64510012** and rack root **64520001** are spent and retired. The frozen runner passed five exact parity checks, then failed its combined parity check on fixture 64510006 and stopped. Six fixtures remain unopened; no retries or replacements. The runtime gate is not evaluated; first-five timing ratios are descriptive only. No M643 action-value inference or Macondo seed use; next external seed remains **20271223**.

**M646 local diagnostic reservation (2026-11-15):** Reserve fresh NWL23 state seeds **64610001-64610064**, common per-state public-unseen rack-world streams derived from **64620001** (eight worlds/state), and game-cluster bootstrap seed **64650001** for the unchanged protected-core Pareto-fringe mechanism using the algebraically equivalent paired-shortlist endpoint. Evaluate only the unique union of both arms (<=16 actions/state), keeping the same root score, full legal opponent reply, and common worlds. This preserves the M643 treatment-minus-control regret difference and registered gates because the common full-action optimum cancels exactly. Require >=24 eligible states from distinct generated games before rack-world sampling. No M643/M645 inputs, seeds, or action outcomes; no retries, replacements, or pooling. No Macondo seed consumed; next external seed remains **20271223**.

**M646 disposition (2026-11-15):** Local seeds 64610001-64610064, rack root 64620001, and bootstrap 64650001 are spent and retired. Public cohort passed at 64/64 games. Paired shortlist oracle completed 6,392 action/world evaluations in 292.21 seconds. Treatment-minus-control regret difference was 0.0 in all 64 states; game-cluster 95% CI [0,0]. The preregistered improvement gate failed and the interval includes zero, so disposition is inconclusive; comparative harm guardrails passed. No strength/absolute-regret inference. No retry or same-seed tuning. Macondo seed 20271223 remains next.

**M647 local diagnostic reservation (2026-11-15):** Reserve fresh NWL23 state seeds **64710001-64710032**, training rack-world root **64720001**, independent held-out rack-world root **64730001**, and bootstrap seed **64750001** for equal-budget uniform versus sequential-halving allocation over the same E4+S8 actions. Each arm receives exactly 96 training action/world evaluations; both selected actions are evaluated on common independent held-out rack worlds. Require at least 24 eligible games before rack sampling; hard 1,800-second cap, no retries/replacements/pooling. No M643/M645/M646 outcome or seed reuse. No Macondo seed consumed; next external seed remains **20271223**.

**M647 disposition (2026-11-15):** State seeds 64710001-64710032 are spent and retired. All 32 public states were collected, but the pre-value fixed-width audit found an eight-action E4+S8 pool in the first state, so no rack worlds were sampled and no values generated. No retry/replacement or later-state subset. M648 repairs the schedule with fresh seeds. No Macondo seed used; next external seed remains 20271223.

**M648 local diagnostic reservation (2026-11-15):** Reserve state seeds **64810001-64810032**, training rack root **64820001**, independent held-out rack root **64830001**, and bootstrap seed **64850001** for width-conditional equal-budget uniform versus sequential-halving allocation. For actual E4+S8 width k=8-12, both arms receive exactly 8k training calls. Require >=24 distinct eligible public states, freeze state/candidate manifests before rack worlds, and use common independent held-out worlds. Hard 1,800-second cap; no retries, replacements, pooling, or reuse of M647/M643-M646 outcomes/seeds. No Macondo seed consumed; next external seed remains **20271223**.

**M648 disposition (2026-11-15):** Seeds 64810001-64810032, training root 64820001, held-out root 64830001, and bootstrap 64850001 are spent and retired. All 32 games and widths 8-12 passed integrity; each arm used exactly 8k training calls and the held-out samples were independent. Mean treatment-control held-out utility was -0.1412 points (95% game-cluster CI [-0.3866,0.0000]); the preregistered upper-endpoint evidence-against condition passed. No same-seed tuning or strength inference. No Macondo seed used; next external seed remains 20271223.

**M649 reservation (2026-11-15):** Reserved fresh NWL23 Macondo v0.13.9 `SIMMING_BOT` seeds **20271223-20271227**, 10 games/arm using two seat-swapped games per seed, for max-score versus phase-conditioned streamed-softmax reply under the frozen EX-182-derived 1200ms decision cap. Preserve initial racks across the seat swap; use pinned EX-182 helper/runtime settings, one thread, 24-second helper context, and a 3,600-second combined cap. Preregistered screen completed with integrity pass, paired mean -52.9 and paired t95 [-189.6,+83.8] over five seed clusters. Neither advancement nor evidence-against condition passed; no confirmation or promotion. No replacement, retry, or temperature tuning. See `M-649_phase_reply_policy_screen_results.md`, decision, raw artifacts, and manifests. Seeds are spent and retired; next external seed is **20271228**.

**M650-M651 seed disposition (2026-11-15):** M650's joint rack/style predictive phase failed its local runtime gate before any external data collection; its conditional Macondo cohort was never reserved. M651 is a deterministic matrix diagnostic and reserves no game seeds. M649's consumed seeds remain retired; the next available external seed is **20271228**. M650 local seeds 65030001-65030005, 65030101-65030105, and 65030201-65030205 are retired and must not be reused; the invalid repeated attempt on 65030101 is separately documented.

**M657 data reservation (2026-11-15):** Reserve 2,000 fresh NWL23 Macondo v0.13.8 HASTY_BOT-vs-HASTY_BOT deterministic autoplay seeds **20271228-20273227**, with seed bytes `SHA256(UTF8("mitsake:M657:game-seed:<decimal-id>"))`. Assign by numeric order: 1,400 training (20271228-20272627), 300 validation (20272628-20272927), and 300 sealed test (20272928-20273227). One thread; 3,600-second total collection cap; no retries, replacements, filtering by outcome, or split movement. Model initialization seeds are 65701/65702/65703; per-game training sample RNG is `65700000 + init_seed*100 + epoch`; test bootstrap seed is 65750001. Retire the full block after any collection attempt. Dataset-only, not a competitive-match or EX-182 block. Next fresh Macondo seed after this reservation: **20273228**.

**M657 seed disposition (2026-11-15):** Retire seeds **20271228-20273227** after the collection attempt. The Python runner piped interactive commands to Macondo's readline loop; the process exited 0 immediately at EOF without starting autoplay or creating any split logs. No seed was consumed by a game, but the preregistered no-reuse rule retires the entire reserved block. Preserve the original logs/manifest and do not rerun. Next unreserved seed remains **20273228**.

**M658 Stage 0 reservation (2026-11-15):** Reserve 10,000 dataset-only NWL23 Macondo v0.13.8 `HASTY_BOT` vs `HASTY_BOT` deterministic autoplay seeds **20273228-20283227**, seed bytes `SHA256(UTF8("mitsake:M658:game-seed:<decimal-id>"))`, unpadded base64url. Eight autoplay threads; one 3,600-second attempt; no retries/replacements. The preregistered pilot reads only game IDs and headers, with gates of exact 10,000-seed coverage, >=100 games/s, and <=10,000 raw log bytes/game. A pass permits a separately preregistered full cohort only; it is not a learning or strength result. On failure retire this block and return to the diversity slate. Next available external seed after reservation: **20283228**.

**M658 Stage 0 first-attempt disposition (2026-11-15):** Retire seeds **20273228-20283227**. Macondo loaded all 10,000 seed records but failed before game start because an absolute Windows output directory was mishandled by its URL-path paired-log construction. Return code 0 did not indicate a started game; the fail-closed validator recorded `FAIL`, zero output bytes, and no outcomes read. Preserve the original freeze/log/result; do not retry these seeds. The preregistered Windows-path correction uses `outputDir="."` and runs Macondo with cwd at the output directory, with every gate unchanged.

**M658 Stage 0 corrected-attempt reservation (2026-11-15):** Under the pre-run Windows-path protocol amendment, reserve fresh dataset-only seeds **20283228-20293227**, same domain-separated seed derivation, 8 threads, one 3,600-second attempt. Preserve all original gates (exact IDs, >=100 games/s, <=10,000 raw bytes/game); one failure retires the block and closes Stage 0. Next available external seed: **20293228**.

**M658 Stage 0 corrected-attempt disposition (2026-11-15):** Retire dataset-only seeds **20283228-20293227** after the single corrected run. The frozen ID/header-only validator passed exact coverage for 10,000 games and 229,165 turn rows; Macondo acknowledged autoplay and exited 0. Elapsed 17.0446756s (586.693477 games/s); combined raw logs were 23,224,268 bytes (2,322.4268 bytes/game). All preregistered throughput, size, integrity, and 3,600s wall gates passed. `outcomes_read=false`; this is infrastructure-only. If a future full-stage preregistration uses these logs, allocate them to training only, never validation/test. Next fresh external seed: **20293228**.

**M660 validation reservation (2026-11-15):** Reserve fresh dataset/action-prediction seeds **20293228-20293527** for 300 NWL23 Macondo v0.13.8 HASTY_BOT-vs-HASTY_BOT games. Seed bytes are `SHA256(UTF8("mitsake:M660:game-seed:<decimal-id>"))`, unpadded base64url. Eight autoplay threads, 3,600-second cap, deterministic single games with no seat swaps. These are validation-only, separate from the M658 pilot training allocation; no competition or EX-182 claim. The collector must freeze exact config/source/runtime/seed hashes before collection and validate exact unique game/turn ID coverage. One collection attempt; failure retires the block. Do not open the M660 sealed test block (20293528-20293827) unless the selected checkpoint is frozen after validation. Next unreserved external seed: **20293528**.

**M660 v14 validation-use disposition (amended 2026-11-15):** Keep seeds **20293228-20293527** retired from further model selection because the earlier one-root/action correctness smoke accessed a validation example. Recovered notebook history records only session creation and upload; the endpoint was IDLE, `/content/work` did not exist, and both official session listings now show no active assignment. The trainer never ran, so v14 did not load labels or score validation; infer no model result. Test block **20293528-20293827** remains sealed, uncollected, and unreserved. If a future M660 amendment requires replacement validation, allocate a fresh block prospectively starting outside the sealed test range (first candidate block begins at 20293828). No new seed block is allocated by this disposition.

**M660 fresh validation reservation (2026-11-15):** Under the prospective split amendment, reserve 300 validation-only NWL23 Macondo v0.13.8 HASTY_BOT-vs-HASTY_BOT seeds **20293828-20294127**, domain-separated bytes `SHA256(UTF8("mitsake:M660:game-seed:<decimal-id>"))`, unpadded base64url; eight threads; one 3,600-second collection attempt; no seat swaps, retries, replacements, filtering, or outcome reads. This replaces the retired validation block 20293228-20293527 solely for future model selection. Sealed test block **20293528-20293827** is unchanged and remains unopened. Freeze exact source/config/runtime/seed hashes before collection; validator reads only game/turn IDs and counts. Next unreserved seed: **20294128**. See `M-660_fresh_validation_split_amendment.md`.

**M660 fresh validation disposition (2026-11-15):** Retire validation seeds **20293828-20294127** after the single frozen collection attempt. Pinned Macondo v0.13.8 acknowledged 300-game autoplay and exited 0; ID/header-only validation passed exact unique coverage for 300 games and 6,926 turn rows in 0.642s. `outcomes_read=false`; this is collection integrity only. Full logs/result/freeze are under `M-660_validation_v2_data/`. The prior validation block 20293228-20293527 remains retired because of the correctness smoke. The sealed test block 20293528-20293827 remains untouched. Next fresh external seed: **20294128**.

**M663 local legal-state reservation (2026-11-15):** Reserve fresh NWL23 local self-play state-generation seeds **66310001-66310032**, training opponent-rack world root **66320001**, independent held-out rack-world root **66330001**, and game-cluster bootstrap seed **66350001** for the preregistered M663 TV-robust opponent-policy transfer diagnostic. Generate at most one eligible public state per game; require >=24 distinct games before reply-value evaluation. Keep held-out rack worlds sealed until training-selected root choices are hashed. No Macondo seed is consumed; the next external seed remains **20294128**. No retries, replacements, pooling, or state filtering after scoring.

**M663 disposition (2026-11-15):** Local state seeds **66310001-66310032**, training root **66320001**, held-out root **66330001**, bootstrap seed **66350001**, and unit-fixture game seeds **66390101-66390103** are spent and retired. The 32-state cohort met the group floor; training choices were hashed before held-out rack worlds were evaluated. Advancement failed (1/32 action changes; held-out robust-value delta +0.162, 95% CI [0.000,+0.487]). No retry, replacement, pooling, or delta/model retuning on these states. No Macondo seeds used; next external seed remains **20294128**.

**M664 supervised-outcome data reservation (2026-11-15; amended 2026-11-16):** Initial validation seeds **20294128-20294427** had one frozen builder attempt that rejected Macondo `(exch …)` notation; retire the full block and all associated outputs, without using its labels or summaries. Fresh validation seeds **20294728-20295027** were used in `M-664_retry1_data`; sealed test seeds **20294428-20294727** remained disjoint. Both used `SHA256(UTF8("M664:game-seed:<decimal-id>"))`, unpadded base64url; pinned Macondo v0.13.8/NWL23, 8 threads, deterministic single games, no seat swaps, one attempt, 3,600s cap. M658 Stage 0 retry1 was training-only; M660 blocks were excluded. M664 adequacy gate failed on sealed-test NLL and all its seeds are retired from further selection/tuning. See the M664 disposition and retry amendment.

**M665 exact-endgame state-generation reservation (2026-11-16):** Reserve 1,000 fresh NWL23 HASTY_BOT-vs-HASTY_BOT Macondo seeds, development **20295028-20295427** and held-out **20295428-20296027**, for bag-empty 7-8 combined-rack-tile root discovery. Derive bytes with unpadded base64url `SHA256(UTF8("M665:game-seed:<decimal-id>"))`; pinned Macondo v0.13.8, deterministic single games, 8 threads, one attempt, 3,600s cap. These generate diagnostic states and are not competitive-strength seeds. Freeze source/config/seed mapping before collection; freeze development-tuned analysis before opening held-out root values. No M618/M619/M664 positions may be reused. If support is below the registered game-group floor, report inconclusive without replacement. See [`M-665_threshold8_exact_endgame_preregistration.md`](../../ai-vault-scrabble/AI_Vault/experiments/M-665_threshold8_exact_endgame_preregistration.md) and its budget amendment. Next unreserved external seed: **20296028**.

**M665 disposition (2026-11-16):** All 1,000 state-generation seeds are spent and retired. ID audit, replay, and public root construction passed (173 development / 251 held-out primary game groups); held-out exact values/actions remain unopened. The independent Python oracle failed feasibility: after the earlier 5,000-node probe and invalid stale-reference attempt, the compact alpha-beta retry ran about 260 CPU seconds without one complete root value or valid regret row. No threshold effect or strength inference. Preserve all raw inputs, roots, freezes, and invalid/partial rows; do not rerun the same oracle or reuse M665 seeds. See `M-665_disposition.md`.

**M666 compute-matched direct strength reservation (2026-11-16):** Reserve fresh competitive NWL23 Macondo v0.13.9 `SIMMING_BOT` seed groups **20296028-20296047** for one paired threshold-6 vs threshold-8 diagnostic. Each arm runs 40 games with seat-swap pairs (20 seed clusters); both arms share the same seeds and a 2,000ms decision deadline, 50ms reserve, and cooperative move-generation deadline. Use Rust E4+S8 settings and one attempt; control then treatment; 7,200s combined cap. The frozen primary is paired per-seed-cluster spread with a two-sided paired t 95% CI (df=19), requiring mean >=+8 and CI lower >0 for a diagnostic pass. The deadline differs from official EX-182; no promotion inference. Both M665 and all prior benchmark seed ranges are excluded. Freeze the panel/analyzer source and runtimes before either outcome. Any integrity/timeout failure retires the whole block with no replacement. See M666 preregistration and implementation freeze. Next unreserved external seed: **20296048**.

**M667 ledger addendum (2026-11-16):** The M667 seed reservation artifact allocates seeds **20296048-20296127** to one 80-game Macondo v0.13.9 `SIMMING_BOT` action-prediction study: 40 development and 40 held-out. The block is spent and retired after its preregistered predictive CI gate failed; it is not a strength block and cannot be reused. This line backfills the shared seed ledger without changing M667's frozen reservation or results. Next available external seed: **20296128**.

**M671 paired champion-relative exploration reservation (2026-11-16):** After preregistration and verified implementation freeze `e6f66f13873c2dadc906b5044c0accf36297e0679ce98ee31ec578da1f5c3b9b`, reserve **20296128-20296132** for the five-pair screen and conditionally reserve **20296133-20296152** for the 20-pair confirmation. Same seed/seat assignment per arm; control then treatment sequentially. The confirmation block may run only after screen integrity passes and the frozen all-five-loss/mean<=-40 futility rule does not trigger. Each stage is one attempt with 2h/4h wall caps; no retries, replacements, or pooling. This is an exploration/adoption diagnostic, not formal EX-182. Preserve full output and retire unused conditional seeds if screen stops. Next fresh external seed after all reserved IDs: **20296153**. See M671 preregistration and seed reservation.



**M671 launch-failure disposition (2026-11-16):** Retire screen seeds **20296128-20296132** after the one-shot runner exited before gameplay because it passed unsupported `--search-engine rust`; retire conditional confirmation seeds **20296133-20296152** unused because the screen activation gate never passed. No game outcomes or panel JSON were produced. Preserve the console/run manifest and do not retry. Next fresh external seed remains **20296153**. See `M-671_disposition.md`.

**M672 protocol-repair reservation (2026-11-16):** Under the documented Research Diversity Policy protocol-repair exception and preregistered unchanged E4+S8-versus-champion hypothesis, reserve fresh screen seeds **20296153-20296157** and conditionally reserve confirmation seeds **20296158-20296177**. The unsupported CLI argument is removed in a new frozen M672 runner; no M671 source/artifact or seed is reused. Screen/confirmation are one attempt each with 2h/4h caps and the original M671 gates. Confirmation requires M672 screen integrity and non-futility. Next fresh external seed after this reservation: **20296178**.


**M671 launch-failure disposition (2026-11-16):** Retire screen seeds **20296128-20296132** after the one-shot runner exited before gameplay because it passed unsupported `--search-engine rust`; retire conditional confirmation seeds **20296133-20296152** unused because the screen activation gate never passed. No game outcomes or panel JSON were produced. Preserve the console/run manifest and do not retry. Next fresh external seed remains **20296153**. See `M-671_disposition.md`.

**M672 protocol-repair reservation (2026-11-16):** Under the documented Research Diversity Policy protocol-repair exception and preregistered unchanged E4+S8-versus-champion hypothesis, reserve fresh screen seeds **20296153-20296157** and conditionally reserve confirmation seeds **20296158-20296177**. The unsupported CLI argument is removed in a new frozen M672 runner; no M671 source/artifact or seed is reused. Screen/confirmation are one attempt each with 2h/4h caps and the original M671 gates. Confirmation requires M672 screen integrity and non-futility. Next fresh external seed after this reservation: **20296178**.


**M672 screen disposition (2026-11-16):** Seeds **20296153-20296157** are spent and retired after the one-shot paired screen. Integrity passed; treatment-minus-control deltas were [-112,+50,+169,+157,+25], mean +57.8, and the registered futility stop did not trigger. The screen is not strength evidence. Hash-bound activation authorizes the reserved conditional confirmation block **20296158-20296177**; next fresh seed remains **20296178**.


**M672 confirmation disposition (2026-11-16):** Retire confirmation seeds **20296158-20296177** after the one-shot 20-pair panel. Integrity passed; paired treatment-minus-control mean -1.4, t95 df19 CI [-76.034,+73.234], inconclusive under the frozen adoption gate. Together with screen seeds 20296153-20296157, all M672 seeds are spent and retired. No pooling of screen into confirmation. Next fresh external seed: **20296178**.

**M673 position-source reservation (2026-11-16):** After the M673 source/collector/evaluator freeze `0ac34033a885ffcfc6556c2399bbc4e487b492504b00351f93de8dc6b9f4338d`, reserve fresh NWL23 Macondo v0.13.9 source-game seeds **20296178-20296187** for `macondo-hasty`, **20296188-20296197** for `macondo-simming`, and **20296198-20296207** for `macondo-elite`. Ten games/profile, one legal public root/game, M673 position-collection amendment 04. These are source trajectories for a regret diagnostic, not a strength panel. Capture only Mitsake acting racks; never capture Macondo racks or analyze panel outcomes. One collection attempt with 45-minute combined cap; any launch/integrity failure retires all 30 seeds without replacements. After collection, next fresh external seed is **20296208**. See M673 source freeze, preregistration amendments, and runner.

**M674 position-source reservation (2026-11-16):** After M674 implementation freeze `e4009ef2c068d2eb1b7926e79207f63ad9b0dfcfadfb0eac56ad1ab64c162920`, reserve fresh NWL23 Macondo v0.13.9 source-game seeds **20296208-20296217** for `macondo-hasty`, **20296218-20296227** for `macondo-simming`, and **20296228-20296237** for `macondo-elite`. Ten source games/profile; one label-free legal public root/game; M674 collection amendment 01. These are diagnostic source trajectories, not a strength panel. Capture acting Mitsake rack only; do not inspect panel outcomes or Macondo racks. One collection attempt under the 45-minute combined cap; any launch/integrity failure retires all 30 seeds without replacement. Next fresh external seed is **20296238**. Seed validation and each profile CLI preflight passed. See the M674 freeze and preregistration.

**M677 local feasibility reservation (2026-11-16):** Reserve fresh local NWL23 RandomAgent game seeds 6770001-6770020 for the one-shot label-blind exact probability-parity and runtime diagnostic, preregistration M-677_streaming_exact_likelihood_preregistration.md, source freeze M-677_runtime_implementation_freeze.json. These are not Macondo benchmark seeds and cannot support strength claims. One attempt only; retire all 20 after execution. Next fresh Macondo seed remains 20296238.

**M676 local feasibility disposition (2026-11-16):** Retire local seeds 6760001-6760020 after the one-shot Tier 2 feasibility attempt. One exact call exceeded the registered 2s maximum; no external seeds or rack labels were used. Next fresh Macondo seed remains 20296238. See M-676_disposition.md.

**M677 local feasibility disposition (2026-11-16):** Retire local seeds 6770001-6770020 after the one-shot local parity/latency diagnostic. Freeze preflight launch errors occurred before seed invocation; the corrected v3 run then completed on all 20 games (26 eligible states), with parity pass and absolute runtime gate pass but no speedup claim. No external seeds or rack labels used. Next fresh Macondo seed remains 20296238. See M-677_disposition.md.

**M679 local runtime reservation (2026-11-16):** Reserve fresh local NWL23 RandomAgent-vs-RandomAgent seeds 6790001-6790020 for the one-shot paired independent-vs-shared-super-rack likelihood timing. Tier 1 passed move/probability parity; source/native freeze is M-679_runtime_freeze.json, preregistration M-679_shared_superrack_gaddag_preregistration.md. This is local-only, not a Macondo benchmark. One attempt; retire all 20 seeds afterward. Next Macondo seed remains 20296238.

**M679 local runtime disposition (2026-11-16):** Retire local seeds 6790001-6790020 after the completed one-shot run (27 eligible transitions across 19/20 games). Exact likelihood parity passed; paired shared/reference median ratio 0.3473, shared faster 27/27, max shared call 183.25ms. No Macondo seed or rack label used. Next fresh Macondo seed remains 20296238.

**M680 local feasibility reservation (2026-11-16):** Reserve fresh local NWL23 RandomAgent-vs-RandomAgent seeds **6800001-6800040** for one label-blind end-to-end analytic composition update after Tier 1 exact-oracle tests and implementation/native freeze `M-680_runtime_freeze.json`. At most the first eligible bag-1-3 transition per game; hidden rack and bag order are not passed to or persisted by the predictor. These are not Macondo benchmark seeds. One attempt, no replacements; retire the full block after execution. First unspent Macondo seed remains **20296238**.

**M680 original local cohort disposition (2026-11-16):** Retire seeds 6800001-6800040. A post-run first-principles audit established that the tested code used the wrong prior weight for the complete hidden old rack; the run's 38-state latency output is preserved as a superseded-implementation diagnostic and is invalid as corrected-candidate feasibility evidence. No rack labels or Macondo data were used. Correctness amendment 01 permits one new label-blind repair-feasibility cohort on fresh local seeds 6800101-6800140 after independent full-rack oracle parity and freeze v2. This repair does not reopen or tune any outcome; first unspent Macondo seed remains 20296238.

**M680 corrected local feasibility reservation (2026-11-16):** After independent full pre-play rack physical-subset oracle parity, reserve fresh NWL23 RandomAgent seeds **6800101-6800140** for the single M680 correctness-repair feasibility run under `M-680_runtime_freeze_v2.json`. One first eligible public state/game, no labels, no replacements. Retire all seeds after the one-shot run. No Macondo seed is reserved or spent.

**M680 corrected local feasibility disposition (2026-11-16):** Retire seeds 6800101-6800140 after the one-shot corrected run produced 35 valid label-blind states. Exact full-rack/refill oracle parity passed; runtime was 34/35 <=1.2s and max 1,554.22ms, within the 2s hard maximum. No rack composition/hidden labels were persisted. No Macondo seed used; next Macondo seed remained 20296238 until the later M680 cohort reservation.

**M680 fresh prediction cohort reservation (2026-11-16):** Following correction amendment 01, independent complete-old-rack physical-subset oracle parity, corrected local feasibility pass, and complete source/runtime/Macondo/lexicon freeze `M-680_implementation_freeze.json` (SHA-256 `977e2b1da399965f3442dc0f3f73f9f592a1cda9ba3de0813eec0eb0b91f9e88`), reserve **180** fresh complete-game NWL23 Macondo v0.13.9 `SIMMING_BOT` seeds **20296238-20296417**, one helper thread and 12-second helper context. Split game indices 0-59 development, 60-119 validation, 120-179 heldout. At most one first eligible public bag-1-3 state/game. 7,200-second combined cap, one attempt; any helper panic/timeout, incomplete game, coverage or integrity failure retires all seeds without replacement. Heldout minimum 30 distinct eligible games, else stop before reading rack labels. No M642/M676 labels/outcomes or local states are reused. Next fresh Macondo seed is **20296418**. See M680 preregistration, amendment 01 and seed snapshot.

**M680 collection failure disposition (2026-11-16):** Retire the full one-shot seed block **20296238-20296417** after the CGP helper panicked with `index out of range [0] with length 0` after 927.87s. Preserve the 861,774-byte partial labeled turn stream and log sealed and unopened; no panel completion, public replay, predictions, or scoring occurred. Do not retry, replace, pool, inspect, or reuse this cohort. Next fresh Macondo seed is **20296418**. See M680 disposition.

**M681 local exact-policy reservation (2026-11-16):** After Tier 1 physical-index oracle parity (focused 9/9 tests) and implementation/native/NWL23/leave-table freeze (embedded digest `c5e5f25b92864b31571a8062ce7c013607a62f36c0f8ca7c36d2f0f09ce2e298`; file SHA-256 `d6646e30a8e650a48338234e8f7a07b7e4283d897508c870cb989f2da7e5be64`), reserve one local RandomAgent-vs-RandomAgent cohort on seeds **6810201-6810240**, development 6810201-6810220 and heldout 6810221-6810240. Capture only the first eligible public bag-1-3 state/game with a seven-tile acting rack; no opponent rack or bag order is serialized. Rank roots by frozen public complexity and select the top 10 per split before policy values. One collection attempt, no replacement; retire the whole block after collection. This is a bounded decision-value diagnostic, not a strength panel; no Macondo seeds consumed, and the next fresh Macondo seed remains **20296418**. See M681 preregistration and implementation freeze.

**M681 local exact-policy disposition (2026-11-16):** Retire all local seeds 6810201-6810240 after one cohort collection and the preregistered development run. The cohort had 37 eligible roots (18 development, 19 heldout), and the frozen top 10 roots per split were selected before policy evaluation. All 10 development treatment runs hit the 60-second per-root wall cap; no exact values or baseline/oracle cohort values were computed. Heldout policy values remain unopened. Classify as development feasibility failure; the strategic hypothesis is unadjudicated. No Macondo seed or hidden rack label was used. Preserve the cohort, ranking, results, and freeze artifacts; do not reuse seeds. Next fresh Macondo seed remains **20296418**. See M681 disposition.


**M682 local scenario audit and cohort reservation (2026-11-16):** After 5,000-scenario fixed-seed audit passed (all 5,000 seeds unique; repeated physical assignments identical across eight arms; exact marginal tolerances and lag-1 correlation limits passed), focused M682 correctness tests passed 5/5, and the implementation/native/lexicon/leave-table freeze was created (embedded SHA-256 `59c77e3b1c755b84a2f76c596a8024be9cb0aed9ac9f3328ffe0091fc9606266`; file SHA-256 recorded in the freeze). Reserve fresh local NWL23 RandomAgent-vs-RandomAgent seeds **6820201-6820240**: development 6820201-6820220, heldout 6820221-6820240. One label-blind collection attempt, no replacement; collect first eligible public bag-1-3 root/game and never serialize hidden opponent rack or bag order. Run development only after freezing cohort membership/action support; heldout values remain closed pending development integrity/feasibility gate. No Macondo seeds used; next fresh Macondo seed remains **20296418**.


**M682 development feasibility disposition (2026-11-16):** Retire local seeds 6820201-6820240 after one public cohort collection and one checkpointed development attempt. Five of 12 selected development roots were attempted: two exact roots completed all 20 paired repetitions, and three exact-oracle calls hit the 60-second cap; seven roots were unattempted. The registered minimum of 10/12 was mathematically unreachable (maximum nine), so stop without regret statistics. Heldout values remain unopened; no replacements or reruns. No Macondo data or strength inference; next fresh Macondo seed remains 20296418. See M682 disposition and continuation freeze.


**M683 isolated Tier 1 fixture (2026-11-16):** Seed 6830001 was used once to generate a deterministic local RandomAgent game for low-bag simulator feasibility; it reached bag size 1 after 31 plies. No rack/bag hidden labels were serialized and no policy values were measured. Retire this fixture seed; it is excluded from the separately reserved M683 cohort seeds 6830201-6830240.

**M683 local public-observation MCTS cohort reservation (2026-11-16):** After focused Tier 1 passed 10/10, the timing-only 512-simulation-per-arm fixture preflight completed within its 180-second parent cap, and the implementation/native/NWL23/leave-table freeze was created (freeze SHA-256 `b73881a0f72b43cdf92a76f719ffe83970d7848e12925892156b2af5905cdf52`), reserve one label-blind local NWL23 RandomAgent-vs-RandomAgent cohort on seeds **6830201-6830240**, development 6830201-6830220 and heldout 6830221-6830240. Capture at most one first eligible public root/game; persist no opponent rack or ordered bag. Select and freeze the first 10 eligible roots per split and top-four static-equity action support before exact values or MCTS outputs. One collection attempt, no replacements. Development must complete at least 8/10 roots with integrity before heldout opens. Local two-decision diagnostic only; it cannot change production defaults or champion and is not a strength claim. No Macondo seed is used; next fresh Macondo seed remains **20296418**.

**M683 cohort feasibility disposition (2026-11-16):** Retire the full seed block 6830201-6830240 after its one collection attempt. Only two eligible public roots were found (one development, one heldout), below the required ten per split. The cohort freezer stopped before action/value evaluation; no exact values, MCTS outputs, or hidden rack/bag order were used. No replacement seeds or roots under M683. See `M-683_disposition.md`; next fresh Macondo seed remains 20296418.

**M684 local cohort-generation feasibility reservation (2026-11-16):** Following the M683 outcome of 2 eligible public roots in 40 ordinary random games, preregister a one-shot comparison on fresh NWL23 local seeds. Control RandomAgent games: 6840201-6840240, split 20/20. State-directed rack-preserving games: 6840241-6840280, split 20/20. Freeze `M-684_implementation_freeze.json` (SHA-256 `37c957ad75ddb88d9596e217f87adf91d6b0bd99193852fa5e56eff1687fdb18`). One first eligible public root/game; no hidden rack or ordered bag persistence. Feasibility-only, no policy values or strength claims. One collection attempt, no replacements. Next fresh Macondo seed remains 20296418.

**M684 cohort-generation disposition (2026-11-16):** Retire all seeds 6840201-6840280. Ordinary random self-play yielded 8/40 eligible roots (1 development, 7 heldout); the state-directed rack-preserving arm yielded 7/40 (5 development, 2 heldout). The intervention shifted all 40 games to six-zero endings but did not increase overall root yield in this small sample. No decision values were computed. Do not pool these states into an MCTS evaluation. See `M-684_disposition.md`; next fresh Macondo seed remains 20296418.

**M685 local cohort-scale reservation (2026-11-16):** Reserve fresh NWL23 local state-directed source-game seeds 6850001-6850200, development 6850001-6850100 and heldout 6850101-6850200. Reuse the exact frozen M684 rack-preserving generation policy; this tests sample-size sufficiency only. Freeze `M-685_implementation_freeze.json` before seed invocation (embedded SHA-256 `f785ccf927fe58247a1ee4ecc7524ca28cdb1d15137aa29824822e8475c69277`). One public root/game, no opponent rack or bag-order persistence, one attempt and no replacements. No action values or algorithm outcomes are computed. Next fresh Macondo seed remains 20296418.

**M685 cohort-scale disposition (2026-11-16):** Retire all seeds 6850001-6850200 after one complete 200-game run. The unchanged state-directed generator yielded 8 eligible development roots and 17 heldout roots; the registered 10-per-split floor failed. No action ranking, exact values, or MCTS outputs were produced. Do not add seeds to M685 or pool M683/M684 states. See `M-685_disposition.md`; next fresh Macondo seed remains 20296418.

**M686 bounded quota-sample reservation (2026-11-16):** After M685 showed 8/100 development and 17/100 heldout eligible roots, reserve fixed fresh seed frames: development 6860001-6860250, heldout 6861001-6861250. The unchanged M684 public state-directed generator runs in ascending order until the first ten eligible roots per split or 250 games. Freeze `M-686_implementation_freeze.json` (embedded SHA-256 `c33a999e5fb473d389b01e6dac95845e06d5b489e851a947b398e9d523ead643`). Heldout collection begins only after ten development roots. No replacement frame, action ranking, exact values, or MCTS outputs. Retire all reserved seeds after this one-shot protocol. Next fresh Macondo seed remains 20296418.

**M686 cohort disposition (2026-11-16):** The quota sampler succeeded: ten eligible development roots were found in 38 games and ten heldout roots in 65 games. Retire full reserved blocks 6860001-6860250 and 6861001-6861250, including unused seeds. No action values were computed. See `M-686_public_cohort.json`; no Macondo seed used.

**M687 exact-reference feasibility disposition (2026-11-16):** No new seeds were used. On the frozen M686 development roots, exact physical-index reference completed 7/10; roots from source seeds 6860004, 6860031, and 6860034 timed out at 60s. The registered 8/10 floor failed, so heldout exact work was not run. Exact values were discarded. M686 seed blocks remain retired; next fresh Macondo seed remains 20296418. See `M-687_disposition.md`.

**M688 local runtime-preflight reservation (2026-11-16):** M688 focused Tier 1 passed 13/13 tests, including public-template tile conservation, hidden-world-invariant choice under common scenario seeds, legal output, M683 node semantics, and killable worker cleanup. Reserve local NWL23 RandomAgent source seeds 6880001-6880040 to find six public states (two opening, two midgame, two low-bag) for decision-time/legality preflight only. Persist no chosen moves, rewards, or match outcomes. Retire the entire local block after the one-shot run. No Macondo seed is reserved yet; do not reserve external seeds until every local latency gate and the full implementation freeze pass.

**M688 local runtime disposition (2026-11-16):** Retire local seeds 6880001-6880040 (only seed 6880001 was used) and Tier 1 fixture seeds 6881001-6881003. Six local legal choices passed hidden-world invariance checks but failed the frozen timing gate: median 1,124.1ms, p95/max 2,661.5ms, two calls above 1,200ms, with only 1-10 simulations completed. No Macondo seeds reserved or used. Search-family streak=2; next substantive hypothesis must use a different family. See `M-688_disposition.md` and the post-disposition slate.

**M689 local runtime-preflight reservation (2026-11-16):** Focused Tier 1 retry passed 16/16 after a test-only legality assertion correction, recorded in `M-689_tier1_retry1_amendment.md` and `M-689_tier1_retry1_results.json`. Freeze `M-689_implementation_freeze.json` (SHA-256 `6bfefb2d9aa45fc04b6bdc5e686fa676356900e31c43d1413bb1e87718058389`) before runtime seed use. Reserve local NWL23 RandomAgent source seeds **6890001-6890040** for the one-shot 12-state phase-stratified support-parity and latency preflight. Persist timing, simulation counts, legality and root action count only; no selected actions, rewards or scores. Retire the entire block after the attempt, including unused seeds. Local feasibility only; no Macondo seeds are used or implied.

**M689 local runtime disposition (2026-11-16):** Retire all local source seeds **6890001-6890040** after the one-shot preflight (source game 6890001 supplied all 12 phase-stratified states). Native top-four/top-eight support parity passed on all 12 states, but treatment p95 was 1,097.05ms (>1,000ms) and median paired latency ratio was 0.9763 (>0.70); runtime feasibility failed. No selected actions, scores, or rewards were stored. No external seeds reserved or used. See `M-689_disposition.md`; proceed with the M690 preregistration from the three-family slate.

**M690 Tier 2 pilot reservation (2026-11-16):** Tier 1 passed 15/15 (`M-690_tier1_results.json`, result SHA-256 `4e4c44992cb01305d4e82540b635e955f2f4cb76495462c6b0c82a893306d39e`). Freeze `M-690_implementation_freeze.json` (SHA-256 `a0c494e7c1bf25e8031818027e215f5c781fae4b84a4f88f29f13ba0085c8834`) verifies 62 fixed inputs and the actual loaded native extension binary (SHA-256 `c177a760de1ef942af51d2299ac4f5087d906e646afa82c4325f1bc464b16a8b`). Reserve local NWL23 RandomAgent-vs-RandomAgent pilot source seeds **6901101-6901300** for exactly 12 public roots (four each: opening, midgame, low bag) and the one-shot resource/reference-stability preflight. The collector invokes no allocators or outcomes and persists no opponent rack or bag order. Preflight caps: 30 seconds/root, 20 minutes total; require 12 completed roots and at least 10 stable reference rankings. One collection and one evaluation only; retire the entire block after use, including unused IDs. Development 6900001-6900200 and heldout 6900201-6900400 remain unreserved unless the pilot passes. No Macondo seeds, strength inference, or production/default/champion change.

**M690 Tier 2 disposition (2026-11-16):** Retire the complete local pilot frame **6901101-6901300**. The one-shot source collector yielded 12 eligible public roots, four per phase. The first parent-isolated worker hit the registered 30-second cap at 30,027.3ms; 0/12 roots completed and no actions, rewards, or reference means were persisted. Tier 2 is infeasible and PSSH-vs-UCB1 quality remains unadjudicated. Do not rerun, loosen caps, or use these roots for tuning. Development and heldout blocks were never reserved. No Macondo seeds used; next fresh Macondo seed remains **20296418**. See `M-690_disposition.md`.

**M692 local exact low-bag prediction cohort reservation (2026-11-16):** After the expanded focused Tier 1 passed 15/15, freeze `M-692_implementation_freeze.json` (SHA-256 `2c4667fafb842bfba55edb24581c2ed760d4ac611aae6864d6168b718f6ab6a7`), covering 68 fixed source/data inputs and the loaded native extension (SHA-256 `c177a760de1ef942af51d2299ac4f5087d906e646afa82c4325f1bc464b16a8b`). Direct verification passed every source and native binary hash. Reserve fresh local NWL23 RandomAgent-vs-RandomAgent seeds **6920201-6920240**, one public low-bag eligible transition/game, no replacement or rerun. Collector persists only public transitions. Predictors are run in separate processes on those public rows; prediction artifact must be frozen before deterministic replay releases selected rack compositions. Require at least 20 complete paired prediction groups, at least 75% coverage, exact <=1,200ms, particle <=500ms, and no exact call >2,000ms; otherwise labels remain unopened. Retire the full frame after the one-shot collection/evaluation. No Macondo seeds or strength/default/champion change.

**M692 prediction-runner disposition (2026-11-16):** Retire the entire local seed block **6920201-6920240** after one collection and one frozen prediction attempt. All 40 games completed; collector captured 37 eligible public rows with no hidden rack/order serialization. All 37 exact and all 37 particle subprocesses timed out at the 2-second parent watchdog; zero paired predictions completed. A read-only startup probe measured NWL23 lexicon load at 1,652.32ms, indicating worker startup consumed most of that cap before inference. Rack labels remain unopened; do not rerun or extend timeouts on this cohort. No Brier score, predictive inference, or strength result. Next fresh Macondo seed remains **20296418**. See `M-692_disposition.md`.


**M693 fixture disposition (2026-11-16):** The isolated fixture seed 6930001 was used once for the warmed-worker feasibility check. The initial row was rejected as incompatible with the frozen M680 transition interface and preserved; corrected fixture root hash `9749b4869447bb96d470219ccbb4f5c16ba0b11de571b0b3392c450c18c7194d` reached READY but its first exact inference exceeded the 1,200ms cap (1,359.56ms). Stop the preflight; do not rerun the fixture. Source frame 6930201-6930240 was conditional and was **never reserved or used**. M693 has no prediction/label result. Next fresh Macondo seed remains 20296418. See `M-693_disposition.md`.


**M694 fixture disposition (2026-11-16):** Fixture seed 6940001 was invoked once with the wrong state-directed generator (invalid attempt), then once under the corrected preregistered RandomAgent policy (seeds 6940021-6940022); the corrected game had no eligible public root. Do not rerun/replace fixture. Source frames 6940201-6940450 (development) and 6941001-6941250 (heldout) were never reserved or used; no MCTS or utility result exists. Next fresh Macondo seed remains 20296418. See `M-694_disposition.md` and the post-disposition slate.

**M695 local runtime-feasibility reservation (2026-11-16):** After preregistration and focused Tier 1 (8/8) plus release native build, freeze the online selector, native evaluator, Macondo turn telemetry hook, pilot, tests, and analysis before using local seeds **6951001-6951004**. Four NWL23 RandomAgent trajectories; probe six predeclared plies/game (0, 6, 12, 18, 24, 30), up to 24 public roots total. Run max-score control and minimax-regret treatment with the same 12-candidate Rust depth-2 configuration and 6,000ms decision cap. Persist only timing/legality/policy counters; no hidden rack/bag labels or move-quality outcomes. One run, no replacement. This is runtime feasibility only, not competitive evidence. Macondo screen/confirm seeds remain unreserved; next fresh external seed is 20296418.

**M695 pilot runner amendment and seed disposition (2026-11-16):** The first local runtime attempt on 6951001-6951004 produced no recoverable rows before interruption and is retired; do not rerun or mine it. Amendment 01 removes exact-endgame-eligible plies from this reply-selector feasibility gate and adds row-by-row checkpoints plus a 600-second cap. After amendment, Tier 1 (8/8), script compilation, and release native build, reserve fresh local NWL23 RandomAgent trajectory seeds **6951011-6951014** for one runtime-only retry (plies 0,6,12,18,24; eligible roots only), gated by the amended source freeze. No Macondo seeds are reserved; next fresh external seed remains **20296418**.

**M695 root-support gate disposition and seed routing (2026-11-16):** Retire local trajectory seeds **6951011-6951014** after stopping the amended pilot on its first treatment row: 135 model-world calls / 3 complete batches imply 15 root actions, above the preregistered maximum 12. Preserve `M-695_runtime_pilot_retry1.jsonl` as a protocol-failure artifact; do not reuse these roots or inspect them for move quality. Amendment 02 freezes `candidate_pool=equity` for both arms and adds a hard adapter rejection above 12 actions. After focused Tier 1 and an amended source freeze, reserve fresh local NWL23 RandomAgent seeds **6951021-6951024** for the corrected runtime-only retry. No Macondo seeds are reserved; next fresh external seed remains **20296418**.

**M695 runtime pilot 2 disposition (2026-11-16):** Retire seeds 6951021-6951024 after 17/17 eligible paired policy evaluations completed with legal moves, 17/17 treatment decisions completed at least one 12-action × 3-model batch, and treatment deadline overrun p99/max 0 ms. However, the registered 600-second total pilot cap was exceeded: measured 601.56s. Do not claim the gate passed or use these roots again. Amendment 03 attributes the runner overhead to local Python trajectory generation; the final local retry advances reachable boards with Rust `generate_plays_best`, preserving all selector, per-decision and total wall-cap gates. Reserve fresh local seeds **6951031-6951034** after amended-source freeze. No Macondo seed is reserved; next fresh external seed remains **20296418**.

**M695 runtime pilot 3 disposition (2026-11-16):** Retire local seeds 6951031-6951034 after the first treatment row had no selector counters; the position had no legal root play and must not count toward this action-selection feasibility gate. Preserve partial `M-695_runtime_pilot_retry3.jsonl`; no move-quality inference. Amendment 04 now filters no-play states with the native legal-play probe before eligibility counting. Reserve fresh local NWL23 trajectory seeds **6951041-6951044** for the final runtime-only attempt after source freeze. Any further pilot protocol failure ends M695 without Macondo seed reservation; next fresh external seed remains 20296418.

**M695 runtime pilot 4 disposition (2026-11-16):** Retire local seeds 6951041-6951044. The source-freeze metadata named those seeds, but the pilot constant still contained the previously retired 6951031-6951034 frame; the run was stopped after two rows, and no measurements are valid. Amendment 05 corrects the pilot frame to **6951051-6951054** and requires the freeze utility to embed the active seed constant. Preserve the partial retry4 JSONL; do not reuse its seeds or rows. This is the last permitted local feasibility retry. No Macondo seeds are reserved; next fresh external seed remains 20296418.

**M695 disposition (2026-11-17):** The minimax-regret reply selector passed focused correctness (9/9) and local per-decision feasibility on 17 eligible roots (17/17 legal moves; 16/17 completed at least one full batch; 94.12%; max decision overrun 56.80ms). The registered 600-second total pilot cap failed at 601.92s. No Macondo games/seeds were reserved; the strength hypothesis remains unadjudicated. Retire all local frames 6951001-6951004, 6951011-6951014, 6951021-6951024, 6951031-6951034, 6951041-6951044, and 6951051-6951054; preserve partial runs and final hashes in the M695 disposition. Next fresh Macondo seed remains **20296418**. No champion/default/EX-182 change.

**M696 fresh cross-profile action-trace reservation (2026-11-17):** Following preregistration, focused tests (2/2), Python compilation, EX043 CLI validation, frozen M632 map/scorer audit, and source/runtime freeze verification, reserve 40 fresh NWL23 Macondo v0.13.9 games: `macondo-hasty` seeds **20296418-20296437**, then `macondo-simming` seeds **20296438-20296457**. Each seed is used once; Mitsake alternates seats by game index (10 games/profile in each seat). The freeze is `ai-vault-scrabble/AI_Vault/experiments/M-696_implementation_freeze.json` (file SHA-256 `7d26d0e5713a8c3fd122f78ab7be828cee73657474dca59b3c13ed0dca923b43`; embedded aggregate `608036ecd151143925ec432e1fbdefa64bd13c9ad808468c00041db7f67cce34`). Both ranges passed `validate_panel_seeds`; no replacement seeds. One collection attempt, 3,600-second total wall cap; any incomplete panel or integrity/runtime failure retires the full block. This is action-prediction evidence only, with no strength inference or production/champion/EX-182 change. Next unused Macondo seed after reservation is **20296458**.

**M696 disposition (2026-11-17):** Retire the complete HASTY/SIMMING seed block **20296418-20296457** after all 40 games completed in 970.46s. Label-blind integrity passed: 20 terminal games/profile, 10 seats/profile/seat, 232 HASTY and 241 SIMMING eligible legal plays, zero rack leaks, and registered phase coverage met. The frozen T6/T4 model had equal-profile action-likelihood gain -0.1169 nats/play (95% stratified game-cluster CI [-0.1971,-0.0317]); HASTY -0.5023, SIMMING +0.2686. This meets the preregistered evidence-against-transfer criterion but carries a disclosed post-collection scorer protocol deviation after two metadata/schema corrections before likelihood calculation; it is not fully preregistration-confirmatory and is not strength evidence. No replacements, refit, or production/default/champion/EX-182 change. Next fresh Macondo seed is **20296458**. See `M-696_disposition.md` and the preserved amendments/freezes.

**M697 local collection attempt 0 disposition (2026-11-17):** Frozen collector overfilled bag-phase quotas because selection ignored remaining capacity. Retire complete local blocks 6970201-6970700 and 6971001-6971500; partial public states and hidden labels are archived, sealed, and excluded. No predictions, label release, scoring, or algorithm inference. See M-697_attempt0_collection_failure.md. Fresh retry frames 6972001-6972500 (development) and 6973001-6973500 (heldout) are registered by amendment 05, pending corrected retry-specific freeze. Macondo seed sequence is unchanged.

**M697 retry 1 runtime-failure disposition (2026-11-17):** Retire complete local blocks 6972001-6972500 and 6973001-6973500 after correct 40/60-state phase quotas and 200 paired public observations were collected. The first development posterior took 2,999.47ms, exceeding the frozen 2,000ms hard cap; prediction stopped before a completion manifest, labels remain sealed, and no scoring ran. Archive all attempt-1 data and partial prediction artifacts; do not resume or tune on those rows. Exact zero-likelihood support contraction is under separate fixture validation. Amendment 06 registers fresh retry-2 frames 6974001-6974500 (development) and 6975001-6975500 (heldout), pending final source freeze. The fixture timing evidence is exploratory per amendment 07; no predictive or strength inference.

**M697 retry 2 runtime-failure disposition (2026-11-17):** Retire complete local blocks 6974001-6974500 and 6975001-6975500 after correct 40/60-state phase quotas and 200 paired observations. Even after exact zero-likelihood rack-support contraction, the first development posterior took 2,931.77ms (>2,000ms hard cap); no prediction manifest or score was produced, and labels remain sealed in the attempt archive. Do not resume or tune on these rows. Amendment 08 preregisters a shared multi-temperature native kernel and fresh retry-3 frames 6976001-6976500 (development) and 6977001-6977500 (heldout), pending parity/runtime gates and a new source freeze. No predictive or strength inference.

**M697 retry 3 registration (2026-11-17):** Amendment 08 preregisters fresh local frames 6976001-6976500 (development) and 6977001-6977500 (heldout), pending native exact-parity/runtime gates and retry-3 source freeze. Retry-2 blocks 6974001-6974500 and 6975001-6975500 are retired after the first development posterior exceeded the hard cap despite exact support contraction. No labels were opened. Retry 3 tests a shared multi-temperature native traversal; all original split quotas, policy models, Brier thresholds, and latency limits remain unchanged. Any retry-3 gate failure retires both whole frames.

**M697 retry 3 runtime-failure disposition (2026-11-17):** Retire full local blocks 6976001-6976500 and 6977001-6977500 after exact 40/60-state collection (47/72 source seeds attempted). Despite support contraction and the shared multi-temperature kernel, the first development posterior took 2,965.74ms (>2,000ms hard cap); no prediction manifest or score was produced, and labels remain sealed in the attempt archive. Do not resume/tune on these data. M697 low-bag posterior pipeline is paused after three feasibility failures; its predictive hypothesis remains untested. No further M697 source seeds are reserved. Select the next research family by a documented three-family slate. Macondo seed sequence is unchanged.

**M698 local diagnostic reservation (2026-11-17):** Fresh local NWL23 RandomAgent source frames 6980201-6980500 (development) and 6981001-6981300 (heldout) are registered for an exact value audit of guarded depth-1 6x4 versus opt-in depth-2 6x4 SearchAgent actions. Preregistration requires >=6 development and >=8 heldout exact legal roots, public-only complexity selection, 250,000 expansions/60s/2GiB per exact tree, and no partial exact values. Do not invoke seeds until Tier1 parity, implementation, collector/oracle, loaded native binary, lexicon, and source freeze pass. No M675/M697 rows or labels; no strength claim. Retire each entire frame after one attempt.

**M698 disposition (2026-11-17):** Development seeds 6980201-6980206 were invoked once; six games completed and yielded 12 sanitized public states. Six complexity-ranked roots and both 6x4 SearchAgent actions were frozen. The corrected exact runner did not finish the first root within its 60s cap because observation grouping can run for long intervals between budget checks. No exact value, regret, or partial result was persisted. Stop before heldout; retire the entire M698 development and heldout frames. The strategy-fusion hypothesis remains untested. See `M-698_disposition.md` and amendments 01-03.

**M699 local diagnostic reservation (2026-11-17):** Fresh NWL23 RandomAgent source frames 6990201-6990500 (development) and 6991001-6991300 (heldout) are registered for exact normalized-belief DAG transposition reuse versus the uncached information-consistent solver. Require >=6/8 exact roots, public-only ascending-complexity selection, exact value parity, and per-root 250,000 expansions/60s/2GiB caps. M675/M697/M698 rows and actions are prohibited. Do not invoke either frame before synthetic exact-parity Tier1, solver/runtime gates, and the full implementation/native/environment freeze pass. No strength claim; retire each entire frame after one attempt.


**M699 disposition (2026-11-17):** Retire unused local dev/heldout frames 6990201-6990500 and 6991001-6991300 after the uncached control exceeded its per-root 60s cap before values were persisted. No heldout use. These are local diagnostic frames and do not alter the Macondo seed sequence.

**M700 disposition (2026-11-17):** The proposed HASTY/SIMMING ranges 20296458-20296497 were not reserved or used because compute-parity feasibility failed before external collection. Retire the proposal unused; next fresh Macondo seed remains 20296458. No benchmark seed was consumed.


**M701 local diagnostic reservation (2026-11-17):** After preregistration, focused Tier 1 (4/4), `cargo check`, and implementation freeze SHA-256 `8f37ff32a85789aee95e0cb953c8909d55b08257a6cf1d5de27eb32d26c1ae94`, reserve fresh local NWL23 RandomAgent game seeds **7010201-7010220**. Use each once to produce one public root at ply 8 and run the frozen 8-action ? 8-trial native cost diagnostic with a 6,000ms cap. One collection attempt, no replacement roots; preserve incomplete rows and retire the entire frame if fewer than 15 roots complete. No Macondo seeds, strength inference, or production/champion/EX-182 change. Collector: `mitsake/scripts/m701_collect_costs.py`; freeze: `ai-vault-scrabble/AI_Vault/experiments/M-701_implementation_freeze.json`.


**M701 amendment 01 seed disposition (2026-11-17):** Retire original local frame 7010201-7010220 after the collector used 7010201 through the root decision and failed before writing any cost row; 7010202-7010220 were never invoked. The formatter repair is documented in `M-701_preregistration_amendment_01_collector-identity-repair.md`; original criteria are unchanged. Following retry Tier 1 (6/6), cargo check, and retry freeze SHA-256 `cfebd52328dce6422e1d44efcfbe3a2dc512b47dedda4952771ac74a4f5f648a`, reserve fresh local NWL23 RandomAgent seeds **7010301-7010320** for one amended collection attempt. No replacements or Macondo use.


**M702 local exact-endgame diagnostic reservation (2026-11-17):** Following preregistration, focused Tier 1 (8/8), seed-free feature probe (20/20 finite feature vectors), and implementation freeze SHA-256 `c5cb91c8a7b5ce7950d159433575b835d059896897e68d5b4a17aaa2f616df0a`, reserve fresh local NWL23 Greedy-vs-Greedy frames: development seeds **7020201-7020260** and heldout seeds **7021001-7021060**. Each seed is used once; retain at most first eligible bag-empty 2-6 combined-rack position. One collection attempt, minimum 25 eligible game groups/split and 8 development / 5 heldout in each context. Exact-label cap 1,800s; heldout labels stay sealed until the selected global/context programs are frozen. No Macondo seeds, strength claim, default/champion/EX-182 change.


**M702 disposition (2026-11-17):** Retire development seeds **7020201-7020260** and heldout seeds **7021001-7021060** after the one-shot cohort and exact-value evaluation completed. 51/60 development and 57/60 heldout groups were eligible; all preregistered context floors passed. Integrity passed, but the contextual GP did not advance: global-minus-contextual regret -1.211 points, game-bootstrap 95% CI [-3.158,+0.193]; large-context harm guard failed. No replacements, Macondo use, or strength claim. See `M-702_disposition.md`.


**M703 local endgame reservation (2026-11-17):** After preregistration, retry1 Tier 1 (10/10), py_compile, and pre-data freeze SHA-256 `1874b57043e8aeea276295321ab0d7f152ebc257f68767f6bd4035567d637a32`, reserve fresh NWL23 Greedy-vs-Greedy seeds **7030201-7030360** (development) and **7031001-7031160** (heldout). Each seed once; at most one eligible bag-empty 2-6 rack position/game. One collection attempt; minimum 50 positions/split and 20/context/split, no replacements. Exact labels have 1,800s/split caps; holdout labels remain sealed until global and context programs freeze. No Macondo/strength/default/champion claim.


**M703 disposition (2026-11-17):** Retire local development seeds **7030201-7030360** and heldout seeds **7031001-7031160**. Collection produced 143/160 development and 134/160 heldout eligible groups; exact labels and independent checks completed. The fixed pooled rank selector did not advance (global-minus-pooled +0.149, 95% CI [0,+0.448], below frozen +0.25 and lower-bound gates). No replacements, Macondo use, or strength claim. Next unused external Macondo seed remains **20296458**. See `M-703_disposition.md`.


**M704 fresh Macondo profile-model reservation (2026-11-17):** After preregistration, Tier1 retry1 (8/8), compilation, EX043 CLI validation, native-export verification, and pre-data freeze SHA-256 `e88f0a619740fe0c0887149ed7076045b191b0fbd4c0927a75c287fcbd51ec4c`, reserve development HASTY seeds **20296458-20296477**, development SIMMING **20296478-20296497**, conditional confirmation HASTY **20296498-20296517**, and conditional confirmation SIMMING **20296518-20296537**. All four frames passed `validate_panel_seeds`; none has been invoked. Development collection is one-shot with a 3,600-second stage cap; confirmation remains sealed and may run only after integrity, support, and frozen model-separation gates pass. Otherwise retire the confirmation block unused. Prediction only; no strength/default/champion/EX-182 inference.


**M704 disposition (2026-11-17):** Retire used development HASTY/SIMMING seeds 20296458-20296497 and confirmation HASTY/SIMMING seeds 20296498-20296537. Each stage completed 20 games/profile with 10/10 seat balance, complete terminal games, rack/tile replay and zero rack leaks. The initial collector refusal was prelaunch and consumed no seed; subsequent development and confirmation stages each ran once. No replacements or seed reuse. Next unused Macondo seed is **20296538**; M705 frames are not reserved until its own code/runtime freeze.


**M705 fresh rack-posterior reservation (2026-11-17):** After preregistration/amendments 01-06, Tier1 retry5 (9/9), Python compilation, EX043 CLI, native-export and source/runtime preflight, reserve fresh complete-game NWL23 Macondo v0.13.9 frames: HASTY **20296538-20296577**, SIMMING **20296578-20296617**. Final freeze SHA-256 `3df11868e28158e6acc34b6caaf34ee395efcfd5b1ad525c11e7fd4f515b7660`. Both frames passed `validate_panel_seeds`; no seed invoked yet. One 7,200-second total wall cap, one-shot full-game collection. Next seed after reservation is 20296618. Rack-prediction only; no strength/default/champion/EX-182 inference.


**M705 disposition (2026-11-17):** Retire HASTY seeds 20296538-20296577 and SIMMING seeds 20296578-20296617 after complete 40-game/profile collection, label-blind predictions, and one-shot scoring. No replacements or reuse. Prediction gate failed; no strength inference. Next unused Macondo seed is 20296618.


**M706 disposition (2026-11-17):** Retire local NWL23 feasibility seeds 7060201-7060220 after the one-shot runtime diagnostic. Proposed HASTY/SIMMING Macondo seed ranges 20296618-20296677 were never reserved or invoked because pre-data feasibility failed; no Macondo seed is consumed. Next fresh Macondo seed remains 20296618.


**M707 disposition (2026-11-17):** Retire local feasibility frames 7070201-7070220 (initial partial/error frame) and 7070301-7070320 (registered retry; Tier2 failed). No M707 Macondo seeds were reserved or invoked; proposed 20296618-20296697 remain unused. Next fresh Macondo seed remains 20296618. M708 local feasibility frame 7080201-7080220 is preregistered, not reserved pending Tier1.


**M708 disposition (2026-11-17):** Retire local frames 7080201-7080220 (Game API failure), 7080301-7080320 (Game API failure), 7080401-7080420 (phase mismatch after nine transitions; partial rows excluded), and 7080501-7080520 (completed Tier2; gates failed). Smoke fixtures 7080991-7081000 are not experiment rows. No Macondo seeds used; next fresh seed remains 20296618.


**M709 preregistration (2026-11-17):** Proposed local NWL23 cohort 7090201-7090240 (development 7090201-7090220; heldout 7090221-7090240) remains unreserved pending complete Tier1 and source freeze. No Macondo seed is reserved; next fresh Macondo seed remains 20296618.


**M712 fresh confirmation reservation (2026-11-17):** Reserve paired NWL23 Macondo v0.13.9 SIMMING frames 20296618-20296627 after focused objective tests (5/5), script compilation, venv/native-export preflight, and seed validation. The fresh confirmation uses the unchanged M631 margin-tail policy and thresholds; source/runtime freeze is required before invocation. The old M631 block 20270793-20270802 remains retired. Seeds not invoked at reservation.
**M713 local low-bag sampling diagnostic reservation (2026-11-17):** After retry2 Tier 1 (4/4 focused tests), synthetic execution of all three equal 768-call methods including both covariance branches, real native repeatability/Python-Rust candidate parity, py_compile, and frozen source/native integrity SHA-256 a6dc74470376343955bb8991bb4f41eac6e6d2775eb5c2724a99d71ec50219d, reserve local NWL23 development seeds **7130201-7130450** and heldout seeds **7131001-7131250**. Frames are reserved but uninvoked; collect development only first, then freeze development analysis before invoking heldout. Quota 20/split, one root/game, no replacements, 240s/root and 14,400s/split caps. No Macondo benchmark seeds or strength/default/champion/EX-182 changes. Collector requires M-713_implementation_freeze_retry2.json.

**M713 development disposition (2026-11-17):** Use development seeds **7130201-7130344** once (144 source games; 20 eligible roots). The fixed quota was reached and remaining development-frame seeds 7130345-7130450 are retired unused. Root evaluation completed all 20 within 1,424.46s; corrected integrity audit passed and development outputs/analysis are frozen before heldout. Primary development contrast is 0.0 regret points (descriptive only); 17/20 adaptive roots selected shared continuation, 3 independent. Heldout 7131001-7131250 remains reserved and uninvoked. See M713 integrity and collection-publication amendments.

**M713 final seed retirement (2026-11-17):** Heldout seeds 7131001-7131208 were used once for the 20-root cohort; retire 7131209-7131250 uninvoked after quota. M713 development/heldout are complete, with disposition inconclusive; all M713 seeds 7130201-7130450 and 7131001-7131250 are now retired. No Macondo seed consumed; next fresh Macondo seed remains **20296628**.

**M714 local diagnostic reservation (2026-11-17):** Following preregistration, focused Tier1 (7/7 checks), Python compilation, focused pytest (2/2), seed-frame validation, and pre-collection source/runtime/native freeze SHA-256 `223d053e2f2171c5e9a810527fc7fc04a30d0c2245abe8fa5237fd83668e7e13`, reserve fresh local NWL23 RandomAgent-vs-GreedyAgent frames: development seeds **7140201-7140500** (quota 40 roots) and heldout seeds **7141001-7141300** (quota 20 roots). Each frame stops at its fixed root quota and cannot be extended or replaced. Heldout collection/value evaluation is barred until development labels, fitted ridge model, and analysis freeze are sealed. These are local decision-value diagnostics; no Macondo seeds, strength panels, default, champion, or EX-182 settings are changed.

**M714 final seed retirement (2026-11-17):** Development used seeds **7140201-7140392** for 40 roots; retire 7140393-7140500 unused. Heldout used 7141001-7141072 for 20 roots; retire 7141073-7141300 unused. M714 is complete and inconclusive; no retry or replacement. No Macondo seed consumed; next fresh Macondo seed remains **20296628**.

**M715 local target-domain reservation (2026-11-17):** Following M715 preregistration, external source audit, pre-seed eligibility amendment 01, focused Tier1 retry (PASS), focused M714 feature/model tests (2/2), Python compilation and seed-free champion SearchAgent probe (legal root, 0.085s), reserve local NWL23 source seeds **7150201-7150500** for one 20-root heldout target-domain cohort (max 300 games). Implementation/native/model freeze SHA-256 `1143be51aa4d4533b6ee110f6d50a895c1382bbc523816c87d6e408c6c48ce41`. The model is unchanged and no M715 values were computed before reservation. Stop on quota or frame exhaustion; no replacement or extension. This is a local diagnostic only; no Macondo seed or promotion panel is reserved.

**M715 final seed retirement (2026-11-17):** The one-shot SearchAgent-root cohort used source-game seeds **7150201-7150223**. The first root (source seed 7150201, turn 14) consumed 1,536 native reference calls before a result-serialization `KeyError`; no result row persisted. The registered hard-failure rule bars retry. Retire all collected roots/ephemeral values and seeds 7150201-7150223. Retire 7150224-7150500 unused. No Macondo seed consumed; next fresh Macondo seed remains **20296628**.

**M716 local target cohort reservation (2026-11-17):** After preregistration, M715 three-family slate, M714-development-only model freeze, Tier1 (8/8 checks), focused tests (5/5), compilation and source/native/data freeze SHA-256 `69a987ae5d4ffdc86ecae68905fc82f6011726da202b7bcf4f878c5a87a96d95`, reserve fresh local NWL23 RandomAgent-vs-GreedyAgent seeds **7160201-7160500** for one 20-root heldout cohort (maximum 300 complete games). Contextual model is frozen from exactly 40 M714 development roots/480 action rows with eight preregistered interactions and alpha 10.0; M714 heldout and all M715 values are excluded. One-shot only; no replacements/extensions. No Macondo seed or strength panel reserved.

**M729 retirement recorded (2026-11-17):** Retire HASTY 20296818-20296847 and SIMMING 20296848-20296877 after the one-shot collection failed; partial outputs were not analyzed and all seeds are ineligible for reuse. See `ai-vault-scrabble/AI_Vault/experiments/M-729_seed_retirement.json`.
**M732 Tier 2 fixture retirement (2026-11-17):** Local feasibility seeds 7320001-7320020 were used once for the 20-root, four-arm fixture (80/80 legal, zero cap overruns, all treatment throughput ratios 1.0); retire them. This is feasibility evidence only.
**M732 target reservation (2026-11-17):** Following Tier 1 (33/33), Tier 2 pass, source/runtime freeze `cf38b34fc6ea0b64e2d21044548bdc796e367ed8d92d0a58a7f0090138d43681`, and no-collision audit, reserve fresh paired NWL23 Macondo v0.13.9 blocks HASTY 20296878-20296907 and SIMMING 20296908-20296937 for four arms per seed. The one-shot total wall cap is 7,200 seconds; no replacements. No target seed has been invoked. Next fresh seed after this reservation is 20296938. See `ai-vault-scrabble/AI_Vault/experiments/M-732_seed_reservation.json`.

**M732 target retirement (2026-11-19):** Retire all reserved target seeds HASTY 20296878-20296907 and SIMMING 20296908-20296937 after the one-shot collection failed at `macondo-simming/shared-t4`; no replacement or analysis. The five completed panels remain quarantined and no scores/spreads were inspected. Next fresh Macondo seed is 20296938. M732 fixture seeds 7320001-7320020 were separately retired above. Source audit verifies the pinned v0.13.9 deadline/empty-PV panic path; see M732 disposition and external audit.

**M733 fixture retirement (2026-11-19):** Retire local fixture seeds 7330001 and 7330002. Seed 7330001 had no durable command output and yields no inference; 7330002 passed the one-root legality/runtime fixture (12 legal candidates, 96 pilot + 3,072 holdout calls, 47.37s). Artifact `M-733_tier2_fixture_7330002.json`; Tier1 record `M-733_tier1_validation.json`. Source frame 7330201-7330600 is uninvoked and not reserved.

**M733 source reservation (2026-11-19):** After implementation freeze `4f38e8222b3ac30b242a0ce36c52444411d72391fdcadf6597b8757c1e272caf`, reserve local source seeds 7330201-7330600 for one 60-root disagreement-discovery cohort. One-shot; retire the full frame after any collector invocation. No Macondo seeds used. See `M-733_seed_reservation.json`.

**M733 source-frame retirement (2026-11-19):** After the one-shot source invocation, retire the complete reserved local frame 7330201-7330600 (60 source games used 7330201-7330260); no replacement or reuse. Mined/random holdout results are diagnostic only. See `M-733_seed_retirement.json` and disposition. Next fresh Macondo seed remains 20296938.

**M734 Tier 2 fixture reservation (2026-11-19):** Reserve local NWL23 fixture seeds 7340001-7340002 for a one-shot 2-profile x 4-arm feasibility matrix (two games/panel, common fixture seeds). Child cap 420s; aggregate cap 3,600s. Retire both IDs after any runner invocation. These are not target or strength seeds. M734 Macondo target proposal 20296938-20296997 remains unreserved. See `M-734_tier2_fixture_reservation.json` and preregistration amendment 01.

**M734 fixture retirement (2026-11-19):** Retire local fixture seeds 7340001-7340002 after the one-shot Tier2 matrix stopped at SIMMING/max-score timeout. Four HASTY fixture panel JSONs are quarantined; no spreads were analyzed. No M734 target seed was reserved or invoked; next fresh Macondo target seed remains 20296938. See `M-734_tier2_disposition.json`.

**M735 proposed local source frame:** 7350201-7350600, one-shot 80-root matched discovery of champion-action counterexamples. **Not reserved or invoked.** Fixture proposal 7350001-7350020 is also unreserved. Do not consume either frame before M735 implementation tests, full source freeze, and reservation.

**M735 pre-data fixture ID retirement (2026-11-19):** Retire 7350001 after an invalid hand-built synthetic-view probe used it as an agent RNG seed; the view had inconsistent public inventory and yields no inference. Corrected handcrafted smoke used seed 0 only, not a game/source seed. Remaining proposed fixture IDs 7350002-7350020 and source frame 7350201-7350600 remain unreserved/uninvoked. See `M-735_predata_note01_seed_retirement.md`.

**M735 Tier 2 fixture reservation (2026-11-19):** Reserve local NWL23 fixture game seed 7350002 for one reachable RandomAgent-vs-RandomAgent root (first eligible bag-11-20 state), 8-world pilot plus 128-world holdout, 180s hard cap. One shot; retire seed after any runner invocation. Target source frame 7350201-7350600 remains unreserved. Fixture seed 7350001 is retired by the prior pre-data note. See `M-735_tier2_fixture_reservation.json`.

**M735 Tier 2 fixture retirement (2026-11-19):** Retire fixture seed 7350002 after one-shot runner failure before game start: the direct script invocation could not import `scripts.m735_discovery`. No game, public root, rack sample, or evaluator call was produced; no inference. Evidence: `M-735_tier2_fixture_7350002.log` and worker state. No retry or replacement of 7350002.

**M735 Tier 2 fixture reservation 02 (2026-11-19):** After pre-data amendment 04, focused tests and a fresh launcher/runtime freeze, reserve local NWL23 fixture game seed **7350003** for one reachable RandomAgent-vs-RandomAgent root (first eligible bag-11-20 state), 8-world pilot plus 128-world holdout, 180s hard cap. One shot; retire after any runner invocation. Seeds 7350001-7350002 are retired. Target source frame 7350201-7350600 remains unreserved.

**M735 Tier 2 fixture retirement 02 (2026-11-19):** Fixture seed 7350003 completed the one-root feasibility run (bag 20, 109 legal moves, support 12, 96 pilot + 1,536 holdout calls, disjoint worlds, invariants pass, 34.36s). Retire the seed. This is feasibility only; regret and equity values were omitted and no strength inference is permitted. Fixture 7350002 remains retired unused-before-game due launcher failure.

**M735 source reservation (2026-11-19):** After source freeze `38a190f3f153a6fac8c946fdcb6b9a498e4bde1f6a126a219c53bc31e72de2ba`, reserve local source seeds 7350201-7350600 for one 80-root matched counterexample-discovery cohort. One-shot; retire the full frame after any collector invocation. No Macondo seeds used. See `M-735_source_reservation.json`.

**M735 source-frame retirement (2026-11-19):** The one-shot local cohort used seeds 7350201-7350280 (80/80 roots); retire the entire registered frame 7350201-7350600, including 320 unused seeds. M735 is inconclusive and no seed replacement is permitted. Integrity audit passed; champion-action regret delta +2.1505, paired 95% CI [-0.6326,+5.5810]. No Macondo target seed used; next fresh Macondo seed remains 20296938. See M-735 disposition and seed-retirement JSON.

**M736 fixture reservation (2026-11-19):** After frozen source `1195abfb2dd41031eca3b035e631738a2fcc8e3668d66248384fc6535baac408`, reserve local NWL23 fixture seeds 7360001-7360020 for the one-shot six-root shared-frontier batch benchmark. Retire the full frame after any runner invocation; no replacement. No Macondo seeds used. See `M-736_fixture_reservation.json`.

**M736 fixture retirement (2026-11-19):** One-shot fixture used seeds 7360001-7360004 and 7360014-7360015 for six public roots (two per legal-play branching stratum); retire the full frame 7360001-7360020, including unused seeds, with no replacement. Exact batch/scalar values passed and median throughput ratio was 5.386x. This is performance feasibility only; no Macondo seeds were used, next fresh remains 20296938. See M736 Tier2 artifact and disposition.

**M737 fixture reservation (2026-11-19):** After frozen candidate/runtime `096ba978851352a9b103b8492d8f6db1b0a4f02ae886ff668a663087aa02dd04`, reserve local NWL23 fixture seeds 7370001-7370016 for six legal bounded-decision checks. Retire the full frame after any runner invocation; no replacements. No Macondo seeds used. See `M-737_fixture_reservation.json`.

**M737 fixture frame retirement v01 (2026-11-19):** Retire the full local frame 7370001-7370016 after the one-shot run on 7370001 exceeded the registered per-decision 1,200ms cap (1,735.932ms) before a fixture artifact was written. No score/action values or strength inference; no retry/replacement. See M-737 fixture v01 disposition and worker logs.

**M737 v02 fixture reservation (2026-11-19):** After frozen candidate/runtime `69c5206144b2d0894bad1363d965b34c5413cbea8cc93d8e16670c3281b3cd63`, reserve local NWL23 fixture seeds 7370101-7370120 for six legal bounded-decision checks. Retire the full frame after any runner invocation; no replacements. No Macondo seeds used. See `M-737_fixture_reservation_v02.json`.

**M737 v02 fixture retirement (2026-11-19):** Retire local NWL23 fixture seeds 7370101-7370120 after the first invoked seed exceeded the registered 1,200ms decision cap (1,637.571ms); no result/action values or scores persisted. No replacement within this frame. See `M-737_fixture_v02_disposition.json`.

**M737 v03 fixture reservation (2026-11-19):** After frozen candidate/runtime `a01d14f4c6e1bf45531a3e85d4fefe23430c20f5436a1b50b0e3868b8481b2a3`, reserve local NWL23 fixture seeds 7370201-7370220 for six legal bounded-decision checks. Retire the full frame after any runner invocation; no replacements. No Macondo seeds used. See `M-737_fixture_reservation_v03.json`.

**M737 v03 fixture retirement (2026-11-19):** Retire local NWL23 fixture seeds 7370201-7370220 after seed 7370201 exceeded the registered 1,200ms decision cap (1,550.650ms). No result/action values or scores persisted. No replacement within this frame. See `M-737_fixture_v03_disposition.json`.

**M738 proposed local frames (2026-11-19; NOT RESERVED):** Tier 2 fixture proposal 7380001-7380020; one-shot source proposal 7380201-7381400 (600 seeds per bag-1/bag-2 stratum) for 80 public low-bag roots and 16-24 descriptor-matched pairs. No M738 seed invoked or reserved. Reservation requires completed collector/scorer, Tier1 artifact, implementation freeze, and collision audit. No Macondo target seeds authorized.

**M738 Tier 2 retirement (2026-11-19):** Retire the complete one-shot fixture frame 7380001-7380020 after an eligible root exposed a missing public `unseen` adapter field before exact evaluation; no values computed. No replacement within the frame. See `M-738_tier2_reservation.json` and preregistration amendment 03.

**M738 Tier 2 fixture (2026-11-19):** One-shot frame 7380021-7380040 invoked and passed on seed 7380021. Exact two-decision computation completed on 8 hidden worlds in 29.703s / 34,160 expansions; independent physical-index parity passed. No score/regret values retained. No source or Macondo seeds used. See `M-738_tier2_reservation_v02.json` and `M-738_tier2_fixture_v02.json`.

**M738 proposed local source frame (2026-11-19; NOT RESERVED):** 7380201-7381400, 600 seed opportunities per exact bag-count stratum, to collect 80 public roots and freeze 16-24 descriptor-matched elite/control pairs. No source seed invoked or reserved. Reservation requires completed collision/protocol audit and freeze v04 (`edf48137fdf48a82e40cb32169896d644a5712de4c242f17820e530d3fd83241`). No Macondo target seeds authorized.

**M738 source-frame retirement (2026-11-19):** Retire the one-shot frame 7380201-7381400 after 623 complete games exposed the collector quota bug (64 eligible bag-1 roots, 51 eligible bag-2 roots; exact 40/40 cohort could no longer be formed). No public roots were persisted and no pilot/exact scoring ran. No replacement. See `M-738_source_retirement.json` and preregistration source-frame retirement note. The event trace is retained as protocol evidence only.



**M739 development seed reservation (2026-11-19):** After preregistration amendments 01-06, Tier 1/2 PASS, implementation freeze `fd012994efd13c6fca6701e0657d6bee04e7cd9bc22de53df2be620a82a3e48c`, and zero-hit exact collision audit, reserve HASTY 20297000-20297019 and SIMMING 20297020-20297039 for one-shot action-choice collection. Confirmation 20297040-20297079 remains unreserved and sealed. No M734/M737 proposed frames or historical turn data are reused. No replacement seeds. Reservation: `M-739_development_seed_reservation.json`.


**M739 reservation amendment 01 (2026-11-19):** Collector preflight compared the Python package initializer path with the compiled extension path and stopped before starting a child or creating outputs; no seed was invoked. Preserve freeze v01 and the failed attempt. The collector now resolves the compiled submodule, Tier1/Tier2 passed again, and freeze v02 is `c4b45f04cd1cc3af83a53f1f5caa20a25d228a2f7241533d23e8ef9a5f41003d`. The original development reservation 20297000-20297039 remains the same; amendment `M-739_development_seed_reservation_amendment01.json` links it to v02.


**M739 development retirement (2026-11-19):** Retire used one-shot HASTY seeds 20297000-20297019 and SIMMING 20297020-20297039 after the frozen development prediction gate failed (-0.45495 nats/choice; confirmation not collected). Retire proposed confirmation 20297040-20297079 unused; it was never reserved or invoked. No replacements. Next fresh Macondo seed 20297080. See M-739 disposition and seed-retirement record.


**M740 Tier2 fixture reservation (2026-11-19):** After Tier1 PASS and preregistration amendment 01, reserve one-shot local fixture seed 7400001 for deterministic low-bag exact feasibility/physical-index parity. No regret values retained; no source/Macondo seed. No replacement. See `M-740_tier2_fixture_reservation.json`.


**M740 fixture retirement (2026-11-19):** Retire the one-shot local fixture seed 7400001 after it yielded no eligible registered low-bag root. No replacement. Proposed local source frame 7400201-7401400 was never reserved or invoked. No Macondo target seed was used; next fresh remains 20297080. See M-740 disposition and seed-retirement record.


**M741 disposition (2026-11-19):** The six preregistered seedless canonical-deck rotations yielded five eligible low-bag public roots, below the frozen six-root quota. No root rows or values persisted; no algorithm evaluation or Macondo seeds. Rotations exhausted under amendment03; no replacement. Next fresh Macondo seed remains 20297080.

**M743 reservation retirement (2026-11-20):** Retire all reserved clusters **20297080-20297179** after the one-shot panel Macondo CGP helper exited `3221225794` during game index 54. The raw trace contains 54 complete games across 27 complete clusters plus one incomplete game; no panel JSON, dataset, or model exists. Do not restart or replace this block or use partial outcomes. Next fresh Macondo seed: **20297180**. See `M-743_disposition.md` and `M-743_collection_failure.json`.

## M768 Macondo confirmation reservation

| Field | Value |
| --- | --- |
| `base_seed` | `20297208` |
| `clusters` | `32` |
| `games` | `64` (two seat-swapped games per cluster) |
| Game seeds | `20297208`-`20297239` |
| Opponent | Pinned Macondo v0.13.9 SIMMING_BOT |
| Status | Reserved before invocation; see `AI_Vault/experiments/M-768_seed_reservation.json` |
| Next fresh official seed | `20297240` |


## M769 fresh Macondo confirmation reservation

| Field | Value |
| --- | --- |
| `base_seed` | `20297240` |
| `clusters` | `32` |
| `games` | `64` (two seat-swapped games per cluster) |
| Game seeds | `20297240`-`20297271` |
| Opponent | Pinned Macondo v0.13.9 SIMMING_BOT |
| Status | Reserved before invocation; see `AI_Vault/experiments/M-769_seed_reservation.json` |
| Next fresh official seed | `20297272` |


## M768-M769 seed disposition correction

M768 block `20297208`-`20297239` retired after an interim outcome peek; M769 block `20297240`-`20297271` retired after an unfrozen partial invocation. Do not reuse either block. See the experiment recovery records.

## M770 fresh Macondo confirmation reservation

| Field | Value |
| --- | --- |
| `base_seed` | `20297272` |
| `clusters` | `32` |
| `games` | `64` (two seat-swapped games per cluster) |
| Game seeds | `20297272`-`20297303` |
| Opponent | Pinned Macondo v0.13.9 SIMMING_BOT |
| Status | Reserved before invocation; see `AI_Vault/experiments/M-770_seed_reservation.json` |
| Next fresh official seed | `20297304` |

## M770 retirement

Retire the full reserved M770 block **20297272-20297303**. Seeds 20297272-20297297 completed with integrity; seed 20297298 failed Macondo helper CPU coverage (22 observed helper processes for 23 calls in the turn trace), triggering the frozen stop. Seeds 20297299-20297303 were not invoked and are retired without replacement. No outcome analysis or strength inference. Next fresh official seed remains **20297304**. See `AI_Vault/experiments/M-770_disposition.md`.


## M776 fresh Macondo confirmation reservation

| Field | Value |
| --- | --- |
| `base_seed` | `20297304` |
| `clusters` | `32` |
| `games` | `64` (two seat-swapped games per cluster) |
| Game seeds | `20297304`-`20297335` |
| Opponent | Pinned Macondo v0.13.9 SIMMING_BOT |
| Status | Consumed: all 32 clusters completed with integrity; see M776 disposition |
| Next fresh official seed | `20297336` |

M776 seed block was reserved after preregistration and before invocation. M770 seeds 20297272-20297303 remain retired and unavailable.


M776 disposition: all 32 reserved seeds 20297304-20297335 were invoked exactly once and passed integrity. Retire the full block as consumed. Strength gate failed; raw and adjusted decision-wall efficiency gates passed, but the measured worker counts were not compute matched. No promotion claim. Next fresh official seed is 20297336. See `AI_Vault/experiments/M-776_disposition.md`.


## M777 empirical win-probability transfer screen - retired

| Field | Value |
| --- | --- |
| Experiment | M777, 28 paired seed clusters / 112 total games |
| Cluster seeds | 20297336-20297363 |
| Arms | M752 spread vs M752 empirical W/D/L objective; two seat-swapped games per arm/cluster |
| Opponent | Pinned Macondo v0.13.9 SIMMING_BOT |
| Status | Retired on first cluster integrity failure; 20297336 attempted once, 20297337-20297363 uninvoked. See `AI_Vault/experiments/M-777_disposition.md` |
| Next fresh official seed | 20297364 |

M777 produced no comparative evidence and cannot be aggregated. The empirical W/D/L treatment was incompatible with `search_parallel_rollouts`; do not retry or reuse this block. M776 seeds 20297304-20297335 and all M623 seeds remain retired.


## M779 empirical W/D/L transfer - retired

| Field | Value |
| --- | --- |
| Experiment | M779, 28 paired seed clusters / 112 total games |
| Cluster seeds | 20297364-20297391 |
| Arms | M752 spread vs empirical W/D/L objective; two seat-swapped games per arm/cluster |
| Opponent | Pinned Macondo v0.13.9 SIMMING_BOT |
| Status | Retired after startup integrity failure; seed 20297364 dispatched but no panel/game process started. See `AI_Vault/experiments/M-779_disposition.md` |
| Next fresh official seed | 20297392 |

M779 produced no game outcomes; do not aggregate or retry. Retire 20297364-20297391. Next fresh official seed is 20297392. M777 seeds 20297336-20297363 and M776 seeds 20297304-20297335 remain retired.

## M785 reserved screen block

| Field | Value |
| --- | --- |
| Experiment | M-785 game-time transfer mechanism screen |
| Status | Reserved, not invoked; Tier 1 and seedless NWL23 mechanism pilot passed |
| Cluster seeds | 20297436-20297440 |
| Games | 2 seat-swapped games per arm per seed; 20 total |
| Arms | `game_time_fixed` vs `game_time_bank` |
| Opponent | Pinned Macondo v0.13.9 `SIMMING_BOT`, one simulation thread |
| Worker count | Mitsake serial (1), Macondo helper (1) |
| Artifacts | `ai-vault-scrabble/AI_Vault/experiments/M-785_*` |
| Replacement/retry | Forbidden; stop at first integrity failure |

Seedless pilot used no official seeds. M785's reserved seeds are not for champion promotion; any confirmation requires new untouched clusters and the existing owner/champion authorization process. M782 consumed 20297428-20297435; this block begins at the next fresh seed.


## M785 retired block and M786 fresh replication (2026-11-20)

M785's reserved 20297436-20297440 block is retired after the first collector dispatch. Seed 20297436 reached panel construction but no game, turn, or Macondo helper invocation began; 20297437-20297440 were uninvoked. The first integrity failure forbids retry/replacement inside M785. See `AI_Vault/experiments/M-785_integrity_disposition.md`. No outcome analysis or aggregation.

M786 reserves fresh seeds 20297441-20297445 for the unchanged five-cluster game-time-bank screen. Two seat-swapped games per arm/cluster, pinned Macondo v0.13.9 SIMMING_BOT at one thread, serial Mitsake, no retries or replacements, screen-only. Reservation: `AI_Vault/experiments/M-786_seed_reservation.json`; preregistration: `AI_Vault/experiments/M-786_game_time_bank_preregistration.md`.


## M786 retired; M787 fresh replication (2026-11-20)

M786 seed 20297441 was dispatched once; both arms reached the frozen 900-second outer watchdog with incomplete panels (29 turn rows, 14 helper records per arm). No helper timeout occurred; no complete panel or outcome exists. Retire the entire 20297441-20297445 block; do not retry or aggregate. See `AI_Vault/experiments/M-786_integrity_disposition.md`.

M787 reserves fresh seeds 20297446-20297450 for the unchanged five-cluster, two-seat-swap-per-arm screen. Arm watchdog 1,800 seconds; cluster bound 3,700 seconds; eight-hour total collection limit; no retries/replacements; screen-only. See `AI_Vault/experiments/M-787_seed_reservation.json` and `M-787_game_time_bank_preregistration.md`.


## M787 retired; M788 fresh replication (2026-11-20)

M787 seed 20297446 control completed both games, but the integrity collector read bank telemetry from the wrong JSON level and stopped. The treatment arm was terminated after the failed control integrity check. No valid paired cluster; retire 20297446-20297450, no retry/aggregate. See `AI_Vault/experiments/M-787_integrity_disposition.md`.

M788 reserves fresh seeds 20297451-20297455 with unchanged treatment, control and gates; 1,800s/arm, 3,700s/cluster, 8h total. Collector reads `search_diagnostics`, halts immediately on first failed arm, and uses per-game Mitsake decision-wall arrays for efficiency telemetry. Screen only; no promotion. See `AI_Vault/experiments/M-788_seed_reservation.json`.


## M788 retired; M789 fresh replication (2026-11-20)

M788 seed 20297451 reached the first arm's 1,800s watchdog after 41 turn rows and 20 directly covered helper calls (1664.547 helper CPU seconds); panel incomplete, treatment not started. Retire 20297451-20297455; no retry/aggregate. See `AI_Vault/experiments/M-788_integrity_disposition.md`.

M789 reserves 20297456-20297460 with unchanged arms/gates, corrected diagnostic parsing and Mitsake decision-wall metric, immediate stop on first arm failure, 2,700s/arm, 5,500s/cluster, eight-hour total. Screen only. See `AI_Vault/experiments/M-789_seed_reservation.json`.


## M794 adaptive parallel late-depth development screen

Reserve fresh paired NWL23 seeds **20297461-20297468** for eight clusters (two seat-swapped games per arm per cluster; 32 games). Compare the frozen M752 16-trial/12-candidate, 16-worker depth-two control with the otherwise identical M793 adaptive late-depth treatment (depth four at unseen 9-14, depth two elsewhere) against pinned Macondo v0.13.9 SIMMING_BOT at 16 threads. Seeds reserved after preregistration, 23-input source freeze, focused tests, SearchAgent config smoke, and exact-command zero-game preflight. Screen only; minimum seven integrity-valid clusters, no retries/replacements, stop at first integrity failure, 1,900s/cluster, eight-hour total. No confirmation or promotion. Reservation: `AI_Vault/experiments/M-794_seed_reservation.json`; preregistration and freeze alongside. Next fresh official seed: **20297469**.


**M794 disposition (2026-11-21):** All eight reserved seeds 20297461-20297468 were invoked once; all eight clusters passed integrity and resource telemetry. The registered aggregate found no selected arm (adaptive-control +6.0, t95 [-26.32,+38.32]; absolute treatment +16.75, t95 [-8.23,+41.73]). No confirmation/promotion. Retire the full block as consumed; next fresh official seed is **20297469**. See `AI_Vault/experiments/M-794_disposition.md`.

## 2026-11-22 reconciliation: M825/M826 and stopped discovery route

- Local M825 shared-cross-mask diagnostic consumed labels 8250101-8250108. Retire after its frozen run; do not replay, extend, or treat as a strength panel. The post-freeze deadline-guard regression used no seed labels.
- Local M826 positive-stuck feasibility scan consumed its frozen labels 8260101-8260200; retire the entire range. Five qualifying states were found, but no search arm or Macondo call ran. Do not extend or replace this cohort.
- M871 actually invoked retired labels 8711001-8711160 because the frozen runner retained old constants. The amended, uninvoked range 8712001-8712160 is also retired. M871 output is quarantined; no outcome analysis or tuning.
- M872 and M873 were seedless. M873 is stopped at Tier 1 under the owner reassertion; no M874 or other new discovery experiment is authorized by the current task route.
- Official Macondo seed 20297485 remains unreserved and uninvoked. It is not cleared for use: M796's Windows power-button/Modern Standby interruption bars another full panel on this host, and the M815 NWL23 processing-rights boundary remains unresolved. No competitive match was run in the current continuation.
## EX-283 root-support equal-work integration screen reservation (2026-11-22)

Reserve local state-generation labels **2830101-2830112** for twelve independent Greedy-vs-Greedy game seeds. Capture, at most, one early simulation position (bag count 20-45) and one late simulation position (bag count 2-14, with `bag + opponent rack > 8`) per game, for up to 24 paired decision states. These are local position-generation seeds, not official Macondo match seeds. Stop at the frozen cap if the strata are not captured; retire the full range after any invocation, with no replacements or extension. No Macondo call, M871-M873 discovery, cloud transfer, or promotion evidence is authorized by this reservation. Exact controls and gates belong in EX-283 preregistration before any label invocation.

EX-283 disposition: local generation labels **2830101-2830112** were invoked on 2026-11-22 and are fully retired. The screen captured 24 states, then stopped before any search/Macondo decision because actual expected root-work ratio was 1.09917, above the frozen 1.05 limit. No outcomes were evaluated. See `ai-vault-scrabble/AI_Vault/experiments/EX-283_disposition.md`.

## EX-284 fresh equal-work root-support screen reservation (2026-11-22)

Reserve local state-generation labels **2840101-2840112** for twelve independent Greedy-vs-Greedy games. Capture at most one early state (bag count 20-45) and one late state (bag count 2-14, bag plus opponent rack >8) per game, up to 24 states. These are local generation labels, not official Macondo match seeds. Frozen arms are requested width 12 x 16 trials and width 24 x 8 trials; derive actual root work before outcome evaluation and stop outside the preregistered [0.95, 1.05] ratio. Retire all labels after any invocation; no replacement/extension. All processing remains local. Preregistration: `ai-vault-scrabble/AI_Vault/experiments/EX-284_equal-work_root_support_fresh_screen_preregistration.md`.

EX-284 disposition: local state-generation labels **2840101-2840112** were invoked on 2026-11-22 and are fully retired. All 24 positions completed with protocol/resource integrity; the package did not advance (11/24 treatment vs 12/24 control agreement, interval crossed zero). See `ai-vault-scrabble/AI_Vault/experiments/EX-284_disposition.md`.

## EX-285 wider-root adaptive-allocation local screen reservation (2026-11-22)

Reserve local state-generation labels **2850101-2850110** for ten independent Greedy-vs-Greedy games, capturing at most one early simulation state (bag count 20-45) and one late state (bag count 2-14, bag plus opponent rack >8) per game. Target 20 positions; require all 20 across all ten clusters, with at least eight in each stratum. These are not official match seeds. Any invocation retires the full block. Fresh-data local Macondo reference screen only; no cloud transfer, official match, or promotion. Exact treatment and gates are frozen in `ai-vault-scrabble/AI_Vault/experiments/EX-285_wide_root_paired_halving_preregistration.md`.

EX-285 disposition: local labels **2850101-2850110** were invoked and retired. Expected root-work matched, but the adaptive arm completed only 3,562/5,376 slots under the shared cap; CPU ratio was 0.585 and action agreement was 10/20 vs 9/20 (bootstrap 95% interval [0,+15] points). No advancement. See `ai-vault-scrabble/AI_Vault/experiments/EX-285_disposition.md`.

## EX-286 completed-work adaptive allocation local screen reservation (2026-11-22)

Reserve local labels **2860101-2860110** for ten independent Greedy-vs-Greedy games. Capture one early state (bag 20-45) and one late state (bag 2-14, bag plus opponent rack >8) per game, target 20; require all 20, ten clusters and at least eight per stratum. Fresh positions only; retire all labels after any invocation. Compare control width12 x16 at 6,000ms with treatment width24 full union, adaptive halving, 8 trials/root at 12,000ms. Require expected root-work, completed root slots, and process CPU ratios all in [0.95,1.05] before interpreting action agreement. No official match seeds/cloud/promotion. Preregistration: `ai-vault-scrabble/AI_Vault/experiments/EX-286_wide_root_halving_completed_work_preregistration.md`.
EX-286 disposition: labels **2860101-2860110** were invoked and are retired. Integrity passed 20/20; expected root-work ratio 0.9761 and CPU ratio 0.9890 passed, but realized completed-work ratio was 0.8234. Agreement was 7/20 treatment vs 5/20 control, cluster-bootstrap 95% [0,+25] points; registered advancement failed. No strength inference. See `ai-vault-scrabble/AI_Vault/experiments/EX-286_disposition.md`.

## M909 fresh 24-root allocation screen (2026-12-01)

Reserve fresh seeds **20297624-20297635** for twelve matched clusters (two seat-swapped games per arm per cluster). Compare uniform 24x4 with wide paired sequential halving 24x4, equal nominal 96 root-trial budget and identical 400 ms deadlines, against pinned Macondo v0.13.9 SIMMING_BOT under NWL23. Stop on the first integrity failure; all clusters must pass before one-shot outcome analysis. No retries, replacements, outcome peeks, or promotion. Reservation and protocol: `AI_Vault/experiments/M-909_seed_reservation.json` and `M-909_wide_halving_preregistration.md`.


**M909 disposition (2026-12-01):** Seed 20297624 was invoked once. The uniform arm passed integrity, but the panel CLI rejected `wide_paired_sequential_halving` before any treatment game. Per stop rule, no M909 outcome analysis was performed; 20297624 and uninvoked 20297625-20297635 are retired. No retry or seed substitution. See `AI_Vault/experiments/M-909_seed_reservation.json` and `M-909/progress.jsonl`.

## M910 fresh 24-root allocation screen (2026-12-01)

Reserve fresh seeds **20297636-20297647** for twelve matched clusters. Compare uniform 24x4 with wide paired sequential halving 24x4 (both 96 nominal root trials and a 400 ms decision deadline), against pinned Macondo v0.13.9 SIMMING_BOT under NWL23. The corrected M910 preflight verifies that the panel CLI accepts the treatment allocator before any game invocation. Stop on first integrity failure; all clusters must pass before one-shot outcome analysis. No retries, replacements, outcome peeks, or promotion. Reservation/protocol: `AI_Vault/experiments/M-910_seed_reservation.json` and `M-910_wide_halving_preregistration.md`.


**M910 disposition (2026-12-01):** Seed 20297636 was invoked once. Its uniform arm passed integrity, but the treatment's first native decision failed court validation because the effective remaining decision-time cap was below the old wide-allocator cap whitelist. No M910 outcomes were analyzed; all seeds 20297636-20297647 are retired. No retry or seed substitution. See `AI_Vault/experiments/M-910_seed_reservation.json` and progress log.

## M911 fresh 24-root allocation screen (2026-12-01)

Reserve fresh seeds **20297648-20297659** for twelve matched clusters. Compare uniform 24x4 with wide paired sequential halving 24x4 under the same nominal 96 root trials and 400 ms total decision deadline, against pinned Macondo v0.13.9 SIMMING_BOT under NWL23. The source change allows this allocator to honor the remaining total-decision cap; zero-game preflight runs a full synthetic NWL23 native-search decision through the treatment path. Stop at the first integrity failure; analyze outcomes only after all clusters pass. No retries, replacements, outcome peeks, or promotion. Reservation/protocol: `AI_Vault/experiments/M-911_seed_reservation.json` and `M-911_wide_halving_preregistration.md`.


**M910 disposition (2026-12-01):** Seed 20297636 was invoked once. Its uniform arm passed integrity; the first treatment decision failed Rust court validation because the effective total-decision cap was below the old whitelist. No outcomes were analyzed; all seeds 20297636-20297647 are retired. No retries or replacements. See `AI_Vault/experiments/M-910_seed_reservation.json`.

## M911 fresh 24-root allocation screen (2026-12-01)

Reserve **20297648-20297659** for twelve matched clusters: uniform 24x4 vs wide paired sequential halving 24x4, equal 96 nominal root trials under 400 ms total-decision deadlines, pinned Macondo v0.13.9 SIMMING_BOT, NWL23, same cloud host and rules. The frozen zero-game preflight verifies CLI choice and runs a full synthetic NWL23 treatment decision before any seed invocation. Stop on first integrity failure; no outcome analysis until all 12 clusters pass. No retries, replacements, or promotion. See `AI_Vault/experiments/M-911_seed_reservation.json` and `M-911_wide_halving_preregistration.md`.

**M911 post-analysis disposition (2026-12-01):** All 12 clusters passed game integrity, but source audit found that `candidates=24` with `equity_score_union` allowed up to 48 roots. The registered 24-root/96-trial interpretation is invalid; retain the measured result as exploratory wider-union evidence only. No promotion. See `AI_Vault/experiments/M-911/protocol_audit.md`.

## M912 corrected true maximum-24-root screen (2026-12-01)

Reserve fresh seeds **20297660-20297671** for twelve matched clusters. Both arms use `equity_score_union` with per-ranking width 12, giving at most 24 distinct roots; compare uniform allocation with wide paired sequential halving at four trials per actual root under a common 400 ms deadline. Require initial root-list parity, candidate-count cap, NWL23, pinned Macondo v0.13.9 SIMMING_BOT, same hardware and rules. Analyze only after all 12 clusters pass integrity. No retries, replacements, outcome peeks, or promotion. See `AI_Vault/experiments/M-912_seed_reservation.json` and `M-912_capped_union_halving_preregistration.md`.


## M913 six-ply late-depth screen (2026-12-01)

Reserve fresh seeds **20297672-20297683** for twelve matched clusters: fixed depth two versus six-ply continuation when 9-14 tiles remain unseen. Both arms use the same NWL23 roots, 12 candidate width per ranking, eight trials per root, parallel Rust search with four workers, and 6,000ms rollout cap against pinned Macondo v0.13.9 SIMMING_BOT. The six-position seedless cloud pilot passed at every unseen count 9-14, with legal moves, depth-six treatment dispatch, depth-two control, complete trials, and matching root lists. Per-decision traces now record actual depth and unseen-tile count. No seed invoked yet; frozen source and exact-command preflight are required before matches. No retries, replacements, outcome peeks, or promotion. See `AI_Vault/experiments/M-913_seed_reservation.json` and `M-913_six_ply_late_depth_preregistration.md`.


**M913 disposition (2026-12-01 America/Chicago):** Seed 20297672 completed and passed integrity. The cloud executor disconnected during the control arm for seed 20297673; its pair is incomplete. Per the preregistered first-runtime-failure rule, seed 20297673 is retired partial, seeds 20297674-20297683 are retired unused, and no retries/replacements or outcome analysis occurred. The adaptive arm for 20297673 is preserved but not analyzed. No strength/efficiency inference or promotion. See `AI_Vault/experiments/M-913/disposition.md`.


## M914 fresh adaptive six-ply screen (2026-12-01 America/Chicago)

After M913 stopped at the first executor interruption with no outcome analysis, reserve fresh seeds **20297684-20297695** for twelve matched clusters. M914 repeats the same frozen six-ply-vs-depth-two hypothesis without pooling M913 data. Both arms use NWL23, candidate width 12 per ranking, eight trials per root, four parallel Mitsake workers, and the 6,000ms rollout cap against pinned Macondo v0.13.9 SIMMING_BOT. No seed invoked yet; source freeze and exact-command preflight are required. Stop on first runtime/integrity failure; no retries or replacements. See `AI_Vault/experiments/M-914_seed_reservation.json` and `M-914_six_ply_late_depth_preregistration.md`.


**M914 disposition (2026-12-01 America/Chicago):** Superseded before analysis after finding the 12-cluster/48-game/24-hour design exceeded the active exploration policy (five-game/2-hour screen, optional 20-game/4-hour confirmation). One control arm for seed 20297684 completed, but its adaptive pair did not; this seed is retired unpaired, along with 20297685-20297695 unused. Raw outputs are preserved, no outcomes were inspected, and no strategic inference or promotion is made. See `AI_Vault/experiments/M-914/disposition.md`.

## M916 post-analysis invalidation and M918 fresh reservation (2026-12-02)

M916 seed block **20297701-20297705** remains consumed. A source-path audit found that its parallel uniform `equity_score_union` selector had zero direct root visits and used the static-equity fallback despite completing rollout calls. Preserve the original scores as descriptive records only; the registered “crushed” conclusion and treatment inference are void. Do not run the planned M916 confirmation or reuse this block.

Reserve fresh seeds **20297706-20297710** for M918, five paired one-game clusters comparing serial and repaired four-worker parallel depth-two under the same eight trials per root, max-24 union, 6,000ms cap, NWL23, pinned Macondo v0.13.9 SIMMING_BOT, same host/rules. No game has been invoked. Preregistration: `AI_Vault/experiments/M-918_parallel_selection_preregistration.md`; reservation: `AI_Vault/experiments/M-918_seed_reservation.json`. Integrity requires nonzero finite per-root values and exact work reconciliation before outcome analysis. Any first failure retires the full block; no retries/replacements.


## M919 serial/parallel depth-two confirmation (2026-12-02)

Reserve fresh seeds **20297711–20297730** for twenty paired one-game clusters. This is the preregistered confirmation authorized by M918 screening only. Compare serial versus repaired four-worker parallel depth-two under the identical NWL23/Macondo v0.13.9 SIMMING_BOT, WESPA, max-24 root union, eight trials/root, 6,000ms cap, same Cloud host and binaries. Require one-sided 95% time-ratio upper bound <0.95 and paired-spread lower bound >−15 points/game; no retries or replacement. Maximum two hours per arm/four hours total. Reservation and protocol: `AI_Vault/experiments/M-919_seed_reservation.json` and `M-919_parallel_selection_confirmation_preregistration.md`.


**M919 disposition (2026-12-02):** Seed 20297711 was invoked once and retired after the serial arm exited before opponent call because the generated Macondo master seed was 32 hex characters instead of the required 64. The pair failed integrity; seeds 20297712-20297730 are retired unused. No outcomes were inspected or analyzed, and no retry or replacement was made. See `AI_Vault/experiments/M-919/disposition.md`.


## M920 serial/parallel depth-two confirmation (2026-12-02)

Reserve fresh seeds **20297731–20297750** for twenty paired one-game clusters after M918 passed its registered screen gate. M919 retired before completing a pair due to a malformed master seed; none of its seeds are reused. Compare serial versus repaired four-worker parallel depth-two under identical NWL23/Macondo v0.13.9 SIMMING_BOT, WESPA, max-24 root union, eight trials/root, 6,000ms cap, same Cloud host and binaries. Require one-sided 95% time-ratio upper bound <0.95 and paired-spread lower bound >−15 points/game; no retries or replacements. Maximum two hours cumulative per arm/four hours total. Reservation and protocol: `AI_Vault/experiments/M-920_seed_reservation.json` and `M-920_parallel_selection_confirmation_preregistration.md`.


**M921 disposition (2026-12-02):** Seeds 20297751–20297770 were all invoked and the 20 games completed within budget. The cohort was retired before analysis because the integrity checker required a game-level `search_seat` field absent from the panel metadata; seat labels were present in turn telemetry. No outcomes were analyzed; the block is not reused. See `AI_Vault/experiments/M-921_seed_reservation.json` and `M-921/integrity_stop.json`.


## M922 fresh rack-posterior diagnostic (2026-12-02)

Reserve fresh seeds **20297771–20297790** for twenty complete NWL23 games. This reruns the M921 predictive and decision-value protocol after correcting the seat-integrity validator; M921 outcomes and telemetry are not analyzed or reused. Validate seat alternation from the panel’s per-turn `game_index` and `search_seat`, requiring consistency across every row and agreement with game order. No analysis until all games pass tile, rack-label, actor, and game integrity checks. See `AI_Vault/experiments/M-922_seed_reservation.json` and `M-922_rack_posterior_predictive_diagnostic_preregistration.md`.

**M922 disposition (2026-12-02):** All 20 fresh seeds 20297771–20297790 passed integrity and were analyzed once. The action-conditioned rack posterior was worse than the uniform prior on the primary Brier endpoint; the decision-value bridge was inconclusive and inference exceeded its 500ms budget on 13 updates. No competitive screen or promotion is authorized. See `AI_Vault/experiments/M-922_seed_reservation.json` and `M-922/results.md`.


## M923 independent serial/parallel depth-two replication (2026-12-02)

Reserve fresh seeds **20297791–20297890** for 100 paired clusters, one game per arm, independently replicating M920 without pooling its outcomes. Compare serial and repaired four-worker parallel depth-two under identical NWL23, pinned Macondo v0.13.9 SIMMING_BOT, WESPA rules, max-24 root union, eight trials/root, and 6,000ms cap on the same host and binaries. M920 had a large Search decision-wall reduction but failed strength non-inferiority, motivating a larger independent sample: 100 clusters were chosen using its paired SD and fixed before this cohort. Both the one-sided 95% thinking-wall ratio upper bound (<0.95) and paired-spread lower bound (>−15) must pass. All 100 pairs require integrity closure before one-shot analysis. Stop on first failure; no retries/replacements, interim looks, pooling, or champion promotion. See `AI_Vault/experiments/M-923_seed_reservation.json` and `M-923_parallel_selection_replication_preregistration.md`.


## M924 stack-backed static-equity leave replication (2026-12-02)

Reserve fresh seeds **20297891-20297910** for twenty paired games comparing the saved pre-change native extension with the stack-buffer rack-leave optimization. Both arms use identical NWL23, Macondo v0.13.9 SIMMING_BOT, rules, parallel four-worker depth-two search, eight trials per candidate, 12-candidate rankings, 6,000ms caps, and the same cloud host. Require full public-state/root parity and identical Mitsake move sequences in every pair. Analyze only after all 20 pairs pass integrity. Efficiency passes only with the preregistered one-sided 95% thinking-wall ratio upper bound below 0.95; strength requires the paired spread lower bound above -15. No retries, replacement seeds, interim outcome peeks, pooling, or champion promotion. See `AI_Vault/experiments/M-924_seed_reservation.json` and `M-924_equity_stack_leave_preregistration.md`.


## M925 stack-backed static-equity leave timing and non-inferiority (2026-12-02)

Reserve fresh seeds **20297911-20298010** for 100 paired games comparing the frozen pre-change and stack-buffer native extensions. Both arms use NWL23, Macondo v0.13.9 SIMMING_BOT, WESPA rules, four native parallel workers, eight trials per candidate, 12-candidate rankings, and the same cloud host. Require matched opening public state, rack, and ordered roots, plus full per-arm integrity. Analyze only after all 100 pairs pass. Efficiency requires one-sided 95% thinking-wall ratio upper bound <0.95; strength requires paired spread lower bound >-15. The gate uses M923-scale sampling and is explicitly underpowered at zero effect given M923 variance; a miss is inconclusive and blocks integration. No retries/replacements, interim outcome peeks, pooling, or champion promotion. See `AI_Vault/experiments/M-925_seed_reservation.json` and `M-925_equity_stack_timing_preregistration.md`.

## M930 fresh close-exchange diagnostic (2026-12-03)

Reserve **20298011-20298015** for exactly five new NWL23 static self-play source games. Select at most one prospectively eligible public state per game; no retries/replacements. Freeze before execution; separate eight-world selection and 64-world fixed-policy reference. This is a decision-value diagnostic, not a Macondo match or promotion. See M-930/preregistration.md. M925 outcomes remain uninspected and its reserved seeds remain retired.

**M930 disposition:** All five seeds 20298011-20298015 were invoked once and completed. Zero states met the registered close-exchange eligibility rule, so no root simulations/reference comparisons ran. Retire the full block; no retry or replacement. This is collection ineligibility, not strength evidence. Next unused game seed is 20298016.

## M933 corrected retained-leave screen (2026-12-03 America/Chicago)

Reserve **20298016-20298020** for exactly five fresh paired one-game clusters, score-only versus corrected equity_charge, same corrected frozen native binary, identical serial 12x8 depth2 search and NWL23/WESPA/Macondo SIMMING configuration. No retries/replacements, interim outcome inspection or promotion. Freeze/preflight before games; stop on first integrity/runtime failure; max two hours total. Advance gate and uncertainty analysis: M-933_retained_leave_preregistration.md. M930 is retired and M925 outcomes stay closed.

## M935 refill-order correction screen (2026-12-05 UTC)

Reserve **20298021-20298030** for exactly ten fresh paired one-game clusters comparing the frozen pre-M934 corrected-binary snapshot with the M934 refill-order-corrected native binary. Same NWL23/WESPA/Macondo v0.13.9 SIMMING configuration and Mitsake 12x8 serial depth-two budget in both arms; alternate arm order, same seed/state within pair, integrity-first closure, no retries, and no promotion. See M-935_refill_order_screen_preregistration.md.

**M935 disposition:** All ten seed pairs 20298021-20298030 passed integrity and the registered analysis completed once. Refill-corrected minus pre-M934 spread was -2.4 points/game (95% CI [-88.5,+83.7]); geometric total thinking-wall ratio was 1.152 (two-sided 95% log interval [0.860,1.545], one-sided upper 1.461). The screen did not advance; no promotion. See `AI_Vault/experiments/M-935/screen_summary.md` and `analysis.json`.


## M936 bagless root playout correction (2026-12-05 UTC)

M936 identified and corrected a deterministic terminal-state omission in the depth-two rollout: a root play that empties the rack with an empty bag ends the game, but the old rollout continued to opponent reply generation and omitted playout settlement. The correction is recorded in `AI_Vault/experiments/M-936_bagless_root_playout_correction.md`. No seed was reserved or consumed; next fresh official game seed remains **20298031**. M936 is unverified rules-fidelity work only, not a competitive result or promotion. Do not compare binaries until focused parity verification and a new preregistration are complete.


## M937 bagless outplay prevalence (2026-12-05 UTC)

Local diagnostic seeds 9371001-9371100 were used once and are retired. All 100 NWL23 Greedy-vs-Greedy games completed in 130.822 seconds. Of 229 reachable bagless states with more than six combined rack tiles, 38 (16.59%) had at least one legal immediate outplay; 166 outplay candidates were enumerated. Aggregate counts only were retained, with no moves, board states, scores, or outcomes. This measures recurrence only, not strength/runtime. Next official game seed remains 20298031. See `AI_Vault/experiments/M-937_bagless_outplay_prevalence_results.md`.


## M938 bagless-playout screen reservation (2026-12-05 UTC)

Reserve fresh official seeds **20298031-20298050** for 20 integrity-first paired games comparing the frozen pre-M936 native extension against the M936 bagless root playout correction. Both arms use NWL23, WESPA, Macondo v0.13.9 SIMMING, and matched Mitsake 12x8 serial depth-two budgets. Alternate arm order; require identical initial public state, acting rack, and ordered root list within each pair. No retries, interim outcome inspection, seed replacement, or promotion. See `AI_Vault/experiments/M-938_bagless_playout_screen_preregistration.md`.

M938 seeds 20298031-20298050 were invoked or reserved and are all retired after an environment reset interrupted seed 20298046. Fifteen pairs passed integrity; seed 20298046 was partial; seeds 20298047-20298050 were uninvoked. The frozen preregistration required all 20 integrity passes before outcomes could be read, so no outcomes were analyzed. See `AI_Vault/experiments/M-938/interruption_closure.json`.

M939 diagnostic seeds 9391001-9391100 were reserved and retired after the frozen control script failed at the first eligible position due to an action-ID serialization bug. No game completed, treatment did not start, and no position results were analyzed. See `AI_Vault/experiments/M-939/interruption_closure.json`.

M940 reserved fresh local diagnostic seeds 9401001-9401100 for the preregistered bagless outplay value comparison. No seeds have been invoked. See `AI_Vault/experiments/M-940_bagless_value_diagnostic_preregistration.md`.

Correction 2026-12-05: the M938 runner session remained alive after an earlier status check. It eventually logged 16 integrity-passed pairs and had started the control arm of seed 20298047 before manual termination. This protocol deviation is documented in `AI_Vault/experiments/M-938/interruption_closure.json`; all M938 seeds remain retired and no game outcomes were analyzed.
M940 seeds 9401001-9401100 were also retired after the started control arm overlapped in time with the surviving M938 runner on the same host. No arm result file was written, treatment did not start, and no outcomes were inspected. See `AI_Vault/experiments/M-940/interruption_closure.json`.

M941 reserved fresh local seeds 9411001-9411100 for the preregistered bagless outplay value diagnostic. Arms have not started. See `AI_Vault/experiments/M-941_bagless_value_diagnostic_preregistration.md`.

M941 seeds 9411001-9411100 were fully run in both arms (100 deterministic Greedy self-play games/arm), but the preregistered exact constant-value-delta gate failed: 0/153 outplay actions matched the assumed treatment-minus-control +2*rack-face delta, while all 27426 non-outplay actions were unchanged. The verifier stopped before any best-action or selection-rate comparison. All seeds are retired. See `AI_Vault/experiments/M-941/interruption_closure.json`.

M942 reserved fresh local diagnostic seeds 9421001-9421100 for the preregistered treatment-terminal-oracle check and paired action-selection diagnostic. Not invoked. See `AI_Vault/experiments/M-942_bagless_value_diagnostic_preregistration.md`.

M942 completed and analyzed the fresh 100-seed local bagless value diagnostic. Integrity passed on 38 reachable outplay states and 20688 legal actions: treatment matched exact terminal values on 310/310 outplay candidates and preserved all 20378 non-outplay values. Best action matched in 38/38 states; outplay-choice rate was 29/38 in each arm, paired seed-cluster delta 0 (95% t CI [0,0]). This is a fixed-world Greedy-self-play diagnostic only, with no strength or production-time claim. Seeds 9421001-9421100 are retired. See `AI_Vault/experiments/M-942/results.md`.

M943 reserved fresh diagnostic seeds 9431001-9431100. This is a single-binary, single-process comparison of the M936 terminal branch toggled off/on in the production legacy depth-2 path. Not invoked. See `AI_Vault/experiments/M-943_terminal_search_diagnostic_preregistration.md`.

M943 diagnostic seeds 9431001-9431100 were invoked and retired after the first legacy batch call failed due to one extra nesting level in the sampled-rack argument. The paired evaluation did not run to completion, no result file was written, and no outcomes were analyzed. See `AI_Vault/experiments/M-943/interruption_closure.json`.

M944 reserved fresh diagnostic seeds 9441001-9441100 for same-binary paired depth-two terminal toggle study; frozen and not invoked. See `AI_Vault/experiments/M-944_terminal_search_diagnostic_preregistration.md`.

M944 completed fresh seeds 9441001-9441100. The frozen same-binary legacy depth-2 terminal toggle passed integrity on 34 reachable outplay states and 25614 legal actions: treatment matched exact terminal values on 118/118 outplays and kept 25496/25496 non-outplay values unchanged. Outplay-choice rate was 14.7% control vs 70.6% treatment; 19/34 selected actions changed. Paired seed-cluster rate delta +55.9pp, 95% CI [+38.3,+73.5]pp. This is a fixed-world Greedy-self-play diagnostic, not match strength. Diagnostic wall ratio 1.0044 is not per-game runtime evidence. Seeds retired; no promotion. See `AI_Vault/experiments/M-944/results.md`.


M-945 seeds 20298051-20298070 are reserved fresh for a 20-pair integrity-first screen of the M936 bagless root terminal correction against pre-M936. NWL23/WESPA, Macondo v0.13.9 SIMMING, and matched 12-candidate x 8-trial serial depth-two budgets; no retries, interim outcome peeks, or promotion. See AI_Vault/experiments/M-945_bagless_playout_screen_preregistration.md.

M945 deviation closure (2026-12-05): the M945 block 20298051-20298070 was retired after four complete integrity pairs and a partial seed 20298055. Its four-hour cap was infeasible at observed paired wall time (mean 828.0 seconds; projected 276 minutes for 20). No spreads, winners, or action outcomes were opened or analyzed; see `AI_Vault/experiments/M-945/interruption_closure.json`. All M945 seeds are retired. M946 reserves fresh seeds 20298071-20298090 for the same matched comparison with an eight-hour total cap and four-hour per-arm cap, sized from the integrity-only runtime audit.


## M947 codegen specialization reservation (2026-12-05 UTC)

Reserve local diagnostic seeds **9471001–9471020** for fresh NWL23 Greedy-vs-Greedy positions captured at ply 12. Compare runtime-bool and const-generic production instantiations of the same bagless terminal behavior with matched single-thread depth-two search. This is a codegen timing test, not a strength test or promotion. See `AI_Vault/experiments/M-947_codegen_specialization_preregistration.md`.


M947 seeds 9471001-9471020 retired after a complete preregistered codegen timing panel. No cap hits or action mismatches; the const-generic specialization missed its runtime gate and was reverted. See `AI_Vault/experiments/M-947/results.md`.


## M948 shared public state diagnostic reservation (2026-12-05 UTC)

Reserve local seeds **9481001–9481020** for fresh NWL23/WESPA Greedy games, one public state after 12 plies each. Compare production support and selected move with static-equity and score ranks using the native legacy two-ply evaluator on 48 shared hidden-rack worlds split into 24 discovery and 24 holdout. Diagnostic only; no competitive-strength inference or promotion. See `AI_Vault/experiments/M-948_shared_public_reply_ranking_preregistration.md`.


M948 local seeds 9481001-9481020 are retired after completed shared-public-state analysis; no candidate or model change passed a promotion gate. See `AI_Vault/experiments/M-948/results.md`.


## M949 common-world stability diagnostic reservation (2026-12-05 UTC)

Reserve local diagnostic seeds **9491001–9491020** for 20 fresh NWL23/WESPA public states after 12 completed plies. Compare existing independent and `pair_trial_samples` depth-two modes on identical root support, 8 trials/root, and 24 search-seed replicates; evaluate roots on 64 independent shared hidden-rack worlds. This is a mechanism/variance diagnostic, not match strength or promotion. See `AI_Vault/experiments/M-949_common_world_stability_preregistration.md`.


## M949 common-world stability diagnostic reservation (2026-12-05 UTC)

Reserve local diagnostic seeds **9491001–9491020** for 20 fresh NWL23/WESPA public states after 12 completed plies. Compare the native independent-rack and existing `pair_trial_samples` depth-two modes on identical root support, 8 trials/root, and 24 matched search-seed replicates; evaluate roots on 64 independent shared hidden-rack worlds. This is a mechanism/variance diagnostic, not match strength or promotion. See `AI_Vault/experiments/M-949_common_world_stability_preregistration.md`.


M949 was retired before any registered panel positions were invoked: its out-of-panel pilot found that paired-world candidate values were accumulated without visit counts, causing selection to fall back rather than use paired trial means. The code correction passed its out-of-panel integrity pilot. M949's reserved seeds remain retired; see `AI_Vault/experiments/M-949/interruption_closure.json`.

## M950 common-world stability diagnostic reservation (2026-12-05 UTC)

Reserve fresh local diagnostic seeds **9501001-9501020** for the preregistered independent-vs-common-world ranking and heldout-value study after the selector-accounting correction. Panel collection and measurement have not started. See `AI_Vault/experiments/M-950_common_world_stability_preregistration.md`.


## M951 paired-world match screen reservation (2026-12-05 UTC)

Reserve fresh official seeds **20298091-20298110** for 20 integrity-first NWL23/WESPA paired one-game clusters comparing the current independent-world champion configuration with the same frozen binary using common-world depth-two sampling. Both arms use Macondo v0.13.9 SIMMING, 12 candidates x 8 serial trials, and matched 6,000 ms caps; paired mode is the only treatment change. This is an exploratory screen with no promotion. See `AI_Vault/experiments/M-951_common_world_match_screen_preregistration.md`.

## M952 diagonal-symmetry root-support screen reservation (2026-12-05 UTC)
Reserve official seeds **20298111-20298150** for 40 fresh NWL23/WESPA paired one-game clusters, comparing default independent-world root support with an opt-in exact transpose-orbit quotient. Same pinned Macondo v0.13.9 SIMMING, 12 roots x 8 depth-two trials, and one native worker per Mitsake arm. The treatment must pass all preregistered exact-symmetry/correctness preflight gates before any seed is invoked. No outcomes or promotion. See `AI_Vault/experiments/M-952_symmetric_root_support_preregistration.md`.

## M952 integrity stop and M953 fresh reservation (2026-12-05 UTC)
M952 seeds 20298111-20298150 are retired in full. Seed 20298111 was invoked but failed before either game started; zero panels, turns, spreads, or Macondo calls were produced. Cause: missing `play_search_vs_macondo` option forwarding, documented in `AI_Vault/experiments/M-952/integrity_stop_diagnosis.md`. No M952 outcome analysis was performed.
Reserve new official seeds **20298151-20298190** for M953, a fresh 40-pair screen of the same default-off exact transpose-orbit root-support option after plumbing repair. The M953 source freeze and zero-game preflight must pass before any seed invocation. See `AI_Vault/experiments/M-953_symmetric_root_support_preregistration.md`.

## M953 integrity stop and M954 fresh reservation (2026-12-05 UTC)
M953 seeds 20298151-20298190 are retired in full. Both games for seed 20298151 completed, but the pair failed the runner's erroneous whole-game 96-visit assertion; the shared opening itself matched exactly at 12 roots x 8 trials in both arms. No outcome analysis was performed. Diagnosis: `AI_Vault/experiments/M-953/integrity_stop_diagnosis.md`.
Reserve new official seeds **20298191-20298230** for M954, a fresh 40-pair screen with corrected integrity accounting and an explicit 96-visit check on the shared opening. No seed may be invoked before a fresh source freeze and clean preflight. No outcomes or promotion. See `AI_Vault/experiments/M-954_symmetric_root_support_preregistration.md`.

## M954 integrity stop and M955 fresh reservation (2026-12-05 UTC)
M954 seeds 20298191-20298230 are retired in full. Both games for seed 20298191 passed arm-level integrity, but equal-work integrity failed because control ranked 24 opening roots while treatment was capped at 12. No outcome analysis was performed. Diagnosis: `AI_Vault/experiments/M-954/integrity_stop_diagnosis.md`.
Reserve new official seeds **20298231-20298270** for M955. Treatment now preserves the default union ranker's actual root count and uses a four-times-wider ranked support to replace transpose duplicates. Require equal initial root counts and eight trials/root, as well as all other preflight safeguards. No outcomes or promotion. See `AI_Vault/experiments/M-955_symmetric_root_support_preregistration.md`.

M956 reserves 20298271–20298310 for the fresh symmetric opening support screen with a zero-placement integrity branch.

## M957 root-value uncertainty diagnostic reservation (2026-12-06)

The M957 actual consumed 20-game block is recorded in the lifecycle table (not a keep/revert performance cycle). The old proposed block was not invoked. The lifecycle table is the only place in this file that may name M957 numeric seed ranges; subsequent reservations must follow that table. Historical experiment JSON may still list an avoided unreserved prior proposal; that artifact is unchanged and is not a lifecycle reservation. Local-only NWL23/WESPA public-position root-value uncertainty / 8-trial move-selection stability diagnostic: one public state after 12 completed plies per seed; no hidden opponent rack; no replacement; not Macondo or promotion. Do not reuse M948 seeds 9481001–9481020. See `AI_Vault/experiments/M-957_root_value_uncertainty_preregistration.md`.

## Root AGENTS.md harness seed lifecycle

`benchmarks/benchmark.py` and `benchmarks/paired_engine_benchmark.py` require `--base-seed` and `--games` (no reusable default). The paired runner additionally requires `--games >= 40`. The exact block must appear in the table below **before** invocation, with reservation marker `RESERVED_NOT_INVOKED`. The paired pre-screen uses **the same fresh block for both isolated arms** as one experiment (identical game seeds and starter schedule); it does not consume the block twice. Before the first arm subprocess the runner atomically sets that row to `INVOKED_RETIRED` (blocked). Both arms plus the summary artifact must succeed before `CONSUMED`. Any exception or nonzero arm exit leaves `INVOKED_RETIRED`; status is never rolled back to `RESERVED_NOT_INVOKED`. `--validate-only` is read-only. `--overwrite` may replace JSON only after that fresh-block check; it never reuses a consumed, invoked-retired, or retired seed. A missing or malformed lifecycle table rejects execution.

Seed-overlap scan of recursive experiment `*.json`: skip a discovered file if and only if it has **exactly zero bytes** (no seed data; do not treat the capture as valid JSON). Parse every nonempty file with BOM-aware UTF-32, then UTF-16, then UTF-8 (else strict UTF-8). Then `json.loads`. The only extra parse exception is the eight audited M-409/M-410/M-411 files that are one complete JSON object followed by exactly two literal characters backslash+n (`\\n`, a PowerShell `Set-Content` trailer typo): after decoding, `JSONDecoder.raw_decode` may return that object if and only if it parses one complete JSON value and the remaining suffix is exactly those two characters (no other trailing characters or whitespace outside the parsed value). Scan all seed-bearing fields of that parsed value. Fail closed on every other nonempty unreadable, malformed, trailing, or invalid JSON file. Do **not** rewrite the eight historical JSON files or alter seed rows.

**M-409 / M-410 / M-411 PowerShell literal-`\\n` trailer (preserve in place):**

| File | Role |
| --- | --- |
| `ai-vault-scrabble/AI_Vault/experiments/M-409_analysis_manifest.json` | M-409 analysis manifest |
| `ai-vault-scrabble/AI_Vault/experiments/M-409_implementation_freeze.json` | M-409 freeze |
| `ai-vault-scrabble/AI_Vault/experiments/M-409_implementation_freeze_amended.json` | M-409 amended freeze |
| `ai-vault-scrabble/AI_Vault/experiments/M-409_implementation_freeze_postfix.json` | M-409 postfix freeze |
| `ai-vault-scrabble/AI_Vault/experiments/M-410_analysis_manifest.json` | M-410 analysis manifest |
| `ai-vault-scrabble/AI_Vault/experiments/M-410_implementation_freeze.json` | M-410 seed-bearing freeze **20267130–20267134** |
| `ai-vault-scrabble/AI_Vault/experiments/M-411_analysis_manifest.json` | M-411 analysis manifest |
| `ai-vault-scrabble/AI_Vault/experiments/M-411_implementation_freeze.json` | M-411 seed-bearing freeze **20266819–20266828** |

Those freeze seed ranges stay forbidden for new official use via the existing ledger/disposition text; this scanner exception only lets the overlap check read the objects. Do not edit the JSON bytes.

**M-861 v02 zero-byte failed stdout capture (preserve in place):** `ai-vault-scrabble/AI_Vault/experiments/children/M-861/tier1_v02_runner.json` is a tracked 0-byte stdout redirect from the v02 runner, which exited with `NameError: name 'state' is not defined` before any scenario/seed loop (`tier1_v02_runner_stderr.txt`; `tier1_v02_execution_meta.json` records `runner_exit` 1, `source_freeze` v02). Do not edit, rename, or overwrite that artifact. No seeds are recoverable from it. Canonical M-861 result is v03 (`tier1_v03_runner.json` / `M-861_results.json`); amendment `M-861_amendment02_pretrajectory_runner_nameerror.md` retired attempted labels `8611001-8611016` and reserved `8612001-8612016` for v03.

Do not reuse P0 (`20261601`-`20261640`), M952 (`20298111`-`20298150`), or any retired/consumed block (including M956 `20298271`-`20298310`).

| base_seed | games | last_seed | status | notes |
| --- | --- | --- | --- | --- |
| 20298311 | 4 | 20298314 | CONSUMED | first real AGENTS.md baseline 2026-12-06 vs frozen heuristic; artifacts `BENCH-root-harness-20298311.json` and `BENCH-champion_vs_heuristic_20298311_4games.json`; engine zip `BENCH-root-harness-20298311-engine-snapshot.zip` (identity unproven vs exact four-game arm) |
| 20298315 | 40 | 20298354 | CONSUMED | preregistered paired native pre-screen; `BENCH-last-board-context-20298315-preregistration.md`; baseline and candidate bundle hashes recorded there; no Macondo/promotion claim |
| 20298355 | 40 | 20298394 | CONSUMED | preregistered paired native pre-screen; `BENCH-scan-line-start-reach-20298355-preregistration.md`; baseline ZIP SHA-256 `3e07545deef49211d7cc0fe3ce4e2d2e068a820081fb857d812a237835915e44`; candidate ZIP SHA-256 `72473c4d1710403742490b84981f12fa316af8d487d2462c0c895514fff15f2a` (post-PDB-substitution); no Macondo/promotion claim |
| 20298395 | 40 | 20298434 | CONSUMED | preregistered paired native pre-screen compact-maxscore-dedup; `BENCH-compact-maxscore-dedup-2026-12-06-20298395-preregistration.md`; baseline ZIP `BENCH-scan-line-start-reach-baseline.zip`; candidate ZIP `BENCH-compact-maxscore-dedup-candidate.zip`; keep/revert court n=40; no Macondo/promotion claim |
| 20298435 | 40 | 20298474 | CONSUMED | preregistered supplemental descriptive-only root `benchmark.py` for compact-maxscore-dedup cycle; n=40; not keep/revert; not Macondo; not promotion; not a paired-gate substitute; no match invocation |
| 20298475 | 40 | 20298514 | CONSUMED | preregistered paired native pre-screen stack-score-spans; `BENCH-stack-score-spans-2026-12-06-20298475-preregistration.md`; baseline ZIP `BENCH-scan-line-start-reach-baseline.zip`; candidate ZIP `BENCH-stack-score-spans-candidate.zip`; keep/revert court n=40; no Macondo/promotion claim |
| 20298515 | 40 | 20298554 | CONSUMED | preregistered supplemental descriptive-only root `benchmark.py` for stack-score-spans cycle; n=40; not keep/revert; not Macondo; not promotion; not a paired-gate substitute; no match invocation |
| 20298555 | 40 | 20298594 | RETIRED | contiguous-trie-edges paired block reserved never invoked; pytest metadata gate (TASK still named this next unused seed after reservation); no match; no speed/strength inference |
| 20298595 | 40 | 20298634 | RETIRED | contiguous-trie-edges supplemental root block reserved never invoked; same metadata gate; not keep/revert; no match; no speed/strength inference |
| 20298635 | 40 | 20298674 | CONSUMED | preregistered paired native pre-screen fused-word-score; `BENCH-fused-word-score-preregistration.md`; baseline ZIP `BENCH-scan-line-start-reach-baseline.zip`; candidate ZIP `BENCH-fused-word-score-candidate.zip`; keep/revert court n=40; no Macondo/promotion claim |
| 20298675 | 40 | 20298714 | CONSUMED | preregistered supplemental descriptive-only root `benchmark.py` for fused-word-score cycle; n=40; not keep/revert; not Macondo; not promotion; not a paired-gate substitute; no match invocation |
| 20298715 | 40 | 20298754 | RETIRED | rejected by seed overlap with M-957 JSON avoided range; never invoked |
| 20298755 | 40 | 20298794 | RETIRED | rejected by seed overlap with M-957 JSON avoided range; never invoked |
| 20298795 | 20 | 20298814 | CONSUMED | M-957 root-value uncertainty diagnostic completed; 20 NWL23/WESPA public states at ply 12; not keep/revert; not Macondo; not promotion |
| 20298815 | 40 | 20298854 | CONSUMED | paired native pre-screen opening 2LS vowel penalty; `2026-12-06-opening-2ls-vowel-preregistration.md`; artifact `BENCH-paired-prescreen-20298815.json`; FAIL / REVERTED; not Macondo/promotion |
| 20298855 | 40 | 20298894 | CONSUMED | supplemental descriptive-only root `benchmark.py` for opening-2LS cycle; artifact `BENCH-root-harness-20298855.json`; not keep/revert; not Macondo |
| 20298895 | 40 | 20298934 | CONSUMED | paired native pre-screen search-root-exchanges; `2026-12-06-search-root-exchanges-preregistration.md`; artifacts `BENCH-paired-prescreen-20298895.json`, `BENCH-paired-prescreen-20298895_40games_baseline.json`, `BENCH-paired-prescreen-20298895_40games_candidate.json`; v3 native-only bundles; FAIL / REVERTED; not Macondo/promotion |
| 20298935 | 40 | 20298974 | INVOKED_RETIRED | supplemental descriptive-only root `benchmark.py` for search-root-exchanges; not keep/revert; not Macondo |
| 20298975 | 40 | 20299014 | CONSUMED | replacement supplemental descriptive-only root `benchmark.py` for search-root-exchanges after prior descriptive block INVOKED_RETIRED; n=40; `--search-rollout-depth 2`; artifacts `BENCH-root-harness-20298975.json`, `BENCH-champion_vs_heuristic_20298975_40games.json`; not keep/revert; not Macondo |
| 20299015 | 40 | 20299054 | CONSUMED | preregistered paired native pre-screen lane-anchor-mask; `2026-12-07-lane-anchor-mask-preregistration.md`; artifact `BENCH-paired-prescreen-20299015.json`; KEEP: legal-plays/s geo 1.12926 CI [1.04714, 1.21781], wall geo 0.98255 CI [0.97402, 0.99116], outcomes/spreads identical 40/40; internal frozen-heuristic screen; not Macondo/promotion |
| 20299055 | 40 | 20299094 | CONSUMED | supplemental descriptive-only root `benchmarks/benchmark.py` for lane-anchor-mask; artifact `BENCH-root-harness-20299055.json`; Moves/Sec 324784.41, score_rate 0.425 (17-23-0) vs frozen heuristic; not keep/revert; not Macondo/promotion |

Register the next **keep/revert** cycle as a new row with the exact `base_seed`/`games>=40` and status `RESERVED_NOT_INVOKED` before running:

`python3 benchmarks/paired_engine_benchmark.py --baseline-bundle <zip> --candidate-bundle <zip> --base-seed <seed> --games <n>`

The 4-game `20298311`-`20298314` heuristic root result is preliminary only and must never be reused. The freeze zip `BENCH-root-harness-20298311-engine-snapshot.zip` is a current tested correctness-gate snapshot; baseline match identity is unproven. Do not hand-edit a row back to `RESERVED_NOT_INVOKED` after an invocation attempt. Lexicon remains local NWL23 (`mitsake/lexicons/nwl23.txt`); opponent is frozen heuristic, not Macondo. This paired runner is an internal pre-screen, not a Macondo panel.

## M1118 official local panel disposition

**M1118 disposition (2026-12-18):** Consume official local NWL23 seeds **20301859–20301870** after 12 seat-swapped clusters / 24 games completed and the independent trace, selector, clock, score, and WDL audit passed. Descriptive treatment W/D/L 14/0/10; match points 0.5833; mean spread -0.75. The original runner audit exit 1 and stderr are preserved with the independent reconciliation; no champion promotion. Full evidence: `../scrabble-proof-clock/ai-vault-scrabble/AI_Vault/experiments/M1118_afterstate_paired_results.md`. M1038 remains held.

## M1118 external Quackle panel reservation

**M1118 external reservation (2026-12-18):** Reserve fresh official local NWL23 seeds **20301871–20301890** for 20 paired clusters / 80 games: the frozen M1118 afterstate treatment and champion each play pinned Quackle Toronto in both seats, using the M1094 adapter and equal 60,000 ms actor clocks. Status `RESERVED_NOT_INVOKED`; invoke once after source freeze and preflight. Prereg `../scrabble-proof-clock/ai-vault-scrabble/AI_Vault/experiments/M1118_quackle_external_preregistration.md`; freeze `../scrabble-proof-clock/ai-vault-scrabble/AI_Vault/experiments/M1118_quackle_source_freeze.json`. Exploratory/no promotion; M1038 held.


## M1118 Quackle panel invocation

Seed clusters `20301871`-`20301890` were marked `INVOKED_RETIRED` immediately before launching the frozen 80-game external screen on 2026-12-18. The block must remain retired if any game or audit fails.


## M1118 Quackle panel disposition

The 20301871-20301890 block completed 80/80 games and passed independent audit: 80 legal public-view replays, 20 paired clusters, zero game errors, all clocks within 60 seconds. Afterstate W/D/L 17/0/23; champion W/D/L 23/0/17; paired match-point delta -0.150 (cluster-bootstrap 95% CI -0.275 to -0.025); paired mean spread delta -28.225 (95% CI -60.750 to 0.325). Exploratory only; no champion promotion. Detailed evidence: `../scrabble-proof-clock/ai-vault-scrabble/AI_Vault/experiments/M1118_quackle_external_results.md`. The initial audit schema mismatch and correction are documented there and in the retained failure record.
