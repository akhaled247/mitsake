# M1064 preregistration: clock-aware whole-decision ceiling for E4+S8

M1063 static 1100 ms deadline was stopped before games: the synthetic-only preflight interrupted opening root generation with zero admitted roots. It remains reserved-not-invoked and is not reused. M1038 remains held.

Question: does a cumulative-clock-aware absolute deadline reduce budget96 clock-forfeit risk while retaining useful multi-root search? Baseline is unchanged E4+S8 budget96 (depth2, 12 roots, 8 requested trials, 1200 ms rollout cap); candidate is identical, with the existing absolute decision deadline, cooperative movegen, 100 ms internal reserve, and a per-call ceiling `min(2500 ms, max(100 ms, remaining_side_clock - 200 ms))`. This leaves a 200 ms game-clock reserve and allows up to 2500 ms when well funded. Control is the registered production champion.

Four fresh NWL23/WESPA-double seat-swapped clusters, seeds 20301571-20301574, 15,000 ms cumulative clock per side per game, one worker. Primary descriptive outcome: candidate W/D points and paired cluster rates. N=4 is exploratory only; no strength or promotion claim. Report W/D/L, forfeit/overrun, legal completed games, spreads excluding forfeits, charged clocks, actual game wall, full/fallback trials, root activation and decision deadlines. No tuning, replacement seeds, or default changes. Persist each game before next; any interruption retires the invoked block.

Proceed only after native release compatibility, synthetic-only clock boundary/side independence, legal smoke actions, and >=2 admitted/visited roots on a cold opening plus frozen replay views. Seed reservation and invocation are recorded before games. No M1038 modification, no cloud transfer.
