# M492 ? paired Macondo rack-inference ablation

Preregistered after M491. This paired experiment isolates Macondo v0.13.9 rack inference under matched time and code-version conditions. Exploratory only; not the official ladder or promotion court.

## Hypothesis

Macondo `SIMMING_INFER_BOT` choice inference improves its result against fixed Mitsake EX-182 versus `SIMMING_BOT` without rack inference, with both sharing the 3,000ms decision context, simulation thread count, release, lexicon, and helper. Predict lower Mitsake spread in the inference arm. This tests the contribution of inference and does not compare transformer opponents.

## Frozen paired design

- Mitsake both arms: M491 EX-182 configuration, 3,000ms depth-2 cap.
- Arm A: Macondo v0.13.9 (`8a2a24b`) NWL23 `SIMMING_BOT` (`macondo-simming`), one thread, 3,000ms context.
- Arm B: same release/helper/data with `SIMMING_INFER_BOT` (`macondo-simming-infer`), one thread, 3,000ms context.
- Twenty common fresh seeds 20268273?20268292; both arms once per seed (40 games total), same alternating seat schedule in each pair.
- Total cap 14,400s; no retries, substitutions, or replacements. Freeze all inputs before collection.

## Primary analysis and integrity

For each seed compute `d = Mitsake spread (infer arm) - Mitsake spread (plain simming arm)`. Primary is mean paired d with two-sided 95% paired t interval (df=19). Negative supports an inference benefit to Macondo. Classify benefit if mean <= -8 and interval upper <0; harm if mean >= +8 and interval lower >0; otherwise inconclusive. Report paired outcomes, seats, legality/completion, bot/config/seed integrity, timeouts, and both agents' decision wall-time distributions. Any missing/invalid pair, illegal move, timeout/panic, or configuration mismatch retires the entire block. No official strength or promotion claim; no default/champion change.

## Reproduction

From `mitsake/`, run EX043 twice with identical environment and flags, IDs `M-492-plain` and `M-492-infer`, base seed 20268273 and 20 games each, changing only `--macondo-opponent` between `macondo-simming` and `macondo-simming-infer`. Set `MACONDO_BOT_DECISION_TIMEOUT_SEC=3.0`; keep one thread, 15s helper timeout and all EX-182 settings identical. Save separate turn and result files.
