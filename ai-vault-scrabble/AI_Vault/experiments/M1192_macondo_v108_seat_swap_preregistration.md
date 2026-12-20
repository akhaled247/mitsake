# M1192 Macondo v1.0.8 custom bridge seat-swap diagnostic

**Scope: seedless bridge plumbing only.** M1190 completed one unpaired game with Mitsake in seat 2. M1187–M1189 reported actor mismatches in paired mode. M1191 stopped before game start because the config writer emitted a UTF-8 BOM. This run uses BOM-free JSON serialization and independent, unpaired games.

Run exactly two one-game NWL23 `autoplay` invocations at development seed `118500606`: (A) HASTY_BOT p1, Mitsake CUSTOM_BOT p2; (B) Mitsake CUSTOM_BOT p1, HASTY_BOT p2. Use one thread and the M1190 1 candidate × 1 trial bridge profile. Do not use `gamePairs`. Give each invocation a separate output directory, experiment ID, and trace. Do not inspect or compare game outcomes. Record exit status, Macondo completed turns by seat, successful bridge actions, external player index, bridge errors, and endpoint wall times. Stop at the first nonzero exit or bridge error; no retries or replacement games. The development seed is not an official match seed and must not be entered in the benchmark seed registry.

Plumbing pass requires both invocations to exit zero, complete a game, and show one successful bridge action per Macondo-reported custom turn, with every trace row assigned to the expected seat and zero errors. This does not establish strength, fairness, paired-game correctness, or clock suitability.
