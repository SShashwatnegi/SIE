"""
SIE Dashboard API - Real-time metrics server for the React UI.
"""
import asyncio
import json
from collections import deque
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse

# Import from project root
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.system_probe import system_probe
from core.telemetry_logger import TelemetryLogger
from core.lhm_monitor import get_lhm_metrics

# In-memory metrics buffer (last 10 minutes at 1s interval)
METRICS_BUFFER = deque(maxlen=600)
TELEMETRY_LOGGER: TelemetryLogger | None = None


def set_telemetry_logger(logger: TelemetryLogger):
    """Inject the active telemetry logger when running main_test."""
    global TELEMETRY_LOGGER
    TELEMETRY_LOGGER = logger


def collect_metrics():
    """Collect current system metrics."""
    if TELEMETRY_LOGGER:
        data = TELEMETRY_LOGGER.collect_metrics()
    else:
        # Standalone mode - collect without test context
        cpu_usage = __import__("psutil").cpu_percent(interval=None)
        ram_usage = __import__("psutil").virtual_memory().percent
        lhm = get_lhm_metrics()
        data = {
            "timestamp": datetime.now(),
            "cpu_usage": cpu_usage,
            "ram_usage": ram_usage,
            "thread_count": 0,
            "phase": "idle",
            "cpu_temp": lhm["cpu_temp"] if lhm else None,
            "cpu_power": lhm["cpu_power"] if lhm else None,
            "pcore_avg_freq": lhm["pcore_avg_freq"] if lhm else None,
            "pcore_freq_std": lhm["pcore_freq_std"] if lhm else None,
        }

    # Serialize for JSON
    out = {
        "timestamp": data["timestamp"].isoformat() if hasattr(data["timestamp"], "isoformat") else str(data["timestamp"]),
        "cpu_usage": round(data["cpu_usage"], 2),
        "ram_usage": round(data["ram_usage"], 2),
        "thread_count": data["thread_count"],
        "phase": data["phase"],
        "cpu_temp": round(data["cpu_temp"], 2) if data.get("cpu_temp") is not None else None,
        "cpu_power": round(data["cpu_power"], 2) if data.get("cpu_power") is not None else None,
        "pcore_avg_freq": round(data["pcore_avg_freq"], 2) if data.get("pcore_avg_freq") is not None else None,
        "pcore_freq_std": round(data["pcore_freq_std"], 2) if data.get("pcore_freq_std") is not None else None,
    }
    return out


async def metrics_collector():
    """Background task: collect metrics every second."""
    while True:
        try:
            m = collect_metrics()
            METRICS_BUFFER.append(m)
        except Exception:
            pass
        await asyncio.sleep(1)


@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(metrics_collector())
    yield
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass


app = FastAPI(title="SIE Dashboard API", lifespan=lifespan)

# Serve dashboard (standalone HTML - no npm required)
DASHBOARD_DIR = Path(__file__).resolve().parent.parent / "dashboard"


@app.get("/")
def serve_dashboard():
    """Serve the dashboard HTML."""
    index = DASHBOARD_DIR / "index.html"
    if index.exists():
        return FileResponse(index)
    return {"message": "SIE API running. Dashboard not found at dashboard/index.html"}


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/probe")
def get_probe():
    """System probe info (CPU, RAM, safe envelope)."""
    return system_probe()


@app.get("/api/metrics/current")
def get_current_metrics():
    """Latest metrics snapshot."""
    return collect_metrics()


@app.get("/api/metrics/history")
def get_metrics_history(limit: int = 300):
    """Historical metrics for charts (last N samples)."""
    data = list(METRICS_BUFFER)
    return data[-limit:] if data else []


@app.get("/api/metrics/stream")
async def metrics_stream():
    """Server-Sent Events stream for real-time updates."""

    async def generate():
        while True:
            m = collect_metrics()
            yield f"data: {json.dumps(m)}\n\n"
            await asyncio.sleep(1)

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
