from memory_worker import MemoryWorker
import time

mem = MemoryWorker(memory_gb=1.0)

print("Starting memory stress...")
mem.start()

time.sleep(15)

print("Stopping memory stress...")
mem.stop()