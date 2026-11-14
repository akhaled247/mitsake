# Session 176 — M-311 live collection and candidate audit (2026-11-06)

## Disposition

M-311 complete. The registered M-310 data have 20 valid games and 242 valid Mitsake search turns; integrity recheck passed. The offline candidate audit evaluated 80 fixed bag-bin positions, with 77 complete. No engine code, strategy default, champion, or promotion state changed. Rung 13 remains blocked on EX-182.

## Findings

- Game-level recurrence: 19/20 had a lead-erasing reply (Wilson 95% CI 0.7639–0.9911); 18/20 had a 70+ reply (0.6990–0.9721); 17/20 had adjacent replies totaling 100+ (0.6396–0.9476).
- Final spread mean -10.35 (game-level t CI -53.74 to +33.04); score rate .50; 10 losses.
- Candidate audit: 80 positions; 77 complete; actual play in the top-12 set in 79/80; 76 positions have a complete actual rank. Game-cluster mean rank 3.80/12 (95% bootstrap CI 3.18–4.44), model regret 6.90 (5.13–8.93).
- Bag 0–14 had the largest descriptive mean model regret (10.50); earlier bins were 5.22–6.60. It used only 17 complete ranked positions. Treat as a hypothesis generator, not a strength finding.
- Three positions reached their 6,000ms cap: seeds 20266169 turn 0 and 22; 20266173 turn 18.
- Current `m310_live_data_audit.py` hash differs from the preregistered fingerprint. Re-running it reproduced the integrity pass and all primary statistics exactly. Other collection source fingerprints and candidate evaluator fingerprint match the lock.

## Artifacts and continuation

- Full results and reproduction commands: `experiments/M-311_live_candidate_audit_results.md`.
- Candidate output: `experiments/M-310_candidate_audit_20266169.json`.
- Integrity recheck: `experiments/M-310_live_data_audit_20266169_recheck.json`.
- Live panel/traces: `experiments/bench-external/M-310_live_collection_20266169_20games.json`, `experiments/traces/M-310_live_collection_20266169.jsonl`.

Next: develop a fresh, preregistered exploration hypothesis from the low-bag candidate-rank signal. Explicitly distinguish phase-conditioned posterior use from EX-222's whole-game posterior and EX-278's unrun posterior-weighted ISMCTS; do not infer that `legal_state` should be enabled because EX-225 was ambiguous and the M-310 evaluator differs from the live court. Reserve fresh seeds before any preregistration or implementation. Keep EX-182 promotion frozen.
