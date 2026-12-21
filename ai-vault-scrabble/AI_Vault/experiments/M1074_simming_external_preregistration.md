# M1074: parser-corrected budget96 vs champion against pinned Macondo SIMMING

**Status:** Prospective exploratory panel. The prior M1073 attempt integrity-stopped after 5/48 game rows and has no strength result. M1072 seeds 20301579–20301590 and M1073 seeds 20301591–20301602 remain `INVOKED_RETIRED`; neither block will be reused.

## Question and primary outcome

Repeat the original comparison: current Rust E4+S8 budget96 versus registered Rust champion against pinned Macondo v0.13.9 `SIMMING_BOT` (`macondo-elite`) on local NWL23/WESPA games. Primary is W/D points vs Macondo and paired budget96-minus-champion cluster points (W=1, D=.5, L=0). Supporting outcomes: non-forfeit spread, charged per-side choose-wall, whole-game wall, caps/forfeits, completed/fallback search work, and replayable public views. Twelve clusters are exploratory; no promotion or broad strength claim.

## Frozen arms, clock, and opponent

- Candidate: Rust depth 2, `equity4_score8_budget96`, 12 roots × 8 trials, 1200 ms rollout cap, max-score reply, legacy utility, exact threshold 6.
- Control: current Rust depth-1 champion, equity pool, 6 roots × 4 trials, same rollout cap/reply/utility/exact threshold.
- Opponent: Macondo v0.13.9 commit `8a2a24b`, `SIMMING_BOT`; M964 context-bound helper SHA-256 `5fd165327903aefc617ace8c9d07820555e9a77ad222aad375589ed3fd898e54`; pinned NWL23 KWG/KLV2 and English distribution; one worker, `GOMAXPROCS=1`.
- Each side gets 60,000 ms cumulative charged outer choose-wall per game. Charge the entire `agent.choose()` wall for both engines, including Macondo helper startup, IPC, and parse. At or above remaining time, do not apply the move and adjudicate a cumulative-clock forfeit. The 2.5 s SIMMING cap and 10 s helper watchdog are distinct limits. Report Go BestPlay internal duration separately; never substitute it for charged wall.
- On ordinary SIMMING context cap, accept only exactly one metrics record, positive completed `iters`, semantically matching rank-1 and emitted action, and a legal move. Exact/pre-endgame decisions require completed un-cancelled results; cancelled no-proof is a distinct no-result forfeit, never pass or static fallback. Integrity errors stop the run.

## Notation fix and seedless gates

The M1073 stop was a parser defect, not a Macondo policy defect: `(WO)` represents two through tiles, but the parser collapsed it to one. The central parser now expands each parenthesized character to one dot, preserves assigned blank identity from the board, sets the full main word, and retains the source word-start coordinate for notation round-trips.

Before reserving seeds, require all of:

1. `M1074_macondo_notation_corpus_audit.json` passes over every captured M1072/M1073 rank/PLAY pair, canonical alternate-notation round-trip, and applied board transition; no mismatches.
2. M1074 seedless actual-helper preflight passes legal blank-through, exchange, archived pass, exact bag-empty and ordinary capped SIMMING cases. The capped move must have positive iterations and semantically equal legal rank-1/PLAY. Exact must complete without cap. Semantic fixtures cover single/multiple through tiles, blanks, exchange, and pass.
3. Candidate and champion seedless moves are legal; budget96 activates at least two roots. Actor-only cumulative clock and exact-no-result handling pass. Opponent rack and future/bag-order data remain hidden.
4. Runner, parser, helper, Macondo/data assets, preflight, corpus audit, and prereg are frozen and hash-verified. No runner/source changes after invocation.

A preflight or audit failure means no new seed reservation or game invocation.

## Fresh paired design

After the gates and freeze pass, reserve **20301603–20301614** (12 fresh clusters). Every seed is shared by both arms; run both seat assignments per arm (48 games). Balance arm order by seed parity and deterministically shuffle cluster order with `10740002`. One invocation; no retries or replacement. Mark `INVOKED_RETIRED` immediately before the first game. Change to `CONSUMED` only after exact coverage, terminal/adjudicated game rows, legal action/cap provenance, clock reconciliation, public-view privacy, summary, and closeout all pass. Otherwise preserve `INVOKED_RETIRED` with no strength inference.

Primary paired 95% interval: 20,000 cluster-bootstrap replicates, seed `10740001`, percentile interval. Persist turn and game progress durably. Replay views are limited to acting Mitsake public state/rack; no opponent rack or hidden future state. M1038 remains reserved and held, untouched. No champion default change; no NWL23 upload.

## Invocation

From `mitsake/`, only after successful preflight and freeze:

```powershell
./.venv/Scripts/python.exe scripts/m1074_simming_clocked_panel.py --pilot
./.venv/Scripts/python.exe scripts/m1074_simming_clocked_panel.py
```

Artifacts use the `M1074_*` prefix. The source freeze and seed ledger document the exact assets and disposition.
