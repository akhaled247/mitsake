# M-350: Max-reply counterexample audit — results

## Disposition

Completed as a descriptive audit on a previously used cohort. The data support a gap between Macondo's observed reply and the current max-score / max-static-equity approximations under sampled public-rack worlds. This is not a fit, an estimate conditional on Macondo's actual hidden rack, independent confirmation, or strength evidence. Do not change the reply model or engine defaults from this result alone.

## Frozen procedure and integrity

Used the 20-game `M-310_live_collection_20266169.jsonl` cohort (seeds 20266169–20266188), already used by M-310 and M-314. Evaluated the 218 eligible replies using 16 deterministic public-conditional rack worlds per reply, with no hidden rack access and no model fitting. The full 218/218 scheduled set completed; 20 ineligible turns were excluded under preregistered reasons. No errors. Runtime was 133.18 seconds. This is intentionally a reused-data descriptive audit, not held-out evidence.

## Results

- Mean score regret (best legal score under sampled worlds minus Macondo's actual reply score): 10.09 points per reply; game-cluster bootstrap 95% CI [8.57, 11.61].
- Mean static-equity regret: 8.91; game-cluster bootstrap 95% CI [7.69, 10.18].
- Actual reply was max-score-optimal in 36.49% of sampled-world comparisons and max-static-equity-optimal in 37.91%.
- Exact action agreement with sampled-world max-score was 30.46% (95% CI [26.47%, 34.44%]); with max-static-equity it was 35.78% (95% CI [30.67%, 40.60%]).
- Max-score and max-static-equity actions agreed with each other in 56.05% (95% CI [52.53%, 59.49%]).

All values and stratifications are retained in `M-350_max_reply_counterexample_audit.json`. Run from `mitsake/`:

```powershell
python scripts/m350_max_reply_counterexample_audit.py --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-310_live_collection_20266169.jsonl --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-350_max_reply_counterexample_audit.json
```

## Interpretation and next question

This confirms the descriptive mismatch on this sample, not its cause. Since opponent-policy likelihood, softmax temperature fitting, restricted top-K policies, posterior rack modeling, and risk-sensitive variants have already produced mixed fit, high cost, or crushed panels, do not repeat those unchanged. The next useful distinction is whether a more expressive action-choice model predicts choices on genuinely disjoint archived games after conditioning only on public features and uncertainty over racks. An offline evaluation can test this first; any useful model then needs a preregistered matched-budget strength panel. The hidden-rack caveat remains material: a public-rack-world average is not a probability of Macondo's action on its true rack.

## External research note

Ganzfried (2025, arXiv:2508.17671, v9 dated 2026-10-25) identifies a consistency failure in existing imperfect-information opponent models and proposes convex sequence-form minimization with convergence under sufficiently informative observations. The transferable idea is to test calibration/consistency as a property separate from immediate action fit. Its sequence-form assumptions and full-game representation do not directly map to Scrabble's huge action and hidden-rack spaces; no source code was copied. Ganzfried & Sun (2016, arXiv:1603.03491, v6) give an exact Bayesian best-response method for a natural class with a Dirichlet opponent prior, while noting approximation challenges for general imperfect-information games. These sources motivate a disjoint-cohort calibration/mechanism screen, not direct implementation. See [2025 paper](https://arxiv.org/abs/2508.17671) and [2016 paper](https://arxiv.org/abs/1603.03491).
