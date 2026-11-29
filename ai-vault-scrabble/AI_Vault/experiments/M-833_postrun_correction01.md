# M833 post-run metadata correction 01

The frozen M833 v03 runner and `M-833_manifest_v03.json` both identify `M-833_amendment02.md`, which contains the active-strata correction actually used for the run. The result JSON's free-text `amendment` field was inherited from the v02 runner and incorrectly names amendment01. This is a metadata-only labeling error: the v03 source, v03 freeze, input hashes, active-strata counts, evaluator values, analysis, and registered gates are unchanged. Preserve the original result JSON; use amendment02 as the authoritative run amendment.
