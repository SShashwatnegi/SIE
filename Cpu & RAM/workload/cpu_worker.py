import numpy as np
import threading
import time


class CPUWorker:
    def __init__(self, matrix_size=1000):
        self.matrix_size = matrix_size
        self.threads = []
        self.running = False

    def _compute_task(self):
        """Heavy CPU task using matrix multiplication"""
        A = np.random.rand(self.matrix_size, self.matrix_size)
        B = np.random.rand(self.matrix_size, self.matrix_size)

        while self.running:
            np.dot(A, B)

    def start(self, thread_count):
        self.running = True
        self.threads = []

        for _ in range(thread_count):
            t = threading.Thread(target=self._compute_task)
            t.daemon = True
            t.start()
            self.threads.append(t)

    def stop(self):
        self.running = False
        time.sleep(1)
        self.threads = []

    def update_threads(self, thread_count):
        """Adjust thread count dynamically"""
        self.stop()
        self.start(thread_count)