# M764 preregistration: block-aggregated late-state allocator timing

**Status:** preregistered before implementation or measurement. This is a measurement-resolution replication; no strength or production claim.

## Question and hypothesis

M763's late-state wall ratio was near parity (1.030 geometric, 13/24 states slower), and CPU ratios varied with order because per-decision CPU increments were quantized at 31.25 ms. M764 uses repeated blocks to reduce clock quantization and timing noise. The question is whether paired allocation has a real late-state CPU or wall cost when measured over longer, counterbalanced blocks.

Hypothesis: if M762's late CPU increase reflects intrinsic allocator cost, paired/uniform block-level CPU ratio and wall ratio will both exceed 1, with at least 60% of fixed states favoring uniform. Otherwise classify the late-cost explanation as unsupported by these controlled measurements.

## Frozen procedure

Generate 24 deterministic NWL23 trajectories from `Game.new(seed=940000..940023)` using the same max-immediate-score legal policy and stable candidate-ID tie-break as M762/M763. Capture each state at ply 20; retain any missing/ended trajectory without replacement. For each exact full state, run two blocks of eight fresh decisions per allocator: block A uniform then paired; block B paired then uniform. Restore the identical state before every decision and use the same search seed within paired uniform/treatment calls. Measure total wall and process CPU around each eight-decision allocator block, rather than differencing a single short call. Store individual decision telemetry and the aggregate block times.

Both allocators use the frozen 16-worker, first-12-root, 96-full-evaluation, depth-2 setup, 6000 ms cap, NWL23, score/max-score legacy transition, and spread objective. Warm runtime outside the sample. Require at least 16 states with all four blocks valid.

Primary statistic: for each state, geometric mean of the two block-level paired/uniform CPU ratios; aggregate by geometric mean and median across valid states, plus count above 1. The wall statistic is parallel and separately reported. Also report block-order effects, individual decision timing distributions, action agreement, and complete worker/root integrity. Descriptive only; no p-values or strength inference.

## Integrity and decision rule

Every one of the eight decisions per arm/block must use identical ordered roots (12), complete 96 full evaluations, no fallback/cap, correct visit schedule, 16 workers summing to 96, and a legal action. If any call fails, retain the state and mark the full state block invalid. Do not retry or replace. Support intrinsic late allocator cost only if CPU and wall state-level geometric mean ratios both exceed 1 and at least 60% of valid states favor uniform. Otherwise reject this explanation for now and investigate game-path or other end-to-end costs.

No production code/default change, promotion, or strength claim follows.

## Reproduction

Freeze source/native/lexicon/host and run `mitsake/.venv/Scripts/python.exe mitsake/scripts/m764_late_block_timing.py --out ai-vault-scrabble/AI_Vault/experiments/M-764_measurements.json`.
