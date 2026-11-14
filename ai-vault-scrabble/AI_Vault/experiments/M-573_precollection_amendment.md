# M573 precollection amendment: mutually exclusive telemetry flags

The first panel invocation exited with argument-validation status 2 and the message `select only one acting rack for a turn telemetry stream`. It terminated before panel initialization: no game, seed draw, Macondo request, Mitsake decision, or turn record occurred; no panel JSON or JSONL was produced. This is a harness invocation error, not a feasibility outcome. The reserved fresh block 20269978-20269987 remains unused.

The frozen panel command incorrectly combined `--include-search-rack-in-turns` with `--include-macondo-rack-in-turns`. M573 requires only the actual Macondo rack, captured after the opponent chooses, so the corrected command drops `--include-search-rack-in-turns` and retains `--include-macondo-rack-in-turns`. No algorithm, opponent, timeout, court, seed, or registered gate changes. The corrected command and amendment are added to the implementation freeze before collection.
