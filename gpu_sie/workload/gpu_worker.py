import torch
import threading
import time


class GPUWorker:
    def __init__(self, tensor_size=4096, num_streams=2, sleep_time=0.0):
        self.tensor_size = tensor_size
        self.num_streams = num_streams
        self.sleep_time = sleep_time

        self.running = False
        self.thread = None

        self.device = torch.device("cuda")

        # Pre-allocate tensors to avoid reallocating every loop
        self._allocate_tensors()

    # ---------------- INTERNAL ----------------
    def _allocate_tensors(self):
        self.a_tensors = []
        self.b_tensors = []

        for _ in range(self.num_streams):
            a = torch.randn(
                (self.tensor_size, self.tensor_size),
                device=self.device
            )
            b = torch.randn(
                (self.tensor_size, self.tensor_size),
                device=self.device
            )

            self.a_tensors.append(a)
            self.b_tensors.append(b)

    def _worker_loop(self):
        streams = [torch.cuda.Stream() for _ in range(self.num_streams)]

        while self.running:
            for i, stream in enumerate(streams):
                with torch.cuda.stream(stream):
                    torch.matmul(self.a_tensors[i], self.b_tensors[i])

            # Wait for GPU work to finish
            torch.cuda.synchronize()

            # 🔥 Duty cycle control (THIS creates utilization variance)
            if self.sleep_time > 0:
                time.sleep(self.sleep_time)

    # ---------------- PUBLIC CONTROL ----------------
    def start(self):
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self._worker_loop)
            self.thread.start()

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join()

    def update_intensity(self, tensor_size=None, sleep_time=None):
        # Update tensor size if changed
        if tensor_size and tensor_size != self.tensor_size:
            print(f"[GPUWorker] Updating tensor size → {tensor_size}")
            self.tensor_size = tensor_size
            self._allocate_tensors()

        # Update sleep time (duty cycle)
        if sleep_time is not None:
            print(f"[GPUWorker] Updating sleep_time → {sleep_time}")
            self.sleep_time = sleep_time