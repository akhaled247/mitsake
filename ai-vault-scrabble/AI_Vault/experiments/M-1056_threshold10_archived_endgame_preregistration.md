# M-1056 threshold-10 archived endgame diagnostic

**Question.** Does the existing exact endgame solver at total-rack threshold 10 improve decisions over threshold 6 on untouched late decisions from complete archived games, while completing under a bounded decision budget?

**Frozen positions.** `M-1056_frozen_positions.json` was generated before invoking either search arm. It contains the first three distinct search-seat public views, ordered by seed/turn, from complete M951 common-world games, with empty bag and 7–10 combined rack tiles. The source collection contains nine eligible views. These keys have not been used for exact-solver outcomes: threshold 6 was ineligible at each root, and no prior M1056 solver was invoked. M951 outcomes remain historical and are not strength evidence here.

**Arms and reference.** Compare champion depth-1 settings (6 candidates ×4 trials, exact threshold 6) with bounded exact threshold 10. Run a 5,000 ms native exact budget per root decision, record external wall and completion. Incomplete results are legal immediate-score fallbacks and count as no exact activation. On complete solves, record exact final spread and win/draw/loss category from root perspective. For the threshold-6 action, apply it to a clone and exact-solve the continuation with the same 5,000 ms budget; if capped, report its regret as unavailable. Validate every action by `Game.apply`. Record cap overrun and fallback provenance. Do not substitute positions.

**Decision.** A local comparison may proceed only if threshold-10 exact search completes on all three positions, stays within 5,500 ms external wall per root, returns legal actions, and threshold-6 continuation values are also exact on all three. Otherwise stop without games. This is a feasibility/decision-quality diagnostic, not a strength claim. Any later local game comparison requires a separate registration and fresh seed reservation before invocation; M1038 remains held.

**Runner/profile.** `mitsake/scripts/m1056_threshold10_archived_endgame.py`; profile `M-1056_profile.json`.
