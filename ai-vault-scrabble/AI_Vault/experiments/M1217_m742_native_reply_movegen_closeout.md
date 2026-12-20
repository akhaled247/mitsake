# M1217 closeout: fixture clone API error

The corrected progress path allowed fixture seed 12170001 to complete setup (43 board tiles, bag count 43, 133 legal roots). The runner then called nonexistent `Game.copy()` while preparing its parity state. No Python/native parity or candidate tree ran. Retire the fixture seed; no result or strength inference.

The M1218 runner uses `copy.deepcopy` for the state clone and a new preregistered seed.
