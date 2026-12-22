# M1291: terminal-safe exact rerun of M1290 cohort

## Reason and scope

M1290 stopped at context 41 after 40 states because the runner sent a terminal recorded-action continuation to the exact solver. Its 40 progress rows and live output exposed completion and miss booleans but no exact categories, spreads, or aggregate. This rerun preserves the frozen 50-state cohort, limits, and follow-up gate, and uses a fresh solver seed namespace. It is a recovery execution on the same positions, not an independent position replication. The prior M1290 partial output will not be combined with M1291.

## Cohort

Reuse all 50 public bag-empty M1284 control SearchAgent play views from 35 clusters, combined racks 7-10, in the frozen order already specified in M1290. Recheck count and public tile invariant. Do not read or group by game outcome. No hidden tiles or draws are inputs.

## Exact evaluation

For each position, solve the root and the recorded-action continuation. Unfinished states use the native exact solver with a 1,980 ms budget and `max_rack_tiles=10`. If applying the actual move ends the game, classify the continuation directly from the settled `Game.scores` for the original root player; this is exact terminal accounting and requires zero search nodes. Use root seed `129101121 ^ (cluster << 8) ^ view_index`; continuation seed is root seed XOR `0x1291`.

A confirmed category miss requires both root and continuation values exact and the actual continuation category below the exact root category. Incomplete root solves remain censored. Further exact-solver engineering is warranted only with at least 3 confirmed category misses and at least 8 paired complete states. This gate is unchanged from M1290.

## Integrity and limits

Freeze source/lexicon/cohort/runner hashes before calls. Persist per-state progress. Audit all public move legality, state tile invariants, terminal settlement, solver completion, and aggregate fields. No games, opponent calls, official seeds, engine dispatch changes, or strength claims.
