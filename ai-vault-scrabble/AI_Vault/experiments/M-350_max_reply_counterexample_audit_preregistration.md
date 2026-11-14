# M-350 preregistration: max-reply model counterexample audit

## Question

M-208's small 22-reply replay sample found 0% exact agreement between the champion's max-score reply and observed Macondo replies; max-static-equity agreement was 4.55%. That evidence is old and undersized. M-314 later evaluated 218 actual Macondo replies from the M-310 cohort under a normalized all-legal-action likelihood, but did not directly measure max-score/max-equity reply regret. M-350 will quantify that counterexample on the archived M-310 games without fitting parameters or making a strength claim.

## Data and contamination

- Source: `traces/M-310_live_collection_20266169.jsonl`, 20 Macondo-simming games, seeds `20266169-20266188`.
- Eligible row: Macondo play with an immediately preceding Mitsake search move and following Mitsake search record, matching M-314 selection. Only already archived rows; no new games or seeds.
- This cohort was previously used for M-310 candidate auditing and M-314 leave-one-game-out reply-likelihood fitting. M-350 is strictly descriptive counterexample analysis on a reused cohort. It cannot validate or tune any new model and cannot support an independent generalization claim.
- For each eligible reply, derive the public unseen pool from the pre-reply board and next Mitsake acting rack. Draw 16 public-consistent hidden-rack worlds without replacement from the same deterministic seed stream as M-314 (the first 16 of its 64 worlds), conditioned on the observed played tile multiset. Hidden Macondo racks are never read or inferred.

## Measurements

For every reply/world, evaluate the actual Macondo action, current max-score legal reply, and current max-static-equity legal reply using native NWL23 generation. Verify the actual move's notation score and legality under the conditioned rack. Record:

- score regret: max legal score minus actual Macondo score;
- static-equity regret: max legal static equity minus actual move static equity;
- exact action agreement and score-optimal agreement probabilities under the public conditional worlds;
- max-score versus max-equity action agreement.

Report reply averages and equal-weight game means with game-cluster bootstrap 95% intervals. Also split descriptively by bag phase and Mitsake score margin, with no threshold selection after results. No temperature/weight fit, no reply ranking model training, and no selection of favorable rows.

## Integrity and disposition criteria

Require 218 expected replies across 20 games, no exclusions beyond the M-314-defined non-play/no-following-rack exclusions, 16 worlds per reply, exact actual notation score parity, and successful legal generation of the observed move under every conditioned rack. If an integrity check fails, preserve row errors and do not summarize the affected rows as complete.

This is an observational mechanism audit only. Even strong max-score regret does not show that an alternative reply model improves Mitsake strength. Any treatment requires a separate primary-source survey, fresh seed registration, preregistration, correctness/release gates, and matched-compute Macondo exploration panel. Champion, defaults, EX-182, and all seeds remain unchanged.

## Reproduction

From `mitsake/`:

```powershell
python scripts/m350_max_reply_counterexample_audit.py --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-310_live_collection_20266169.jsonl --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-350_max_reply_counterexample_audit.json
```
# Final disposition (2026-11-07)

Completed 218/218 eligible replies over the frozen reused 20-game M-310 cohort, using 16 public-conditional rack worlds per reply. The observed score regret was 10.09 points/reply (game-cluster 95% CI [8.57, 11.61]); static-equity regret was 8.91 (CI [7.69, 10.18]). Exact agreement with sampled-world max-score and max-static-equity actions was 30.46% and 35.78%. Full interpretation and caveats are in [`M-350 results`](M-350_max_reply_counterexample_audit_results.md). This is a descriptive reused-cohort audit, not actual-hidden-rack likelihood or strength evidence; no model fit or default change. Next, seek disjoint archived Macondo reply data for an offline model consistency/calibration screen before any strength intervention.
