# M1092 Quackle replayable cumulative-clock feasibility pair

Registered 2026-12-14 before invocation. Feasibility only; no strength inference or promotion.

## Frozen setup and hashes

- Opponent: local Quackle Toronto at `35e11bb21a3bf362c533541d0b5fe8ad92a0c08f`, `ComputerParameters{2,false}`, one thread. Mitsake current champion, four threads. Both policies remain unchanged.
- Local generated NWL23 dictionaries only; no lexicon transfer. Same local source and Quackle assets as M1090/M1091.
- Equal 60,000 ms cumulative decision-wall cap per side/game, charging full `Game::haveComputerPlay` wall including IPC. Cooperative 2,000 ms dispatch is not a hard per-turn cap. Any cumulative overrun is a forfeit and is durably logged; no retries or replacements.
- One fresh seed, two seat-swapped games. Stop on nonzero child process code, failed legality/replay, missing decision view, incomplete game, missing seat or clock overrun. M1090 seed 20301801 and M1091 seed 20301802 remain retired and are not reused.
- Adapter SHA-256 `E8931853F98F6A51CCABC61792B02E734F0F3A075DA0A4312B738485699AFA99`; runner SHA-256 `230E2EBB29FA7D50E80E83869F711E5D841F47E9B513C55CC3150815E4E6EB5A`; native binary SHA-256 `8DCFF67E11CE522491B1C32E50BFD567127DAAB8DC1856362963E6CCEC26F13D`.

## Seedless gates

Recorded in `M1092_seedless_preflight.json`: adapter return code 0; ordinary/late legal decisions; valid pass/exchange mapping; an actual decision-start public view plus Quackle play independently replayed; two-turn legal replay and board/actor/score/bag continuity; Python/WSL child exit codes 0 and 37 propagated separately from stdout/stderr. M1091's board-shape audit bug was corrected and its single raw trace now independently replays 23 legal decisions; its unpaired seed remains retired.

## Invocation and disposition

Reserve fresh seed **20301803** for one pair. Run `.tools/quackle-35e11bb/m1092_runner.py --game 20301803 0 M1092_game0 M1092_game0.trace.jsonl` and then seat 1 with the corresponding `M1092_game1` paths. Runner writes stdout, stderr, process return code, and fsynced start/completion JSONL separately. Public views contain the acting rack and aggregated unseen counts only, never the opponent rack. Auditor replays each action from its actor's legal view and checks board/actor/score/bag continuity.

Consume only after both process codes are zero, both seat-swapped games terminate, every action trace passes, both clocks remain within 60,000 ms, and the paired summary succeeds. Otherwise retain `INVOKED_RETIRED`; do not resume or replace the seed. Preserve M627, M1090, M1091 and M1038 dispositions.
