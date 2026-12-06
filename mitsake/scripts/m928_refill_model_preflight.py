"""Check table support before running the M-928 full-rack model."""
import hashlib
import json
import os
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO/'mitsake'))
TABLE = REPO/'.tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.klv2'
os.environ['MITSAKE_NWL23_KLV2_PATH'] = str(TABLE)
from scrabble_engine.klv2_reader import KLV2, _letters_to_machine

OUT = REPO/'ai-vault-scrabble/AI_Vault/experiments/M-928'
if (OUT/'preflight.json').exists():
    raise RuntimeError('preflight already recorded')
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
freeze = {str(p.relative_to(REPO)): sha(p) for p in [
    Path(__file__), OUT/'preregistration.md', TABLE,
    REPO/'mitsake/scrabble_engine/refill_expectation.py',
    REPO/'mitsake/scrabble_engine/klv2_reader.py',
    REPO/'mitsake/scrabble_engine/kwg_reader.py',
]}
(OUT/'preflight_freeze.json').write_text(json.dumps(freeze,indent=2)+'\n')
k = KLV2.from_path(TABLE)
probes = []
for rack in ['AEINST','AEINRST','AAAAAAA','AEIRST?']:
    index = k._kwg.word_index_of(k._word_counts, _letters_to_machine(list(rack)))
    probes.append({'rack':rack,'present':0<=index<len(k._leave_values)})
result = {'status':'MODEL_SUPPORT_FAILED' if any(not p['present'] for p in probes) else 'SUPPORT_PROBES_PASS',
          'probes':probes, 'position_values_computed':0,
          'note':'Missing table entries return zero in the legacy reader; do not treat these as trained rack values. Probes are structural checks, not an exhaustive support proof.'}
(OUT/'preflight.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
