# M1072: budget96 and champion vs pinned Macondo SIMMING

**Status:** Prospective exploratory panel. No new game has started and no seeds are reserved yet. Run `mitsake/scripts/m1072_simming_clocked_panel.py --pilot` first; reserve the fresh block only if its seedless runner and source checks pass.

## Pinned policy and decisions

Opponent: Macondo v0.13.9 `SIMMING_BOT` (`macondo-elite`), repository commit `8a2a24b`, M964 context-bound helper SHA-256 `5fd165327903aefc617ace8c9d07820555e9a77ad222aad375589ed3fd898e54`, NWL23 KWG/KLV2 hashes from the source freeze. One worker, `GOMAXPROCS=1`, `MACONDO_BOT_DECISION_TIMEOUT_SEC=2.5`, and a 10 s helper hard/process watchdog. Go internal BestPlay time is diagnostic only; the charged clock is the outer wall around the same `agent.choose()` boundary for both engines, including helper startup/IPC/parse for Macondo. A process-watchdog expiry with no returned action is a distinct decision-cap forfeit; unexpected non-timeout helper failures abort the run.

Macondo ordinary SIMMING may return its best-so-far when the 2.5 s context cap stops simulation. Accept that move only when one metric record has positive completed `iters`, the helper's emitted `PLAY` matches rank 1 in `details`, and the move is legal. Record the context deadline as cap provenance. A missing result, invalid metric, rank mismatch, zero iterations, or illegal action is never replaced with a static play. For exact endgame and pre-endgame, accept only an un-cancelled solver result with one legal move. A context-cancelled exact/pre-endgame result with no proof is a distinct **decision-cap forfeit**; never coerce it into pass or static fallback. A non-deadline helper error or telemetry-integrity failure aborts the run and retires the invoked block without inference.

## Arms, clock and design

- Treatment: Rust depth 2, `equity4_score8_budget96`, 12 requested roots x 8 requested trials, 1200 ms rollout cap, max-score reply, legacy utility, exact threshold 6.
- Control: registered Rust depth-1 champion, equity pool, 6 roots x 4 trials, same 1200 ms per-decision rollout cap, max-score reply, legacy utility, exact threshold 6.
- Both engine arms and Macondo receive the same 60,000 ms cumulative charged choose-wall budget per side per game. Charge the full elapsed decision; if elapsed is greater than or equal to the actor's remaining clock, do not apply the action and award the game to the opponent. A no-result exact/pre-endgame decision cap is separately labeled and also forfeits the game.
- 12 fresh NWL23/WESPA seat-swap clusters, one seed per cluster, two games per arm per seed (48 total). Both arms share each seed and both seat assignments. Arm order is balanced by seed parity. Proposed fresh seeds: **20301579–20301590**; collision scan and registry reservation occur after pilot only. One attempt; no retries/replacements.

Primary: W/D points (win=1, draw=.5, loss=0) vs Macondo and paired budget96-minus-champion cluster point difference, 20,000 cluster-bootstrap replicates with fixed seed 10720001 and percentile 95% interval. N=12 is exploratory; no promotion or strength claim beyond this opponent/configuration. Spread on non-forfeit games, per-side charged clock, whole-game wall, cap outcomes, fallbacks, exact failures, completed depth-2 work, and replayable public decision views are supporting evidence.

Persist each turn event and each complete game durably. Capture only the acting Mitsake public view/rack; never split bag contents from opponent rack. A clock-forfeit/error event includes the public pre-move view when available and marks any selected action unapplied. Audit exact seed/seat coverage, legal applied moves, rank-1 provenance for accepted capped SIMMING decisions, bilateral charged clock totals, and replay privacy before marking seeds CONSUMED. M1038 remains held and untouched; failed EX043 blocks remain retired; no NWL23 data leaves this machine.
