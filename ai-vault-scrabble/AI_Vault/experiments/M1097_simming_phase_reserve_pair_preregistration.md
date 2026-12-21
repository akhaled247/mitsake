# M1097 phase-aware SIMMING feasibility pair

Status: prospective before seed reservation. One fresh seed, two seat-swapped games; feasibility only, no strength inference.

## Arms and clock

Compare current Mitsake champion against pinned Macondo v0.13.9 `SIMMING_BOT` using the M1097 phase-aware decision policy. Each actor receives an equal 60,000ms cumulative game clock. Charge full measured outer `choose` wall, including helper startup and the fallback call. The Macondo actor uses one simulation thread; Mitsake uses one configured search worker. Report resource differences and total thinking wall.

On ordinary turns, SIMMING receives `min(2.5s, remaining actor clock - 0.5s)` with positive cap. Ordinary capped choices are usable only with positive completed iterations, legal emitted rank-1 action, and exactly one metric. When Macondo classifies a turn as exact endgame, cap the proof attempt at `min(20s, remaining actor clock - 15s)`. Accept its move only with uncancelled telemetry and independent legality. If no exact slice is available or context cancellation occurs, discard that candidate and invoke `SIMMING_BOT_NO_EG` as a separately timed static legal fallback. Macondo v0.13.9 source defines this fallback as `GenerateMoves(1)[0]` when endgame solving is disabled; record it distinctly, never as completed search or exact proof. Any fallback failure or cumulative clock exhaustion is a forfeit; no pass substitution.

## Outcomes and integrity

Primary report: W/D/L in each seat and operational forfeits. No statistical strength claim from two games. Persist each game and every turn before continuing, with actor-only decision-start public views, move/action mapping, exact proof/cancellation/fallback provenance, and per-actor charged milliseconds. Independently replay every completed move for legality, board/scores/bag continuity and view privacy. Reconcile bilateral cumulative totals to event sums. Both games must reach terminal or frozen clock adjudication. Any integrity failure means no competitive inference and the invoked seed remains retired. Only after full coverage and successful summary, mark the fresh seed CONSUMED. M1079's old cap/forfeit result remains unchanged; M1038 remains held.

## Readiness evidence

Before reservation, require M1097 ordinary 2.5s completed-work legality, the uncancelled legal exact proof on the frozen 14-tile close-score archived view within 20 seconds, legal static fallback evidence, pinned asset and helper hashes, runner lifecycle/no-output checks, and no seed collision. Then reserve exactly one fresh seed for the seat-swapped pair.
