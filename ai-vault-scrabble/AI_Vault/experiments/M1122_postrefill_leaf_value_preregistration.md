# M1122 post refill rollout leaf value: schema aligned predictive screen

## Hypothesis and scope

M1121 rollout leaf value showed no W/D improvement and lower mean spread. Its training rows encoded the actor's retained pre refill leave, but native inference encoded that actor's post refill rack. M1122 tests whether training the same fixed compact evaluator on the actual nonterminal post action rack improves held out terminal value prediction. This is a local predictive screen only: it cannot establish playing strength or authorize a champion default.

## Frozen implementation

- Keep M1121's fixed 1301 input, 32x32 ReLU MLP, scalar residual plus three W/D/L logits, fixed optimizer, 12 epochs, and fixed initialization seed. Do not tune architecture or optimizer on validation or held out data.
- Version the feature schema as `m1122-board-letter-rack-phase-v1`. Board, scores, bag, phase, and move kind use the M1121 encoding. Replace the retained-leave multiset with the complete rack held by the actor who just moved, after refill.
- Generate self play with the M1121 policy mixture and NWL23 locally. After applying each action, record the actor's actual rack, board, scores, bag, and action kind. Exclude terminal afterstates because the leaf evaluator is never called after exact terminal completion.
- Labels remain actor-relative terminal margin minus current actor-relative margin and terminal W/D/L. All positions from one game stay in one partition. Train-only standardization.

## Fresh data and immutable split

- Train: seeds 112200000–112200599 (600 games).
- Validation: seeds 112201000–112201119 (120 games).
- Held out: seeds 112202000–112202199 (200 games).
- Excluded implementation smoke: seed 112209999; never enters any partition or metric.
- The three blocks are disjoint from M1121's 112100000, 112101000, 112102000, and 112103000 blocks. They are local self play data seeds, not match seeds.
- Freeze generator source and NWL23 hash before the first game. Persist raw game rows, per game split, exact seeds, source hashes, and completion status. No partial game may enter a partition.
- Smoke output is `experiments/M1122_smoke_112209999.jsonl`; it must contain one complete legal game, nonterminal rows only, and rack sizes from zero through seven before partition generation is authorized.

## Predictive screen and gates

Compare the fixed M1122 model with a training mean residual and training W/D/L class prior. Report MAE, RMSE, accuracy, log loss, class counts, inference latency, and paired per game bootstrap intervals on validation and held out partitions. Do not inspect held out metrics until model weights and validation report are frozen.

The predictive gate passes only if held out residual MAE improves at least 5% over the train mean predictor and held out W/D/L log loss improves at least 5% over the train class prior; paired 95% game bootstrap intervals must exclude zero improvement for both metrics. Report draws separately; absence of draw labels means draw calibration remains unvalidated.

No native integration, external games, match seeds, strength claim, or champion change is authorized by this screen. If predictive gates pass, register a distinct opt in integration and clock matched external comparison before wiring the evaluator into play.
