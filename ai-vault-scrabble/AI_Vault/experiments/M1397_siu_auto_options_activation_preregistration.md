# M1397 preregistration — native SIU option-path activation

**Question.** Does `SiuAutoOptions` emit parameters accepted by the exact pinned Macondo v1.0.8 Zig SIU binary and preserve legal move/clock handling?

**Fixture.** One deterministic synthetic NWL23 opening position with rack `AEINRST`; no game, outcome, external seed, hidden rack, or lexicon transfer. Run only `.tools/macondo-v1.0.8/unpacked/macondo-zig.exe`, one worker, local data.

**Command.** `go auto movetime 2000 inferbudget 0 candidates 100 stopcondition 99 cap 1000 bestcap 10000 cycle 1 leaves 1 leafbag 2 leafplies 2 seed 13970001`, through `MacondoSiuClient` with external stop at 1,980 ms and 100 ms grace.

**Pass.** SIU handshake and search complete without protocol/error output; the returned move parses and applies legally; wrapper elapsed is <=2,080 ms; command/profile and native info lines are preserved. This is command integration evidence only, not a clock profile, strength or SIMMING rung result. No default change.
