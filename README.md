# SIE — System Integrity Evaluation

Real-time system monitoring and stress evaluation with two modules: **CPU & RAM** and **GPU**. Each module provides telemetry, workload generation, and (where applicable) ML-based power prediction and dashboards.

---

## Project structure

```
SIe/
├── Cpu & RAM/          # Module 1: CPU and RAM monitoring & stress
│   ├── api/            # FastAPI server for dashboard metrics
│   ├── core/           # Telemetry logger, system probe
│   ├── controller/     # Phase manager (stress phases)
│   ├── workload/       # CPUWorker, MemoryWorker, tests
│   ├── run_dashboard.py
│   └── main_test.py    # Run stress test + API
├── gpu_sie/            # Module 2: GPU monitoring & power prediction
│   ├── core/           # GPU telemetry logger (NVML, carbon tracking)
│   ├── workload/       # GPUWorker (PyTorch/CUDA matmul stress)
│   ├── ml/             # Preprocess, train (power prediction model)
│   ├── dashboard/      # Streamlit app (live power, CO₂, predictions)
│   ├── data/           # gpu_telemetry.csv (written at runtime)
│   ├── main_gpu.py     # Calibration run (phased stress)
│   ├── run_25min.py    # 25-min sustained run for live dashboard
│   └── SYSTEM_DESIGN.md
├── docs/
├── README.md           # This file
└── requirements.txt   # Combined dependencies for both modules
```

---

## Module 1: CPU & RAM

**Purpose:** Stress and monitor CPU and RAM with a React dashboard backed by a FastAPI API.

### Features

- **CPU stress:** `CPUWorker` — matrix multiplication (NumPy) across configurable threads; `update_threads(n)` for dynamic load.
- **RAM stress:** `MemoryWorker` — allocates a configurable GB of RAM and runs continuous read/write with stride access.
- **Telemetry:** `TelemetryLogger` and system probe (CPU usage, RAM, thread count, optional HWiNFO metrics).
- **Phases:** `PhaseManager` drives warm-up, peak, adaptive, and cooldown using a safe operating envelope (e.g. `safe_threads` from system probe).

### Metrics (dashboard)

- CPU usage (psutil)
- RAM usage (psutil)
- CPU temperature, power, P-core frequency (HWiNFO Remote Sensor Monitor on port 8085)
- Thread count from stress test

### Quick start (CPU & RAM)

```bash
cd "Cpu & RAM"
pip install -r ../requirements.txt

# Terminal 1 — API only (monitoring without stress)
python run_dashboard.py

# Terminal 2 — React dashboard
cd dashboard && npm install && npm run dev
# Open http://localhost:5173

# Or run stress test (starts API automatically)
python main_test.py
# Keep dashboard open at http://localhost:5173
```

---

## Module 2: GPU (gpu_sie)

**Purpose:** GPU stress, telemetry, and a **power-aware sustained intelligence** pipeline: log GPU metrics, train a model to predict future GPU power, and show live power/CO₂/predictions in a Streamlit dashboard.

### What the GPU module does

| Component | Role |
|-----------|------|
| **workload/gpu_worker.py** | `GPUWorker`: PyTorch/CUDA matrix multiply (`A @ B`) on configurable tensor size and multiple CUDA streams. Drives sustained GPU load; `update_intensity(tensor_size=..., sleep_time=...)` varies stress. |
| **core/gpu_telemetry_logger.py** | `GPUTelemetryLogger`: NVML-based sampling every 0.5 s. Logs `gpu_util`, `gpu_temp`, `gpu_power`, `vram_used`, `gpu_clock`, `intensity`. Includes `CarbonTracker`: energy (kWh) and CO₂ (e.g. India 820 g CO2/kWh). Writes **data/gpu_telemetry.csv**. |
| **ml/preprocess.py** | Loads telemetry CSV, adds lag features (`lag_1_power`, `lag_2_power`, `lag_1_clock`), target `future_gpu_power`. Fits `StandardScaler`, saves `scaler.pkl` and `processed_data.pkl`. |
| **ml/train.py** | Loads processed data, trains `RandomForestRegressor` for next-step power prediction, saves **ml/model.pkl**. Reports R², MAE, RMSE. |
| **dashboard/app.py** | Streamlit dashboard: 20‑min rolling window, live power vs predicted power, temperature, CO₂/energy, status (WARNING if predicted power > 85 W). Uses Plotly for charts; optional fragment/autorefresh. |
| **main_gpu.py** | **Calibration run** (~12 min): warm-up (2 min, tensor 2048) → peak (3 min, 4096) → adaptive (5 min, 3072) → cooldown (2 min, 2048). Overwrites telemetry; used to collect training data. |
| **run_25min.py** | **Sustained run** (25 min) at fixed intensity (e.g. 3072). For live dashboard demos; start dashboard first, then run this. |

### Design (power before temperature)

GPUs often throttle on **power** before temperature. This module focuses on:

- Logging and **predicting GPU power** (not just utilization).
- Carbon and energy tracking from power.
- Dashboard status: throttling risk (e.g. predicted power > 85 W) vs stable.

See **gpu_sie/SYSTEM_DESIGN.md** for stress strategy, phase plan, and graph rationale.

### Quick start (GPU)

```bash
cd gpu_sie
pip install -r ../requirements.txt

# 1. Collect telemetry (calibration run, ~12 min)
python main_gpu.py

# 2. Train model (needs data/gpu_telemetry.csv)
python ml/preprocess.py
python ml/train.py

# 3. Start GPU dashboard
streamlit run dashboard/app.py
# Open URL (e.g. http://localhost:8501)

# 4. Optional: 25-min live run (start dashboard first, then in another terminal)
python run_25min.py
```

### GPU requirements

- NVIDIA GPU with NVML (drivers).
- CUDA and PyTorch for `GPUWorker`.

---

## Dependencies (unified)

Install once from repo root for both modules:

```bash
pip install -r requirements.txt
```

- **CPU & RAM:** psutil, numpy, pandas, scikit-learn, matplotlib, streamlit, py-cpuinfo, requests, fastapi, uvicorn.
- **GPU:** adds pynvml, torch, joblib, streamlit-autorefresh, plotly (see **requirements.txt**).

For the CPU & RAM **React** dashboard, also run `cd "Cpu & RAM/dashboard" && npm install`.

---

## Summary

| Module    | Stress              | Telemetry / API        | Dashboard / ML                          |
|-----------|---------------------|------------------------|-----------------------------------------|
| **CPU & RAM** | CPUWorker, MemoryWorker | FastAPI + TelemetryLogger, HWiNFO (optional) | React app (port 5173)                   |
| **GPU**       | GPUWorker (PyTorch matmul) | NVML → gpu_telemetry.csv, CarbonTracker   | Streamlit (port 8501), power prediction (RandomForest) |

Both modules are independent: run CPU & RAM from `Cpu & RAM/` and GPU from `gpu_sie/` with the same **requirements.txt** at the repo root.
