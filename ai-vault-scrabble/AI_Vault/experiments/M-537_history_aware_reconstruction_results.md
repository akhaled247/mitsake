# M537 history-aware Macondo reconstruction and inference probe

**Status:** PUBLIC-STATE PARITY PASS; INFERENCE EXECUTION PASS; no strength inference.

- Retry3 restored the M530 seed20269678/game0/turn9 public state from nine legal GCG history events. The helper's parity-only preflight returned `HISTORY_PARITY: PASS events=9 onturn=0 bag=54`; board squares including blank identities, scores, turn, bag count, and current rack all matched the CGP. The hidden current opponent placeholder rack was returned to the unseen pool. `UseOppRacksInAnalysis` is false.
- One frozen call at inference budget 1 returned a play. `PrepareFinder` succeeded; `Infer` was attempted and returned without error. RangeFinder recorded 1 mini-simulation, 267 posterior racks, complete posterior, and 694.5ms inference time. The direct count matched the legacy `LastInferenceCount`.
- The 3s move context was expired at BestPlay return (3.042s internal, 3.109s process wall). Search details report 23 iterations. This is one fixed state and one budget; it does not establish posterior accuracy, general latency, opponent ranking, or strength.
- Retry history: initial M537 GCG serializer omitted an existing endpoint tile and failed parsing. Retry1 parsed but failed bag parity because it retained the hidden current rack. Retry2 applied that correction but exceeded its 15s outer timeout; its runner did not save output, recorded in `M-537_retry2_timeout_record.json`. Retry3 added timeout capture and budget1; its parity and inference gates passed. Raw failed artifacts remain unchanged.
- All 17 retry3 frozen input hashes match. No competitive seeds were consumed, and no default, champion, or EX-182 gate changed.

**Next:** compare small fixed leaf budgets against true previous-move leave on several legal history-backed diagnostic states. Measure posterior score/calibration, inference work, and decision cost; keep discovery and held-out states separate. No competitive panel until this mechanism test and phase-tail feasibility pass.
