---
title: M-311 live collection and model-based candidate audit results
agent_load: optional
---

# M-311: M-310 collection disposition

**Date:** 2026-11-06  
**Purpose:** observational recurrence and model-based candidate audit only. This is not a strength comparison or promotion result. Rung 13 remains blocked on the frozen EX-182 court.

## Preregistered live cohort

The scheduled 20 games on seeds `20266169-20266188` completed with 20 valid games, 490 trace rows, and no exclusions. The reproduced integrity check passed all 242 Mitsake search turns, including the public unseen-multiset count and privacy checks. The reproduction artifact is `M-310_live_data_audit_20266169_recheck.json`; the original is `M-310_live_data_audit_20266169.json`.

| Live outcome, game-level | Count | Rate | Wilson 95% CI |
|---|---:|---:|---:|
| At least one reply erased a positive lead | 19/20 | 0.95 | [0.7639, 0.9911] |
| At least one actual reply scored 70+ | 18/20 | 0.90 | [0.6990, 0.9721] |
| At least one adjacent reply pair totaled 100+ | 17/20 | 0.85 | [0.6396, 0.9476] |

Mean final Mitsake-relative spread was -10.35 (game-level 95% t CI [-53.74, +33.04]); score rate was 0.50, with 10 losses. These outcomes describe this fresh cohort only and are not pooled with EX-264.

## Frozen candidate audit

The offline evaluator finished in about 3 minutes, below its two-hour cap. It selected four preregistered bag-bin positions per game (80 total), evaluated 12 candidates on eight common public-consistent worlds per position, and marked incomplete positions rather than ranking partial sets.

| Bag before move | Positions | Complete | Actual move in candidate pool | Complete actual rankings | Mean actual rank | Mean model regret |
|---|---:|---:|---:|---:|---:|---:|
| 61+ | 20 | 19 | 20 | 19 | 4.00/12 | 5.22 |
| 31-60 | 20 | 20 | 20 | 20 | 3.15/12 | 5.59 |
| 15-30 | 20 | 20 | 20 | 20 | 3.80/12 | 6.60 |
| 0-14 | 20 | 18 | 19 | 17 | 3.82/12 | 10.50 |

Across games, the mean actual move rank was 3.80/12 (game-cluster bootstrap 95% CI [3.18, 4.44]); mean model regret was 6.90 points (game-cluster bootstrap 95% CI [5.13, 8.93]). The actual move appeared in the candidate set at 79/80 positions; 76 positions had both complete evaluations and an actual move in the pool. Three positions hit the 6,000ms cap: seed `20266169` turns 0 and 22, and seed `20266173` turn 18. No partial ranking was included.

These rank and regret values are counterfactual estimates under the fixed offline evaluator. It used eight worlds and `legal_state` transitions, while the live court used the registered legacy transition and 48 requested trials. The low-bag regret is a diagnostic signal, not evidence that changing the engine to the offline evaluator would improve match strength. EX-225 previously tested `legal_state` in the live court and produced an ambiguous confirm at -39.2 mean spread; do not repeat that intervention unchanged.

## Integrity and provenance

The live audit was rerun from the registered panel JSON and trace JSONL using the current `m310_live_data_audit.py`. It reproduced the original integrity pass and all primary summary statistics. The current helper hash (`719C2135D712CCCE5A6983EA4010F6DC2C3A812DD6DCCFB309C1FC9204B5A124`) differs from the preregistered hash (`DA66EB22C58FE0162C62ACD376E6C88E05B489C79D0C2ACB42C425BC4C25BC32`); this is a source provenance deviation, mitigated for the reported integrity outputs by exact reproduction against the same inputs. The collection source fingerprints and `m310_candidate_audit.py` fingerprint match their preregistered values. No engine or production default was changed.

Artifacts:

- Live panel: `bench-external/M-310_live_collection_20266169_20games.json`
- Live turns: `traces/M-310_live_collection_20266169.jsonl`
- Reproduced integrity audit: `M-310_live_data_audit_20266169_recheck.json`
- Candidate audit: `M-310_candidate_audit_20266169.json`
- Frozen design: `M-310_live_loss_collection_preregistration.md`

Reproduction commands, from `mitsake/`:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m310_live_data_audit.py --panel-json ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-310_live_collection_20266169_20games.json --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-310_live_collection_20266169.jsonl --experiment-id M-310 --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20266169_recheck.json
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m310_candidate_audit.py --input-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-310_live_collection_20266169.jsonl --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-310_candidate_audit_20266169.json --position-cap-ms 6000
```

## Research disposition and next direction

M-311 is complete. The live reply pattern recurred, but M-309/M-310 do not identify which preceding Mitsake move caused the replies. The counterfactual audit shows model disagreement with live choices, strongest in the low-bag stratum, but the evaluator mismatch and small world count prevent a causal interpretation. The current evidence therefore rejects immediate implementation or promotion based on candidate rank alone.

The next research step should examine whether public-play rack beliefs become more useful specifically in low-bag states, where the audit's model regret was largest, while avoiding another generic root allocator. This must be treated as a new exploration hypothesis with fresh registered seeds, explicit compute matching, and a focused screen. Existing evidence constrains it: EX-222's whole-game posterior was ambiguous (+5.2, CI [-28.5, +38.9]) and expensive; EX-278's posterior-weighted ISMCTS was superseded before implementation or panel and has no strength evidence. Any new package must change the phase-conditioned decision mechanism, not repeat EX-222 or EX-278.

External mechanism notes:

- Richards & Amir, [Opponent Modeling in Scrabble (IJCAI 2007)](https://www.ijcai.org/Proceedings/07/Papers/239.pdf): reconstruct feasible opponent racks from public played tiles and weight them by the likelihood of the observed play under a decision model. Their original approximation assumes a shared static evaluator; it does not validate a modern Macondo-simming model. Transferable experiment: measure posterior concentration and decision changes by bag phase before allocating search to those beliefs. No code or tables were copied.
- Pearce, Poloczek & Branke, [Bayesian Optimization Allowing for Common Random Numbers (2019)](https://arxiv.org/abs/1910.09259): treat a random seed/scenario as part of a stochastic objective and jointly model alternatives under shared scenarios; their KG-CRN method chooses both the alternative and whether to reuse or draw a scenario. This is not a ready-made Scrabble policy and overlaps prior root-allocation experiments; use it only if a new experiment establishes that within-position uncertainty, rather than evaluator mismatch, is the limiting factor.
- Frazier, Powell & Dayanik, [The Knowledge-Gradient Policy for Correlated Normal Beliefs (2009)](https://doi.org/10.1287/ijoc.1080.0314): sequential sampling can exploit correlated beliefs across alternatives. The offline M-310 values are too few and the payoff model too mismatched to justify such an allocator now.

