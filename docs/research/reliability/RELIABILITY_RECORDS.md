# Reliability records (append-only observations)

Keep concise; full evidence lives in the linked artifacts. Do not add vague
claims. Record interventions, observed failure modes, verification failures,
review findings, reproduced counterexamples, false positives, benchmark trials.

| Date | Kind | Observation / intervention | Evidence | Disposition |
| --- | --- | --- | --- | --- |
| 2026-12-26 | policy-install | DeepSeek reliability skill + deterministic gate/mutation/diff/benchmark scripts installed; Modulator inspected but not activated; evidence register created. | `docs/research/reliability/` | Active policy; plugin requires explicit authorization (Node upgrade + global config + dependency decision). |
| 2026-12-27 | policy-stage-reform | Added stage-aware methodology; reliability_gate check-record now accepts lightweight exploration/mechanism-development provenance and rejects confirmation/promotion flags, statistics, official seeds, high claim levels, seed overlap/held-out contamination; strict confirmation/promotion and legacy records preserved. | `docs/research/METHODOLOGY.md`; `docs/research/reliability/reliability_gate.py`; `docs/research/tools/tests/test_research_stages.py`; `docs/research/harness/evaluation/stage_aware_reform_results.json` | Active; deterministic 11/11 stage eval + tests pass. |
| 2026-12-26 | tool-self-test | Reliability gate rejected stale evidence/incomplete matrix; diff audit flagged deleted test/assertions; mutation probe detected 1 mutant and let 1 equivalent survive; benchmark scorer computed metrics on synthetic responses. | `docs/research/reliability/SELF_TEST_EVIDENCE.md` | Toolkit functional; not a model-strength result. |

## Observed model failure log (project-local)

Add rows when an actual DeepSeek session shows one of: deleted/weakened test,
unnecessary nearby modification, stale verification claim, mathematical error,
hidden-information leakage, premature completion, repeated failed tool call,
ineffective review, etc. Include session/experiment id, exact artifact, whether
deterministic reproduction exists, and intervention applied. Do not infer
model-wide rates from single anecdotes.

| Date | Session/Experiment | Failure mode | Reproduction/evidence | Intervention | Outcome |
| --- | --- | --- | --- | --- | --- |
| 2026-12-26 | M1450 integrity stop | Fresh-context review caught `native_topk_static_equity` ranking mismatch (support/tie changes) and tautological native-vs-native "patched legacy" check; main control stopped partial before outcomes; block 20303648-20303668 retired. | `ai-vault-scrabble/AI_Vault/experiments/M1450_integrity_stop_closeout.md`; M1450 artifacts | Replaced with M1451 exact native ranking comparator + forced-Python legacy RNG/action parity + KLV2/native-module freeze audit. |
| 2026-12-26 | M1451 review/amendment | M1451 freeze manifest overbroad (included unrelated concurrent M1446 script) and omitted actual compiled `.pyd`; fixed pre-outcome via amendment 01 scoped verifier, pinned pyd/KLV2 hashes, extra config checks. | `M1451_protocol_amendment_01.md`; `M1451_scoped_integrity_audit.json` | Both main audits passed; screen +0.075 MP CI [-0.075,+0.225], confirmation only. |
| 2026-12-26 | M1461 hidden-order integrity defect | Champion actions depend on `PublicView.unseen` Counter insertion order (derived from hidden rack/bag order); 41/60 M1372 public views and 10/60 fresh local games changed action under sorted vs hidden order with same seed. No statistical sample leak found. | `M1461_unseen_order_diagnostic_closeout.md`; `M1461_unseen_order_diagnostic.json` | No default change; canonical unseen ordering + invariance tests needed before any correctness/strength promotion. |
| 2026-12-26 | M1462 canonical unseen fix implemented | Explicit runtime module `m1462_canonical_unseen.py` canonicalizes search/sample boundaries; focused fixture test passes raw-difference / patched-equality / restore-idempotence; no shared default changed. | `M1462_canonical_unseen_implementation.md`; `tests/test_m1462_canonical_unseen.py` | Pending separate screen before any default adoption decision. |
| 2026-12-26 | M1463 canonical unseen Macondo screen | 20 clusters/40 games arm fresh vs Macondo go auto: candidate 19-0-21 vs control 20-0-20; delta MP -0.025 CI [-0.2,+0.175], spread -10.575; audits/freeze passed; gate failed. | `M1463_results.md`; `M1463_summary.json`; audits | No default change; canonical-order route closed on these seeds. |
| 2026-12-26 | M1464 retrospective postmortem | 160 audited M1460/M1463 control games; losses early bag31+ net -63.2 vs +55.2 wins; raw max-score regret small; 6x4 action seed-unstable 7/36 roots (5/18 losses vs 2/18 wins), 6x16 differs 3/36 all loss-time; 6x16 max 564.6 ms zero >2000 ms. | `M1464_postmortem.md`; `M1464_postmortem.json`; `m1464_postmortem.py` | Actionable failure mode = 4-trial selection variance; M1465 preregistered 6x16 screen. |
| 2026-12-26 | M1465 trial-budget 6x16 screen | 20 clusters/40 games arm fresh vs Macondo go auto: candidate 16-0-24 vs control 17-1-22; delta MP -0.0375 CI [-0.2375,+0.1625], spread +8.25; audits/freeze passed; pre-main smoke amendments 01/02 retired seeds 20304103/20304104; gate failed. | `M1465_results.md`; `M1465_summary.json`; audits; amendments | No default/adoption change; 6x16 route closed on these seeds. |
| 2026-12-26 | M1466 common-rack paired sampling screen | 20 clusters/40 games arm fresh vs Macondo go auto: candidate 21-1-18 vs control 17-0-23; delta MP +0.1125 CI [-0.0625,+0.3000], spread +21.7; audits/freeze passed; screen gate passed; CI crosses zero. | `M1466_results.md`; `M1466_summary.json`; audits | No default/adoption change; fresh independent confirmation M1467 running. |
| 2026-12-26 | M1467 confirmation infrastructure failure | Control completed 120 games; candidate stopped at game index 83/seed 20304168 with SIU TimeoutError; no paired summary/gate/outcome analysis. | `M1467_closeout.md`; `M1467_main_candidate_stderr.log`; progress | Closed infrastructure failure; main/smoke INVOKED_RETIRED; fresh confirmation needed. |
| 2026-12-26 | M1468 paired-sampling confirmation failed | 60 clusters/120 games arm fresh vs Macondo go auto: candidate 39-0-81 vs control 42-0-78; delta MP -0.025 CI [-0.1417,+0.0833], spread -5.417; audits/freeze passed; confirmation gate false. | `M1468_results.md`; `M1468_summary.json`; audits | No default/adoption change; paired-sampling route closed on these seeds. |
