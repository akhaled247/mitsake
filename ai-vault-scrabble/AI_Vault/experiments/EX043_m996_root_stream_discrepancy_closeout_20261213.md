# EX043 M996 root-choice discrepancy ? closeout, 2026-12-13

## Finding

The public-view/rack rows, turn actions, chronology, and pinned Macondo/NWL23 assets were not the mismatch. M996's worktree was at the pinned Git head but intentionally dirty with the hashed M963 deadline changes (per `M-966_candidate_freeze_manifest.json` and `M-996_source_freeze_manifest.json`). The M996 launcher supplied `--search-total-decision-deadline-ms 2500`, activating that depth-1 path.

In the frozen M963 `search_choose_legacy` implementation (`search.rs` SHA256 `f5ad653279c2a86bcea94791ccb06f365a9bcab0fdbe21905b0c924c8080136d`), a deadline uses `generate_plays_all_streaming`. Its callback contract is `true = stop`, `false = continue`; M996's collector appended a move and returned **true**, stopping after the first legal play. The caller copied only `stream.deadline_interrupted` into its root-interruption status and ignored `generation_complete`. Since this was an intentional callback stop, `root_interrupted=false`, `cap_hit=false`; the one-play list was ranked and searched as if it were a complete six-root list. The Python native bridge likewise reported `candidates × trials` simulation counts on cap-free return, masking the actual one-root width. This is why 8 ms archived turns selected legal actions absent from the reconstructed full top six.

The current main checkout's `search_choose_legacy` uses exhaustive `generate_plays_all`; it has no deadline-stream callback path. I made no change to the frozen M996 worktree or current root search core. No M1038 or seed status changed.

## Reproduction and prevalence

Using the exact M996 dirty worktree source, installed extension SHA256 `F5E2E43C…61ECBF85`, NWL23 text, trie warmup, Rust backend, recorded 4/64 trial count, 2500 ms setting, exact public views/racks, seed, and chronological SearchAgent index, all **98/98** search moves replayed in six complete games (three selected game indices per arm). In the unbounded native top-six audit, only **5/47** baseline actions and **7/51** candidate actions appeared; the other **86/98** did not. The bounded streaming route replayed the archived move in every case with no deadline/root-interruption flag. Four direct bounded-vs-unbounded calls also reproduced the archived move in the capped route and the full-search alternative when uncapped.

These are local replays of consumed historical games, not new games or strength evidence. M996's completed/legal games and original outcome report remain preserved, but its 4-vs-64 comparison did **not** run the preregistered six-root policy; do not treat its outcomes as evidence about that treatment or reuse any M996 seed.

## Trace semantics

Depth-1 `decision_trace=True` makes `_rust_rollout_eligible()` false and runs the Python reference implementation. Its candidate list therefore is not a record of M996's native candidate shortlist. The earlier apparent shortlist discrepancy came from inspecting that Python trace; it cannot establish historical root admission.

I updated root `SearchAgent` trace extras to state `execution_backend`, whether native depth-1 would be eligible without tracing, and whether tracing changes backend. The focused regression test passed: `pytest tests/test_decision_trace.py -k "depth1_trace_identifies_python_backend_override or trace_disabled_matches_enabled_choice_and_rng"` (**2 passed**).

## Artifacts and corrections

- `EX043_m996_exact_chronological_replay_20261213.json`: six full-game chronologies, all 98 exact action matches, timing/cap stats.
- `EX043_m996_root_admission_stratified_audit_20261213.json`: archived action membership in unbounded native top six.
- `EX043_m996_warmed_exact_config_replay_20261213.json`: Python trace path only; useful to confirm trace backend change, not historical action replay.
- `EX043_m996_decision_reference_20261213.json` and matched-world evaluation were generated from the **main checkout**, not the M996 frozen worktree. Their conditional one-reply outcomes remain descriptive for that local continuation policy, but do not validate M996 decisions or imply the historical engine considered those moves.
- `EX043_m996_exact_config_stratified_replay_20261213.json` and `EX043_m996_frozen_source_trial_profile_20261213.json` were run with the main checkout first on `sys.path`; marked superseded by this exact-worktree audit.

No competitive intervention is supported by the superseded local reference comparison. The historical M996 engine-path defect is identified and the live main tree has no equivalent streaming callback. The practical follow-up is a focused regression test if a deadline-aware depth-1 streaming path is reintroduced; do not rerun M996 or use its consumed seed block.
