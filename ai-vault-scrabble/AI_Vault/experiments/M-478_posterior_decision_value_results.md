# M478 results: posterior decision value diagnostic

**Disposition: the preregistered decision-value hypothesis was falsified on this development cohort.** The posterior changed 5 of 25 selected actions, but its median regret delta under the shared posterior reference was zero in every state. The equal-weighted mean of per-state median treatment-minus-control regret was 0.000 points, and zero of five states had a lower treatment median. No strength or promotion inference follows.

## Design and integrity

The five earliest eligible public transitions came from M476's audited control games, one per game. The M310 audit reported full candidate-pool coverage (20/20); the preregistered M478 selection reconstructed five transitions at turns 2 or 3 using only public state and the acting player's own rack. No hidden opponent rack was supplied to SearchAgent.

Control used uniform rack sampling. Treatment used the 64-proposal tau-3 native deadline-aware observed-play posterior and uniform fallback. Each pair used the same SearchAgent seed, 48 trials, 6,000ms whole-decision clock, and 250ms reserve; arms alternated order. All 25 treatment posteriors completed, with no fallback. Every selected action was in the same frozen root candidate pool; all 25 pairs and all 10 reference vectors were valid. Each reference distribution used 256 fixed racks shared across both arms: one from the independent full-64 posterior approximation, one from the uniform public-consistent distribution.

The independent evaluator measures **one-reply** max-score legacy utility, not the engine's full depth-2 return. On the registered action-value proxy, per-state mean regret deltas (treatment minus control) were 0.000, 0.000, -0.020, 0.000, and +1.749 points. Per-state median deltas were all exactly 0.000, so the primary hypothesis fails. Under the uniform reference, the posterior did not produce lower median regret in any state either.

| State | Candidate count | Changed actions | Treatment lower posterior regret | Mean posterior regret delta |
|---:|---:|---:|---:|---:|
| 0 | 18 | 0/5 | 0/5 | 0.000 |
| 1 | 18 | 0/5 | 0/5 | 0.000 |
| 2 | 18 | 2/5 | 2/5 | -0.020 |
| 3 | 17 | 0/5 | 0/5 | 0.000 |
| 4 | 24 | 3/5 | 1/5 | +1.749 |

Across the 25 measured decisions, mean wall time was 5,749ms control and 5,658ms treatment. One control decision reached 6,106.5ms; no treatment decision exceeded 6,000ms. Treatment completed a mean 597.7 full depth-2 trials versus 632.1 control, with mean posterior time 186ms. These small reused-state timing differences do not establish a compute advantage.

## Interpretation

The posterior is correctly wired into native depth-2 rack sampling, and the diagnostic confirms that it can change selected actions. The one-reply proxy provides no consistent evidence that those changes improve action value: the only state with more than one changed action had mixed outcomes, including two worse posterior-reference regret deltas. M478 therefore rejects the simple claim that this posterior's changed moves are already justified by one-reply opponent-score value on these early-game states.

This experiment does not test full depth-2 candidate values, generalize beyond the five M476 games, or establish whether another opponent model is useful. Its one-reply proxy may miss downstream consequences. The next experiment should reduce root-comparison noise under the actual depth-2 objective before adding more posterior complexity.

## Execution history

- Attempt 1 exceeded the 900-second cap with no progress journal and was stopped; no results were available.
- Attempt 2 journaled states 0–3 and one state-4 reference, then reached the same cap. Its partial regret values were not analyzed or merged into the result.
- Before attempt 3, a batched Rust max-score scorer was added. It preserves the scalar formula and passed focused scalar/batch parity tests. Attempt 3 reran the complete frozen cohort and finished in 516.5 seconds. The retry changed evaluator dispatch only; seed derivation, hypothesis, sample counts, and regret statistic stayed fixed.

The two interrupted attempts are archived in [attempt 1 record](M-478_attempt1_incomplete.md), [attempt 1 freeze](M-478_attempt1_implementation_freeze.json), and [attempt 2 progress](M-478_decision_value_diagnostic_retry1.json.progress.jsonl). The scalar-to-batch change is specified in the [execution addendum](M-478_batch_evaluator_addendum.md).

## Reproduction and artifacts

From repository root:

```powershell
$env:SCRABBLE_ENGINE = "rust"
.\mitsake\.venv\Scripts\python.exe -m pytest --override-ini addopts= .\mitsake\tests\test_m478_batched_rack_evaluation.py .\mitsake\tests\test_ex279_softmax_posterior.py .\mitsake\tests\test_observed_play_posterior.py -q
.\mitsake\.venv\Scripts\python.exe .\mitsake\scripts\m478_posterior_decision_value_diagnostic.py --output .\ai-vault-scrabble\AI_Vault\experiments\M-478_decision_value_diagnostic_retry2.json
```

Focused tests: **22 passed**. The release native build succeeded. All frozen hashes matched at verification. Result JSON SHA-256: `24d5d1b4c296e8ec74a1daa26522b08033e84b32b3909368644847ec74f6ba78`.

Artifacts: [preregistration](M-478_posterior_decision_value_diagnostic_preregistration.md), [retry 2 freeze](M-478_retry2_implementation_freeze.json), [batched-evaluator addendum](M-478_batch_evaluator_addendum.md), and [complete raw JSON](M-478_decision_value_diagnostic_retry2.json).
