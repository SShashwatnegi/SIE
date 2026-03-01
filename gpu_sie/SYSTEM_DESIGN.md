# GPU SIE — System Design & Rationale

This document explains how we stress the GPU, how we vary that stress, what the dashboard graphs show, and how they support the project’s objective: a **power-aware sustained performance intelligence engine** that reflects real GPU throttling behavior (power before temperature).

---

## 1. How We Place Stress on the GPU

### What we use

- **PyTorch** and **CUDA** to run compute on the GPU.
- **Matrix multiplication (matmul)** as the stress kernel: we repeatedly compute `A @ B` where `A` and `B` are large square matrices on the GPU. Matmul is compute-bound and keeps the GPU busy, so it drives power and temperature in a predictable way.
- **Tensor size** as the main “intensity” knob: larger matrices do more work per kernel launch (e.g. 2048×2048 vs 4096×4096). We expose this as `tensor_size` in `GPUWorker` and log it as `intensity` in telemetry.
- **Multiple CUDA streams** (default 2): we issue matmuls on separate streams so the GPU can overlap work. This keeps utilization high and avoids idle gaps that would under-represent power under load.
- **No sleep between iterations** in the default worker loop (`sleep_time=0`): the loop does matmul → `torch.cuda.synchronize()` → repeat, so the GPU is driven continuously. Optionally, `sleep_time` can be set to introduce a duty cycle and reduce average load.

### Why this specifically

- **Matmul** is a standard, reproducible way to load the GPU and is representative of many ML/HPC workloads.
- **Tensor size** gives a single, clear lever: bigger = more FLOPs per call = higher power and thermal response.
- **Streams + sync** give sustained load without busy-wait on the CPU, so telemetry reflects real GPU behavior under compute stress.

---

## 2. How We Move / Vary the Stress

### Mechanisms

- **`GPUWorker.update_intensity(tensor_size=..., sleep_time=...)`**  
  - Changing `tensor_size` reallocates new random matrices of that size and uses them in the loop, so the next phase runs at a different compute intensity.  
  - Changing `sleep_time` adds a pause after each sync, lowering effective utilization and power over time.

- **`GPUTelemetryLogger.update_intensity(intensity)`**  
  We pass the same numeric value (e.g. 2048, 3072, 4096) into the logger so each telemetry row has an `intensity` column. That links stress level to power/temp/clock in the data and in the model.

### Where we vary stress

- **`main_gpu.py` (calibration run)**  
  - **Warm-up (2 min):** `tensor_size=2048` — moderate load.  
  - **Peak (3 min):** `tensor_size=4096` — highest load.  
  - **Adaptive (5 min):** `tensor_size=3072` — medium-high.  
  - **Cooldown (2 min):** `tensor_size=2048` — back to moderate.  
  So we deliberately move from low → high → medium → low to capture power and throttling across different stress levels.

- **`run_25min.py`**  
  Single intensity (e.g. 3072) for 25 minutes so the dashboard and model see a long, stable segment of stress for live prediction and chart behavior.

Together, this gives:
- **Phased runs** for training data that include transitions and different power regimes.
- **Steady runs** for live demos and validation of predictions and graphs.

---

## 3. What Graphs We Made and Why

All dashboard charts use a **20-minute rolling window** of telemetry and refresh every 250 ms so the view stays live and recent.

| Chart | What it shows | Why we have it |
|-------|----------------|----------------|
| **GPU Power (actual)** | Instantaneous GPU power (W) over time. | Direct measure of load and the quantity we predict. Shows how power responds to stress and throttling. |
| **GPU Temperature** | GPU temperature over time. | Complements power: thermals follow power and can trigger throttling. We don’t predict temp, but it explains behavior. |
| **GPU Clock** | SM clock over time. | Throttling often shows as clock drops when power or temp limits are hit. This graph shows when and how much the GPU is backing off. |
| **Power vs Predicted Power** | Actual power, model prediction, smoothed prediction, and rolling average power. | Core “intelligence” view: compares real power to predicted future power and to smoothed/rolling views so we can see accuracy and trends. |

Additional logic on the dashboard:

- **Status (warning / stable):** If predicted power > 85 W we show a **warning** (throttling risk); otherwise **stable**. This turns the model into a simple operational signal.
- **Prediction error** and **exponential smoothing** of predicted power are computed and can be used in the fourth chart to reduce noise and show sustained trends.

---

## 4. What the Graphs Prove and How They Solve the Objective

### Objective (short)

Build a system that:

- Logs GPU telemetry in real time.
- Predicts **future GPU power** (not utilization).
- Surfaces that in a live dashboard with rolling charts and a clear status.
- Stays modular and production-friendly.

The underlying assumption: **modern GPUs throttle on power before temperature**. So modeling and visualizing power (and its prediction) is what we need for “power-aware sustained performance.”

### What each graph contributes

1. **GPU Power (actual)**  
   - **Proves:** Power tracks our stress (intensity) and responds to throttling (e.g. drops when the GPU hits limits).  
   - **Solves:** Establishes the main signal we care about and that the model is trained to predict.

2. **GPU Temperature**  
   - **Proves:** Temperature follows power and stress over time; helps explain why clock or power might drop in some phases.  
   - **Solves:** Gives context for “sustained” behavior and validates that we’re not missing thermal effects in the story.

3. **GPU Clock**  
   - **Proves:** Clock drops when the GPU is power- or thermal-limited, i.e. real throttling behavior.  
   - **Solves:** Shows that our stress and telemetry capture the kind of behavior we want to be “power-aware” about.

4. **Power vs Predicted Power**  
   - **Proves:** The regression model (trained on current power, clock, temp, intensity, and lags) can approximate next-step power; smoothed and rolling lines show whether predictions are stable and plausible.  
   - **Solves:** Delivers the “intelligence” part: we don’t just look at current power, we anticipate it and flag when predicted power exceeds a safe threshold (e.g. 85 W).

### End-to-end

- **Stress** is applied via PyTorch matmul and tensor size (and optionally duty cycle).  
- **Stress is varied** in phased or sustained runs via `update_intensity` and different entry points (`main_gpu.py`, `run_25min.py`).  
- **Graphs** show power, temperature, clock, and prediction in a 20-minute rolling window so we can see how the GPU behaves and how well we predict power.  
- **Status** turns the prediction into a binary “throttling risk” vs “stable” signal.

Together, this gives a power-aware sustained performance view that aligns with real GPU throttling behavior and keeps the architecture modular and production-ready.

---

## Commands to Run

Run everything from the project root (`gpu_sie/`).

### 1. Setup (once)

```bash
cd gpu_sie
pip install -r requirements.txt
```

### 2. Train the model (once, or after new telemetry)

You need at least one run of telemetry data in `data/gpu_telemetry.csv`. If you already have data, skip to the preprocess/train commands. If not, run step 4 first, then come back to step 2.

```bash
cd gpu_sie
python ml/preprocess.py
python ml/train.py
```

### 3. Start the dashboard (live charts + predictions)

```bash
cd gpu_sie
streamlit run dashboard/app.py
```

Open the URL shown (e.g. http://localhost:8501) in your browser. The dashboard refreshes every 250 ms and shows the last 20 minutes of data from `data/gpu_telemetry.csv`.

### 4. Collect telemetry (choose one)

**Option A — Calibration run (phased stress, ~12 min)**  
Warm-up → Peak → Adaptive → Cooldown. Overwrites existing telemetry.

```bash
cd gpu_sie
python main_gpu.py
```

**Option B — 25-minute sustained run (for live dashboard)**  
Single intensity for 25 minutes. Overwrites existing telemetry. Start the dashboard (step 3) in another terminal first, then run:

```bash
cd gpu_sie
python run_25min.py
```

### 5. Full pipeline (first-time or refresh model + dashboard)

```bash
cd gpu_sie
pip install -r requirements.txt
python main_gpu.py
python ml/preprocess.py
python ml/train.py
streamlit run dashboard/app.py
```

Then, for a live 25-minute test with the dashboard already open, in a **second terminal**:

```bash
cd gpu_sie
python run_25min.py
```
