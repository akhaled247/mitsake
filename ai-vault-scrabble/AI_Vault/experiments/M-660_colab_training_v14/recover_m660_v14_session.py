"""Rebuild only the local Colab CLI state for M660's confirmed orphan runtime.

Reads the active assignment through the official CLI client, matches the exact
endpoint captured in the M660 notebook log, and stores it through Colab's
StateStore API. Secret proxy credentials are never printed.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from colab_cli.common import state as default_state
from colab_cli.state import SessionState, StateStore


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--endpoint", default="gpu-t4-s-ass1c3-3gija4kkzj0fp")
    parser.add_argument("--session", default="m660-factorized-policy-v14")
    parser.add_argument(
        "--state-path",
        default="/tmp/colab-gpu-workbench-m660-v14-recovery.json",
    )
    args = parser.parse_args()
    matches = [
        item for item in default_state.client.list_assignments()
        if item.endpoint == args.endpoint
    ]
    if len(matches) != 1:
        raise RuntimeError(f"expected exactly one matching assignment; found {len(matches)}")
    assignment = matches[0]
    if assignment.accelerator.value != "T4":
        raise RuntimeError(f"matched assignment is not T4: {assignment.accelerator.value}")
    proxy = assignment.runtime_proxy_info
    recovered = SessionState(
        name=args.session,
        token=proxy.token,
        url=proxy.url,
        endpoint=assignment.endpoint,
        token_expires_at=proxy.expires_at(),
        variant=assignment.variant.name,
        accelerator=assignment.accelerator.value,
        machine_shape=assignment.machine_shape.name,
    )
    target = Path(args.state_path)
    existing = StateStore(str(target)).list()
    if existing and set(existing) != {args.session}:
        raise RuntimeError("refusing to replace recovery state containing other sessions")
    StateStore(str(target)).add(recovered)
    print(json.dumps({
        "status": "STATE_RESTORED",
        "session": args.session,
        "endpoint": assignment.endpoint,
        "accelerator": assignment.accelerator.value,
        "state_path": str(target),
        "secret_values_printed": False,
    }))


if __name__ == "__main__":
    main()
