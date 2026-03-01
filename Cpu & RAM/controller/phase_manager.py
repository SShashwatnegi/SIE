import time
from controller.adaptive_controller import AdaptiveController
from workload.memory_worker import MemoryWorker

class PhaseManager:
    def __init__(self, cpu_worker, telemetry_logger, safe_threads, memory_gb=1.0):
        self.cpu_worker = cpu_worker
        self.logger = telemetry_logger
        self.safe_threads = safe_threads
        self.memory_worker = MemoryWorker(memory_gb=memory_gb)

    def run(self):
        adaptive_controller = AdaptiveController(
            self.cpu_worker,
            self.logger,
            self.safe_threads
        )

        # ---------------- WARM-UP ----------------
        warmup_threads = max(1, int(0.4 * self.safe_threads))
        self.logger.update_runtime_context(warmup_threads, "warmup")
        self.cpu_worker.start(warmup_threads)

        print(f"[Phase] Warm-up with {warmup_threads} threads")
        time.sleep(120)   # 2 minutes warm-up

        # Start memory worker before peak
        self.memory_worker.start()

        # ---------------- PEAK PHASE ----------------
        peak_threads = self.safe_threads  # full saturation
        print(f"[Phase] Peak with {peak_threads} threads")

        self.cpu_worker.update_threads(peak_threads)
        self.logger.update_runtime_context(peak_threads, "peak")

        time.sleep(180)   # 3 minutes peak (allow temp + prediction rise)

        # ---------------- ADAPTIVE PHASE ----------------
        print("[Phase] Adaptive (ML control active)")

        self.logger.update_runtime_context(self.safe_threads, "adaptive")
        self.cpu_worker.update_threads(self.safe_threads)

        adaptive_controller.monitor(duration=300)  # 5 minutes adaptive

        # ---------------- COOLDOWN ----------------
        cooldown_threads = warmup_threads
        self.logger.update_runtime_context(cooldown_threads, "cooldown")
        self.cpu_worker.update_threads(cooldown_threads)

        print(f"[Phase] Cooldown with {cooldown_threads} threads")
        time.sleep(120)   # 2 minutes cooldown

        # Stop workers
        self.cpu_worker.stop()
        self.memory_worker.stop()

        print("[Phase] Test complete")