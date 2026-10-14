# Changelog

## EX-022 — 2026-10-13

Equity lead floor `T=9.55` missed the +8 spread bar and the 1200 s combined wall. Default stays off (D-024).

## EX-019 / EX-020 — 2026-10-13

Depth-2 strength match (EX-019) exceeded the 1200 s combined ceiling (1361 s) and is invalid. A 4-game timing prefix (EX-020) estimates 1505 s and does not authorize a 40-game rerun. Default depth stays 1.

## EX-017 profile gate — 2026-10-13

Opt-in depth-2 rollout. Native wall ratio 3.878 failed the preregistered 2.05 gate. No match. Default depth stays 1 (D-019).

## Comms protocol v1 — 2026-10-13

Added `COMMS_PROTOCOL.md` and `.cursor/rules/scrabble-comms.mdc` for token-minimal `REQ`/`DONE` handoffs. No engine changes.

## 0.1.0 — 2026-10-10

First runnable engine. Board, English tile set, WESPA endings used in D-004, ENABLE lexicon, anchor trie generator, score and leave agents, a two-ply sampler, CLI, and the HY-001 / HY-002 matches. No CSW24, no external opponent, no trained model.
