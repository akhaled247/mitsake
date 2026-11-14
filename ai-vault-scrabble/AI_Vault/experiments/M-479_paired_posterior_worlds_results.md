# M479 results: paired posterior rack worlds

## Outcome

**Preregistered hypothesis falsified; fixed-budget comparison invalidated by paired-arm deadline overruns.** On five reused M476 public states and 25 paired decisions, common worlds changed 6 moves. Only one state's median posterior-reference regret improved; four medians were exactly zero. The equal-weighted mean state-median delta was -1.590 points, entirely driven by state 4, where all five paired decisions changed actions and improved against the one-reply reference. This does not meet the preregistered three-state criterion and cannot support a strength claim.

The paired arm averaged 6,746.6ms versus 5,521.4ms for independent posterior draws. It exceeded the 6,000ms deadline in 18/25 pairs (maximum 5,386.2ms); the control exceeded it once, by 13.7ms. Paired decisions incurred 7,725 depth-1 fallback trials in aggregate versus 17 for control. Paired full depth-2 counts averaged 603.0 versus 611.0, so the observed regret contrast was not a fair equal-compute comparison. State 4's apparent gain is confounded by these large overruns and is uninterpretable.

## Failure diagnosis

The native paired-world loop iterated over every precomputed rack world and every candidate after the deadline. `evaluate_depth2_candidate_trial_world` converted post-deadline work to depth-1 fallback, but the outer paired loop did not stop once the cap was hit. Thus the implementation continued dispatching hundreds of fallback evaluations (up to 914 in one decision) after the allowed decision budget. The independent path has deadline checks around its candidate/trial work. The root cause is an implementation defect in paired-loop deadline control, not evidence that common random numbers intrinsically require more search compute.

The next step is a narrow opt-in cap-containment fix: complete the current shared world so every candidate receives one observation for that world, then stop before starting another world once the cap is hit. This preserves equal per-candidate sample counts within every admitted world. A fixed-state diagnostic must verify candidate coverage, completed/fallback counts, legal move parity, and deadline overrun before any regret interpretation.

## Reproduction and artifacts

From the repository root:

```powershell
$env:SCRABBLE_ENGINE = "rust"
.\mitsake\.venv\Scripts\python.exe .\mitsake\scripts\m479_paired_posterior_worlds_diagnostic.py --output .\ai-vault-scrabble\AI_Vault\experiments\M-479_paired_posterior_worlds_results.json
```

The run completed all five states and five repetitions per state in 545.97s. Raw result SHA-256: `9a211518048f8565e770cfdfc68b608fc2d1019e37734b56629dd4378ff796ea`. The per-decision journal is `M-479_paired_posterior_worlds_results.json.progress.jsonl`. No defaults, champion, or promotion settings changed.

The M480 release build replaced the compiled extension whose historical hash is listed in the M479 freeze. The pre-cap Rust source was reconstructed byte-for-byte from the frozen SHA-256 and archived as `M-479_search_rs_pre_cap_fix.rs`; its hash matches. The exact old compiled binary is no longer present, so reproduce the M479 implementation from this source snapshot rather than treating the current extension as its binary artifact.

## Limits

The states were reused from M476, and the reference is a one-reply max-score proxy over 256 posterior-weighted racks. This is a development diagnostic only. No general-strength or promotion inference is valid.
