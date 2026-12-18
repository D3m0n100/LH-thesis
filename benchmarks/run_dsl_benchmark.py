# -*- coding: utf-8 -*-
"""Thesis Suite A Benchmark: DSL Compiler Scale Throughput & Fail-Closed Safety."""
import json
import os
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


def run_scale_benchmark():
    compiler = LHCompiler()
    scales = [10, 50, 100, 200, 500]
    results = []
    with tempfile.TemporaryDirectory(prefix="lh_dsl_scale_") as tmp:
        tmp_dir = Path(tmp)
        # Warm-up once
        warm_src = tmp_dir / "warmup.lh"
        warm_src.write_text(build_valid_program(5), encoding="utf-8")
        compiler.compile_file(str(warm_src), str(tmp_dir / "warmup.code"))

        for n in scales:
            src_path = tmp_dir / f"scale_{n}.lh"
            out_path = tmp_dir / f"scale_{n}.code"
            source_text = build_valid_program(n)
            src_path.write_text(source_text, encoding="utf-8")
            timings_ms = []
            instr_count = 0
            code_bytes = 0
            for _ in range(5):
                t0 = time.perf_counter()
                res = compiler.compile_file(str(src_path), str(out_path))
                t1 = time.perf_counter()
                assert res.success, f"Scale {n} failed: {res.errors}"
                timings_ms.append((t1 - t0) * 1000.0)
                instr_count = len(res.instructions)
                code_bytes = out_path.stat().st_size if out_path.exists() else 0
            med_ms = statistics.median(timings_ms)
            results.append({
                "blocks": n,
                "sourceBytes": len(source_text.encode("utf-8")),
                "instructionCount": instr_count,
                "codeBytes": code_bytes,
                "medianMs": round(med_ms, 2),
                "minMs": round(min(timings_ms), 2),
                "maxMs": round(max(timings_ms), 2),
                "blocksPerSec": round(n / (med_ms / 1000.0), 1) if med_ms > 0 else 0.0,
            })

        # Cold CLI subprocess benchmark at N=100
        cli_src = tmp_dir / "scale_100.lh"
        cli_out = tmp_dir / "cli_100.code"
        t0 = time.perf_counter()
        proc = subprocess.run(
            [sys.executable, str(COMPILER_ROOT / "lmc.py"), str(cli_src), "-o", str(cli_out)],
            capture_output=True, text=True, encoding="utf-8"
        )
        t1 = time.perf_counter()
        cold_cli = {
            "blocks": 100,
            "returnCode": proc.returncode,
            "elapsedMs": round((t1 - t0) * 1000.0, 2),
        }
    return {"inProcess": results, "coldCli": cold_cli}


def run_fail_closed_benchmark():
    compiler = LHCompiler()
    cases = [
        ("LREAL_type", "PROGRAM P VAR x : LREAL; END_VAR END_PROGRAM\n"),
        ("ARRAY_decl", "PROGRAM P VAR arr : ARRAY[0..3] OF INT; END_VAR END_PROGRAM\n"),
        ("IF_control_flow", "PROGRAM P VAR c : BOOL; v : INT; END_VAR IF c THEN v := 1; END_IF; END_PROGRAM\n"),
        ("FOR_loop", "PROGRAM P VAR i : INT; END_VAR FOR i := 0 TO 5 DO i := i; END_FOR; END_PROGRAM\n"),
        ("STRING_type", "PROGRAM P VAR s : STRING; END_VAR END_PROGRAM\n"),
        ("Incomplete_FB_FilterBW", "PROGRAM P VAR s : System; f : FilterBW; END_VAR s(Author := 1, Config := 100, Date := 2601); f(Freq := 50); END_PROGRAM\n"),
        ("Div_by_zero", "PROGRAM P VAR x : INT; END_VAR x := 10 / 0; END_PROGRAM\n"),
        ("Int32_overflow", "PROGRAM P VAR x : INT; END_VAR x := 99999; END_PROGRAM\n"),
    ]
    rows = []
    with tempfile.TemporaryDirectory(prefix="lh_dsl_fail_") as tmp:
        tmp_dir = Path(tmp)
        for name, code in cases:
            src_path = tmp_dir / f"{name}.lh"
            out_path = tmp_dir / f"{name}.code"
            src_path.write_text(code, encoding="utf-8")
            # Pre-seed stale artifacts to verify atomic cleanup on failure
            for ext in (".code", ".list", ".typ"):
                out_path.with_suffix(ext).write_text("stale_artifact", encoding="utf-8")

            t0 = time.perf_counter()
            res = compiler.compile_file(str(src_path), str(out_path))
            t1 = time.perf_counter()

            stale_removed = all(not out_path.with_suffix(ext).exists() for ext in (".code", ".list", ".typ"))
            source_intact = src_path.exists() and src_path.read_text(encoding="utf-8") == code
            rows.append({
                "case": name,
                "rejected": (not res.success) and len(res.errors) > 0,
                "staleCleaned": stale_removed,
                "sourceIntact": source_intact,
                "elapsedMs": round((t1 - t0) * 1000.0, 2),
                "firstError": res.errors[0] if res.errors else "",
            })
    return rows


def main():
    out_file = Path(__file__).resolve().parent / "dsl_benchmark_result.json"
    payload = {
        "scale": run_scale_benchmark(),
        "failClosed": run_fail_closed_benchmark(),
    }
    out_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
