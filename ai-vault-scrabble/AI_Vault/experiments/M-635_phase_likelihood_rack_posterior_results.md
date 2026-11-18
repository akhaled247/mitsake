# M635 collection failure disposition

**Date:** 2026-11-14. **Primary family:** Belief state, rack inference, hidden-information modeling (registered streak 2). **Disposition:** collection invalid/incomplete on a frozen helper failure; predictive hypothesis unadjudicated.

## Frozen procedure and failure

M635 preregistered 40 fresh NWL23 games against pinned Macondo v0.13.9 `SIMMING_BOT`, seeds 20270883-20270922, with a 12-second helper context, one helper thread, and a 7,200-second collection cap. It required all 40 games and specified that the first helper failure or panic retires the complete seed block. No replacements, retries, pooling, or selector changes were allowed.

The collector ran for 425.78 seconds and exited 1 during game 15 (seed 20270897). Fourteen games completed; the turn stream then records 21 turns of the failed game, for 373 rows across 15 seeds. The Macondo helper logged `context deadline exceeded` (`abdada-error`) and then panicked in `ai/bot.endGameBest` at `elite.go:166` with an empty-result index error. The complete helper traceback is preserved in the collection log. The panel JSON was never produced. The collector wrote an `INCOMPLETE` manifest with failure `panel exit 1` and preserved the partial turn stream and log.

This is an opponent-helper timeout/panic in the frozen collection process, not an observed failure of the rack-posterior mechanism. A read-only check of the pinned Go module source at `github.com/domino14/macondo@v0.13.9/ai/bot/elite.go` confirms `endGameBest` returns `seq[0]` after `Solve` without checking that the sequence is nonempty; that is the exact caller location in the panic trace. The trace alone does not establish why the solver returned an empty sequence after its context deadline. Although the turn stream schema carries Macondo rack telemetry for later scoring, M635's label-blind predictor and scorer were not run; no posterior calls, selected-state prediction vectors, Brier outcomes, or rack-label analyses were produced. The partial game outcomes were not analyzed.

## Integrity and disposition

- Implementation freeze: `M-635_implementation_freeze.json`, SHA-256 `10145fcdc90cc0107a29ccd014a8b8323feaec44d686cab21c9aec400911818a`.
- Collection manifest: `M-635_collection_manifest.json`, SHA-256 `aead8481274a00cee8f90cc59ec0c780c0a078b10678fbbbc416675b1e862023`.
- Preserved partial turn stream: `bench-external/M-635_macondo_simming_20270883_40games_turns.jsonl`, 373 rows / 403,176 bytes, SHA-256 `71e7a424ec89b9123bc20d2a88daea48fb0f32090b2e0c91fe8bf2037a80b1cc`.
- Preserved helper/panel log: `bench-external/M-635_macondo_simming_20270883_40games.log`.
- Panel output: absent because the helper process terminated before panel completion.

Retire the entire seed block 20270883-20270922, including the 14 completed games and partial seed 20270897. Do not run M635 prediction or scoring, retry collection, replace seeds, pool rows, or infer a Brier result. The rack-prediction hypothesis remains untested. No production, strength, default, champion, or EX-182 status changes. The Belief-state streak remains 2; the next substantive hypothesis must use another primary family under `RESEARCH-DIVERSITY-POLICY.md`.

## Reproduction and continuation

The failed collection command was `\.venv\Scripts\python.exe scripts\m635_collect.py` from `mitsake/`. Re-running is prohibited because the fixed block is retired. For the next hypothesis, first record a fresh three-family slate. Treat Macondo helper deadline/panic behavior as a collection reliability finding; any future panel must retain its registered timeout and stop/retirement rules unless a separately authorized preregistration changes them before new seeds are reserved.
