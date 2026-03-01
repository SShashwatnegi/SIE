import psutil
import platform
from datetime import datetime

try:
    import cpuinfo
except ImportError:
    cpuinfo = None


# ---------------- CPU INFO ----------------
def get_cpu_info():
    cores_logical = psutil.cpu_count(logical=True)
    cores_physical = psutil.cpu_count(logical=False)

    freq = psutil.cpu_freq()
    max_freq = freq.max if freq else None
    current_freq = freq.current if freq else None

    cpu_brand = None
    if cpuinfo:
        cpu_brand = cpuinfo.get_cpu_info().get("brand_raw")

    return {
        "cores_logical": cores_logical,
        "cores_physical": cores_physical,
        "max_freq": max_freq,
        "current_freq": current_freq,
        "cpu_brand": cpu_brand,
    }


# ---------------- MEMORY INFO ----------------
def get_memory_info():
    mem = psutil.virtual_memory()
    return {
        "total_ram_gb": round(mem.total / (1024 ** 3), 2),
        "available_ram_gb": round(mem.available / (1024 ** 3), 2),
        "used_ram_percent": mem.percent,
    }


# ---------------- TEMPERATURE ----------------
def get_temperature():
    if not hasattr(psutil, "sensors_temperatures"):
        return None

    temps = psutil.sensors_temperatures(fahrenheit=False)
    if not temps:
        return None

    for name, entries in temps.items():
        for entry in entries:
            if entry.current:
                return entry.current
    return None


# ---------------- SAFE OPERATING ENVELOPE ----------------
def generate_safe_operating_envelope(cpu_info, mem_info, temp_available):
    logical_cores = cpu_info["cores_logical"]

    safe_threads = max(1, int(0.75 * logical_cores))

    memory_stress_limit = 0.3 * mem_info["available_ram_gb"]

    soe = {
        "safe_threads": safe_threads,
        "memory_stress_gb": round(memory_stress_limit, 2),
        "temperature_available": temp_available,
    }

    return soe


# ---------------- MAIN SYSTEM PROBE ----------------
def system_probe():
    cpu_info = get_cpu_info()
    mem_info = get_memory_info()

    temp = get_temperature()
    temp_available = temp is not None

    soe = generate_safe_operating_envelope(cpu_info, mem_info, temp_available)

    report = {
        "timestamp": str(datetime.now()),
        "platform": platform.platform(),
        "cpu": cpu_info,
        "memory": mem_info,
        "temperature_available": temp_available,
        "initial_temperature": temp,
        "safe_operating_envelope": soe,
    }

    return report


# ---------------- OPTIONAL REAL CPU FREQ (WMI) ----------------
def get_real_cpu_freq():
    try:
        import wmi

        w = wmi.WMI(namespace="root\\cimv2")
        freqs = []

        for cpu in w.Win32_Processor():
            freqs.append(cpu.CurrentClockSpeed)

        if freqs:
            return sum(freqs) / len(freqs)
        return None

    except Exception:
        return None


# ---------------- TEST RUN ----------------
if __name__ == "__main__":
    report = system_probe()
    print("\n=== SIE SYSTEM PROBE REPORT ===")
    for key, value in report.items():
        print(f"{key}: {value}")