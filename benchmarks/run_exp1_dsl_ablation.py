# -*- coding: utf-8 -*-
"""Exp 1 Ablation: Cold CLI Subprocess vs Warm In-Process DSL Compilation."""
import json
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
COMPILER_ROOT = ROOT / "third_party" / "custom_dsp_language" / "compile"
sys.path.insert(0, str(COMPILER_ROOT / "src"))

from lh_compiler.compiler import LHCompiler  # noqa: E402


def build_valid_program(n_blocks: int) -> str:
    var_lines = ["  sys0 : System;"]
    body_lines = ["sys0(Author := 1, Config := 100, Date := 2601);"]
    for i in range(n_blocks):
        var_lines.append(f"  v{i} : INT;")
        body_lines.append(f"v{i} := {(i % 30000) + 1};")
    return "PROGRAM BenchProg\nVAR\n" + "\n".join(var_lines) + "\nEND_VAR\n" + "\n".join(body_lines) + "\nEND_PROGRAM\n"


def main():
    compiler = LHCompiler()
    scales = [10, 50, 100, 200, 500]
    rows = []
    with tempfile.TemporaryDirectory(prefix="lh_exp1_") as tmp:
        tmp_dir = Path(tmp)
        warm_src = tmp_dir / "warmup.lh"
        warm_src.write_text(build_valid_program(5), encoding="utf-8")
        compiler.compile_file(str(warm_src), str(tmp_dir / "warmup.code"))

        for n in scales:
            src_path = tmp_dir / f"scale_{n}.lh"
            out_inproc = tmp_dir / f"inproc_{n}.code"
            out_cli = tmp_dir / f"cli_{n}.code"
            src_text = build_valid_program(n)
            src_path.write_text(src_text, encoding="utf-8")

            inproc_ms = []
            for _ in range(5):
                t0 = time.perf_counter()
                res = compiler.compile_file(str(src_path), str(out_inproc))
                t1 = time.perf_counter()
                assert res.success, f"In-proc {n} failed: {res.errors}"
                inproc_ms.append((t1 - t0) * 1000.0)

            cli_ms = []
            for _ in range(5):
                t0 = time.perf_counter()
                proc = subprocess.run(
                    [sys.executable, str(COMPILER_ROOT / "lmc.py"), str(src_path), "-o", str(out_cli)],
                    capture_output=True, text=True, encoding="utf-8"
                )
                t1 = time.perf_counter()
                assert proc.returncode == 0, f"CLI {n} failed: {proc.stderr}"
                cli_ms.append((t1 - t0) * 1000.0)

            med_in = statistics.median(inproc_ms)
            med_cli = statistics.median(cli_ms)
            mean_in = statistics.mean(inproc_ms)
            sd_in = statistics.stdev(inproc_ms) if len(inproc_ms) > 1 else 0.0
            mean_cli = statistics.mean(cli_ms)
            sd_cli = statistics.stdev(cli_ms) if len(cli_ms) > 1 else 0.0
            rows.append({
                "blocks": n,
                "runs": len(inproc_ms),
                "sourceBytes": len(src_text.encode("utf-8")),
                "inProcMedianMs": round(med_in, 2),
                "inProcMeanMs": round(mean_in, 2),
                "inProcSdMs": round(sd_in, 2),
                "inProcMinMs": round(min(inproc_ms), 2),
                "inProcMaxMs": round(max(inproc_ms), 2),
                "inProcSamplesMs": [round(x, 2) for x in inproc_ms],
                "inProcBlocksPerSec": round(n / (med_in / 1000.0), 1),
                "coldCliMedianMs": round(med_cli, 2),
                "coldCliMeanMs": round(mean_cli, 2),
                "coldCliSdMs": round(sd_cli, 2),
                "coldCliMinMs": round(min(cli_ms), 2),
                "coldCliMaxMs": round(max(cli_ms), 2),
                "coldCliSamplesMs": [round(x, 2) for x in cli_ms],
                "speedupRatio": round(med_cli / med_in, 2),
            })

    out_file = Path(__file__).resolve().parent / "exp1_dsl_ablation.json"
    out_file.write_text(json.dumps({"scales": rows}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"scales": rows}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
