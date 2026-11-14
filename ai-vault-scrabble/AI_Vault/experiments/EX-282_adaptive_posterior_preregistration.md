# EX-282 preregistration: ESS-adaptive GADDAG posterior

**Registered:** 2026-11-07 after M-333 mechanism results, before panel execution. **Lane:** exploration only. No champion-default change or rung promotion is authorized.

## Hypothesis

M-333's preregistered ESS stop matched the fixed-128 root action on 37/40 model-matched local states while using 103.2 particles on average and reducing posterior update time 17.5% vs fixed128. It did not meet fixed128 on every state, and local games are not competitive evidence. EX-282 tests whether adaptive extension beyond the existing fixed64 posterior improves play against Macondo while keeping compute matched to the current uniform-rack control.

## Arms

- **A, treatment:** `observed_play_softmax_adaptive_gaddag_posterior`, tau=3, start 64, add batches of 16 until merged-posterior ESS >=45, hard cap128.
- **B, diagnostic control:** `observed_play_softmax_gaddag_posterior`, tau=3, fixed64.
- **C, primary strength/compute control:** uniform rack model.

A vs C is the primary screen contrast. B estimates whether adaptive refinement changes the existing 64-world posterior's behavior. This is one integrated package; B is diagnostic and does not replace the primary control.

## Frozen court and procedure

NWL23, Rust, `macondo-simming`, 5 paired game seeds `20266254-20266258`, runner seat schedule. All arms use depth2, 12 candidates, 48 trials, `equity_score_union`, 6,000ms end-to-end Mitsake decision deadline, 250ms reserve, spread objective, max-score replies, legacy utility/transition, exact endgame threshold6, and score-sacrifice guard. Run A, B, C serially under one 2-hour wall cap. Set `MACONDO_CGP_BOT_TIMEOUT_SIM=600` seconds explicitly. A timeout or interrupted game invalidates the full paired screen; preserve partial traces and retire the full block. Macondo response randomness is not seeded per reply, so pairing is by initial game seed/seat schedule only.

Before panel, focused posterior/GADDAG tests, exact cap parity, Python compilation, and Rust release build must pass. Preserve panel JSON and turn JSONL for all arms. Report per-arm mean spread/95% interval/WDL/score rate, per-seed paired spreads, mean/median/p90 decision compute, the available native-search-call timer (which source inspection later showed is not a pure root-generation timer), posterior inference time, particles/ESS/fallbacks, depth2 cap hits, deadline overruns, helper timeouts, and panel wall time. The panel timer already includes posterior inference; do not double-count.

## Gates

Only consider a fresh-seed exploration confirm if all three arms complete all five games, A is not crushed (mean spread > -40 and score rate > .15), A's mean measured search compute is within +/-5% of C, and all correctness/release gates pass. The five-game score is not a strength claim. If any gate fails, retire all unused EX-282 seeds and do not confirm. No confirm/guardrail block is reserved in advance. Champion defaults and the EX-182 `significant_win` promotion court remain unchanged.

## Analysis and limitations

Primary contrast is paired spread A-C on the shared five initial game seeds; B-C and A-B are descriptive. Report uncertainty and do not infer superiority from the exploratory screen. The 40-state M-333 synthetic set tests posterior Monte Carlo stability under the same softmax choice model used by the likelihood; EX-282 is the first competitive evaluation of the adaptive policy. A favorable result still requires an independent 20-game exploration confirm before any adoption consideration, and formal promotion requires the frozen EX-182 court.

## Artifacts and reproduction

See [M-333 preregistration](M-333_adaptive_ess_posterior_preregistration.md), [held-out mechanism results](M-333_adaptive_ess_gate_recheck.json), and seed ledger `docs/plan/benchmark-seeds.md`. Commands and outputs are archived with the EX-282 panel artifacts. No EX-281 or EX-280 seed may be reused.
