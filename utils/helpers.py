"""
Shared utility functions used across both simulation modules.
"""

import numpy as np


def clamp(value: float, lo: float, hi: float) -> float:
    """Clamp value between lo and hi."""
    return max(lo, min(value, hi))


def exponential_sample(rate: float) -> float:
    """
    Sample an inter-arrival time from an exponential distribution.
    rate: average events per time unit.
    """
    if rate <= 0:
        return float("inf")
    return float(np.random.exponential(1.0 / rate))


def format_time(seconds: float) -> str:
    """Format a float number of seconds as mm:ss.s"""
    mins = int(seconds) // 60
    secs = seconds % 60
    return f"{mins:02d}:{secs:04.1f}"


def moving_average(data: list, window: int = 5) -> list:
    """Compute a simple moving average over a list of values."""
    if len(data) < window:
        return data
    result = []
    for i in range(len(data)):
        start = max(0, i - window + 1)
        result.append(float(np.mean(data[start: i + 1])))
    return result