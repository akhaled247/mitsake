# M842 disposition: retire the frame after bounded exact enumeration stop

The fresh local fixture acquisition worked: seed 8421001 reached the frozen eligibility gate at ply 34, with per-ten-move progress captured. The M841 supervisor terminated and reaped the direct child at its 120s hard cap. Exact 720-world physical/grouped enumeration produced no persisted values and did not finish. The child had not persisted the public fixture before entering the diagnostic, so there is no recoverable state artifact; do not replay the seed because the frame is retired.

Classification: **operational/resource failure after fixture acquisition**, not an algorithm result and not a source-generator failure. The watchdog itself behaved as registered. The tested exhaustive diagnostic is too expensive for the 120s budget in this implementation, but the experiment cannot isolate which transition/oracle substage dominates because no finer progress was instrumented. No action values or partial aggregate are analyzed.

Retire all source seeds 8421001-8421010. Do not increase the timeout and repeat, reuse the 8421001 position, or edit thresholds based on this run. Preserve the M839 exact oracle as an unverified stepping stone. Next, select a distinct-family slate and design a substantially smaller diagnostic or another high-impact mechanism; any later information-set experiment must persist the public fixture before enumeration and checkpoint diagnostic substage progress before consuming a new seed frame.

Reproduction was the single frozen invocation from repository root: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m842_supervised_information_set.py`. All preregistered source hashes matched before execution; see manifest and raw parent/child logs.
