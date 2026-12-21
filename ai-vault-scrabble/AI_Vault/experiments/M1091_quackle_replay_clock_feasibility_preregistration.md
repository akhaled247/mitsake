# M1091 Quackle replay and cumulative-clock feasibility

Registered 2026-12-14 before invocation. One exploratory feasibility pair only; no strength inference or promotion.

## Frozen setup

- Opponent: local Quackle Toronto from pin `35e11bb21a3bf362c533541d0b5fe8ad92a0c08f`, `ComputerParameters{2,false}`, one thread. Mitsake current champion, four threads. No policy changes.
- NWL23 source remains local; generated Quackle dictionary and membership validation are the same as M1090. No wordlist upload or seed reuse.
- Each side receives the same 60,000 ms cumulative game decision-wall cap. Charge full `Game::haveComputerPlay` wall, including bridge/IPC. The 2,000 ms dispatch is cooperative and not a per-turn hard cap. A cumulative overrun is a forfeit, logged with the returned action and actor view; no restart/replacement.
- One fresh paired seed, two games, Mitsake seats 0 then 1. Quackle uses one thread and Mitsake four; disclose resource mismatch. M1090 seed 20301801 remains `INVOKED_RETIRED` and is never reused.

## Frozen artifacts and preflight

- Adapter source SHA-256: `2A4E413877A5CCF5D7E28AEDD937B7FE824C3AFAB4BA80FB44AB970266A136B9`.
- Runner SHA-256: `F61B373BB118BB4443F5AF93AD849F15CD40B9CFD77C0224DA1DE60507248E14`.
- Native binary SHA-256: `ACAD83B1D8BADF7CEBACEED2C196AFEBE171D2D648C963177930527EE0980A56`.
- Seedless adapter preflight exit code 0; Quackle ordinary/late and Mitsake ordinary actions legal; shared exchange/pass mapper legal against an unmodified dealt rack.
- Python `subprocess.run`/WSL synthetic exit propagation: 0 returns 0 and 37 returns 37, separately from stdout/stderr. Seedless Quackle trace exported one actor-only decision-start view and independently replayed its move with legal action, board, actor, score and bag checks. A second synthetic two-turn Mitsake trace passed the same audit.

## Execution and gates

Use `.tools/quackle-35e11bb/m1091_runner.py --game 20301802 0 M1091_game0 M1091_game0.trace.jsonl`, then seat 1 with `M1091_game1` paths. The runner writes raw stdout/stderr and a separate process JSON containing the actual WSL child return code. The C++ adapter flushes each actor-only public decision-start view and completion record to JSONL and fsyncs the log. The auditor reconstructs each action from that acting player's rack/public view, checks legality, then checks board, actor, score and bag continuity against the next decision. No opponent rack is recorded.

Stop on nonzero child status, invalid replay, incomplete game, missing seat, over-cap side clock, or trace failure. Do not retry or replace the seed. Consume 20301802 only if both games are terminal, both child codes are zero, traces pass, all side clocks are within 60,000 ms, and the paired summary succeeds; otherwise retain `INVOKED_RETIRED`. Keep M627 and M1038 unchanged.
