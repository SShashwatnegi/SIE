import wmi

# Connect to OpenHardwareMonitor WMI namespace
w = wmi.WMI(namespace="root\\OpenHardwareMonitor")


def get_cpu_temperature():
    try:
        for sensor in w.Sensor():
            if sensor.SensorType == u'Temperature':
                if 'CPU Package' in sensor.Name:
                    return float(sensor.Value)

        return None

    except Exception:
        return None