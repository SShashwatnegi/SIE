# SIE Dashboard

Real-time system monitoring UI for SIE (System Integrity Evaluation).

## Quick Start

### 1. Install dependencies

```bash
# Python backend
pip install -r requirements.txt

# React frontend
cd dashboard && npm install
```

### 2. Run the dashboard (standalone monitoring)

**Terminal 1 – API server:**
```bash
python run_dashboard.py
```

**Terminal 2 – React dev server:**
```bash
cd dashboard && npm run dev
```

Open http://localhost:5173

### 3. Run with stress test

When running `main_test.py`, the API starts automatically. Use the same React dev server and open http://localhost:5173 to see live metrics during the test.

## Metrics

- **CPU Usage** – psutil
- **RAM Usage** – psutil
- **CPU Temperature** – HWiNFO (localhost:8085)
- **Power Usage** – HWiNFO
- **Thread Count** – from stress test
- **P-Core Frequency** – HWiNFO

> **Note:** Temperature, power, and frequency require HWiNFO64 with Remote Sensor Monitor running on port 8085.
