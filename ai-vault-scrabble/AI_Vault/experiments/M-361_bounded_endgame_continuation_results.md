# M-361: bounded PEG1 continuation audit — results

## Disposition

The native diagnostic seam worked and all 97 submitted candidate actions matched legal native actions. Recomputed exact root values agreed with the frozen M-360 values for all 12 positions. The bounded PEG1 treatment is **inconclusive under its preregistered compute gate**: only 72/97 candidate actions returned a depth-3 value (74.2%), below the 90% completion requirement.

Among the nine positions where at least two candidate values completed, PEG1 selected actions with mean exact regret 0.56 points versus 2.22 for immediate-score ranking (paired improvement in two positions, tie in seven, worse in none). This exploratory difference is small, based on the same 12 positions used to motivate the hypothesis, and is not strength evidence. On the three positive-regret positions where exact-best/current PEG1 values both completed, PEG1 ordered exact-best above current in 2/3; immediate score also did so in 2/3.

No production defaults, exact threshold, or promotion criteria changed. The diagnostic API is only called explicitly by research code.

## Key observation and new hypothesis

The iterative search completed depth 2 on 24 additional candidate actions, but returned no value because its depth-3 iteration timed out. One candidate completed no iteration. Thus the completion summary depends on an implementation choice: the current `bounded_peg_iterative_tt` propagates timeout as `None` and discards the last fully completed iteration's value. Preserving that value is a concrete, falsifiable follow-up. It may improve candidate coverage at the same deadline, but depth-2/greedy-horizon values may rank moves poorly; M-361 cannot answer this because it deliberately refused partial-depth values.

Natural top-8 exact-best coverage was 11/12 (posthoc derived from the raw action lists). The registered augmented candidate set appended exact-best when absent, so its 12/12 coverage metric is guaranteed by construction and is not evidence about root candidate generation. This preregistration weakness is retained; it did not determine disposition because the compute gate failed.

## Measurements

- 12/12 fixed positions; four had positive exact regret in M-360.
- 97/97 native action identity/legal checks passed.
- Root exact score and placement identity matched M-360 on all 12 positions.
- Full depth-3 completed for 72/97 actions; depth-2 completed for 24/97; zero depth completed for 1/97.
- Mean completed-action fraction: 74.1%; per-action elapsed time mean 93.8ms, median 34.5ms, p90 250.2ms, maximum 250.7ms.
- Process wall time: 157.1 seconds. No new seeds or strength panels used.
- Initial and integrity-intermediate raw runs are preserved as `M-361_bounded_endgame_continuation_initial.json`, `..._integrity_v1.json`, and `..._integrity_v2.json`. The canonical integrity- and timing-instrumented run is `M-361_bounded_endgame_continuation.json`.

## Integrity notes

The first execution did not distinguish native candidate mismatch from deadline interruption. The Rust diagnostic return was amended to report explicit legal-action identity and per-action elapsed time, then the full fixed-cohort run was repeated. All 97 candidates were legal. The three runs' completion fractions varied modestly (74.1–75.1%), but the canonical run's primary ranking/regret values matched the initial run.

The exact-best candidate is forcibly appended when absent from the top eight. Therefore the registered “exact-best shortlist coverage” promise was not a candidate-generation test; report it as a protocol defect, not an outcome. The natural top-8 coverage calculation is posthoc and descriptive.

## Reproduction

From `mitsake/`, after installing the native extension into the repository research environment:

```powershell
..\.venv\Scripts\python.exe scripts\m361_bounded_endgame_continuation.py --m360-json ..\ai-vault-scrabble\AI_Vault\experiments\M-360_pooled_empty_bag_exact_oracle_audit.json --m352-json ..\ai-vault-scrabble\AI_Vault\experiments\M-355_candidate_board_exposure.json --trace352 ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-352_live_collection_replacement_20266279.jsonl --m357-json ..\ai-vault-scrabble\AI_Vault\experiments\M-357_fresh_exposure_replication.json --trace357 ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-357_fresh_exposure_replication_20266299.jsonl --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-361_bounded_endgame_continuation.json --wall-cap-seconds 3600
```

The final JSON freezes input/script hashes and per-action outputs. The targeted Rust unit test is `bounded_peg_diagnostic_returns_only_a_completed_action_value` in `scrabble_native/src/endgame.rs`.

## Next

Preregister M-362 as a development-only test of retaining the last fully completed PEG1 iteration when the next depth times out. Reuse M-360 only to diagnose the mechanism; reserve a fresh disjoint position cohort for any independent confirmation. Do not expose this fallback to the agent policy or claim general strength from this reused set.
