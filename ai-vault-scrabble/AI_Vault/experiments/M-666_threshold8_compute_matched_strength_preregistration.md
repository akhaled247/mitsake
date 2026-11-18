# M666 preregistration: threshold-eight exact-endgame direct strength test

**Date:** 2026-11-16, after M665's oracle-feasibility disposition and before M666 seed reservation, source freeze, or panel outcomes.  
**Primary family:** Search structure and endgame solving (substantive streak 2).  
**Secondary family:** Compute allocation.  
**Scope:** One fresh paired strength diagnostic. No production/default/champion change and no official EX-182 promotion claim.

## Hypothesis and causal mechanism

At bag-empty positions with seven or eight combined rack tiles, allowing the existing native exact endgame solver to run may improve Mitsake's decisions enough to increase competitive spread against Macondo. Because exact solving consumes time that would otherwise be available to rollouts, the candidate is the complete threshold-eight decision policy under a shared fixed decision deadline, not an unbounded solver in isolation.

M665 established that its Python exact-regret oracle could not evaluate the captured roots within the development budget. It did not evaluate valid action regrets and did not falsify this playing-strength hypothesis. M666 uses a distinct, direct game-strength endpoint and fresh seeds. The threshold-eight treatment is frozen as-is; no tuning based on M665 actions, root results, or held-out values is allowed.

## Arms and court

Both arms use pinned Macondo v0.13.9 `SIMMING_BOT`, NWL23, the same fresh seeds, seat-swap pairs, Mitsake Rust E4+S8 settings, and a 2,000ms total decision deadline with a 50ms reserve and cooperative move-generation deadline. The only strategic change is `--search-exact-endgame-tile-threshold`:

- **Control:** threshold 6.
- **Treatment:** threshold 8.

Shared search settings: depth 2; 8 requested trials; 12 candidates; 1,200ms rollout cap; `equity4_score8_budget96`; uniform rack model/allocation; max-score replies; legacy utility and transition; spread objective; flat clock; score-sacrifice guard as in M595; exact root order 0; no completed-action preservation. Warm native search before timing. Both arms use the same explicit deadline settings; this is a compute-matched diagnostic court, **not** the frozen official EX-182 court because EX-182/M595 has no total-decision deadline.

## Seeds, pairing, and one-shot policy

Reserve 20 seed groups: **20296028-20296047**. For each arm run 40 games with `--seat-swap-pairs`: adjacent games share each seed and assign Mitsake to opposite seats. Use the same seed set and pairing procedure in both arms. Aggregate each seed's two `spread_search` values to one seed-cluster mean, then compare treatment minus control across 20 matched seed groups. Preserve ordinary rack assignment (do not enable `--preserve-agent-racks`). Run control and treatment once, sequentially, with output-isolated JSON, turn logs, stdout logs, and frozen source/runtime hashes. Combined wall cap is 7,200 seconds. Any launcher, integrity, timeout, illegal move, missing game, or pairing failure retires the full seed block; no replacement, retry, pooling, or interim outcome analysis.

## Estimand, analysis, and gate

Primary estimand: mean paired seed-cluster difference in Mitsake spread, `treatment - control`, where each cluster is the mean over its two seat-swapped games. Report a two-sided paired Student-t 95% confidence interval over the 20 seed-cluster differences (df=19), plus all per-seed values. Report win/draw/loss, spread, decisions, total and per-decision runtime, exact-solver activations, fallback/timeout/illegal counts, cap overruns, and full panel integrity separately for each arm.

The diagnostic passes only if both panels have exactly 40 completed games, all 20 paired seeds occur twice per arm with complementary starting seats, all required frozen court fields match, no illegal/truncated/missing-fallback game occurs, no total-decision overrun occurs, and the paired mean is at least **+8 spread points** with the 95% interval lower bound greater than zero. Any other valid outcome is inconclusive or evidence against advancement as appropriate. No interim looks or alternate metrics may replace the primary gate.

A pass demonstrates only a candidate strength signal versus this Macondo configuration under the bounded diagnostic. It does not clear the official rung-13/EX-182 gate, because the explicit deadline changes the court. Any official promotion claim requires a separately preregistered comparison on the unchanged EX-182 court and its existing advancement rules.

## Falsification and validity conditions

The practical hypothesis fails its registered advancement gate if the paired mean is below +8 or its lower confidence bound is not above zero. Integrity failure, compute mismatch, treatment overruns, or solver/fallback defects invalidate strength inference rather than count as a strategic loss. A positive mean without the interval/materiality gate is not verified improvement. M665 states, M665 panel/game seeds, M595 seeds, and any prior development data are excluded.

## Reproduction

The commands, source hashes, native extension, lexicon, Python environment, Macondo executable/data, and output paths are recorded in `M-666_implementation_freeze_retry1.json` (which supersedes the two preserved freezes under `M-666_freeze_correction_amendment.md` and `M-666_freeze_correction2_amendment.md`). The one-shot frozen runner is `mitsake/scripts/m666_run.py`; the paired analyzer is `mitsake/scripts/m666_analyze.py`. Run `mitsake/.venv/Scripts/python.exe mitsake/scripts/m666_run.py` from repository root, then wait until both panels finish and audit hashes/integrity before opening comparative outcomes.
