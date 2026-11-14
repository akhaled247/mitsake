# M474: Seeded, warmed equal-budget bounded-PVS Macondo screen

## Rationale and question

M471's five-game screen failed its aggregate-compute and exact-exposure gates, and a post-run audit found that its paired Macondo simulations were not seed-controlled. M472/M473 now verify state-derived RNG seeding for the Macondo v0.13.8 helper on identical CGP requests at both one and the host-default 16 simulation threads. M474 is a new, fresh-seed screen with frozen helper provenance and common random inputs wherever paired states are identical. It does not reopen or change M471.

Question: does bounded exact-endgame root PVS mode 13 show a non-crushing whole-game result and an additional exact completion against Macondo under the official 1,200 ms decision limit and matched total compute?

## Arms

- Control root order 0; treatment root order 13. Root order is the only Mitsake search difference.
- Both arms use Rust depth 2; 12 candidates; 8 trials; `equity_score_union`; max-score reply; legacy utility/transition; uniform rack model/allocation; spread objective; exact threshold 6; preserve last completed exact action; 1,200 ms rollout cap and total decision deadline; 300 ms decision reserve; warmed native bridge/NWL23 trie.
- Opponent: Macondo v0.13.8 `SIMMING_BOT`, NWL23, explicitly pinned `.tools/macondo-cgp-bot-seeded.exe`, 16 simulation threads. Both panels use the same frozen master seed; each CGP request gets SHA-256-derived helper RNG seed from the canonical CGP. Thus identical opponent information states receive identical helper seeds.

## Seeds and cap

Five fresh paired game seeds `20268143-20268147`, identical seat schedule in each arm. One five-game panel per arm, run by the combined-cap supervisor. Total cap 7,200 seconds including both panels and artifact checks. No retries or replacements. Record each acting rack, exact eligibility/completion, actual per-move compute for both bots, warmup, and final score.

## Frozen gates

All games must complete without illegal moves or harness failures; every Mitsake decision must remain <=1,200 ms; mean aggregate Mitsake decision time per game must be within +/-5% between arms. At least five exact-eligible decisions must occur across both panels; treatment exact completions must be >= control with at least one additional completion. Treatment-minus-control mean spread must be > -40 points. Advance only to a separately preregistered 20-game exploration confirmation if every gate passes. Otherwise stop or record the specific failed/inconclusive gate. Five games are not strength or promotion evidence.

No champion, production default, or EX-182 changes.

## Reproduction

Run `mitsake/scripts/m474_seeded_macondo_screen_supervisor.py --seed 20268143 --games 5 --macondo-dir .tools/macondo-v0.13.8 --helper .tools/macondo-cgp-bot-seeded.exe --output-dir ai-vault-scrabble/AI_Vault/experiments/M-474-panel --cap-seconds 7200` with Rust selected. The supervisor freezes thread count 16, the master seed, per-CGP derivation, and both root-order arms.
