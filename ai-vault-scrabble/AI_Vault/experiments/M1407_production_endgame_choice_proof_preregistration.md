# M1407 preregistration — exact W/D/L value of production bag-empty choices

## Question

At first bag-empty roots with 7–14 combined rack tiles (strictly above Mitsake's current six-tile exact threshold), does the production SearchAgent 6×4 choice have a provably worse W/D/L category than the best move found by bounded exact alpha-beta? This tests actionable endgame decision regret, distinct from whether static suffix labels flip.

## Fresh cohort and matched diagnostic

Generate 300 new deterministic local M1122-style game prefixes from seeds 140710001–140710300, with the established top-2/top-4/top-8 schedule. Stop at each game's first unfinished bag-empty root. Include only roots with 7–14 combined rack tiles. Query the existing production SearchAgent configuration (`candidates=6`, `trials=4`, depth 1, 2,000 ms decision cap, existing exact threshold 6) on the public view and record its chosen action transiently. Independently run native bounded root W/D/L alpha-beta with a 100 ms cap and max rack size 14. Prove the production action's exact W/D/L from the same root player's perspective with the existing fixed-state proof API and a separate 100 ms cap. Alternate root-proof and fixed-action-proof order by seed parity. Incomplete proofs remain unknown; do not retry.

Run an excluded smoke on the first eligible 7–14-tile root in the fixed sequence 140719999–140720098. Confirm production chooses a legal action under 2,050 ms; solver/proof calls respect their cap tolerances; and if both exact proofs complete, the full-root optimum category is not below the chosen-action category.

## Outcomes and fixed advance bar

Primary diagnostic is the paired exact category difference `root optimum − production choice` on roots where both proofs complete. Report strict W/D/L regrets, ties, any contradiction, paired proof coverage, and actual SearchAgent decision time. Advance only if at least 20 paired exact positions exist, at least five production choices have a strictly worse exact category, there are zero contradictions, and no production decision exceeds 2,050 ms. This permits a separately preregistered opt-in exact-endgame integration and fresh serious-opponent evaluation; it does not change defaults or claim strength.

## Integrity

Main seeds are disjoint from M1405/M1406. No final suffix outcome or hidden bag/rack assignment is used for root selection or serialized. Persist aggregate exact categories/counts, timing, seed, and proof status only. Freeze the protocol, code, engine extension, and local lexicon before smoke/main invocation.
