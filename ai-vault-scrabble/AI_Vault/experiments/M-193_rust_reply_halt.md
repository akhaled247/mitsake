# M-193 — Rust reply slice **HALT**

**Charter:** M-192  
**Date:** 2026-10-25

## Status

**HALT** — no `search.rs` reply-port churn this session.

## Reason

M-192 bounds require v2b calibration rows before a **GO**; M-173/M-157 **NO-GO** on `level5_mix` class ports remains in force. Narrow top-1 reply weight is deferred until M-191 smoke JSONL has ≥3 non-null `macondo_reply` rows **and** owner explicitly overrides M-173.

## EX-204

Skipped per OQ-SC1 (no prereg when M-193 HALT).
