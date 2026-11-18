# M708 preregistration amendment: runtime-driver API correction and fresh local frame

**Date:** 2026-11-17. This amendment changes no hypothesis, mathematics, thresholds, or game-state criteria.

The first Tier2 launch exited before completing a transition: the runtime driver referenced `Game.bag_count`, while this implementation exposes bag size as `len(Game.bag)`. `Game.new` initialized the first deterministic local fixture (7080201) before the attribute error. Under the one-shot local-frame rule, retire the complete registered frame **7080201-7080220**; no result rows were produced and no transition was evaluated.

The driver now reads `len(game.bag)`. The single permitted retry uses fresh local seeds **7080301-7080320** and writes `M-708_runtime_preflight_retry1.json`. All preregistered gates and phase/profile allocation remain unchanged. No Macondo seed is consumed. This amendment is recorded before invoking the retry frame.
