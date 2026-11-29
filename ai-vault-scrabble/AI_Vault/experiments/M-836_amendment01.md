# M836 amendment 01: script import path

Before any scenario evaluation, attempt 01 failed at module import because Python did not add the package root when the script was launched from `mitsake/`. Add the repository-local `mitsake` directory to `sys.path` before importing the frozen M835 research module. This changes no hypothesis, scenarios, policies, estimator, outcome, or gate. Preserve the original freeze and attempt record; freeze the corrected source as v02 before rerun. The synthetic experiment has no seed frame or hidden outcome labels to retire.
