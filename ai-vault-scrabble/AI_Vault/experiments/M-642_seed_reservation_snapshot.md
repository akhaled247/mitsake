# M642 frozen seed reservation snapshot

Exact reservation text from `docs/plan/benchmark-seeds.md` at the M642 43-input implementation freeze:

> **M642 reservation (2026-11-15):** Reserve 80 fresh NWL23 Macondo v0.13.9 `SIMMING_BOT` games, seeds **20271143-20271222**, for the preregistered fixed gamma=1.0 vs gamma=1.25 high-bag rack-posterior prediction comparison. Use the 16-ply cap, 12-second helper context, one thread, M640/M641 search context, and 7,200-second collection cap. Before collection, pass frozen legality/probability parity and 64-particle 500ms runtime gates; if they fail, retire the block unused. Require >=60 label-blind eligible game groups before posterior calls. No retries, replacements, or pooling. Next fresh seed after the reservation: **20271223**.

The complete frozen seed-ledger input had SHA-256 `e92ee24d4f68b73cc7ecd816a8bf903110753cd022c5cd51a48081583ba53813` and 262,969 bytes, as recorded in `M-642_implementation_freeze.json`. This snapshot preserves the relevant reservation before the ledger receives the post-score disposition.
