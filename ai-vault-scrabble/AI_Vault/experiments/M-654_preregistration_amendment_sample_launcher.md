# M654 sample launcher correction

The first timing-sample launch failed during Python import before any fixture or timer was accessed because the script added the repository package root after importing `scrabble_engine`. Move those imports below the path setup, freeze the corrected launcher, then rerun the unchanged ten-per-cap sample. The failed attempt produced no measurements and is not included in the sample. Scientific gates and fixture remain unchanged.
