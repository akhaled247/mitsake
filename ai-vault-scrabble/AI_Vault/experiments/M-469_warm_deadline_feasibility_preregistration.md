# M469: Warm-runtime deadline reserve validation

## Hypothesis

M468 showed that a 250 ms reserve reduced total-decision overruns, while the first cold control call and one native search overrun prevented the strict 1,200 ms gate. On a warmed native/lexicon path, a 300 ms reserve should leave enough slack for native call granularity and chooser overhead, keeping every measured SearchAgent decision within 1,200 ms.

## Frozen arms and states

- Control: 0 ms `search_decision_deadline_reserve_ms`.
- Treatment: 300 ms reserve.
- All other settings match M468/M467: Rust depth 2, 12 candidates, 8 trials, `equity_score_union`, max-score reply, legacy utility/transition, uniform rack allocation, spread objective, exact threshold 6, root order 0, keep completed exact action, 1,200 ms rollout cap and total deadline.
- Build eight deterministic early/midgame views from diagnostic-only seed `20268131`, using greedy actions to generate the trajectory. Warm the native bridge and NWL23 trie once before timed calls and report warmup duration separately.
- Evaluate each fixed view twice per arm, matched SearchAgent RNG seeds, alternating arm order. 16 calls per arm, 32 total.

## Budget and measures

One fixed-state timing diagnostic, maximum 180 seconds. Primary measure is total chooser wall time over 1,200 ms. Capture the native call, effective depth-2 cap, root-generation, exact-solver, and overrun fields. No move-strength or opponent claims. Preserve completed rows if interrupted; do not retry or replace.

## Decision rule

Feasibility signal requires control >=3/16 overruns, treatment 0/16, and treatment maximum <=1,200 ms. If control has fewer overruns, the warm cohort does not reproduce the cap problem and the reserve effect is inconclusive. Any treatment overrun fails the operational ceiling. Do not tune the 300 ms value on these states.

A pass permits a separately registered panel-feasibility step with warmup and 300 ms reserve. It does not establish whole-game strength. Production defaults remain unchanged.

## Seed/provenance

Seed `20268131` is diagnostic-only and is not used for opponent matches or strength claims. See `M-469_seed_reservation.md`. Freeze the runner, SearchAgent/native implementation, release DLL, and lexicon before collection. Reproduction: `SCRABBLE_ENGINE=rust mitsake/.venv/Scripts/python.exe mitsake/scripts/m469_warm_deadline_feasibility.py --seed 20268131 --json-out ai-vault-scrabble/AI_Vault/experiments/M-469_warm_timing.json`.
