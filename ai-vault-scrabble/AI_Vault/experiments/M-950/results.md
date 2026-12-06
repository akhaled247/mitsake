# M950 results: common-world sampling ranking diagnostic

## Scope

Fresh NWL23/WESPA Greedy-vs-Greedy public positions from seeds 9501001–9501020, captured after 12 plies. In each position, independent-rack sampling and paired common-world sampling were compared on the same 12-root equity/score union support, eight trials per root, 24 matched search seeds, one process/thread, and a 6,000 ms cap. Candidate rankings were evaluated against 64 separate common hidden-rack worlds. No actual opponent racks were retained or used.

## Integrity and environment

All 20 positions and all 960 search decisions completed. Both arms reported exactly eight observations for every supported root, with stable support within each position and no search cap. The panel used the same native extension SHA-256 `04fe1e7820387822429d594536a9e77d89069cb10c21fbc3c9e5fc5c4fb5e3ff`, NWL23 lexicon SHA-256 `5254d44586c3af6a8530427b14ef0251af5aa47906ce32a45e4c229261b1456b`, and host `Linux-6.18.64-x86_64-with-glibc2.41`. The frozen panel data SHA-256 is `3d46d7ce01c4a7060fffcfbf90694d87dc65b170b53777d7efe187f0fe4bf191`. Search collection elapsed 528.75 seconds.

The first analyzer attempt passed all integrity checks and computed the registered metrics, but failed while writing JSON because a preregistered gate was a NumPy boolean. No summary was printed or persisted on that attempt. The analyzer was amended only to cast gate values to built-in booleans, and the same deterministic analysis was rerun. Statistical calculations and thresholds were unchanged. The registered action entropy was not calculated by the analyzer; modal action share and paired action agreement were calculated. Treat the entropy item as unreported.

## Results

- Common-world sampling increased mean per-position Spearman rank correlation to the independent 64-world reference by **0.144** (95% paired-seed t interval **[0.106, 0.182]**). This exceeds the diagnostic threshold of 0.05 with the interval entirely above zero.
- Mean selected-action heldout utility changed by **+0.129 points/decision** (95% CI **[−0.032, +0.291]**). This meets the preregistered noninferiority safeguard (lower bound > −1), but does not establish a positive utility gain.
- Geometric common/independent decision-time ratio was **0.962** (about 3.8% faster); one-sided 95% upper bound **0.989**, meeting the 1.02 diagnostic safeguard.
- Mean modal-action-share change was +0.042 (95% CI [−0.019, +0.103]); paired selected-action agreement across the 24 replicates varied by position. Constant-rank replicate count was zero in both modes.

The registered mechanism diagnostic passed. This does **not** establish competitive strength, total per-game time savings, or promotion eligibility. The selected-action utility interval includes zero and the protocol explicitly requires a separate fresh competitive comparison. The paired-world setting remains opt-in until that comparison is run and independently confirmed.

## Reproduction

Run from `mitsake/` with the frozen environment:

```bash
../.venv/bin/python scripts/m950_common_world_stability.py --positions ../ai-vault-scrabble/AI_Vault/experiments/M-950/public_positions.jsonl --output ../ai-vault-scrabble/AI_Vault/experiments/M-950/raw_stability.json
../.venv/bin/python scripts/m950_analyze_common_world_stability.py
```

The raw per-position/per-replicate data, source freeze, amendments, preregistration, and analysis JSON are stored beside this file.
