# M580 results: root completeness diagnostic invalid

**Disposition:** registered quality gate failed; no root-completeness inference.

All eight calls completed, and treatment movegen interruption was recorded in all eight. However, the diagnostic assumed `SearchStats.root_legal_moves` exposed the native root-play count; it remained zero in both arms because the native bridge does not populate that field. Its action validator also classified exchange as illegal without checking the Scrabble exchange rules. The control-parity and legality gates therefore failed. Do not interpret the script's `partial_root_states=8` as evidence of incomplete roots.

The raw output motivated a corrected held-out diagnostic. M581 independently validated legal exchanges and used the explicit fallback behavior instead of the unavailable root-count statistic. M580 itself remains invalid.

