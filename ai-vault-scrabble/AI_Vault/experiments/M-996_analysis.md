# M-996 paired search-budget screen — post-run descriptive analysis

**Status:** **EXPLORATORY DESCRIPTIVE** (not confirmatory strength, not champion promotion).  
**Court:** preregistered paired baseline (4 trials × 6 candidates) vs candidate (64 trials × 6 candidates), shared 2,500 ms decision ceiling, 20 seed clusters × 2 seat-swapped games = **40 games/arm**. Seeds **20301075–20301094**.  
**Integrity:** per owner, baseline and candidate integrity audits **passed** before this analysis; outcomes were not inspected until both arms completed.

**Tool:** `mitsake/scripts/m996_paired_strength_analysis.py` (--base-seed 20301075 --games 40).  
**Confirmatory verdict in JSON:** `null` (by design).

## Artifact provenance (SHA-256, bytes)

| Artifact | SHA-256 | Bytes |
| --- | --- | --- |
| `M-996_search_budget_paired_screen_preregistration.md` | `0e221c02afd385c5143d3247df345e498f38a20cc2da5cae6ccf49101c407db2` | 6817 |
| `M-996_baseline_results.json` | `a6c1bda767039d87282e506cea5e767f5cbf27cfefca1943b908d5d84aae7b3b` | 208724 |
| `M-996_candidate_results.json` | `c310d4360fab85a6fa30a6b54c9461ac1e86d98291b9d2952dfe45ef3b555793` | 210295 |
| `M-996_analysis.json` | `9369ebe9d5b29a1574256d6a57fcc288c8d2dd773b7ece68e580ffac3230d67b` | 18720 |
| `M-996_turn_diagnostic.json` | `ce9a58833441bf8fda78a1d24e73e7e0ff150cfd36c565e58300af9a6b06f8d0` | 444181 |

## Primary paired spread (20 seed clusters; n=20 paired cluster means)

Candidate minus baseline on cluster-mean `spread_search` (Mitsake/search seat minus opponent).

| Estimand | Value |
| --- | --- |
| Paired cluster count **n** | **20** |
| Mean Δ (candidate − baseline) | **−4.35** |
| SD | 61.52451372805545 |
| SE | 13.757299497855099 |
| df | 19 |
| Two-sided 95% Student-t CI | **[−33.14435877271007, 24.444358772710068]** |

Point estimate favors baseline slightly (more negative spread under candidate); interval is wide and includes zero.

## Final-score W-D-L (integer scores; not from spread sign)

| Arm | W | D | L | Games |
| --- | ---: | ---: | ---: | ---: |
| Baseline | 0 | 0 | 40 | 40 |
| Candidate | 0 | 0 | 40 | 40 |

Per-game mean `spread_search`: baseline **−375.375**; candidate **−379.725**.

## Paired match points (exploratory label in JSON)

Cluster-mean match points (1/0.5/0 from final scores); **n=20** paired clusters.

| Estimand | Value |
| --- | --- |
| Mean Δ (candidate − baseline) | **0.0** |
| SD | 0.0 |
| SE | 0.0 |
| Two-sided 95% Student-t CI | **[0.0, 0.0]** |
| Exploratory flag | **true** (`n_seed_clusters=20 <= 29`) |

All games lost by Mitsake in both arms, so match-point deltas are identically zero.

## Mitsake whole-game decision wall time

Sums of per-game `full_decision_wall_ms_total` over **40** games (paired panels):

| Arm | Total ms (40 games) | Mean ms/game | Median ms/game (JSON arm block) |
| --- | ---: | ---: | ---: |
| Baseline | **7166.32** | 179.16 | 159.69 |
| Candidate | **70161.78** | 1754.04 | 1489.87 |

Paired **cluster** geometric mean ratio (candidate/baseline), as in `M-996_analysis.json`:

| Estimand | Value |
| --- | --- |
| Geometric mean ratio | **9.750761355814037** |
| One-sided 95% upper bound on mean log-ratio (cluster paired, n=20) | **10.995622075614135** |

Candidate used roughly **~9.8×** more Mitsake decision-wall time on the paired cluster schedule (wide one-sided upper ~11.0).

## Prospective advance-to-confirmation screen (preregistration §49; not re-run here)

Evaluated descriptively against preregistered thresholds (no post-hoc criterion changes):

| Criterion | Required | Observed | Met |
| --- | --- | --- | ---: |
| Mean paired spread improvement | ≥ +8 pts/game | −4.35 | No |
| Two-sided 95% CI lower bound | > 0 | −33.14 | No |
| Mean paired match points | improve | 0.0 (no change) | No |

**Do not** advance to confirmation on this screen alone. **Do not** change champion defaults from this result.

## Turn telemetry diagnostic (separate artifact)

`mitsake/scripts/m996_turn_diagnostic.py` run per arm (top **k=25** negative two-ply spread intervals each); merged into `M-996_turn_diagnostic.json`. **Descriptive, noncausal, selection-biased** — not regret, not causal move-quality evidence. Review ranked intervals in the JSON for hypothesis generation only.

## Limitation (from analyzer)

This report is a local post-run descriptive summary for one preregistered paired baseline/candidate comparison on a shared seat-swapped seed block. Per-game win/draw/loss counts use explicit integer final scores only; spread_search alone cannot determine W/D/L. Cluster-level intervals use Student-t over **20** seed clusters. This tool does not gate champion defaults, adoption, or confirmatory strength claims.

**Spread note:** No win-rate or confirmatory strength claim may be inferred from spread_search alone.