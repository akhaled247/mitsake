# M1186 Macondo v1.0.8 custom-engine bridge integrity stop

M1186 stopped at the first seat-swapped cluster. The Macondo shell and external-engine protocol launched successfully with local NWL23 data, but Mitsake returned an invalid placement encoding on the first custom turn: it omitted an existing board-through square and anchored at the first newly placed tile. Macondo rejected the move before it was played. No game outcome or strength inference is valid; the seedless block is closed without retry. The failure exposed a protocol bug, now corrected in the bridge implementation with full-word origin and dot-marked through tiles. The corrected bridge requires a new preregistered seedless preflight before any official seed reservation.

The attempted seed was development-only `118500600`, not an official match seed. Evidence is in `.tools/macondo-v1.0.8/m1186-smoke/` and the frozen preregistration.
