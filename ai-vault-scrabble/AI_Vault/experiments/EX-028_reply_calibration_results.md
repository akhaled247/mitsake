# EX-028 results — predicted reply reduction vs heuristic reply

Disposition: **INCONCLUSIVE** (D-028). Mechanism study. No strength claim. No adoption. Champion defaults unchanged.

Preregistration was saved before the replay: `EX-028_reply_calibration_preregistration.md`.

## Source

- Branch `main`, HEAD `bdd88d6c4705e34c7812fda6f9daf55fc2f2c643`, ahead of `origin/main` by 2. Tree dirty. No commit and no push.
- `agents.py` sha256 `196f8f0daa6d081674ace0c8753dabc1b75f54c2df781ec858b7bcabaefc709d` (unchanged from the preregistration)
- `game.py` sha256 `df36c77797a11ffb041a760377f91732c2739d09ca6930a9d5349ca9d28d1add`
- `scripts/ex028_reply_calibration.py` sha256 `8b1aa1aa6df0f86a9fd680f39372e3fd254976a13f516440f7962723c209eb02`
- EX-021 sha256 `c7ec021345c0fd287c44e26b12253b199e30a0d4726fbad26694c3fb0aee62ff`
- EX-026 sha256 `de9209ef36fe1c9c3e6730c20ffc892dfe00fc70242e31c956ead2101333444b`
- Lexicon ENABLE, 168551 words. `SearchAgent.choose` calls: 0. Reconstruction applied recorded notations and used `HeuristicAgent` on clones.

## Sample

Primary join: 37/37 search-to-move overrides, by game 11, 9, 8, 9. `no_reply` rows: 0. Included rows: 37. Replay end reasons matched EX-021. Wall **22.42 s**. Backend label `python` because `generate_plays` does not switch on `SCRABBLE_NATIVE`.

## Primary

Spearman correlation of predicted reply reduction with realized heuristic reply reduction: **0.0084**.

Game-cluster bootstrap, seed 20261410, 10000/10000 defined, undefined fraction 0. Cluster 95% interval: **−0.171 to 0.256**.

The coefficient is positive and the interval includes 0. Locked label: **INCONCLUSIVE**. The failure rule (coefficient ≤ 0) did not fire. The support rule (interval lower bound > 0) did not fire.

## Secondary

Spearman correlation of predicted mean utility with the one-ply margin gap: **−0.057**. Cluster 95% interval **−0.222 to 0.231**. This does not change the primary label.

## Decision

**No adoption** (D-028). HY-029 is not supported on this sample. Defaults stay depth 1, `legacy`, `max_score`, floor off, flip off, `pair_trial_samples` false, `isolated_trial_sampling` false, `decision_trace` false.

This does not estimate match spread. It does not revive EX-027. It does not justify a reply-weight change.

## Tests

- `python -m pytest tests/test_ex028_reply_calibration.py -q --tb=short` exit 0. 8 passed.
- `python -m pytest --tb=line --override-ini addopts= -q` exit 0. **203 passed, 2 skipped**, 94.23 s.
- `SCRABBLE_NATIVE=1 python -m pytest --tb=line --override-ini addopts= -q` exit 0. **203 passed, 2 skipped**, 89.29 s.

## Artifacts

- `EX-028_reply_calibration_preregistration.md`
- `EX-028_reply_calibration_results.md`
- `EX-028_reply_calibration_2026-10-14.json`
