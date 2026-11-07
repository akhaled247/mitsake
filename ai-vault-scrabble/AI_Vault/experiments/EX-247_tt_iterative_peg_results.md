# EX-247 results: budgeted TT-backed iterative PEG

## Disposition

**Crushed; PEG finalist-completion fidelity failed; no matched control, confirm, or guardrail.** The five-game treatment screen had mean spread **−54.8** (95% CI **−141.48 to +31.88**), score rate **0.40** (2 wins, 3 losses). Mean spread meets the preregistered crushed rule (≤ −40). EX-247 cannot promote rung 13.

## Frozen treatment and artifact

- Treatment: Rust depth 2, 6,000 ms, 12 candidates, 64 requested trials, `equity_score_union`, `search_depth2_peg1_iterative_tt=true`.
- Screen seeds: `20264666`–`20264670`.
- JSON: [`EX-247_scrun_20264666_5games.json`](bench-external/EX-247_scrun_20264666_5games.json).
- Git HEAD recorded in JSON: `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; implementation tree was dirty, so this hash does not contain the treatment.
- Exact CLI: `python scripts/ex043_macondo_panel.py --experiment-id EX-247 --macondo-opponent macondo-simming --base-seed 20264666 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union --search-depth2-peg1-iterative-tt --json-out ../ai-vault-scrabble/AI_Vault/experiments/bench-external/EX-247_scrun_20264666_5games.json --overwrite`.
- Search decisions: 65; cap hits: 31 (fraction **0.4769**); mean Mitsake decision time **5,612 ms**. All decisions retained the 6,000 ms cap.

## Search fidelity and diagnostics

The balanced stage-zero screen completed two common physical-copy worlds for all 12 candidates in **four** one-bag decisions (48 candidate screens total). Each decision selected four finalists (16 finalist slots total). Across their stage-one searches, only **five physical worlds** completed and all four activations fell back; no finalist completed all eight worlds at iterative depth three. The maximum completed depth reached 3 on some worlds.

The TT recorded **3,114 probes, 0 hits, and 0 cutoffs**. This shows no transposition reuse on the observed positions. Reserving stage-one time made some progress, but did not finish any candidate's full hidden-world set. The fidelity gate therefore fails even apart from the crushed spread.

## Observed screen patterns

No replay was run. The preceding EX-246 replay on the same six-second court stalled with Macondo at 4.36 GB, above the documented helper hazard, so this screen was not replayed into another known memory failure. The panel JSON remains the strength authority; no ply-level attribution is claimed.

- Spreads: +25, −80, −82, −193, +56. Three losses included one −193 collapse; two wins were modest-to-positive.
- Cap hits were concentrated in losses on seeds 20264667 (8/11) and 20264669 (7/13), with seed 20264668 at 4/13. The positive seed 20264670 also hit the cap 10/12 times.
- Four PEG activations all fell back without a complete finalist value; TT probes did not yield a hit or cutoff.

## Decision and next step

Do not run EX-247's reserved control, exploration confirms, or guardrail: the treatment is crushed and fails finalist completion. Keep those seed reservations unavailable for recycling. Rung 13 remains blocked; promotion still requires a fresh significant-win confirm on the frozen EX-182 court. M-263 surveys a different mechanism under the post-EX-239 exploration policy.
