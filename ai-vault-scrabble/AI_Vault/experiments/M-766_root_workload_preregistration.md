# M766 preregistration: robust per-root workload diagnostic

**Primary family:** Runtime, correctness, and measurement infrastructure. **Substantive family streak:** unchanged; this diagnostic tests no playing-strength mechanism.

## Motivation

M765 was aborted before producing an artifact because its collector crashed while summarizing an empty per-root trace. The native trace passed focused synthetic-fixture checks, but the collector did not safely retain an inactive or incomplete cell. M766 is a new, fresh-seed diagnostic with the same workload question and registered arms. It will record trace-integrity failures as invalid cells and preserve all cell records. M765's 950000-950023 seed block is retired and will not be reused.

## Hypothesis and mechanism

On late-game NWL23 boards, per-root rollout task elapsed cost may vary, and paired sequential halving may allocate more visits to expensive roots, raising estimated total worker-task elapsed time under the fixed 96-evaluation workload. This is a mechanism diagnostic only. Task elapsed time includes descheduling and is not CPU-cycle accounting. Failure to observe within-state cost variation plus greater estimated work falsifies this proposed explanation for the late paired allocator overhead.

## Frozen comparison

Use 24 deterministic NWL23 legal-policy trajectories with seeds 960000-960023; snapshot ply 20 after a maximum-immediate-score legal policy with stable candidate-ID tie-breaking. Retain missing trajectories and invalid cells; do not replace them. Run one uniform and one paired decision per captured identical state, alternating arm order by seed index. Both arms use 16 workers, the first 12 roots, 96 requested evaluations, and a 6000 ms cap. Separate warmups use seeds 959998-959999.

Uniform uses eight visits per root. Paired uses the frozen schedule with sorted counts `[2,2,2,2,2,2,6,6,6,14,26,26]`. Require 96 complete evaluations, zero fallback/cap, matching ordered root IDs, 16-worker accounting, and exactly one positive task-elapsed sample per completed root evaluation. Keep all raw records, including invalid cells.

For each valid state, compute each root's pooled mean task elapsed from both arms; estimate each schedule's total task work by multiplying those root means by its visit counts. Report observed summed task elapsed separately. Primary diagnostic is whether cost heterogeneity and positive paired-minus-uniform estimated work occur together across states. Also report per-root cost/visit correlation, CV, process CPU, decision wall, and arm order descriptively. No strength claim or allocation change follows.

## Falsification and integrity

The explanation is unsupported if root costs are effectively homogeneous, paired visitation is not positively associated with cost, or estimated paired task work is not greater. Invalid traces remain visible and are excluded only from the valid-state summary. Require at least 16 valid states for the planned diagnostic summary; fewer means feasibility inconclusive. Do not change metrics or thresholds after inspecting results.

Freeze preregistration, runner, implementation, and native binary hashes before measuring this seed block. Save the aggregate and all per-state/per-root raw data in `M-766_measurements.json`; record reproduction command and source hashes. Do not alter production defaults or champion.

## External transfer

The transfer rationale is the resource-constrained best-arm identification mechanism documented for M765: measure arm reward and resource use jointly, and optimize reward under a fixed resource budget rather than reward-per-cost. M766 remains a cost-mechanism diagnostic, not an implementation of resource-rationed successive halving. Source and transfer limits are recorded in `BAIwRC_SH-RR_transfer_2026-11-20.md`.
