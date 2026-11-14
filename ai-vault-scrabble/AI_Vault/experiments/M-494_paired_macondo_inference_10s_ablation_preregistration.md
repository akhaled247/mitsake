# M494 ? paired 10s Macondo rack-inference ablation

Preregistered after M493 passed the paired 10s feasibility gate. Exploratory algorithm comparison only; not the official ladder or promotion court.

## Hypothesis

At matched 10,000ms decision contexts, Macondo v0.13.9 `SIMMING_INFER_BOT` gains strength from choice-based opponent-rack inference relative to `SIMMING_BOT`, against fixed Mitsake EX-182. Predict lower Mitsake spread in the inference arm. M493 was feasibility-only and its seeds are excluded from all M494 analyses.

## Frozen paired design

- Mitsake in both arms: Rust EX-182 configuration as M493, candidate pool 12, eight depth-2 trials, 10,000ms cap, same objective, transition, rack model, allocator, endgame threshold, and score-sacrifice guard.
- Plain arm: Macondo v0.13.9 (`8a2a24b`) NWL23 `SIMMING_BOT`; inference arm: same release/data/helper with `SIMMING_INFER_BOT`. Both one simulation thread, 10,000ms context, 15s process safety timeout.
- Twenty common fresh seeds 20268298?20268317, both modes once per seed, same alternating seat schedule (40 games). No M492 or M493 seed is reused.
- Total cap 14,400s. No retries, replacements, or substitutions. Freeze inputs before collection.

## Primary analysis and integrity

For each seed compute `d = Mitsake spread (infer arm) - Mitsake spread (plain arm)`. Primary is mean paired d and two-sided 95% paired t interval (df=19). Inference benefit to Macondo requires mean <= -8 and interval upper <0; inference harm requires mean >= +8 and interval lower >0; otherwise inconclusive. Report all paired differences, arm spreads/outcomes, seat, legal/completion status, context-cap events, and per-agent wall times. Any missing pair, illegal move, timeout/panic, incomplete game, or configuration mismatch retires the entire seed block; no strength analysis then. No official ladder/promotion/default/champion claim.

## Reproduction

From `mitsake/`, run EX043 twice with base seed 20268298 and 20 games, IDs `M-494-plain` and `M-494-infer`, changing only `--macondo-opponent` between `macondo-simming` and `macondo-simming-infer`, plus output paths. Set `MACONDO_BOT_DECISION_TIMEOUT_SEC=10.0`, one thread, 15s process timeout and `--search-rollout-depth-ms-cap 10000`; keep all other EX-182 options identical.
