# M1482 closeout: root-level exchange selection diagnostic failed gate

**Status: CLOSED / DEVELOPMENT GATE FAILED / NO OFFICIAL SEEDS.**

M1482 tested whether offering champion action plus top-three static-leave
exchange candidates as root actions and selecting among them with paired
terminal playouts on discovery worlds improves held-out terminal match points.
On 48 fresh local roots (8 worlds/root discovery+holdout), 32/48 roots changed
to an exchange action. Holdout paired MP delta was **+0.03906** (95% root
cluster CI **[-0.04167,+0.11979]**), spread delta **-2.854** (CI
**[-16.854,+11.094]**), and selection wall mean/max was **1,931.3/2,639.2 ms**
(per root, terminal-proxy selection cost only). The preregistered CI gate
failed; no CTRL/CI lower >0, spread was negative, and selection runtime is not
within the 2,000 ms decision clock without a native redesign. The route is
closed on this fresh cohort without retuning, official seed reservation,
engine/default change, or strength claim.

Artifacts: `M1482_root_exchange_local_preregistration.md`,
`M1482_development_diagnostic.json`, and
`mitsake/scripts/m1482_root_exchange_local_diagnostic.py`.
