# Session 200 ? M-368 completed; continuation point

## Authoritative state

- M-368's registered 40-game cohort (`20266439-20266478`) completed against M-357 `macondo-simming`; collection returned exit 0.
- M-310 passed: 40/40 valid games, 479 unseen-multiset checks, zero privacy violations.
- Nine eligible empty-bag 7/8-tile states; one exact-root timeout left eight paired positions.
- Frozen gate failed: mean treatment-minus-control exact regret `+0.25`, game-cluster bootstrap 95% CI `[0.0, 0.75]`; treatment completed depth four in all nine and p95 wall/budget was 0.391. No strength claim or promotion.
- Candidate failure detail: treatment's depth-one broad screen selected an immediate-score rank-29 move with two-point regret in one seven-tile state. Control chose score rank 1 with zero regret. A second low-score-rank selection tied exact value. Broader legal coverage was 8/8 exact-best versus 7/8 for static top-eight among solved roots, but that coverage did not translate to strength.
- Preserve M-301 sealed, EX-182, champion, production defaults and routing unchanged.

## Artifacts

- Preregistration: `ai-vault-scrabble/AI_Vault/experiments/M-368_broad_screen_deep_narrow_preregistration.md`
- Results: `ai-vault-scrabble/AI_Vault/experiments/M-368_broad_screen_deep_narrow_results.md`
- Panel: `ai-vault-scrabble/AI_Vault/experiments/bench-external/M-368_broad_screen_observation_20266439_40games.json`
- Trace: `ai-vault-scrabble/AI_Vault/experiments/traces/M-368_broad_screen_observation_20266439.jsonl`
- Integrity: `ai-vault-scrabble/AI_Vault/experiments/M-368_live_integrity.json`
- Raw output: `ai-vault-scrabble/AI_Vault/experiments/M-368_broad_screen_deep_narrow.json`
- Analysis script: `mitsake/scripts/m368_broad_screen_deep_narrow.py`
- Input hashes: trace `ebed1bdd6341092ccc3832d5b1d173c3bd9713425f21e516a4185f7a9996ed55`; panel `f4d353e842b53e8b0844db8dabbc6b8406de15b058496606a392f12fef3cad57`; integrity `349cde4559308cdbf12f1910e6b192eb5ea175dd18e3bcb0a5ee334d7791370e`; script `4c3edee94fd3500da2b4134814c437ae57bf79a976b7e1c9b4ccbab9f25cd7e8`.

## Exact reproduction

From `mitsake/`, use the repository venv:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m310_live_data_audit.py --panel-json ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-368_broad_screen_observation_20266439_40games.json --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-368_broad_screen_observation_20266439.jsonl --experiment-id M-368-observation --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-368_live_integrity.json
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m368_broad_screen_deep_narrow.py --trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-368_broad_screen_observation_20266439.jsonl --panel ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-368_broad_screen_observation_20266439_40games.json --integrity ..\ai-vault-scrabble\AI_Vault\experiments\M-368_live_integrity.json --output ..\ai-vault-scrabble\AI_Vault\experiments\M-368_broad_screen_deep_narrow.json --wall-cap-seconds 7200
```

## M-369 implementation progress

- Added a diagnostic-only native API which completes the broad depth-one screen, then retains the PEG top-eight unioned with explicit protected candidate identities. It returns the actual deduplicated shortlist width. The protected identities are supplied separately from full-list score order, so screen tie order stays preregistered and the entire control candidate set is preserved.
- Added `mitsake/scripts/m369_protected_broad_screen.py` with the frozen exact-regret analysis and both screen/depth-four completion gates. No production routing or default changed.
- Verification passed: focused Rust shortlist-union test, shared-root parity test (including protected API integration), release extension build, Python bytecode compile, and import check for the new binding. Existing compiler dead-code warnings remain.
- Frozen implementation hashes are recorded in the M-369 preregistration.
- M-369 collection has not started; no seeds from its block have been used.

## Next action

M-369 is now preregistered in `ai-vault-scrabble/AI_Vault/experiments/M-369_protected_broad_screen_preregistration.md` on fresh diagnostic seeds `20266479-20266518`. Collect the registered 40-game M-357 panel (seeds `20266479-20266518`), run M-310, then execute the frozen analyzer. Do not rerun code or change hashes after collection begins. Run M-310 before exact-state analysis. The next unused strength seed after that block is `20266519`. Keep EX-182 promotion and production unchanged. The current research-effort window began about 2026-11-07 19:37 America/Chicago; stop or checkpoint at the eight-hour cap (about 2026-11-08 03:37 America/Chicago).


## Supplemental M-370 source audit (completed)

- Inspected pinned Macondo master `f262fef01f93d89715c506e082bde5278f3ed306`, `montecarlo/stopping_condition.go`. The code uses repeated active-arm UCB/LCB pruning every 128 iterations; Del Solar's 2025 BestBot article calls the cutoff a Welch t-test, so the source versions/descriptions differ.
- Independent 5,000-replicate-per-cell Bernoulli audit completed (seed `3700001`, 40 looks, K=8/12/50, three mean profiles). False-prune Wilson 95% upper bounds stayed below 0.67%, so the preregistered repeated-look concern was not supported under this model. With a one-point gap and K=50, best-finalist rate was 24.08%; controls matched.
- Limits: independent/equal-sample Bernoulli arms; no shared tile draws, hidden-rack dependence, or Macondo unignorable/similarity rules. Do not infer a real Scrabble false-prune rate or adopt the source rule. No Scrabble benchmark seeds were used. Details are in `experiments/M-370_macondo_stopping_rule_audit_results.md`.

