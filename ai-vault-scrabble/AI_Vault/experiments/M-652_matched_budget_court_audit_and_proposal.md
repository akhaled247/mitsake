# M652 read-only court compute audit and proposal

**Date:** 2026-11-15. **Status:** audit complete; proposal only. No panel launched, no seed used, and no official court or promotion threshold changed.

## Evidence inspected

- Active owner-approved `docs/spec/RESEARCH-EXPLORATION-POLICY.md` and `docs/spec/SPEC-rung13-rust-court.md`. EX-182 remains the frozen promotion reference: Mitsake Rust depth 2 with a 1,200ms *depth-2 search cap*, 12 candidates/eight requested trials, `equity_score_union`, and the existing rules/metrics. The exploration policy separately permits up to 6,000ms per Mitsake decision and requires equal treatment/control exploration compute; it does not convert exploration into promotion evidence.
- EX-182's retained confirm result is game-level only (+15.3 spread; 95% CI [-58.7,+89.3]); its artifact has no per-agent turn CPU telemetry. It cannot retrospectively establish equal actual compute.
- The rung-13 court spec's `MACONDO_CGP_BOT_TIMEOUT_SIM` value (1200 seconds, or 900 if helper timeouts recur) is likewise a subprocess watchdog, as confirmed by `cgp_bot_timeout_seconds()`; it is not a per-decision thinking allowance.
- M649's frozen paired screen uses the same 1,200ms depth-2 cap but preserves full turn-level `decision_elapsed_ms` for both agents. The complete source/data freeze records an outer Macondo helper timeout of 24 seconds and a 1-thread setting; see its freeze and raw panels.
- The exact M649 helper executable hash is `7cae5b03766c291a93920b665a79f4739d152a55a9d3b2e58f86de6dcebf2169`. Its Go build metadata identifies helper source revision `d27488954d531b90a8911a65254953400e0b6239`, Macondo module v0.13.9, and `vcs.modified=true`. I inspected the committed helper source at that revision using read-only `git show`; the modified build makes that source a lineage reference, not a byte-for-byte source record of the executable.

## M649 observed per-agent wall time

The derived summary in `M-652_per_agent_wall_audit.json` is reproducible with `mitsake/scripts/m652_per_agent_wall_audit.py` from the four frozen panel artifacts.

| Arm / agent | Decisions | Decision wall sum | Median | Maximum | Decisions >1,200ms |
|---|---:|---:|---:|---:|---:|
| Control / Mitsake | 115 | 104.63s | 918.5ms | 2,365.0ms | 34 |
| Control / Macondo | 116 | 357.05s | 2,155.6ms | 11,719.0ms | 80 |
| Treatment / Mitsake | 125 | 117.15s | 916.3ms | 2,086.8ms | 43 |
| Treatment / Macondo | 129 | 417.15s | 2,147.0ms | 11,609.2ms | 93 |

Across each arm, per-agent observed decision wall sums account for nearly all panel game wall: 461.68s of 461.77s in control and 534.30s of 534.40s in treatment. Thus serialized game/harness residual is about 0.08-0.09s per 10-game arm; Macondo helper wall is not an unmeasured background portion. Decision wall includes CGP construction, helper process launch, helper initialization, and thinking; it is not pure search time.

The 1,200ms EX-182-derived setting limits Mitsake's depth-2 search component, not the whole `choose()` call. The larger full-decision wall values include work outside that component (for example root move generation and exact endgame handling). They do not show a breach of the frozen M649 depth-2 cap. M649 remains an equal-configured-depth2-cap, not an equal-total-decision-compute comparison.

## Timeout and execution-path audit

The frozen `MACONDO_CGP_BOT_TIMEOUT_SIM=24` is consumed in Mitsake's `cgp_bot_timeout_seconds()` and passed to Python's external helper subprocess timeout. It is an outer kill watchdog; it is not a 1,200ms Macondo thinking allowance. M649 recorded zero helper decisions over 24 seconds, but that does not establish the helper's internal deadline.

The helper executable's Go build metadata reports source revision `d27488954d531b90a8911a65254953400e0b6239` **and `vcs.modified=true`**. The tracked helper source blob at that commit is `7e406403440d906a0bdd8341f3798fee19a4a40e`. M649 froze the executable hash but not the exact helper source hash. That committed source computes an internal context from a game-clock estimate, with a 180-second hard default; the CGP serializer supplies no `tmr`. That source lineage would allow many seconds per turn (about 16 seconds at an illustrative opening estimate) before the independent 24-second Python watchdog. However, because the executable was built from a modified tree and its source was not frozen, this is not a verified exact-binary setting. M649 also did not freeze a helper decision-time override. The observed decision wall—Macondo median ~2.15s, max ~11.7s versus Mitsake median ~0.92s—is firm evidence that this was not a symmetric 1.2s whole-decision-wall court. The policy comparison remains paired under the same Macondo configuration in both arms; this audit limits only cross-engine compute-fairness claims.

Thread configuration is also not fully recoverable. Mitsake's frozen `search_parallel_rollouts=false`, `search_parallel_root_movegen=false`, and `legacy_fixed` root policy disable its explicit parallel search options. M649 set `MACONDO_BOT_SIM_THREADS=1`. The committed helper at d274 does not parse that variable, while the current helper source does; combined with `vcs.modified=true` and the missing source freeze, it is unknown which exact behavior the binary used. Both inspected implementations use the Macondo inline simulation path at a thread count <=1, but M649 captured no OS thread count, ONNX intra-op thread count, or per-process CPU time. Total thread/CPU parity is therefore unverified.

Tracked Macondo v0.13.9 source has partial graceful-deadline support: the helper passes a Go context to `BestPlay`, and the Monte Carlo simmer checks cancellation between simulation iterations and returns its current sorted plays on deadline. Pre-simulation move generation/setup is not bounded by those iteration checks, and another phase may fail rather than return a legal incumbent. Because the exact M649 helper source was not frozen, this is source-level feasibility evidence, not verification of the binary used. The external Python timeout kills the process and cannot return the helper's current move. Mitsake's M649 setting is a depth-2 cap, not a whole-turn hard deadline. A 1.2-second symmetrical court must first demonstrate legal responses and bounded overrun for both implementations.

## What the records cannot establish

- No M649 or EX-182 per-process CPU seconds are recorded. Wall time includes blocking and process/model initialization; no retrospective CPU comparison can be reconstructed from these logs.
- No per-turn actual helper internal deadline or cancellation reason was captured.
- The helper executable was built with `vcs.modified=true`, and its exact source was omitted from M649's freeze. The historical commit and current source differ in thread-setting support; actual binary handling of the environment variable and internal deadline cannot be verified retrospectively.
- No result here corrects, replaces, or invalidates EX-182/M649 scores. It limits compute-fairness claims only.

## Proposal: separate matched-budget research court

Keep EX-182 exactly as the historical promotion comparator. If a new compute-matched research court is approved and separately preregistered, use these gates and design constraints:

1. **Primary budget:** give each engine a maximum **1,200ms total wall time per decision**, including its adapter and search, with one worker per engine. This uses the EX-182 reference scale while defining the whole decision boundary symmetrically. Report per-decision CPU time as a secondary resource measure; do not infer CPU parity from wall limits.
2. **Graceful-stop feasibility first:** on fixed legal opening, midgame, bag-empty, and pre-endgame fixtures, establish that a deadline still returns one legal move, that move-generation/setup work is inside the budget, and that maximum overrun stays within a preregistered tolerance. Exercise Macondo's internal context timeout rather than relying on the 24-second kill watchdog. If either engine cannot return a legal incumbent within the budget, do not start a strength panel until a safe timeout path exists.
3. **Thread and CPU telemetry:** explicitly enforce one search worker in each engine; set native math/ONNX thread limits where supported. Capture OS process CPU and wall deltas for Mitsake's decision and for Macondo's helper, plus process/thread counts and parent-side adapter CPU. Keep one game at a time per worker and record host load/runtime versions.
4. **Panel design:** only after feasibility and legal-move gates pass, preregister fresh NWL23 paired seed clusters, identical seat/rack handling, pinned Macondo v0.13.9 `SIMMING_BOT`, a five-pair screen and conditional 20-game exploration confirm within the approved wall caps. Freeze analysis before outcomes; no EX-182 seeds or held-out promotion data reuse.
5. **Interpretation:** report paired spread and uncertainty, per-engine decision wall/CPU distributions, timeout/fallback counts, and total game wall. Label this as a separate compute-matched exploration result. Keep the official EX-182 court and its +8/positive-lower-95%-bound promotion gate unchanged; only a separately frozen package may later enter the official promotion lane.

The 1,200ms total-wall proposal is not an established choice or a registered court. A new preregistration should determine tolerance, treatment/control budget matching, and timeout disposition before using seeds. No panel is authorized or started by this audit.

## Reproduction and artifacts

- Re-run `mitsake/.venv/Scripts/python.exe mitsake/scripts/m652_per_agent_wall_audit.py` to regenerate the derived wall-time JSON.
- Read M649 raw panel JSON/JSONL and `M-649_implementation_freeze.json` for the frozen settings.
- Verify helper build metadata with `go version -m .tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe`; its recorded VCS revision is used to inspect `mitsake/cmd/macondo-cgp-bot/main.go` at commit `d27488954d531b90a8911a65254953400e0b6239`.
- Source paths: `mitsake/scrabble_engine/macondo_opponents.py`, `mitsake/scrabble_engine/macondo_match.py`, `mitsake/scrabble_engine/macondo_cgp.py`, `mitsake/scrabble_engine/game.py`, Macondo helper source at the recorded revision, and `.tools/macondo-src/ai/bot` / `montecarlo` for v0.13.9 cancellation behavior.
