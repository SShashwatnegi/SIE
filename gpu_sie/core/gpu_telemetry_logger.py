import time
import csv
import pandas as pd
from datetime import datetime
import os
from pynvml import *

LOG_INTERVAL = 0.5  # seconds
DATA_PATH = "data/gpu_telemetry.csv"

CSV_COLUMNS = [
    "timestamp",
    "gpu_util",
    "gpu_temp",
    "gpu_power",
    "vram_used",
    "gpu_clock",
    "intensity",
    "energy_kwh",
    "co2_kg",
]


import time

class CarbonTracker:
    def __init__(self, emission_factor=820):
        """
        emission_factor = grams CO2 per kWh
        India avg ≈ 820 g CO2 / kWh
        """
        self.emission_factor = emission_factor  # g CO2 per kWh
        self.energy_kwh = 0.0
        self.co2e_grams = 0.0
        self.last_time = time.time()

    def update(self, power_watts):
        current_time = time.time()
        delta_time = current_time - self.last_time
        self.last_time = current_time

        # Energy calculation (kWh)
        energy = (power_watts * delta_time) / (1000 * 3600)
        self.energy_kwh += energy

        # CO2 in grams
        self.co2e_grams = self.energy_kwh * self.emission_factor

        return self.energy_kwh, self.co2e_grams
class GPUTelemetryLogger:
    def __init__(self):
        # Initialize NVML
        nvmlInit()
        self.handle = nvmlDeviceGetHandleByIndex(0)

        # Initialize Carbon Tracker
        self.carbon_tracker = CarbonTracker()

        # Ensure data directory exists
        os.makedirs(os.path.dirname(DATA_PATH) or "data", exist_ok=True)

        # Create CSV if it doesn't exist
        if not os.path.exists(DATA_PATH):
            pd.DataFrame(columns=CSV_COLUMNS).to_csv(DATA_PATH, index=False)

        self.intensity = 0

    def update_intensity(self, intensity):
        self.intensity = intensity

    def collect_metrics(self):
        util = nvmlDeviceGetUtilizationRates(self.handle)
        temp = nvmlDeviceGetTemperature(self.handle, NVML_TEMPERATURE_GPU)
        power = nvmlDeviceGetPowerUsage(self.handle) / 1000  # mW → W
        mem = nvmlDeviceGetMemoryInfo(self.handle)
        vram_used = mem.used / (1024 ** 2)  # bytes → MB
        clock = nvmlDeviceGetClockInfo(self.handle, NVML_CLOCK_SM)

        return {
            "timestamp": datetime.now(),
            "gpu_util": util.gpu,
            "gpu_temp": temp,
            "gpu_power": power,
            "vram_used": vram_used,
            "gpu_clock": clock,
            "intensity": self.intensity,
        }

    def log(self):
        while True:
            data = self.collect_metrics()

            # Carbon calculation
            energy_kwh, co2_kg = self.carbon_tracker.update(data["gpu_power"])

            row = [
                data["timestamp"].isoformat(),
                data["gpu_util"],
                data["gpu_temp"],
                data["gpu_power"],
                data["vram_used"],
                data["gpu_clock"],
                data["intensity"],
                energy_kwh,
                co2_kg,
            ]

            with open(DATA_PATH, "a", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(row)
                f.flush()

            time.sleep(LOG_INTERVAL)