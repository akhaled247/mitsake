-- Generate ranked plays from CGP snapshot; lexicon comes from the CGP line (NWL23 on ladder).
local macondo = require("macondo")
local f = assert(io.open(os.getenv("CGP_FILE"), "r"))
local cgp = f:read("*l")
f:close()
macondo.load("cgp " .. cgp)
local limit = os.getenv("GEN_LIMIT") or "30"
local out = macondo.gen(limit)
print("GEN_TABLE_START")
print(out)
print("GEN_TABLE_END")
