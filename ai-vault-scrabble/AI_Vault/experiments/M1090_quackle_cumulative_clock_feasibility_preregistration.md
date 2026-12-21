# M1090 Quackle cumulative-clock feasibility pair

Registered 2026-12-14, before game invocation. Feasibility only; no strength inference or promotion.

## Frozen route

- Opponent: local Quackle Toronto profile built from source commit `35e11bb21a3bf362c533541d0b5fe8ad92a0c08f`; `TorontoPlayer`, `ComputerParameters{2,false}`, one thread. Mitsake is the current champion worker, four threads. Strategy and assets are fixed for this pair.
- Rules/lexicon: English NWL23, with Quackle DAWG/GADDAG generated locally from `mitsake/lexicons/nwl23.txt`; no NWL23 data leaves the machine. Dictionary source SHA-256 `fe303b9bee29cfe56415913e8c16bdc7c457631297bb1b74d242b16461dd540b`; generated DAWG/GADDAG hashes and membership validation are recorded in the local build logs.
- Clock: equal 60,000 ms cumulative decision wall per side per game. Charge the full outer `Game::haveComputerPlay` wall to the acting seat, including bridge/IPC overhead. The 2,000 ms dispatch is cooperative only; it is not a hard per-turn cap. If a call returns after the actor exceeds 60,000 ms, that game is a clock forfeit for that actor. No restart or replacement.
- Resources: Quackle one thread; Mitsake four threads. Report the difference; no equal-resource claim.
- Pairing: one fresh game seed, two games with Mitsake seats 0 and 1. Record each completed game immediately to separate durable files and preserve raw stdout/stderr and exit status. Stop if either game exits nonzero, exceeds its cumulative clock, is illegal, or fails to reach a terminal state. No retry or replacement seed.
- Required checks: legal complete games, action/replay continuity, actor-specific full wall totals, each side at or below the cap, both seat assignments present, no hidden-state logging, and a summary derived from the two raw game records. A failed gate means no feasibility pass and no strength inference.

## Seedless gate evidence

Pinned build and locally generated NWL23 membership check passed. The corrected `--preflight` completed with exit 0: Quackle ordinary `8D POILU` and late `8H UTOPIA` were legal; Mitsake ordinary `8D PULAO` was legal; shared action mapping produced a legal original-rack exchange (`-A`) and pass (`- `). Decision wall in that probe: Quackle ordinary 309.5 ms and late 443.4 ms. This confirms legality and adapter mapping, not natural-policy selection of pass/exchange or game-total clock performance. Quackle's prior M627 >2.1 s per-turn failures remain preserved; this route uses only the cumulative game clock and explicit forfeit semantics.

## Decision

Run exactly the registered seat-swapped pair on seed `20301801` only after its ledger row is `INVOKED_RETIRED`. Consume only after both complete legal games, clock audit and summary succeed; otherwise retain `INVOKED_RETIRED`. Keep M627 and M1038 dispositions unchanged.
