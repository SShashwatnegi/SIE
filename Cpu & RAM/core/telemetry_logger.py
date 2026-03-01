import psutil
import pandas as pd
import time
from datetime import datetime
import os
from core.lhm_monitor import get_lhm_metrics

LOG_INTERVAL = 1  # seconds
DATA_PATH = "data/telemetry.csv"


class TelemetryLogger:
    def __init__(self):
        self.thread_count = 0
        self.phase = "init"

        os.makedirs("data", exist_ok=True)

        # Create file with header if not exists
        if not os.path.exists(DATA_PATH):
            df = pd.DataFrame(columns=[
                    "timestamp",
                    "cpu_usage",
                    "ram_usage",
                    "thread_count",
                    "phase",
                    "cpu_temp",
                    "cpu_power",
                    "pcore_avg_freq",
                    "pcore_freq_std",
                ])
            df.to_csv(DATA_PATH, index=False)

    def update_runtime_context(self, thread_count, phase):
        self.thread_count = thread_count
        self.phase = phase

    def collect_metrics(self):
        cpu_usage = psutil.cpu_percent(interval=None)
        ram_usage = psutil.virtual_memory().percent

        lhm = get_lhm_metrics()

        return {
            "timestamp": datetime.now(),
            "cpu_usage": cpu_usage,
            "ram_usage": ram_usage,
            "thread_count": self.thread_count,
            "phase": self.phase,

            # LHM metrics
            "cpu_temp": lhm["cpu_temp"] if lhm else None,
            "cpu_power": lhm["cpu_power"] if lhm else None,
            "pcore_avg_freq": lhm["pcore_avg_freq"] if lhm else None,
            "pcore_freq_std": lhm["pcore_freq_std"] if lhm else None,
        }
    def log(self):
        while True:
            data = self.collect_metrics()
            df = pd.DataFrame([data])
            df.to_csv(DATA_PATH, mode="a", header=False, index=False)
            time.sleep(LOG_INTERVAL)