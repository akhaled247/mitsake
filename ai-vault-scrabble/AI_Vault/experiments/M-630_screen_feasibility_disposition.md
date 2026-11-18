# M630 screen feasibility disposition

**Recorded:** 2026-11-14. **Status:** screen infeasible; no strength inference.

The frozen two-arm screen exceeded its 7,200-second combined deadline. The collector completed Arm A and started Arm B, then raised `TimeoutExpired` after 7,200.031 seconds. Arm B did not complete. The manifest is `INCOMPLETE`; the paired analyzer was not run. No spread, win-rate, move, or per-game outcome from either arm was opened. The partial outputs are retained as sealed protocol-failure artifacts and must not be analyzed or pooled.

## Feasibility diagnosis

The M630 preregistration set `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`. In the frozen source, `scrabble_engine.macondo_opponents.cgp_bot_timeout_seconds` converts this environment value directly to seconds. Recent M626 and M629 panels used 12 seconds; M626 completed 100 games per arm in 6,155.93 seconds under its 1,200ms/8-trial search court. M630's 6,000ms/64-trial court is heavier, but a 1,200-second per-response allowance is a major runtime mismatch with the recent 12-second court. This is a plausible feasibility cause, not a proven causal attribution and not an algorithm result.

The M630 hypothesis is **unadjudicated**. The timeout does not falsify or support score-margin-conditioned CVaR. The original screen seeds 20270773-20270777 are retired; conditional seeds 20270778-20270787 were unused and are also retired under the preregistered timeout rule. Do not rerun, replace, pool, or inspect these outcomes. No default, champion, or EX-182 change.

## Preserved artifacts

- Frozen screen: `M-630_screen_freeze.json`, SHA-256 `98728949b0a6ed5eee21ec429d1eec8edf7548ad13ce75097ef3f64f5ad65cce`.
- Collection manifest: `M-630_screen_collection_manifest.json`, SHA-256 `fe5119334727e8a0e4f161caa269bd3225b896dea0db49c158b98ebfd663fb69`.
- Arm A artifacts are listed and hashed in that manifest. Its panel output exists because the subprocess returned successfully; contents remain unopened.
- Arm B partial turn stream: `bench-external/M-630_screen_margin_cvar25_20270773_5games_turns.jsonl`, 62,801 bytes, SHA-256 `b5e6cf01903ed4828c5948093eaf85d18052ecfed5cc14822229de8db3bd9e31`.
- Arm B log: `bench-external/M-630_screen_margin_cvar25_20270773_5games.log`, 0 bytes, SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.
- No Arm B panel JSON exists. All spawned Macondo and panel processes were confirmed stopped after the deadline.

The original freeze and collector source remain unchanged. Reproduction of the failure classification: `python scripts/m630_collect_margin_cvar_panel.py screen`; it refuses to overwrite the existing freeze, manifest, and output files.
