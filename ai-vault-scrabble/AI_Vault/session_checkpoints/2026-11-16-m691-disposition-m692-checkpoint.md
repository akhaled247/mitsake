# M691 disposition / M692 continuation checkpoint

## Mission status

- Current global champion/default remains guarded legacy Rust depth-1 6x4. No ladder, Macondo strength, production, default, champion, or EX-182 change.
- No commits, pushes, resets, or cleans. Preserve the repository's extensive preexisting dirty state.
- User requests no routine chat updates; repository records are current. Single-agent work only.
- `docs/spec/RESEARCH-DIVERSITY-POLICY.md` applies. M690/M691 are consecutive substantive Compute allocation experiments; streak=2. M692 is preregistered as a different primary family, Belief state, and starts streak=1.

## M690 disposition

Tier 1 passed 15/15. Freeze SHA `a0c494e7c1bf25e8031818027e215f5c781fae4b84a4f88f29f13ba0085c8834` included the actual native `.pyd` (SHA `c177a760de1ef942af51d2299ac4f5087d906e646afa82c4325f1bc464b16a8b`) and verified. Pilot seed block 6901101-6901300 was collected once: 12 eligible public roots, 4 per phase, no hidden rack/order or outcome serialization. The first parent worker hit the frozen 30s cap at 30,027.3ms; 0/12 roots completed. No selector, reward, or reference mean persisted. The full pilot block is retired; development/heldout were never reserved. The PSSH quality hypothesis is unadjudicated due feasibility failure. Preserve `M-690_runtime_preflight.json`; do not rerun or tune on pilot roots.

## M691 disposition

Tier 1 passed 6/6; implementation freeze SHA `b1d93d853748e64e201d9e997c11c49104b213afd8c715d5186eeb79b1b40588`. Development synthetic gate used 500 replicates per four laws. VOC stopped after mean 8.104 vectors, but regret vs uniform-128 increased by +0.3822 (95% paired CI [+0.3443,+0.4215]), failing the +0.25 margin. The fixed estimator/threshold is rejected. Heldout remained unopened. Discrete-law posterior-best Brier was 0.1015, passing its cap. No Scrabble positions or seeds used. Do not tune this method on M691 development outcomes.

## Active M692 hypothesis

Preregistration: `experiments/M-692_exact_low_bag_local_prediction_preregistration.md` plus amendment 01. Compare the corrected exact low-bag opponent-rack composition posterior to 64-particle T6/gamma=1 and uniform unseen composition on fresh local NWL23 RandomAgent games. One eligible low-bag post-opponent-play transition per game; require at least 20 distinct groups. Exact/control inference caps are 1,200ms/500ms; at least 75% of states must have both updates complete, with no exact call above 2s. No source seeds have been reserved. M680's Macondo helper partial event stream contains labels and remains sealed/retired; M680 seeds/outcomes and M642/M676 heldout data are forbidden.

### Immediate next actions

1. Audit the exact predictor dependencies and the M680 local runtime collector. Confirm hidden rack labels are not available to the predictor and a deterministic fresh-seed replay can release only the selected rack composition after the prediction artifact hash is frozen.
2. Implement a new public-only collector, prediction freeze, separate one-shot label release/replay, and scorer for M692. Do not modify frozen M680/M679 artifacts or read sealed labels.
3. Add focused correctness/integrity validation, preregister any needed protocol detail before outcome generation, and freeze source/native/lexicon/runtime inputs.
4. Only after freeze and seed-ledger collision check, reserve the 40 local seed block; run one collection attempt and one prediction pass. Freeze predictions before label release. Require the preregistered 20-group minimum before opening labels.

M692 preregistration already defines the Brier estimand, paired game-cluster interval, data integrity, group floor, and advancement/evidence-against rules. If any implementation detail changes those rules, amend before collection. No Macondo seed or strength-panel reservation is authorized.
