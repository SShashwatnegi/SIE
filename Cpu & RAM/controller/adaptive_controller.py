import psutil
import time
from ml.predictor import SIEPredictor


class AdaptiveController:
    def __init__(self, cpu_worker, telemetry_logger, safe_threads):
        self.cpu_worker = cpu_worker
        self.logger = telemetry_logger
        self.safe_threads = safe_threads
        self.current_threads = safe_threads

        # 🔒 Minimum sustained workload floor (50% of safe threads)
        self.min_threads = max(2, int(0.5 * safe_threads))

        self.predictor = SIEPredictor()

    def monitor(self, duration=120):
        print("[Adaptive] Predictive monitoring active...")
        print(f"[Adaptive] Min thread floor: {self.min_threads}")

        start_time = time.time()
        high_load_duration = 0

        while time.time() - start_time < duration:
            cpu_usage = psutil.cpu_percent(interval=1)
            predicted_cpu = self.predictor.predict_future_cpu()

            # ---------------- PREDICTIVE CONTROL ----------------
            if predicted_cpu is not None:
                print(f"[Predictive] Future CPU: {predicted_cpu:.2f}%")

                if predicted_cpu > 90:
                    new_threads = max(self.min_threads, self.current_threads - 1)

                    if new_threads < self.current_threads:
                        print(f"[Predictive] Reducing threads → {new_threads}")
                        self.current_threads = new_threads
                        self.cpu_worker.update_threads(new_threads)
                        self.logger.update_runtime_context(new_threads, "predictive")

                    continue

            # ---------------- REACTIVE FALLBACK ----------------
            if cpu_usage > 90:
                high_load_duration += 1
            else:
                high_load_duration = 0

            if high_load_duration >= 8:
                new_threads = max(self.min_threads, self.current_threads - 1)

                if new_threads < self.current_threads:
                    print(f"[Reactive] Reducing threads → {new_threads}")
                    self.current_threads = new_threads
                    self.cpu_worker.update_threads(new_threads)
                    self.logger.update_runtime_context(new_threads, "reactive")

                high_load_duration = 0

        print("[Adaptive] Monitoring complete")