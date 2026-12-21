# M-996 — 16× search-trial budget paired strength screen

**Status:** PREREGISTERED DEVELOPMENT SCREEN; no games invoked.  
**Purpose:** test whether using more of Mitsake’s available decision budget improves real play, and capture actual Mitsake decision positions for follow-up diagnosis. This is not a champion-promotion or confirmatory-strength experiment.

## Motivation and hypothesis

M-966 compared the frozen depth-1, 6-candidate × 4-trial Mitsake package with pinned Macondo v0.13.9 SIMMING_BOT at a 2,500 ms per-decision ceiling. Its verified outcome analysis reported 0–0–200 W-D-L and mean Mitsake-minus-Macondo spread −393.4 (95% CI [−406.92, −379.88]). Mitsake’s geometric total decision-wall ratio to Macondo was 0.00465. M-966 did not capture turns, so it cannot identify the choices behind the losses. Its seeds 20299575–20299674 are retired and will not be reused.

**Hypothesis:** increasing root trials from 4 to 64 while retaining six candidates, depth-1 legacy rollout, and the same 2,500 ms decision ceiling will reduce sampling error and improve competitive outcomes. The M-966 time ratio makes additional search plausible; it does not establish that more trials will improve move quality.

## Arms and one treatment difference

| Setting | Baseline | Candidate |
|---|---:|---:|
| Search engine | Rust | Rust |
| Candidates | 6 | 6 |
| Trials per candidate | 4 | 64 |
| Rollout depth / utility | 1 / `legacy` | 1 / `legacy` |
| Reply evaluation | `max_score` | `max_score` |
| Total decision deadline | 2,500 ms | 2,500 ms |
| Exact endgame tile threshold | 6 | 6 |
| Workers | 1 | 1 |

The 16× trial-count increase is the only intended engine-setting change. Both arms use the exact frozen M-966 engine sources and the same rebuilt native extension. No production default changes.

## Match protocol

- Opponent: Macondo v0.13.9 `SIMMING_BOT`, `macondo-elite`, with the M-966 pinned CGP helper. Require exact hashes recorded in the M-996 freeze.
- Lexicon/rules: local NWL23, WESPA/double-challenge, legal moves only. The NWL23 text, KWG, and KLV2 remain local.
- Host: AMD Ryzen 7 PRO 8840HS, 8 cores / 16 logical processors; Windows 11 Pro build 26200. Same host and paths for both arms.
- Clocks: both engines receive a 2,500 ms per-decision wall ceiling. `MACONDO_CGP_BOT_TIMEOUT_SIM=600` is a helper watchdog only, not thinking time. Set Mitsake, Macondo simulation, and Go workers to one.
- Run 20 seed clusters, each with two seat-swapped games, **40 games per arm**. Baseline and candidate use the same seed block and identical game-index/seat mapping. Run the complete baseline arm first and candidate arm second, with no other benchmark process running. Do not inspect either arm’s outcomes until both have completed and passed integrity.
- Capture per-turn public board state and Mitsake’s acting rack only on Mitsake decisions. Do not capture Macondo’s rack. Do not enable root decision diagnostics; keep observer overhead limited to the established flushed turn stream.
- Preserve per-game Mitsake full-decision wall, Macondo BestPlay wall/CPU, helper trace, seeds, scores, and terminal status. The M-996 wrapper verifies the frozen M-962 wrapper and retains its helper/timing checks.

## Seeds and one-shot rule

Reserve the fresh 20-cluster block **20301075–20301094** in `docs/plan/benchmark-seeds.md` as `RESERVED_NOT_INVOKED` before any game. The block is shared by both arms. Transition it to `INVOKED_RETIRED` immediately before launching the first baseline game. Mark `CONSUMED` only after both arms, the integrity checks, and the paired summary artifact all succeed. Any failure retires the entire block; no retries, replacements, or partial strength analysis. M-966/M-967 and all later retired/reserved blocks remain untouched.

## Integrity and frozen analysis

Before invocation, verify the source and native-extension freeze, wrapper/reference hashes, Macondo/helper/KWG/KLV2 hashes, lexicon path, worker/clock environment, output absence, and exact seed collision audit. Stop before the first game on any mismatch.

After both arms finish, require exactly 40 complete legal games per arm, 20 identical seat-swapped seed clusters, final integer scores, finite spread and positive Mitsake decision-wall totals, complete turn telemetry, helper trace integrity, no truncated games, and identical runtime provenance except the registered trial count and arm-specific output paths. If any gate fails, do not analyze outcomes.

Primary exploratory comparison: for each seed, average the two seat-swapped game spreads within each arm; report the 20 paired candidate-minus-baseline cluster differences, their mean, SD, SE, and two-sided 95% Student-t CI. Also report final-score W-D-L and paired match-points difference with its interval. Report actual whole-game Mitsake decision-wall totals and the paired candidate/baseline geometric ratio with one-sided 95% upper bound. Report Macondo BestPlay time/CPU separately. Do not substitute spread-sign for final-score W-D-L.

**Prospective advance-to-confirmation screen:** only after integrity passes, advance this unchanged candidate to a separately preregistered fresh-seed confirmation if (a) mean paired spread improvement is at least +8 points/game, (b) the two-sided 95% CI lower bound for paired spread improvement is above 0, and (c) mean paired match points improve. This 20-cluster screen alone is exploratory, does not establish a Macondo hurdle, and cannot promote defaults or support a paper claim. Report decision-time changes regardless of strength direction; there is no post-result clock gate.

## Position diagnosis limits

The local M-996 turn analyzer ranks negative spread movement from one Mitsake decision through the opponent reply to Mitsake’s next decision. This is descriptive observed-play attribution, not counterfactual regret or a causal estimate of move quality. Review the captured board/rack/move positions to select a distinct next hypothesis; do not tune or validate on those same positions. Top-loss selection is post-hoc and selection-biased. No decision-level claim follows from the ranking alone.

## Frozen artifacts and commands

- Panel wrapper: `mitsake/scripts/m996_paired_panel.py`; reference wrapper SHA-256 `01c35edf2e741215e23d90d53845d2786d652d3e7e1bd8113b2b3e4d96e9de1a`.
- Paired analyzer: `mitsake/scripts/m996_paired_strength_analysis.py`.
- Turn analyzer: `mitsake/scripts/m996_turn_diagnostic.py`.
- Synthetic focused checks: `tests/test_m996_paired_panel.py`, `tests/test_m996_paired_strength_analysis.py`, `tests/test_m996_turn_diagnostic.py`; 40 passed on 2026-12-12.
- Freeze manifest and arm launcher must be written and re-hashed before seed invocation. Panel outputs and turn JSONL stay under `AI_Vault/experiments/` and local.

