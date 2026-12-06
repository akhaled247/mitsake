# M904 analysis schema erratum

The single preregistered analysis invocation encountered a data-shape error before producing results: 26 exact-endgame decisions carry `exact_nodes` and `exact_elapsed_ms` diagnostics but no root `candidates` or `selected_index` fields. The collection integrity validator had correctly allowed these bounded exact-solver records.

The analyzer was corrected to report all search decisions, count exact-endgame diagnostics separately, and compute root candidate coverage only over traces that contain the registered root-candidate fields. No raw match files or registered comparisons changed. The first invocation emitted only a `KeyError: 'candidates'` traceback; it produced no report, aggregate output, or promotion decision. The corrected analyzer then generated the sole results report. Its limitation section records this adjustment.

The frozen preregistration requires exact solves/nodes and root candidate coverage as separate reported measures; this correction aligns the summary with those distinct diagnostic schemas. M904 remains a development screen and does not authorize promotion.
