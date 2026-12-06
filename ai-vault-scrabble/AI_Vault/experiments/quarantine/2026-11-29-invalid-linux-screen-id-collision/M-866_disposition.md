# M866 disposition

M866 stopped on the first control-arm helper invocation. The collector created the game from seed 20297486, then the helper rejected the copied invalid master-seed string before making a move. No game outcome was recorded. Under the registered stop rule, retire seed 20297486 and do not retry it. This is a setup failure, not an engine result. Preserve partial logs. M867 uses the next fresh seed and a verified hexadecimal master seed.
