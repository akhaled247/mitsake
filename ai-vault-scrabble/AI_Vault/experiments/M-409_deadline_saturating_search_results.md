# M-409 results: deadline-saturating root search

## Claim and disposition

M-409 asked whether raising only the requested depth-two trial ceiling from 48 to 4,096 could use otherwise idle decision time under the existing 6,000ms decision deadline and 6,000ms search cap. The registered mechanism gate required at least 20% more median full depth-two calls in three of five states, treatment cap hits in at least 80% of decisions, and p90 deadline overrun at most 250ms.

**Result: mechanism gate failed.** Treatment hit its native cap in 25/25 decisions and p90 overrun was 0ms (maximum 115.6ms). It gained at least 20% median full calls in only one of five states. M-409 does not proceed to a strength screen. No strength or move-quality inference is made.

| State (seed / turn) | Candidate roots | Control median full calls | 4,096 ceiling median full calls | Median paired relative change |
|---|---:|---:|---:|---:|
| 20267130 / 2 | 18 | 864 | 1,470 | +70.1% |
| 20267131 / 3 | 16 | 566 | 581 | +1.6% |
| 20267132 / 2 | 18 | 479 | 484 | 0.0% |
| 20267133 / 3 | 18 | 550 | 561 | +0.2% |
| 20267134 / 2 | 21 | 678 | 665 | +0.4% |

The pooled median was 582 calls at ceiling 48 and 591 at ceiling 4,096. Control hit the cap in 20/25 decisions; treatment hit it in 25/25. Decision-time medians were 5,781.6ms and 5,778.8ms, respectively. One treatment decision overran the 6,000ms decision deadline by 115.6ms; the preregistered p90 overrun gate still passed.

The relative-change column is the median of the five per-repetition paired ratios for each state, so it need not equal the ratio calculated from the two median call counts.

## Implementation finding

The first high-ceiling warm-up exposed a pre-existing deadline defect: the legacy uniform trial loop did not check the clock between candidate trials. A focused treatment call exceeded 20 seconds before it was stopped. Source inspection confirmed that this branch omitted the cap checks used by neighboring allocator branches. M-409 added a check before each candidate evaluation and exits the uniform trial loop when the existing cap is reached. The release native extension was rebuilt. A post-fix focused call returned in 5,782ms, hit the 5,750ms native cap, and completed 1,435 full calls plus one depth-one fallback.

Two runner failures and the pre-fix stalled call are retained in the preregistration/freeze and progress artifacts. They yielded no measured pairs and did not consume M-409 evaluation states. The corrected run completed all 25 preregistered pairs with deterministic root-candidate hashes and legal returned moves.

## Interpretation

The fixed 48-trial ceiling constrained search materially in only one of these five early-game states. In the other four states, the 48-ceiling arm already reached the native cap, leaving little additional work for a larger ceiling to unlock. This falsifies the broad claim that a higher ceiling alone provides meaningfully more search across representative states. It does not test whether a different within-cap allocation policy improves move quality.

The Rust deadline guard is a correctness fix for the existing time-cap contract. It does not change the default trial ceiling or authorize a champion/default promotion. M-407 remains a compute-gate no-go; champion, other production settings, and EX-182 remain unchanged.

## Reproduction

From `mitsake/` with the project virtual environment:

```powershell
.\.venv\Scripts\python.exe -m maturin develop --release
.\.venv\Scripts\python.exe scripts\m409_deadline_saturating_search_diagnostic.py `
  --trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-407_control_20267130.jsonl `
  --audit ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20267130_M407_control.json `
  --output ..\ai-vault-scrabble\AI_Vault\experiments\M-409_deadline_saturating_search_results_v4.json
```

Primary numeric artifact: `M-409_deadline_saturating_search_results_v4.json`; append-only progress: matching `.progress.jsonl`; source/config/input hashes: `M-409_implementation_freeze_postfix.json`.

## Next experiment

Do not retune the 4,096 ceiling on these states. Explore a within-cap root-allocation mechanism that spends the existing compute preferentially on unresolved candidate comparisons, and first use a deterministic mechanism test to measure candidate coverage and decision-budget compliance. Any strength claim requires a separately preregistered fresh-seed screen against the frozen M-402/M-407 court.
