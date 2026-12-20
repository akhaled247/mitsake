# M1188 Macondo v1.0.8 GCG turn-mapping diagnostic

**Scope: seedless integrity diagnostic only.** M1187 accepted 13 actions, then stopped at a GCG actor-order assertion. The temporary GCG file was not saved, so the cause is unresolved. M1188 adds a public-only diagnostic record containing GCG actor IDs, notation tokens, recorded scores and totals (never rack strings or board hidden state) when reconstruction fails.

Run one fresh seedless HASTY_BOT/Mitsake seat-swapped pair, development seed `118500602`, using the same local NWL23 and custom protocol. The objective is to capture the first failing actor/move sequence and stop there. Do not analyze game outcomes, retry the seed, or use any official match seed. M1188 can close only as root cause identified or integrity stop; a subsequent correction needs a new preregistration before another game.
