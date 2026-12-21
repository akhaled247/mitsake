"""M1251 parameterization of the independent paired-world holdout audit."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import m1247_holdout_audit as audit

EXPERIMENT_ID = "M1251"
BASE_SEED = 20302683
MASTER_SEED = 12_510_001
BOOTSTRAP_SEED = 125_103_001


def main() -> int:
    audit.EXPERIMENT_ID = EXPERIMENT_ID
    audit.BASE_SEED = BASE_SEED
    audit.MASTER_SEED = MASTER_SEED
    audit.BOOTSTRAP_SEED = BOOTSTRAP_SEED
    return audit.main()


if __name__ == "__main__":
    raise SystemExit(main())
