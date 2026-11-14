# M471 runtime provenance erratum

## Finding

M471's freeze pinned .tools/macondo-cgp-bot-seeded.exe, but the M471 supervisor invoked the ordinary EX043 panel and scrabble_engine.macondo_opponents.cgp_bot_helper_path() resolves to .tools/macondo-cgp-bot.exe. The actual binary's current SHA-256 is $helper; Go build metadata reports Macondo v0.13.8, helper revision e619cded36b59a82ee01fdfc433e974980f55d6f, build time 2026-10-18, and a modified source tree. The seeded executable is a distinct newer build (revision d27488954d531b90a8911a65254953400e0b6239, 2026-11-07). The supervisor did not set MACONDO_BOT_SEED; the helper invocation inherits environment but the active shell had no such variable. Thus M471 did not use the seeded helper frozen in its manifest, and did not control Macondo's simulation random stream across paired arms.

The source of the seeded build (mitsake/cmd/macondo-cgp-bot/main.go) accepts a 64-hex MACONDO_BOT_SEED, seeds global frand before loading Macondo state, and seeds bag draws. The ordinary helper binary predates that seeded build. M471's actual helper SHA was not included in the freeze, so exact runtime binary provenance cannot be retroactively proven from that freeze; the current file hash is retained here as the resolver target observed during audit.

## Effect on M471 interpretation

Do not treat same Mitsake game seeds as common random numbers for the Macondo opponent. The two panels still used the same Macondo policy family, ruleset, and per-decision compute settings, but independently randomized Macondo simulations add variance to paired spread and can alter game trajectories. This is an evaluation-provenance limitation, not a discovered algorithm effect. M471 already fails its preregistered aggregate-compute and exact-exposure gates, so its disposition remains no advancement and no strength inference. Preregistration and raw outputs remain unchanged.

## Required follow-up

Before another strength panel, pin the actual helper path/hash and explicitly select the seeded helper. Derive a deterministic 32-byte seed from a frozen master seed plus the canonical CGP position, pass it through MACONDO_BOT_SEED, and verify repeated identical requests return the same result under the frozen helper. Document any remaining nondeterminism from parallel simulation or wall-clock stopping. Do not reuse M471 seeds for that validation or for strength claims.
