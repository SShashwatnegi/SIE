from core.telemetry_logger import TelemetryLogger
import threading

logger = TelemetryLogger()

def run_logger():
    logger.log()

# Simulate runtime context
logger.update_runtime_context(thread_count=5, phase="warmup")

t = threading.Thread(target=run_logger, daemon=True)
t.start()

# Run for 10 seconds test
import time
time.sleep(10)

print("Telemetry logging test complete")