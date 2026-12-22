# M1290 closeout: exact runner stopped on terminal continuation

M1290 froze 50 public bag-empty decisions across 35 clusters and completed 40 exact root/recorded-action pairs. It stopped on context index 40 because the recorded action ended the game. The runner passed that already-terminal state to the exact solver, which correctly rejected it. The settled post-move score is directly exact, but handling it now would amend the procedure after partial completion flags had been exposed.

No aggregate analysis or gate evaluation was performed. Preserve the frozen cohort and 40 durable progress rows. M1290 is invalid and supports no estimate of exact misses. A separate preregistered rerun may classify already-terminal continuations from settled game scores and must use a fresh deterministic solver seed namespace.

Evidence: `M1290_bag_empty_actual_action_exact_audit.json`, freeze, and progress JSONL.
