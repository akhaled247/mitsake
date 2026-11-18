"""Non-label diagnostic for the M660 Colab upload-to-exec handoff."""
from __future__ import annotations
import json
import platform
import sys
import time
from pathlib import Path

probe_id = "M660-HANDOFF-20261115-A"
content = Path("/content")
started = {"probe_id": probe_id, "event": "ENTRY_STARTED", "utc_epoch": time.time(),
           "python": sys.version, "platform": platform.platform(), "cwd": str(Path.cwd())}
(content / "M660_handoff_probe_started.json").write_text(json.dumps(started, indent=2) + "\n", encoding="utf-8")
print("M660_HANDOFF_PROBE_STARTED=" + json.dumps(started), flush=True)
try:
    import torch
    started["torch"] = torch.__version__
    started["cuda_available"] = torch.cuda.is_available()
    started["gpu_name"] = torch.cuda.get_device_name(0) if torch.cuda.is_available() else None
except Exception as exc:
    started["torch_probe_error"] = f"{type(exc).__name__}: {exc}"
completed = {**started, "event": "ENTRY_COMPLETE", "result": "transport_probe_only"}
path = content / "M660_handoff_probe_completed.json"
path.write_text(json.dumps(completed, indent=2) + "\n", encoding="utf-8")
print("M660_HANDOFF_PROBE_COMPLETE=" + json.dumps(completed), flush=True)
