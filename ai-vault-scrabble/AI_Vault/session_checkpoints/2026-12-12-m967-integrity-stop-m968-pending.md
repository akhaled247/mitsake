---
title: M-967 integrity stop; M-968 pending
audience: agent
agent_load: default
date: 2026-12-12
---

# M-967 closed; M-968 reserved not launched

**M-967:** INTEGRITY STOP / NO STRENGTH INFERENCE. No `M-967_results.json`. Audit `experiments/M-967_integrity_audit.json` SHA-256 `874bf9e51046fab78eee3d8c9ae550d6c76be8972692a687b5ff598a0a2a4a9c` fail. After 144/200 progress, helper record 1808 returncode 2; `context deadline exceeded` then Macondo v0.13.9 `endGameBest` panic `elite.go:166`. Seeds **20299675–20299774** `INVOKED_RETIRED` forever. No analysis, retry, result, or commit.

**M-968:** same frozen depth-2 12×8 package; matched ceilings **5000 ms** both arms; 600 s watchdog not thinking time. Seeds **20299775–20299874** `RESERVED_NOT_INVOKED`. Collision-free. Launcher not started. LOOP **ACTIVE**. Next unused **20299875**.
