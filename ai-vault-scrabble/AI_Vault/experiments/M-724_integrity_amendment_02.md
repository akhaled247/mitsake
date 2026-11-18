# M724 integrity amendment 02

**Recorded before any second fixture attempt or M724 value evaluation.**

The first seed-free fixture attempt reached the legality gate and stopped before native depth-2 value calls. It failed because the implementation assumed the top 12 from `equity_score_union` must match the prefix of a request to rank every legal move. The registered hypothesis only requires the first 12 unique native-ranked actions and legal-move parity; full-list order equality is not a registered condition. The failure report is `M-724_runtime_probe.json` (SHA-256 `a2c5640bd8bcc7676314b9e5d16b3b1a962a029d816277e412418c63f0e120d7`); no numeric values or target seeds were persisted.

Correction: request only the native top 12 for the registered candidate support, independently verify Python/native legal-set equality, and verify that the 12 actions are unique legal actions. Add focused tests for this exact integrity contract. This repairs implementation scope without changing treatment, control, metric, or candidate definition.

Retire the entire original seed-free fixture frame 7240001-7240020 after the integrity stop; do not rerun those seeds or examine any values. Use the next predeclared disjoint seed-free frame 7240101-7240120 for one no-replacement feasibility attempt. The M724 target frame remains unchanged at 7240201-7240500, unreserved and untouched. If the replacement fixture frame fails any gate, stop M724 before target reservation.
