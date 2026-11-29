# M780 amendment 01: require the experiment-specific runner path

Before M780 source freeze or seed invocation, audit of M779's startup failure found that the M779 collector invoked `m777_run_cluster.py`. M780's preflight now asserts its cluster runner resolves to `mitsake/scripts/m780_run_cluster.py`, that the reserved seed is in M780's range, and that the child reports zero game calls and no seed consumption. The collection runner persists child stdout/stderr and command/cwd provenance on startup failures. No M780 arm, seed, outcome gate, or threshold changed.
