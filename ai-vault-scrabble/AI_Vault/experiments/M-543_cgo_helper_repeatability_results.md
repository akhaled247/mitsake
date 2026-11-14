# M543 cgo helper repeatability results

**Classification:** non-seed helper/runtime diagnostic.

All five direct launches on the frozen M539 CGP succeeded: 5/5 exit code 0, no timeouts, each returned `13F CENTRA.S`, with median wall 3.09s. The frozen helper hash matches M530's helper; all M543 frozen hashes still match. This rules against a general launch failure on this fixture/environment, but does not reproduce or explain M542's state-specific or transient exit.

The runner wrote the complete raw JSON after all five calls, then exited nonzero because its printed summary attempted to sum a boolean and a play string. No helper call was retried. The raw calls and frozen runner are retained; this is a reporting defect, not a failed helper call.

No seed was used. Next: collect histories on the next fresh block under strict pre-run hash verification and fail-fast launch sequencing; if a helper failure recurs, retain the exact input state for diagnosis.
