# M1284: paired root sampling vs current champion on Macondo

## Question and arms

Does enabling the existing `pair_trial_samples` common-rack mechanism improve actual terminal match points at the current champion's depth1 6x4 budget? M1283's development gate was inconclusive; this fresh W/D/L comparison is a separate outcome-based estimand. Its results cannot revise the M1283 screen or its threshold.

- Control: current guarded champion, Rust NWL23, WESPA, six equity candidates, four depth1 legacy trials, `pair_trial_samples=False`.
- Candidate: identical settings with `pair_trial_samples=True`.
- Opponent: local Macondo Zig v1.0.8 `go auto`, SIU `macondo-tf`, four threads, one ONNX thread.
- Both engines request 2,000ms per decision. Mitsake uses four workers and 20ms reserve. The same 40 fresh seed clusters are played as 80 seat-swapped games/arm. Run control once, then candidate once; do not inspect outcomes between arms.
- Host: AMD Ryzen 7 PRO 8840HS, Windows x64. Freeze current runtime, native extension, Macondo binary, model/data and lexicon hashes before invocation.

## Integrity and clocks

Use the common 2,050ms maximum measured decision elapsed time for either actor, including wrapper/scheduling. Any overrun, invalid clock, missing trace, mismatched settings, incomplete arm, or replay failure stops inference and leaves the block `INVOKED_RETIRED`. Preserve durable panel progress and turn telemetry. Record actual per-game/per-arm thinking totals for both agents. No resume, replacement seeds, or rerun after any official game starts.

## Outcomes and decision rule

Primary: paired per-cluster candidate-minus-control match points, where each cluster is the mean of the two seat-swapped game points (win=1, draw=.5, loss=0); 20,000 paired cluster-bootstrap resamples; two-sided 95% percentile interval. Report W/D/L, mean spread, paired spread interval, and game-total SearchAgent/Macondo thinking time as supporting metrics.

The terminal strength signal passes only if candidate mean match-point delta is positive and its 95% interval lower bound is strictly above zero, with all integrity gates passed. A pass supports retaining the opt-in for further opponent evaluation only. **No champion default or promotion change is permitted from M1284.** Failure or inconclusive evidence closes this candidate for this Macondo profile; it does not alter the M1283 result.

## Seeds and artifacts

Reserve fresh block **20302867–20302906** (40 paired clusters; two seat-swapped games per cluster/arm) in `docs/plan/benchmark-seeds.md` before smoke or official invocation. Seedless preflight base is `12840802`, never an official seed. Run both arms' two-game smoke and independent integrity audits; freeze exact sources/dependencies and verify official output paths absent. Mark the block `INVOKED_RETIRED` immediately before control. Change to `CONSUMED` only after both official arms, both audits, and paired summary succeed.

Record raw panel/progress/turn files, exit/stdout/stderr, audits, source/dependency freeze, paired summary/results, and seed disposition. Never inspect terminal outcomes before both arms pass independent audit.

## Seedless-preflight amendment 01

The first control smoke used seed 12840801, completed two games, then failed its outcome-excluding audit because the M1284 settings validator looked for `search_candidates`/`search_trials` while the panel JSON schema records `candidates`/`trials`. Its artifacts are preserved under `M1284_smoke_control_*`; no outcomes were read, and no paired smoke or official game was started. Seed 12840801 is retired from further use. The validator now checks the recorded schema fields. Use fresh seedless base 12840802 under the `M1284_smoke2_*` artifact prefix. Official block, engine arms, strength criterion, and analysis remain unchanged.

The smoke2 control and paired arms each completed two seat-swapped games and passed independent legal/clock audits with zero integrity errors. Smoke2 is excluded from official analysis; no smoke outcome fields were read.

## Freeze-preflight amendment 02

The first official launch attempt stopped before invocation after source/dependency freeze attempt 01 because PowerShell `String.Split` made the reserved-row uniqueness check ambiguous. Both attempt-01 freeze JSON files are preserved. The launcher now checks uniqueness with ordinal `IndexOf`. No official output was created and the 20302867–20302906 block remains `RESERVED_NOT_INVOKED`; rerun the source/dependency freeze and output-absence check before invoking.
