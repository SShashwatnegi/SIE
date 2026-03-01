import threading
import time
import os

from workload.gpu_worker import GPUWorker
from core.gpu_telemetry_logger import GPUTelemetryLogger


# ---------------- CONFIG ----------------
NUM_STREAMS = 2
DATA_PATH = "data/gpu_telemetry.csv"


def main():
    print("[GPU SIE] Starting calibration run...")

    # 🔥 Delete old telemetry file (fresh run every time)
    if os.path.exists(DATA_PATH):
        os.remove(DATA_PATH)
        print("[GPU SIE] Old telemetry file removed.")

    # Initialize worker and logger
    worker = GPUWorker(tensor_size=2048, num_streams=NUM_STREAMS)
    logger = GPUTelemetryLogger()

    # Start telemetry thread
    log_thread = threading.Thread(target=logger.log, daemon=True)
    log_thread.start()

    # Start GPU workload
    worker.start()

    # ---------------- WARM-UP ----------------
    print("[GPU SIE] Warm-up phase")
    logger.update_intensity(2048)
    worker.update_intensity(tensor_size=2048)
    time.sleep(120)

    # ---------------- PEAK ----------------
    print("[GPU SIE] Peak phase")
    logger.update_intensity(4096)
    worker.update_intensity(tensor_size=4096)
    time.sleep(180)

    # ---------------- ADAPTIVE (SIMULATED) ----------------
    print("[GPU SIE] Adaptive phase (simulated)")
    logger.update_intensity(3072)
    worker.update_intensity(tensor_size=3072)
    time.sleep(300)

    # ---------------- COOLDOWN ----------------
    print("[GPU SIE] Cooldown phase")
    logger.update_intensity(2048)
    worker.update_intensity(tensor_size=2048)
    time.sleep(120)

    # Stop workload
    worker.stop()

    print("[GPU SIE] Calibration complete. Fresh data saved to data/gpu_telemetry.csv")


if __name__ == "__main__":
    main()