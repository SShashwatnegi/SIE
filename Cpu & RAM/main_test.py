import threading
from core.telemetry_logger import TelemetryLogger
from workload.cpu_worker import CPUWorker
from controller.phase_manager import PhaseManager
from core.system_probe import system_probe

# Get system safe threads
probe = system_probe()
safe_threads = probe["safe_operating_envelope"]["safe_threads"]

logger = TelemetryLogger()
cpu = CPUWorker(matrix_size=400)

# Start API server in background (for dashboard)
def run_api():
    import uvicorn
    from api.server import set_telemetry_logger
    set_telemetry_logger(logger)
    uvicorn.run("api.server:app", host="127.0.0.1", port=8000, log_level="warning")

api_thread = threading.Thread(target=run_api, daemon=True)
api_thread.start()

# Start telemetry logging thread
log_thread = threading.Thread(target=logger.log, daemon=True)
log_thread.start()

# Run phase manager
phase_manager = PhaseManager(cpu, logger, safe_threads)
phase_manager.run()