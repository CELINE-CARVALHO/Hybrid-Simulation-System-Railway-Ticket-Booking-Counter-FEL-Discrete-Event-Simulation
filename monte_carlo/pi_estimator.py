"""
Monte Carlo Pi Estimation Engine.

Generates random points in the unit square [-1, 1] x [-1, 1].
Points inside the inscribed unit circle (x^2 + y^2 <= 1) are counted.
π ≈ 4 * (inside / total)
"""

import numpy as np
from typing import Tuple


class MonteCarloPI:
    """
    Stateful Monte Carlo π estimator.
    Accumulates points across multiple batches.
    """

    def __init__(self):
        self.reset()

    def reset(self):
        """Clear all accumulated data."""
        self.total_points: int = 0
        self.inside_points: int = 0

        # Store last batch for plotting
        self.last_x_in: np.ndarray = np.array([])
        self.last_y_in: np.ndarray = np.array([])
        self.last_x_out: np.ndarray = np.array([])
        self.last_y_out: np.ndarray = np.array([])

        # History of π estimates (for convergence chart)
        self.pi_history: list = []
        self.total_history: list = []

    def add_points(self, n: int) -> float:
        """
        Generate n new random points and update the estimate.
        Returns the current π estimate.
        """
        # Random x, y in [-1, 1]
        x = np.random.uniform(-1, 1, n)
        y = np.random.uniform(-1, 1, n)

        # Determine inside/outside the unit circle
        dist_sq = x ** 2 + y ** 2
        inside_mask = dist_sq <= 1.0

        self.inside_points += int(inside_mask.sum())
        self.total_points += n

        self.last_x_in = x[inside_mask]
        self.last_y_in = y[inside_mask]
        self.last_x_out = x[~inside_mask]
        self.last_y_out = y[~inside_mask]

        pi_est = self.estimate_pi()

        # Record for convergence chart
        self.pi_history.append(pi_est)
        self.total_history.append(self.total_points)

        return pi_est

    def estimate_pi(self) -> float:
        """Return current π estimate."""
        if self.total_points == 0:
            return 0.0
        return 4.0 * self.inside_points / self.total_points

    @property
    def error(self) -> float:
        """Absolute error from actual π."""
        return abs(self.estimate_pi() - np.pi)

    @property
    def error_pct(self) -> float:
        """Percentage error from actual π."""
        return 100.0 * self.error / np.pi

    def get_snapshot(self) -> dict:
        """Return current state for rendering."""
        return {
            "total": self.total_points,
            "inside": self.inside_points,
            "outside": self.total_points - self.inside_points,
            "pi_estimate": self.estimate_pi(),
            "error": self.error,
            "error_pct": self.error_pct,
            "x_in": self.last_x_in,
            "y_in": self.last_y_in,
            "x_out": self.last_x_out,
            "y_out": self.last_y_out,
            "pi_history": list(self.pi_history),
            "total_history": list(self.total_history),
        }