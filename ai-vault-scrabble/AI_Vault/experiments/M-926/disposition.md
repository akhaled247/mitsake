# M-926 disposition

Two eligible public endgame positions were frozen from reused M-916 development trajectories. This is development diagnosis, not fresh competitive confirmation.

- Four versus two rack tiles: baseline and corrected Python search both returned spread +94 in 120 nodes. The unpruned reference hit its preregistered 100,000-node limit, so this position remains unadjudicated. No exact-reference claim.
- One versus two rack tiles: baseline and corrected search both returned spread -128 in 34 nodes. Independent unpruned minimax returned -128; each selected move also had reference utility -128. Reference completed in 975 visited nodes.

No observed baseline error on the one adjudicated real position. One of two reference solves capped. The constructed regression remains the demonstrated correctness improvement. There is no statistical basis here for strength or timing improvement, and no promotion.

Implementation detail: the solver under test and reference search are Python. Legal move generation is shared and defaults to native Rust in this environment: SCRABBLE_NATIVE=0 does not override the default SCRABBLE_ENGINE=rust. Therefore these results are not independent move-generation checks. The source freeze hashes the baseline/corrected solvers, lexicon, script, preregistration, fixtures and source logs; shared Game/move-generation dependency hashes were not included prospectively, a reproducibility limitation to fix in future comparisons.

The deployed SearchAgent uses native exact search when Rust is enabled. This Python correction must not be credited with native speed or strength changes. For next strength-bearing work prioritize the native route, with more real-position oracle coverage before changing its dispatch threshold or search policy. Existing native endgame tests already cover lower/upper bound probing; repeating the Python correction in Rust is unnecessary.
