# M1202 Macondo v1.0.8 cumulative game-clock preflight

**Scope: seedless clock-control correctness and feasibility only.** M1201 measured SIMMING p1 at 18.916s and Mitsake p2 at 5.988s in one game, but the stock v1 runner does not enforce a cumulative side clock. M1202 validates a local, instrumented runner with a shared 60,000 ms cumulative decision-wall bank per player.

## Clock rule

Build from source tag v1.0.8 (`47c8c952c477f90d117659651773e526d16bb69e`). Add a per-game `[2]time.Duration` bank, reset in `StartGameWithSeed`. Before each `BestPlay`, pass a context capped at the smaller of remaining side bank and the existing 30s normal-turn / 15s bag-empty cap. Charge measured wall around the full `BestPlay` call, including external client startup/IPC. Log player index, turn index, remaining-before, turn cap, elapsed, and remaining-after. If no time remains or elapsed exceeds the bank, return a timeout error and stop the game. No move-selection, bot, or scoring code changes.

Run one unpaired NWL23 game at development seed `118500614`, one game thread, SIMMING p1 (`minSimPlies=2`), persistent Mitsake CUSTOM_BOT p2 (6 equity roots × 4 depth-one trials). Use the local loopback worker. No outcome fields may be inspected. Stop at first nonzero exit, bridge error, clock timeout, or missing/invalid timing record; no retry.

Pass requires game completion; per-player clock banks reset at game start; every decision record shows nonnegative remaining and `elapsed <= remaining_before`; both cumulative sums stay ≤60,000 ms; every worker action maps to a p2 record; zero bridge errors. This validates only this clock harness and one seat. No strength inference or official match seed.
