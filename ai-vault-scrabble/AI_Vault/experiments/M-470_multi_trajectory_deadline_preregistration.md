# M470: Multi-trajectory warmed deadline-reserve feasibility

## Hypothesis

The 300 ms SearchAgent reserve can keep total decision wall time below the official 1,200 ms court ceiling after native/lexicon initialization, including across varied greedy-generated opening and middle-game positions. M468 showed a reserve benefit but retained one overrun; M469 had zero treatment overruns but too few hard control decisions to satisfy its exposure rule. This fresh diagnostic increases state and trajectory coverage without evaluating competitive strength.

## Arms and sampling

- Control reserve 0 ms; treatment reserve 300 ms.
- Same frozen SearchAgent settings as M469/M467: Rust, depth 2, 12 candidates, 8 trials, `equity_score_union`, max-score replies, legacy utility/transition, uniform rack sampling/allocation, spread objective, exact threshold 6, root order 0, preserve last completed exact action, 1,200 ms rollout cap and total deadline.
- Four new diagnostic-only seeds `20268132-20268135`; generate eight fixed search-seat public views per seed using deterministic greedy play (32 states total).
- Warm native bridge/NWL23 trie once before timing and report warmup separately. Two paired repeats per state/arm, matched SearchAgent RNG seeds, alternating arm order. 64 decisions per arm, 128 total.

## Budget and procedure

Maximum wall time 300 seconds. Record total chooser wall time plus native call, effective cap, root move generation, exact solve, and overrun fields. No opponent panel or strength claim; no retries or replacements. Preserve all rows if interrupted.

## Decision rule

Feasibility signal requires at least 6/64 control calls over 1,200 ms, zero treatment overruns, and treatment maximum <=1,200 ms, with all four trajectories represented. Fewer control overruns means insufficient stress exposure; any treatment overrun fails the strict budget condition. Do not tune the reserve on these states.

A pass permits a separately preregistered five-game Macondo feasibility screen with the 300 ms reserve and explicit native warmup; it still cannot establish strength. A failure requires investigation of native search granularity or alternative budget allocation. Production defaults remain unchanged.

## Seed/provenance

Seeds 20268132-20268135 are diagnostic-only, never for opponent strength evaluation. Reservation is in `M-470_seed_reservation.md`. Freeze the runner, Rust source/release DLL, SearchAgent, native bridge, and NWL23 lexicon before execution. Reproduction: `SCRABBLE_ENGINE=rust mitsake/.venv/Scripts/python.exe mitsake/scripts/m470_multi_trajectory_deadline.py --seed-start 20268132 --seed-count 4 --json-out ai-vault-scrabble/AI_Vault/experiments/M-470_multi_trajectory_timing.json`.
