# M843 disposition: preserve VOI primitive; quarantine pre-freeze run

The implementation computed exact expected decision value over a finite belief and signal model. Three focused tests passed; the runner reported all nine frozen example gates passing. However, the formal runner was executed before source hashes were frozen, contrary to the preregistered sequence. Record the full result as `PROTOCOL_INVALID_EXPLORATORY_ONLY`; no registered gate is adjudicated.

The observed examples show why entropy can be decision-irrelevant: a perfect one-bit signal carried zero action value, while a lower-entropy noisy signal carried VOI 5/2. This is a constructed mathematical counterexample, not evidence that an engine agent benefits from the primitive. No Scrabble or strength claim follows.

Preserve the source as a research stepping stone, but do not rerun the same cases and call them confirmation. The next substantive experiment requires a new frozen case family, independent exact oracle, source freeze before formal execution, and a transfer question tied to legal Scrabble decisions. The current champion/defaults remain unchanged.
