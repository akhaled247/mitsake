# 2026-11-19 M739 development collection checkpoint

## Authority and preserved state

The active NWL23-MACONDO-ELITE mission remains unchanged. Champion `champion-guarded-legacy-depth1`, production defaults, and official ladder gates are unchanged. Preserve all preexisting dirty work. No commits or pushes. `docs/spec/RESEARCH-DIVERSITY-POLICY.md` applies; M738 was infrastructure-only, so the Search-family streak remains 2 and the selected M739 Opponent action/reply mechanism is substantive family streak 1.

## M739 preregistration and gates

M739 tests a pooled six-feature conditional-logit model for Macondo legal-play choices under sampled racks. It has no profile-ID or hidden-rack predictor input; complete-game cross-fitting, equal-game train weights, per-profile train-fitted fixed equity-softmax controls, and a stratified game bootstrap are frozen in the preregistration and amendments 01-07. Prediction results alone cannot establish playing strength.

Tier 1 retry passed **9/9** focused tests. Tier 2 synthetic oracle passed with heldout probability max error `1.39e-16`; sampled heldout mean logp `-1.4166` vs uniform `-2.5840`; 10,000 action rows fit in `0.179s`. The first Tier1 result artifact is a preserved parser false-negative (pytest returned 0 and passed nine tests, but quiet output omitted count). Retry1 records the valid count. Tier2 v03 is the current source-compatible result.

## Frozen implementation and seed status

Source freeze v01 remains archived. The first collector preflight compared `scrabble_native.__file__` (Python package initializer) to the compiled extension path and stopped before child launch, target seed invocation, manifest, or outputs. Amendment 07 records the correction. Tier1/Tier2 passed again and freeze v02 is SHA-256 `c4b45f04cd1cc3af83a53f1f5caa20a25d228a2f7241533d23e8ef9a5f41003d`. The original development reservation is retained without seed change and linked by reservation amendment 01. Collision audit reported zero exact hits.

Reserved one-shot development seeds:

- HASTY: `20297000-20297019`
- SIMMING: `20297020-20297039`

Confirmation seeds `20297040-20297079` remain unreserved/sealed pending development advancement. M734/M737 proposed seeds `20296938-20296997` are left untouched. Do not run a second collector or replace any seed.

## Active process at checkpoint creation

Command from `mitsake/`:

```powershell
.\.venv\Scripts\python.exe scripts/m739_collect.py development
```

Unified exec session `42064` remains active; parent PID `11448`. HASTY 20297000-20297019 completed in 361.93 seconds with panel/turn/log hashes recorded in the append-only event journal. SIMMING 20297020-20297039 has started. Total stage cap remains 3,600 seconds. Poll session 42064 and inspect only process/log completion metadata. Do not inspect turns, labels, scores, or behavior before the full stage is complete and scoring starts.

## Exact continuation

1. Poll/await session 42064; if it exits incomplete, preserve every artifact, retire all 40 development seeds, and do not retry/analyze.
2. On complete run, verify final event journal, summary, panel/turn hashes and 20-game completion for each profile.
3. Run once from `mitsake/`: ` .\.venv\Scripts\python.exe scripts/m739_score.py development` (remove the leading space before the dot). Scorer verifies hashes, profile/version/lexicon, seed coverage, legality, tile conservation, terminal games, rack boundary, and cross-fit group isolation before action likelihoods.
4. Persist development analysis and disposition using preregistered gates. If no PASS, confirmation remains sealed; archive the result and route via a fresh three-family slate after M739 disposition. If PASS, reservation and collection of confirmation must be explicitly audited before invocation.
5. Update `AGENT_CURRENT.md`, `tasks/todo.md`, `tasks/plan.md`, session log, registry, and this checkpoint. Do not change champion/defaults or claim strength improvement from prediction.

## Repository artifacts

- Preregistration: `experiments/M-739_cross_fitted_conditional_reply_preregistration.md` and amendments 01-07.
- Tier results: `experiments/M-739_tier1_results.json` (preserved runner failure), `M-739_tier1_results_retry1.json`, and `M-739_tier2_synthetic_results_v03.json`; summary `M-739_tier2_results.md`.
- Runtime: `experiments/M-739_implementation_freeze.json` (superseded, immutable), `M-739_implementation_freeze_v02.json` (active).
- Reservation: `M-739_development_seed_reservation.json`, `M-739_development_seed_reservation_amendment01.json`, audits v01/v02, collection manifest and event journal.
- Implementation: `mitsake/scrabble_engine/m739_conditional_reply.py`, `m739_offline.py`; scripts `m739_collect.py`, `m739_score.py`, `m739_tier2_synthetic.py`, Tier1/freeze/reservation helpers; focused tests `tests/test_m739_conditional_reply.py`.
