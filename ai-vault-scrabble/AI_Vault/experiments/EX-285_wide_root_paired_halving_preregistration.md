---
title: EX-285 adaptive allocation over wider root support
agent_load: default
---

# EX-285: wider root support with paired sequential halving

## Rationale and hypothesis

This is an established-method integration under the current integration-efficiency mission. EX-284 found that requested width 24 increased Macondo reference-move inclusion from 20/24 to 22/24, but uniform 8-trial sampling selected one fewer reference action than the 12-root/16-trial control (11/24 vs 12/24). EX-757's serial paired-halving screen showed a promising but underpowered spread signal and fewer cap/fallback events; EX-760 did not confirm a strength or efficiency gain for its parallel implementation. These are distinct prior results, not pooled evidence.

Hypothesis: over the wider `equity_score_union` support, exact-budget paired sequential halving will better retain and sample promising roots than uniform 8 trials per root, improving action agreement with pinned Macondo v0.13.9 `SIMMING_BOT` at matched root work and process CPU. The proposed causal mechanism is to retain the wider action set while directing later common-world samples toward leading candidates. This local policy-reference comparison is not a strength claim.

## Treatment and control

Both arms use Rust, serial execution, depth-2 rollouts, `equity_score_union`, spread utility, uniform rack sampling, exact-endgame threshold 6, 6,000ms per-decision depth-2 cap, and the same initial search seed per state.

- Control: requested width 12, uniform 16 trials per candidate.
- Treatment: requested width 24, new opt-in wide-support paired sequential halving, exact total budget equal to `actual_ranked_root_count * 8` trial slots.

The treatment must keep the full ranked width-24 union (normally 30-48 roots), not truncate it to 24. Before any search or Macondo action, count actual `R12` and `R24` on the fresh states and require aggregate `sum(R24*8)/sum(R12*16)` in `[0.95,1.05]`. The halving schedule must allocate exactly `R24*8` root-trial slots for every possible actual root count in the frozen support range; each active candidate receives the same number of shared-world trials within each stage. No schedule or parameter changes are allowed after inspecting the cohort's agreement outcomes.

Measured aggregate Mitsake process CPU ratio is a separate hard gate in `[0.95,1.05]`. Persist candidate visits, completed depth-2 and fallback trials, cap hits, worker count, wall time, and CPU for both arms. Report reference-move support separately from selected-action agreement.

## Correctness and feasibility tier

Before labels are invoked:

1. Add a separately named opt-in allocator without changing existing allocator behavior or defaults.
2. Verify its integer stage schedule on candidate counts 30-48 at 8 trials/root: positive per-stage rounds, active sizes following ceil-halving, exact total budget, deterministic schedule, and no panic/overflow. Include parity fixture coverage for the existing 12-root/8-trial schedule.
3. Verify the treatment ranks and retains the complete width-24 `equity_score_union`, and that reported per-root visit totals equal the schedule absent caps.
4. Build the Rust extension and pass the seedless preflight. Reject and stop before position generation if any check fails.

## Fresh local positions and resource bounds

Use ten independent local Greedy-vs-Greedy state-generation labels **2850101-2850110**. Capture at most one early state (bag count 20-45) and one late state (bag count 2-14, bag plus opponent rack >8) per game, for a target of 20 states. Require all 20 across 10 clusters and at least eight in each stratum. No replacement labels, changed strata, or position reuse. Retire the whole label range after any invocation.

Capture cap 240 seconds; total parent cap 1,200 seconds; Macondo decision timeout 15 seconds and outer timeout 20 seconds. All work and NWL23 assets stay on this host. Use pinned Macondo v0.13.9, one SIMMING thread and deterministic per-state seed. No official match seed, cloud transfer, full competitive match, promotion, or default change.

Freeze code, helper/data/lexicon hashes, source positions, root counts, runtime/host, commands and arm settings after capture and before outcome decisions. Persist state hashes, helper stdout/stderr digests, legality/invariant results, and all resource/search telemetry. Stop on first integrity or helper failure; quarantine incomplete outcomes.

## Analysis and decision rule

Primary metric is paired action agreement with Macondo. Report counts/rates overall and by stratum. The uncertainty unit is source-game seed; compute a paired cluster bootstrap with 10,000 repetitions and frozen RNG seed 28599999.

Advance only to a separately preregistered competitive development screen if both resource gates pass, treatment gains at least 3 of 20 agreements (15 percentage points), and the 95% cluster interval lower endpoint is above zero. Otherwise close as unsupported or inconclusive. Do not tune/retest on these positions. Agreement is not an oracle or strength result.

## Reproduction

From `mitsake/`:

```powershell
& '.venv/Scripts/python.exe' scripts/ex285_wide_root_paired_halving.py --preflight
& '.venv/Scripts/python.exe' scripts/ex285_wide_root_paired_halving.py --fixture-check
& '.venv/Scripts/python.exe' scripts/ex285_wide_root_paired_halving.py --execute
```

