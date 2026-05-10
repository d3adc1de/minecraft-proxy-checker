import time


class Stats:
    def __init__(self):
        self.checked = 0
        self.alive = 0
        self.dead = 0
        self.current_threads = 150
        self.start_time = time.time()

    def cps(self):
        elapsed = max(time.time() - self.start_time, 1)
        return round(self.checked / elapsed, 2)

    def dashboard(self):
        print(
            f"\n[DASHBOARD] "
            f"alive={self.alive} | "
            f"dead={self.dead} | "
            f"checked={self.checked} | "
            f"cps={self.cps()} | "
            f"threads={self.current_threads}"
        )


stats = Stats()