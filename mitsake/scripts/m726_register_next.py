"""Add selected M727 route to the experiment registry without re-encoding it."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
path = ROOT / "ai-vault-scrabble/AI_Vault/EXPERIMENT_REGISTRY.md"
content = path.read_bytes().decode("cp1252")
if "| M-727 |" in content:
    raise SystemExit("M727 registry row already exists")
row = "| M-727 | Fixed-work rack posterior improves decision value under hidden-rack uncertainty | Sampled public rack posterior from frozen action-policy likelihoods; uniform and true-rack oracle controls | **SELECTED; preregistration/feasibility pending.** New Belief-state family after M726 root-support result. First gate is outcome-blind high-bag sampled-likelihood feasibility and exact low-bag oracle parity; no target seeds reserved. | `experiments/M-726_post_disposition_three_family_slate.md`, `experiments/M-726_external_research_audit.md` |"
match = re.search(r"^\| M-726 \|.*$", content, flags=re.MULTILINE)
if not match:
    raise SystemExit("M726 registry row missing")
end = match.end()
newline = "\r\n" if content[max(0, end-2):end] == "\r\n" else "\n"
content = content[:end] + newline + row + content[end:]
path.write_bytes(content.encode("cp1252"))
print("Registered M727.")
