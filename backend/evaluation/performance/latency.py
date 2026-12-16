
import time


class LatencyTracker:

    def __init__(self):
        self.timings = {}

    def measure(self, stage_name, function, *args, **kwargs):
        """
        Execute a function and record its execution time.
        """
        start_time = time.perf_counter()

        try:
            result = function(*args, **kwargs)
        finally:
            end_time = time.perf_counter()

            elapsed_ms = (end_time - start_time) * 1000

            self.timings[stage_name] = round(elapsed_ms, 3)

        return result

    def get_results(self):
        return self.timings.copy()

    def get_total_latency(self):
        return round(sum(self.timings.values()), 3)
