# M792 disposition: late-game depth feasibility

**Status:** schedule and feasibility sub-gates passed; full correctness gate remains open; no strength result.

## Frozen pilot outcome

The serial paired pilot used 12 deterministic legal NWL23 public states: six ordinary controls (bag counts 15, 24, 40, 55, 70, 86) and six eligible late states covering every bag count 2-7. Control and treatment used identical per-state RNG seeds, 12 root candidates, eight trials, and a 6,000 ms cap; the treatment enabled depth four only when unseen tiles were 9-14. No official evaluation seeds were used.

All 12 returned moves were legal. Effective depths matched the schedule on every state. All six late treatments completed depth-four work (128-152 full trials per state), no cap/fallback event occurred, and there were zero >250 ms overruns in 12/12 states. Treatment changed the selected move on one of six eligible positions. These schedule and feasibility sub-gates pass.

The treatment call wall times for the six eligible states were 358, 597, 688, 267, 496, and 460 ms, versus 279, 387, 464, 175, 293, and 317 ms for depth two. This small diagnostic has no inferential strength value; it only shows depth four completes well inside the cap on these positions. The first control call had a pronounced warm-up effect, so aggregate wall/CPU comparisons are not interpreted.

## Implementation constraint and limitation

The registered checks for an interrupted depth-four rollout's PRNG rollback and direct trial-level tile-transition parity were not exercised by this no-interruption pilot. Treat full correctness as open. Inspection found that the existing native parallel worker is explicitly depth two and the native parallel court rejects other depths. Before observing the pilot, an addendum therefore ran both arms serially. Adaptive depth rejects `search_parallel_rollouts=True` rather than reaching an unsupported native configuration. This qualification does **not** meet the owner mission's identical-worker competitive comparison and is not grounds to reserve official seeds, claim strength, or promote the feature.

## Artifacts and reproduction

- Registration and pre-pilot clarification: `M-792_late_game_depth_preregistration.md`
- Raw pilot artifact: `M-792_seedless_pilot.json`
- Position generation, pairing, and telemetry: `m792_seedless_pilot.py`
- Focused tests: from `mitsake`, `.\\.venv\\Scripts\\python.exe -m pytest tests/test_depth2_rollout.py -k 'm792 or depth_defaults_and_rejected_combinations' -q` (8 passed)
- Pilot command: from `mitsake`, `.\\.venv\\Scripts\\python.exe ..\\ai-vault-scrabble\\AI_Vault\\experiments\\m792_seedless_pilot.py`

The pilot script refuses to overwrite its one-shot JSON artifact. Its synthetic position seed range begins at 792001; these are not ladder seeds. The pinned source reference is Macondo v0.13.9 `ai/bot/elite.go`; no code was copied.

## Decision and continuation

Retain the serial adaptive-depth implementation as an opt-in research candidate; champion and production defaults remain unchanged. Complete correctness verification, including depth-four interruption/PRNG rollback and tile transitions. Then implement a pure-Rust parallel four-ply worker and compare it against the serial evaluator on identical prepared worlds, including move, score, tile-transition, cap, and fallback parity. Only after these gates pass should a separate fresh held-out SIMMING strength/total-thinking-time screen be preregistered. Fresh official seed 20297461 remains unreserved.
