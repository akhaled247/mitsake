# M1259: common-world adaptive allocation vs independent 6x4 roots

Date: 2026-12-21

## Question

On frozen, outcome-blind development positions, does pairing the four initial opponent-rack samples across all six roots and spending one fifth shared sample on the top three roots improve root choice value over four independent samples per root, with at most 5% additional wall time?

This tests a different use of the M1253 clock slack than uniform extra trials. M1258 found no game-strength gain from 6x64 at roughly 12x game-total SearchAgent time. The selective treatment has the existing native `pair_trial_samples` implementation and uses 27 reply evaluations versus 24 in control.

## Frozen development data and arms

- Use the 12 M1126 control-trace positions already selected outcome-blind by M1254: four early, four middle, four late. Reconstruct only each SearchAgent public view; do not read game result fields.
- Control: native SearchAgent, six equity roots, four independent trials/root, score-sacrifice guard enabled.
- Treatment: same roots, utility, guard and base work; four common opponent racks across all six roots, then one additional common rack for the top three roots (`pair_trial_samples=true`, `pair_trial_extra_roots=3`): exactly 27 completed root-world evaluations.
- Run 16 paired choice seeds per position for each policy. The same seed is used for the paired control/treatment choice. Keep inference seed block 125903021 for choice sampling.
- Evaluate the selected actions using 32 newly generated common racks per position, separate from both choice arms. Reference seed 125903121; native depth-2 `legacy` value, same shared rack worlds for both selected actions.
- Both policies use the Rust backend, four-worker environment, 2,000 ms decision limit, cooperative root generation and 20 ms reserve. No full games or official match seeds.

## Metrics and prospective gate

Primary: treatment-minus-control independent depth-2 value per view, averaged over the 16 paired action selections and 32 reference worlds. Estimate a two-sided 95% hierarchical bootstrap interval with 20,000 resamples, independently resampling positions, choice replicates and reference worlds; bootstrap seed 125903221. Advance only if the lower interval bound is above zero.

Also report legal action rate, changed-choice rate, completed work (24 vs 27), per-decision wall time and treatment/control geometric mean wall ratio. Any illegal action, incomplete work, deadline overrun, or geometric mean wall ratio above 1.05 fails the efficiency screen. The screen permits only a new external-strength preregistration; it cannot change a champion default or support a game-strength claim.

Keep the six-root pool, 16 repetitions, 32 reference worlds, bootstrap rule and thresholds unchanged after results. Record hashes of every source trace used. Do not invoke or reuse M1250's reserved official seed block 20302659-20302682.
