"""
Run telemetry + GPU workload for 25 minutes. Use with live dashboard.
"""
import threading
import time
import os

from workload.gpu_worker import GPUWorker
from core.gpu_telemetry_logger import GPUTelemetryLogger

DATA_PATH = "data/gpu_telemetry.csv"
NUM_STREAMS = 2
DURATION_SEC = 25 * 60  # 25 minutes


def main():
    print("[GPU SIE] 25-minute run — telemetry + workload. Keep dashboard open.")
    if os.path.exists(DATA_PATH):
        os.remove(DATA_PATH)
        print("[GPU SIE] Old telemetry file removed.")

    worker = GPUWorker(tensor_size=3072, num_streams=NUM_STREAMS)
    logger = GPUTelemetryLogger()

    log_thread = threading.Thread(target=logger.log, daemon=True)
    log_thread.start()

    worker.start()
    logger.update_intensity(3072)
    worker.update_intensity(tensor_size=3072)

    print(f"[GPU SIE] Running for {DURATION_SEC // 60} min. Dashboard: streamlit run dashboard/app.py")
    for remaining in range(DURATION_SEC, 0, -60):
        print(f"  ... {remaining // 60} min left")
        time.sleep(60)

    worker.stop()
    print("[GPU SIE] 25-min run complete. Data in data/gpu_telemetry.csv")


if __name__ == "__main__":
    main()
