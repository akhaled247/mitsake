# M1093 Quackle full-trace cumulative-clock feasibility pair

Registered 2026-12-14 before invocation. One seat-swapped pair; feasibility only, no strength inference.

## Frozen opponents and clock

- Pinned Quackle Toronto `35e11bb21a3bf362c533541d0b5fe8ad92a0c08f`, `ComputerParameters{2,false}`, one thread; current Mitsake champion, four threads. Both policies and NWL23 assets remain unchanged. No lexicon leaves the host.
- Equal 60,000 ms cumulative actor decision-wall per side/game. Charge full `Game::haveComputerPlay` wall, including Mitsake IPC. Cooperative 2,000 ms dispatch is not a hard turn limit. Log a completed overrun decision as a forfeit and stop; do not retry/replace.
- Fresh seed 20301804, two games with Mitsake seats 0 and 1. M1090 seeds 20301801 and M1091 seed 20301802 stay retired; M1092 seed 20301803 remains consumed.
- Required: zero child return codes, terminal summaries, complete durable start/completion trace, independent replay legality and board/actor/score/bag continuity, privacy, both clocks within cap, and paired summary. No strength/default inference.

## Source freeze and seedless gates

- Quackle adapter SHA-256 `B202DDA4E8D72150AD1E7A81DD7CA1907EBFA85810F1EDC6F9EB08294DFC5DC4`.
- Python runner SHA-256 `A5EAB68708D891014E00B06B3A9EE54BEADB258C51F002F43BDCD1B197AA6791`.
- Native binary SHA-256 `3133AE1BDEC87E74FB301E214D20ED2566B2F8F1D84672DE4CAF5674D44CE735`.
- Seedless preflight exit 0: ordinary and late moves legal, pass/exchange mappings legal, and one exported Quackle actor view/action independently replayed.
- Audit regression covers the archived full M1091 23-decision trace; both M1092 traces; legal pass, exchange, blank play, and terminal record; a >2.1 s turn under the game clock; clock at 59,999 ms; and explicit rejection of cumulative 60,001 ms as a forfeit. Synthetic WSL child exit 0 and 37 are separately captured as 0 and 37. Evidence `M1093_audit_regression.json` and `M1093_seedless_preflight.json`.

## Invocation

Run once: `.tools/quackle-35e11bb/m1093_runner.py --pair 20301804 M1093_pair`. Each game's stdout, stderr, actual child return code, and fsynced actor-only decision trace are written separately; no hidden opponent rack is serialized. Consume the seed only after both games and summary/audits pass; otherwise leave `INVOKED_RETIRED`. Preserve M627 and M1038.
