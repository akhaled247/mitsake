# Checkpoint: pinned Macondo root-generation audit

## Finding

Pinned Macondo v0.13.9 `ai/bot/elite.go` requests `GenerateMoves(100)` for the ordinary non-endgame SIMMING path. This limits the candidate support passed to SIMMING; it does not by itself imply top-100-only legal move generation for standard Scrabble.

Source trace:

1. `ai/bot/bot_player.go::BotTurnPlayer.GenerateMoves` calls `GenerateWordSmogTopPlays`.
2. `ai/turnplayer/wordsmog.go::GenerateWordSmogTopPlays` returns `false` when `gen.IsWordSmog()` is false.
3. The standard path therefore calls `gen.GenAll` and reads `gg.Plays()` before `AssignEquity` and `TopPlays` truncate the list.
4. `movegen/movegen.go::GenAll` calls `GenAllWithShadow` only if `gen.shadow.useShadow` is true. The pinned constructor initializes it false. The regular root `GenerateMoves` path does not enable the top-N recorder; `SetRecordNTopPlays` is used by the WordSmog helper and by stochastic static-eval setup on internal simulation players.

Conclusion: the documented Macondo/Mitsake gap is candidate support and downstream ranking/search allocation after exhaustive standard legal generation. Do not pursue WordSmog-specific top-N generation as a transfer for the standard benchmark.

## Prior work that constrains follow-up

Mitsake M-346 already implemented orientation-specific anchor bounds for exact best-play search. Bounds and selected actions matched exhaustive oracles on both frozen sets, but the registered wall gate failed: held-out median shadow call 2.040 ms vs 1.997 ms exhaustive, with 0.56 ms median bound-construction time. Do not tune or rerun on M-334/M-335 positions. This is evidence against that implementation/workload, not against all possible move-generation designs.

Macondo v0.13.9 source is GPL-3.0. This audit records behavior only; no code was copied. Local pinned source path: `C:\Users\abdul\go\pkg\mod\github.com\domino14\macondo@v0.13.9`.

## Verification and next route

- Read source at `ai/bot/elite.go`, `ai/bot/bot_player.go`, `ai/turnplayer/wordsmog.go`, `ai/turnplayer/static_player.go`, `movegen/movegen.go`, and `movegen/alpha_gen.go`.
- Confirmed exact support of the standard `GenerateMoves(100)` caller and the WordSmog variant gate.
- No tests, game data, benchmark seeds, Macondo runs, or lexicon transfers were used in this source audit.
- Keep the strength-bearing next route as fresh M794-family selective depth after M796 host reliability and M815 rights scope are resolved. No root-generation prefilter is justified by this audit. Continue only asset-free source/correctness work while blocked.
