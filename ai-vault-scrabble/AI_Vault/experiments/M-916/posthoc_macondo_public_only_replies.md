# M916 public-only Macondo action diagnostic

Classification: post-hoc, exploratory, no inference. This is not a strength comparison or promotion evidence.

I selected search decision indices 0 and 4 from each of the ten M916 completed games. Paired arms share the same public board/rack at both sampled decision indices, so the ten distinct states were evaluated twice. For each state I serialized only the public board, acting rack, public scores, side to move, and consecutive-zero count to CGP; the opponent rack was cleared. Macondo v0.13.9 `SIMMING_BOT` ran with four threads and a deterministic state-derived seed. Raw actions are in `posthoc_macondo_public_only_replies.json`.

The helper returned the same action on both copies of all ten states, as expected from identical public inputs and seeds. At the move-notation level it differed from Mitsake on seven states: one opening differed only in orientation for JUG; the other differences included ATOLL versus ALLOT, playing REV versus exchanging RVWW, BEAK versus BAKE, RAVELLERS versus SLAVER, and SAITH versus SITH. These are leads for focused evaluation, not mistakes established by an oracle. Different legal plays may have similar or better expected value, and CGP clears the opponent rack, so Macondo's modeled unseen pool does not preserve the real bag/opponent-rack split.

No hidden rack or M916 game outcome was used to choose or score these recommendations. The diagnostic does not establish a treatment effect. Next useful check: replay each public state under matched hidden-rack sampling and compare candidate continuation distributions and leave values, then preregister any resulting engine change on fresh seeds.
