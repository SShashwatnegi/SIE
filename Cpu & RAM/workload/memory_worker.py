import numpy as np
import threading


class MemoryWorker:
    def __init__(self, memory_gb=1.0):
        self.memory_gb = memory_gb
        self.running = False
        self.data = None

    def _memory_task(self):
        # Allocate large memory block
        size = int(self.memory_gb * (1024**3) / 8)  # float64 elements
        self.data = np.ones(size, dtype=np.float64)

        while self.running:
            # Continuous memory write + read
            self.data *= 1.0000001
            self.data += 0.0000001

            # Force cache miss with stride access
            _ = self.data[::64]

    def start(self):
        self.running = True
        t = threading.Thread(target=self._memory_task)
        t.daemon = True
        t.start()

    def stop(self):
        self.running = False
        self.data = None