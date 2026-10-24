# Todo archive: Engine core v2 (`S-ENGINE-CORE-V2`)

**Parent:** `NWL23-MACONDO-ELITE`  
**Completed:** 2026-10-23 (M-117)  
**Plan / spec:** `tasks/plan.md` § *S-ENGINE-CORE-V2*; `docs/spec/SPEC-engine-core-v2.md`  
**Synthesis checkpoint:** `ai-vault-scrabble/AI_Vault/session_checkpoints/2026-10-23-session94-m117-engine-core-v2-exit.md`

```text
ARCHIVE|initiative=NWL23-MACONDO-ELITE|phase=S-ENGINE-CORE-V2|tasks=M-110..M-117|disposition=EX-190_ambiguous|rung13=BLOCKED|pytest=363
```

## Session table (all complete)

| Session | Task | Summary |
| --- | --- | --- |
| 1 | M-110 | Profile EX-182 court; bottleneck memo |
| 2 | M-111 | GADDAG go/no-go — **DEFER** |
| 3 | M-112 | Rust depth-2 cap-path throughput |
| 4 | M-113 | Micro-bench vs pre-M-112 |
| 5 | M-114 | EX-190 prereg (`trials=10`) |
| 6 | M-115 | EX-190 SC-RUN + EX-190-D diagnostic |
| 7 | M-116 | EX-190 10g confirm |
| 8 | M-117 | pytest + phase exit |

## Key artifacts

| Path | Role |
| --- | --- |
| `M-110_profile_bottleneck_memo.md` | Rollout/cap-hit binding in-process |
| `M-111_gaddag_go_no_go.md` | GADDAG deferred |
| `M-112_throughput_slice_a.md` | Rust `search.rs` cap path |
| `M-113_throughput_slice_b.md` | Fixture bench confirm |
| `EX-190_*` prereg + SC-RUN + 10g results | `trials=10` vs `macondo-hasty-cgp` — **ambiguous** |

## Strength (EX-190, promotion)

| Panel | Mean spread (95% CI) | Gate |
| --- | --- | --- |
| SC-RUN 4g | **−18.0** (**−93.5** to **+57.5**) | ambiguous |
| Confirm 10g | **−24.6** (**−112.3** to **+63.1**) | ambiguous |
| EX-190-D simming 4g (diagnostic) | **−140.5** (**−301.9** to **+20.9**) | crushed |

No champion default change.
