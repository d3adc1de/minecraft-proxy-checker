from core.stats import stats
from core.config import THREADS


def adjust_threads():
    if stats.dead > stats.alive * 10:
        stats.current_threads = max(50, stats.current_threads - 10)
    else:
        stats.current_threads = min(300, stats.current_threads + 5)