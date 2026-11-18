# M695 disposition: compute-capped minimax-regret reply selection

**Date:** 2026-11-16. **Primary family:** Opponent action or reply policy (family streak 1 after M694 Search). **Status: FEASIBILITY GATE FAILED; no competitive data or strength result.**

## Hypothesis and implementation

M695 preregistered live root selection by the frozen M673 minimax-regret rule over `max_score`, `score_top3_uniform`, and `equity_softmax_all`, against the same max-score depth-2 SearchAgent under a 6,000 ms decision cap. The M673 regret selector is unchanged. The online treatment samples shared hidden-rack worlds and evaluates every action/model in complete batches, retaining a legal static-equity fallback. M695 also added an opt-in `reply_eval="minimax_regret"` hook and per-turn policy counters. No default, champion, EX-182, or official rung was changed.

## Correctness and local runtime evidence

Focused Tier 1 tests passed 9/9 after the online adapter and native evaluator were built in the repository virtual environment. The final source freeze is `M-695_runtime_freeze_retry5.json` (file SHA-256 `4576c142923c243421c56a33b32539949c3ced6d8050335e70c89a00b7fff380`; embedded aggregate `aefd166f00f51bb4cd23666fd151b138a8b131f2aa321af2535335d8c01f1431`).

The final local pilot used 17 eligible reachable NWL23 roots from seeds 6951051-6951054; control and treatment both returned legal moves on all 17. All 17 treatment roots used the registered 12-action support. Sixteen of 17 treatment decisions completed at least one full three-model batch (94.12%, above the frozen 90% minimum); p99 and maximum decision deadline overruns were 0 and 56.80 ms, respectively (both within 250 ms). Treatment median wall time was 5,536 ms versus 558 ms for control, under the same 6,000 ms cap. This is local runtime feasibility evidence only.

However, the registered 600-second total pilot cap was exceeded: final elapsed time was **601.92 seconds**. This is a hard gate failure; do not treat the pilot as passed. The repeated runtime pilot attempts also exposed and repaired several protocol issues (exact-endgame roots, oversized `equity_score_union` support, no-play roots, and a stale seed constant); every affected local seed block is retired and its partial artifacts preserved. The final pilot seed block is also retired. The final JSON reports `complete=true` for paired decision coverage, but that does not override the separate elapsed-time cap.

## Disposition and restrictions

M695 stops before Macondo collection. No M695 external seeds were reserved or consumed; the next fresh Macondo seed remains 20296418. The minimax-regret strength hypothesis is **unadjudicated**; no strategic or strength inference follows from the local pilot. Do not repeat the final local run or use any M695 local roots for tuning. Preserve all source freezes, partial JSONL attempts, final runtime logs, and amendments as research evidence.

Retired local seed frames: 6951001-6951004, 6951011-6951014, 6951021-6951024, 6951031-6951034, 6951041-6951044, and 6951051-6951054. Several attempts were stopped before a full JSON report; the final frame's one-shot result remains in `M-695_runtime_pilot_final.json` and `.jsonl` (JSON SHA-256 `22c745a0086687183a582e6161a197b4626448bb03d6dd3c1bc342c8dabfdd19`; JSONL SHA-256 `12754a7a07e4bab7c53ebf70a1595ed3fe552adc86114fa7c817d700061d6d7f`).

## Reproduction

Focused correctness: from `mitsake/`, `.venv/Scripts/python.exe -m pytest tests/test_robust_reply_online.py tests/test_robust_reply_policy.py tests/test_robust_reply_diagnostic.py -q`.

The final local pilot command was `.venv/Scripts/python.exe scripts/m695_runtime_pilot.py --output ../ai-vault-scrabble/AI_Vault/experiments/M-695_runtime_pilot_final.json`. Do not rerun it; its local seed frame is retired.
