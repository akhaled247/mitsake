"""Reproduce Windows manifest replacement collisions with concurrent readers."""
from __future__ import annotations
import argparse
import os
import subprocess
import tempfile
import time
from pathlib import Path


def run_case(mode: str, seconds: float) -> dict:
    with tempfile.TemporaryDirectory(prefix="scrabble-manifest-race-") as directory:
        root=Path(directory);target=root/"manifest.json";target.write_text('{"n":0}',encoding="utf-8")
        reader=None
        if mode!="none":
            share=("[IO.FileShare]::Read" if mode=="restrictive" else
                   "([IO.FileShare]::ReadWrite -bor [IO.FileShare]::Delete)")
            script=(f"$p='{target}';$share={share};$opens=0;"
                    f"$sw=[Diagnostics.Stopwatch]::StartNew();"
                    f"while($sw.Elapsed.TotalSeconds -lt {seconds}){{"
                    "try{$f=[IO.File]::Open($p,[IO.FileMode]::Open,[IO.FileAccess]::Read,$share);"
                    "$opens++;Start-Sleep -Milliseconds 8;$f.Dispose()}catch{};"
                    "Start-Sleep -Milliseconds 1};Write-Output $opens")
            reader=subprocess.Popen(
                ["powershell","-NoProfile","-Command",script],
                stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,
            )
        attempts=failures=0;deadline=time.monotonic()+seconds
        while time.monotonic()<deadline:
            source=root/f"replacement-{attempts}.json"
            source.write_text('{"n":1}',encoding="utf-8")
            try:os.replace(source,target)
            except PermissionError:failures+=1
            attempts+=1
        opens=0
        if reader is not None:
            out,err=reader.communicate(timeout=5)
            if reader.returncode!=0:raise RuntimeError(f"PowerShell reader failed: {err}")
            opens=int(out.strip().splitlines()[-1])
            if opens==0:raise RuntimeError("reader did not open the manifest; invalid test")
        return {"mode":mode,"duration_seconds":seconds,"replace_attempts":attempts,
                "permission_errors":failures,"reader_successful_opens":opens,
                "failure_fraction":failures/attempts if attempts else 0.0}


def main()->int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds-per-case",type=float,default=2.0)
    args=parser.parse_args()
    if os.name!="nt":raise SystemExit("this probe requires Windows")
    import json
    print(json.dumps([run_case(mode,args.seconds_per_case)
                      for mode in ("none","restrictive","shared-delete")],indent=2))
    return 0

if __name__=="__main__":raise SystemExit(main())
