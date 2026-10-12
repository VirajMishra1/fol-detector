"""Record an isolated environment and require working CUDA on the allocated GPU."""
import argparse
import importlib.metadata as metadata
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import sysconfig
import hashlib
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.retention_v2 import atomic_json, run_dir

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--run-id", required=True); args = p.parse_args()
    import torch
    cuda_root = Path(os.environ.get("CUDA_HOME", ""))
    nvcc = cuda_root / "bin" / "nvcc"
    if not nvcc.is_file() or not (cuda_root / "include" / "cuda_runtime.h").is_file():
        raise RuntimeError("Configured CUDA compiler/headers unavailable")
    nvcc_version = subprocess.check_output([str(nvcc), "--version"], text=True).strip()
    if "release 13.0," not in nvcc_version:
        raise RuntimeError("Expected pinned CUDA 13.0 compiler")
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA unavailable: refusing experimental inference")
    # A real operation detects incompatible drivers before model startup.
    assert (torch.ones(2, device="cuda") + 1).sum().item() == 4
    # Triton must compile/load its CUDA helper; CUDA tensor operations alone
    # do not detect missing Python development headers.
    from triton.runtime import driver
    target = driver.active.get_current_target()
    if target.backend != "cuda":
        raise RuntimeError("Triton selected a non-CUDA target")
    header = Path(sysconfig.get_paths()["include"]) / "Python.h"
    if not header.is_file():
        raise RuntimeError("Matching Python development headers unavailable")
    if os.environ.get("VLLM_USE_FLASHINFER_SAMPLER") != "0":
        raise RuntimeError("Frozen all-greedy run requires unused FlashInfer sampler disabled")
    runtime = {"cuda_home": str(cuda_root), "nvcc": str(nvcc),
               "nvcc_version": nvcc_version,
               "cxx": os.environ.get("CXX"), "flashinfer_sampling_policy": "disabled; temperature-zero requests already use native greedy path","python_include": str(header.parent),
               "python_header_sha256": hashlib.sha256(header.read_bytes()).hexdigest(),
               "python_executable_sha256": hashlib.sha256(Path(sys.executable).resolve().read_bytes()).hexdigest(),
               "triton_target": str(target),"python": platform.python_version(), "executable": sys.executable,
               "packages": dict(sorted((d.metadata["Name"], d.version) for d in metadata.distributions())),
               "torch_cuda": torch.version.cuda, "gpu": torch.cuda.get_device_name(0),
               "nvidia_smi": subprocess.check_output(["nvidia-smi", "--query-gpu=name,driver_version,memory.total", "--format=csv,noheader"], text=True).strip(),
               "node": platform.node(), "job": os.environ.get("SLURM_JOB_ID", "local")}
    out = run_dir(args.run_id); out.mkdir(parents=True, exist_ok=True)
    atomic_json(out / ("runtime-" + runtime["job"] + ".json"), runtime)
    print(json.dumps({k: runtime[k] for k in ("python", "torch_cuda", "gpu", "nvidia_smi", "job", "triton_target", "flashinfer_sampling_policy")}))
