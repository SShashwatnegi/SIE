from cpu_worker import CPUWorker
import time

cpu = CPUWorker(matrix_size=400)

print("Starting CPU load with 4 threads...")
cpu.start(thread_count=4)

time.sleep(10)

print("Reducing to 2 threads...")
cpu.update_threads(thread_count=2)

time.sleep(10)

print("Stopping CPU load...")
cpu.stop()