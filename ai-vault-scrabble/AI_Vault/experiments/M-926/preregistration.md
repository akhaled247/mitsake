# M-926: Python exact-endgame correctness diagnostic

Registered before fixture extraction or solver outputs, 2026-12-03.

Development-only diagnosis using existing M-916 public trajectories. These are reused development games, not fresh confirmation or competitive strength evidence. Do not read M-925 outcomes.

Select the first four distinct public predecision states in sorted M-916 turn-log path and event order with bag_count=0, total rack tiles <=6 and both racks nonempty. Deduplicate canonical public views. Freeze the views and SHA256s of baseline, corrected solver, diagnostic script, lexicon and input logs before computing values. If no states qualify, stop as ineligible without changing selection rules.

Compare baseline Python endgame.py from repository HEAD, corrected working-tree implementation and an independent unpruned minimax reference with exact-value memoization. Reference shares legal move generation and Game rules; it checks search logic, not move-generation/rule independence. Each solve gets 60 seconds, reference <=100,000 visited nodes. Never call capped results exact. Alternate baseline/corrected order by fixture index. Use identical NWL23 lexicon, WESPA position rules, same host and Python backend for all three.

For each completed fixture report exact reference spread, each solver's spread and reference utility of its selected move, nodes, elapsed wall time, and correctness. Eligibility and cap failures stay in the denominator. Stop on any corrected-solver disagreement; diagnose before any expansion. No timing superiority or strength promotion from four reused states. No tuning on this cohort followed by a confirm on it. A fresh preregistered fixture/game comparison is required for any performance claim.
