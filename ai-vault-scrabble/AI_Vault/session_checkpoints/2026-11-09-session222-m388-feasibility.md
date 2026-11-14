# Session 222 ? M-388 candidate-support feasibility failure (2026-11-09)

M-388 was preregistered and frozen before fixed-world calls; focused tests passed. It compared paired sequential selection over 12 versus 48 `equity_score_union` candidates at 96 discovery calls/arm and 256 shared holdout worlds over the 48-candidate pool. The expected holdout was 12,288 calls/root under a 120-second cap.

Root 1 timed out at 120 seconds. Root 2 was interrupted when the run was stopped; roots 3?40 were not started. There are zero complete roots and no regret estimate. No retry or replacement occurred. M-387's comparable root 40 needed 6,912 native calls and took 181.936 seconds, indicating the frozen cap and holdout were incompatible. This is a design feasibility failure, not hypothesis evidence. M-388 protocol/freeze remain unchanged.

Next: preregister M-389 with the same candidate pool comparison and equal 96-call discovery budget, but 64 shared holdout worlds (3,072 calls) plus discovery, preserving the 30-complete-root floor and 120-second per-root cap. Reuse only public M-386 trace roots and M-310 audit; no panel outcomes/hidden racks. No seeds. M-380 remains stopped; champion/default/EX-182 unchanged.

Artifacts: M-388 preregistration/freeze/runner/tests; `experiments/M-388_candidate_support_results.json/.md` and progress journal. No commit.
