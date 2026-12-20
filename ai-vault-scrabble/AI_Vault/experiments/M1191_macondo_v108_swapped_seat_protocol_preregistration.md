# M1191 Macondo v1.0.8 swapped-seat protocol preflight

**Scope: seedless bridge correctness only.** M1190 completed one unpaired game with HASTY_BOT as p1 and Mitsake as p2. M1187–M1189 showed an actor-order mismatch only under Macondo's built-in `gamePairs=true` path. M1191 tests swapped seats using two separately invoked one-game runs, avoiding that path while preserving the same development seed.

Run exactly two one-game NWL23 preflight arms at development seed `118500605`: (A) HASTY_BOT p1 / Mitsake CUSTOM_BOT p2; (B) Mitsake CUSTOM_BOT p1 / HASTY_BOT p2. Each arm uses one Mitsake candidate × one trial, fixed one worker. Both games must terminate, all Mitsake actions must be accepted, GCG replay and player mapping must pass, and durable trace rows must equal Macondo's Mitsake turn count. This tests both player indexes and seed reproducibility only. No outcomes are analyzed, no official seeds are used, and any integrity failure stops without retry.
