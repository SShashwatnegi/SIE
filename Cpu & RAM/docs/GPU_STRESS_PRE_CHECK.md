# GPU Stress Workload — Pre-Code Checklist

Before writing the GPU stress worker (and integrating it like CPU/RAM), run these checks.

---

## 1. Environment checks

| Check | How to verify |
|-------|----------------|
| **NVIDIA GPU present** | Device Manager → Display adapters, or run `nvidia-smi` in a terminal. |
| **CUDA toolkit installed** | `nvidia-smi` shows driver version; for CuPy you need a matching [CuPy wheel](https://docs.cupy.dev/en/stable/install.html) for your CUDA version. |
| **Python can see GPU** | Run the smoke test script (below). |
| **CuPy optional dependency** | Add `cupy-cuda12x` (or matching your CUDA) to `requirements.txt` when we implement the worker; keep it optional so the project still runs on CPU-only machines. |

---

## 2. Run the smoke test (do this first)

From the project root:

```bash
python workload/check_gpu.py
```

This script:

- Tries to import CuPy.
- If successful: reports GPU name, total/free VRAM, and runs a small matrix multiply on the GPU.
- If it fails: prints what went wrong (no GPU, CUDA mismatch, etc.).

**Do not proceed with GPU stress code until this script runs successfully.**

---

## 3. Design decisions (aligned with CPU/RAM)

| Topic | Decision |
|-------|----------|
| **Library** | Use **CuPy** (already used in `system_probe.detect_gpu()`). Same NumPy-like API as your CPU worker, keeps stack consistent. |
| **Safe limit** | Add a **VRAM limit** to the safe operating envelope (e.g. use up to 70–80% of *free* VRAM at start, similar to 30% of free RAM for memory worker). |
| **Worker API** | Mirror `CPUWorker`: `start(intensity)`, `stop()`, optional `update_intensity()` for adaptive phase. Intensity could be matrix size or number of concurrent GPU ops. |
| **PhaseManager** | Add an optional `GpuWorker`; start/stop it in the same phases as the memory worker (after warmup, before cooldown). Only start if `gpu_available` in the envelope is True. |
| **Telemetry** | Later: add GPU metrics (VRAM used %, GPU utilization or temp if available) to `TelemetryLogger` and CSV for analysis/adaptive control. |

---

## 4. What to add to the codebase (after smoke test passes)

1. **core/system_probe.py**  
   - Add `get_gpu_info()` (device name, total VRAM, free VRAM) when CuPy is available.  
   - In `generate_safe_operating_envelope()`, add e.g. `gpu_vram_stress_gb` (e.g. 0.7 * free VRAM at probe time).

2. **workload/gpu_worker.py**  
   - New class `GpuWorker`: CuPy-based matrix multiply (or similar) loop, with configurable size/duration to respect `gpu_vram_stress_gb`.  
   - `start(intensity)`, `stop()`, and optionally `update_intensity()`.

3. **workload/test_gpu_worker.py**  
   - Standalone script (like `test_cpu_worker.py` / `test_memory_worker.py`) to run the GPU worker for a few seconds and then stop.

4. **controller/phase_manager.py**  
   - Accept optional `gpu_worker` and `gpu_available` (or read from envelope).  
   - Start GPU worker with CPU/memory in peak phase; stop before cooldown.

5. **main_test.py**  
   - If `gpu_available`: create `GpuWorker`, pass safe VRAM limit, and pass the worker into `PhaseManager`.

6. **Optional:** Telemetry and adaptive control for GPU (VRAM %, utilization) once the basic worker and phases work.

---

## 5. Summary

- **Before writing code:** Run `python workload/check_gpu.py`. Ensure it reports GPU and VRAM and runs the small GPU matrix multiply.  
- **Then:** Extend system probe with GPU info and safe VRAM limit, implement `GpuWorker` and its test script, then integrate into `PhaseManager` and `main_test.py` behind `gpu_available`.
