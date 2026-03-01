import requests
import statistics

LHM_URL = "http://localhost:8085/data.json"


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


def get_lhm_metrics():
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

    return {
        "cpu_temp": cpu_temp,
        "cpu_power": cpu_power,
        "pcore_avg_freq": avg_freq,
        "pcore_freq_std": freq_std,
    }