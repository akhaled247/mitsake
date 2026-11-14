# M486 — fresh-seed characterization against Macondo `macondo-tf`

**Registered before M486 collection.** This is the conditional exploration follow-up authorized by M485's non-crushed, integrity-passing screen. It is not the official Macondo ladder or EX-182 promotion court.

## Hypothesis

M485's positive estimate (+110.6 over five games) may reflect a real EX-182 advantage over Macondo v0.13.9 `FAST_ML_BOT` with `macondo-tf`, or may be seed variance driven by one large game. On fresh seeds, predict the point estimate remains positive. A single 20-game panel is intended to resolve the direction with substantially more precision, not to certify universal engine superiority.

## Frozen treatment and opponent

- Mitsake remains exactly the M485 EX-182 reference: Rust; 12 root candidates; eight requested depth-2 trials; 1,200 ms depth-2 cap; `equity_score_union`; max-score reply; legacy transition and rollout utility; uniform opponent rack and allocation; spread objective; exact endgame threshold 6; score-sacrifice guard on. No changes or tuning based on M485 results.
- Opponent remains Macondo v0.13.9 (`8a2a24b`) `FAST_ML_BOT` with the default shipped `macondo-tf` ONNX model, CPU ONNX Runtime 1.29.1, NWL23, and the same isolated seeded CGP helper/data configuration as M485.
- Seeds `20268193-20268212`, one game per seed; harness alternates which player starts. M485 seeds are excluded. No retry, substitution, or replacement.
- One 14,400-second wall cap for the 20-game panel. Record end-to-end decision times for both agents. The helper process-load cost remains part of the recorded runtime.
- Before collection, freeze the panel code, Mitsake implementation/native extension, Macondo executable/data/model, ONNX Runtime DLL, helper source/binary, lexicon, and this preregistration in `M-486_implementation_freeze.json`.

## Analysis

- **Primary:** mean Mitsake score spread across all twenty games; report per-game spreads and a two-sided 95% t interval over game-level spreads.
- **Secondary:** win/draw/loss count, score rate, seat-specific means, termination/integrity status, and per-decision wall-time median/p90/max for each agent.
- **Frontier advantage classification:** mean spread >=+8 and interval lower endpoint >0.
- **Frontier disadvantage classification:** mean spread <=-8 and interval upper endpoint <0.
- Otherwise classify the characterization as inconclusive. These are descriptive criteria for this opponent/version only; they do not clear any formal rung or change a champion.

Any illegal action, wrong model/runtime/version, seed mismatch, truncated game, or cap breach invalidates strength interpretation and retires the entire seed block. Do not open or tune on any later promotion data. Do not alter scoring, filters, seeds, or thresholds after viewing outcomes.

## Reproduction

From `mitsake/`, use the same environment and five-game command recorded in M485, with `EX043_OPPONENT_VERSION=v0.13.9+NWL23+macondo-tf+onnxruntime-1.29.1`, `--experiment-id M-486`, `--base-seed 20268193`, `--games 20`, and new outputs `../ai-vault-scrabble/AI_Vault/experiments/M-486_turns.jsonl` and `M-486_results.json`. Keep the remaining EX-182 search and opponent arguments identical to the M485 reproduction command.
