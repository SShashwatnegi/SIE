import time
import csv
import psutil
import requests
import statistics


LHM_URL = "http://localhost:8085/data.json"


# -----------------------------
# JSON SENSOR PARSER
# -----------------------------
def clean_value(val):
    if val is None:
        return None
    try:
        return float(val.split()[0])
    except:
        return None


def find_sensor(node, name, sensor_type):
    if isinstance(node, dict):

        if node.get("Text") == name and node.get("Type") == sensor_type:
            return clean_value(node.get("Value"))

        for child in node.get("Children", []):
            result = find_sensor(child, name, sensor_type)
            if result is not None:
                return result

    elif isinstance(node, list):
        for item in node:
            result = find_sensor(item, name, sensor_type)
            if result is not None:
                return result

    return None


def get_pcore_freqs(node):
    freqs = []

    if isinstance(node, dict):
        if node.get("Type") == "Clock" and "P-Core" in node.get("Text", ""):
            val = clean_value(node.get("Value"))
            if val:
                freqs.append(val)

        for child in node.get("Children", []):
            freqs.extend(get_pcore_freqs(child))

    elif isinstance(node, list):
        for item in node:
            freqs.extend(get_pcore_freqs(item))

    return freqs


# -----------------------------
# METRIC EXTRACTION
# -----------------------------
def get_cpu_metrics():
    try:
        data = requests.get(LHM_URL, timeout=1).json()
    except:
        return None

    cpu_temp = find_sensor(data, "CPU Package", "Temperature")
    cpu_power = find_sensor(data, "CPU Package", "Power")

    pcore_freqs = get_pcore_freqs(data)

    if pcore_freqs:
        avg_freq = sum(pcore_freqs) / len(pcore_freqs)
        freq_std = statistics.pstdev(pcore_freqs) if len(pcore_freqs) > 1 else 0
    else:
        avg_freq = None
        freq_std = None

    cpu_util = psutil.cpu_percent(interval=None)

    return {
        "cpu_util": cpu_util,
        "cpu_temp": cpu_temp,
        "cpu_power": cpu_power,
        "pcore_avg_freq": avg_freq,
        "pcore_freq_std": freq_std
    }


# -----------------------------
# LOGGER LOOP
# -----------------------------
def start_logging(output_file="telemetry.csv", duration_sec=3600, interval=1):
    with open(output_file, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "time",
            "cpu_util",
            "cpu_temp",
            "cpu_power",
            "pcore_avg_freq",
            "pcore_freq_std"
        ])

        start_time = time.time()

        while True:
            elapsed = time.time() - start_time
            if elapsed > duration_sec:
                break

            metrics = get_cpu_metrics()

            if metrics:
                row = [
                    round(elapsed, 2),
                    metrics["cpu_util"],
                    metrics["cpu_temp"],
                    metrics["cpu_power"],
                    metrics["pcore_avg_freq"],
                    metrics["pcore_freq_std"]
                ]

                writer.writerow(row)

                print(
                    f'T={row[0]}s | '
                    f'Util={row[1]}% | '
                    f'Temp={row[2]}°C | '
                    f'Power={row[3]}W | '
                    f'Freq={row[4]} MHz | '
                    f'σ={row[5]}'
                )

            time.sleep(interval)