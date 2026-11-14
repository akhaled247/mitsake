---
title: M-319 Macondo seedable RNG seam audit
agent_load: optional
---

# M-319: Seedable Macondo RNG seam audit

## Finding

The pinned Macondo v0.13.8 source has a partial deterministic path but no complete CGP-helper seed input. `game.Game.SeedBag([32]byte)` stores the seed and attaches a custom RNG to the bag. `montecarlo.Simmer.makeRNGs` derives per-thread `frand.RNG`s from `Game.Seed()`, turn number, and thread index; the Simmer uses these for per-thread rollout sampling and shuffle/bag draws. This offers a clean path for the expensive stochastic search itself.

But final move selection and some alternate policies still consume global `frand` functions:

- `ai/bot/bot_player.go:245`: weighted random selection from normalized move probabilities. This is directly on the bot decision path.
- `ai/bot/filters.go:144`: per-play random threshold for stochastic move filters.
- `ai/turnplayer/utils.go:47`: stochastic static turn selection.
- `game/pairedbag.go:62`: unseeded bag random fallback when no custom RNG was attached.
- `zobrist/hash.go`: global random values initialize transposition hash tables (hash identity should not itself change policy, but can affect iteration/cache behavior).

The `frand` package initializes a cryptographically seeded global master RNG and exposes no seeding API for global `Float64`/`Intn`; `NewCustom` only returns an instance-local RNG. Thus setting `SeedBag` alone cannot make the decision repeatable. M-318's four distinct choices on one opening snapshot are consistent with the final weighted selection call, but the test did not identify the individual random draw responsible.

## Design conclusion

A bounded local-helper experiment can add an opt-in seeded mode without changing the pinned default: vendor/fork the MIT-licensed `frand` v1.5.1 package inside the helper module, add a global reseed entry point that resets the master RNG and pool before any Macondo state is parsed, and call `Game.SeedBag` with a domain-separated seed after CGP parsing. Make it conditional on an explicit seed environment variable; absence of that variable must preserve existing behavior and binary outputs. Keep the baseline helper executable and panel route untouched.

Risks to test: resetting a pooled global RNG is only safe before any concurrent use; seeded global draws may still be scheduling-sensitive if concurrent call sites use the package; an alternate stream can preserve each draw's uniform distribution while correlations differ from independent cryptographic draws. A distribution parity experiment is therefore mandatory before use in a strength comparison.

## Next preregistration

M-320 freezes an alternate seeded-helper prototype and tests (1) identical-seed same-snapshot action repeatability, (2) distinct-seed variation, (3) identical seeded output for a small fixed set of source positions, and (4) empirical action distribution against the unseeded pinned helper on those same positions. No promotion-court or default opponent changes; use only the alternate binary. The distribution test is exploratory and can veto the seam, not certify statistical equivalence from a small sample.
