"""
Monte Carlo π visualization using matplotlib.
Draws the scatter plot (inside/outside circle) and convergence chart.
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import Circle
from typing import Dict, Any


BG_COLOR     = "#0d0d1a"
INSIDE_COLOR = "#00ee66"
OUTSIDE_COLOR= "#ff3355"
CIRCLE_COLOR = "#00ffcc"
TEXT_COLOR   = "#00ffcc"
GRID_COLOR   = "#1a1a2e"
PI_LINE_COLOR= "#ffdd00"


def draw_scatter(ax: plt.Axes, snapshot: dict, max_points: int = 3000):
    """
    Draw the unit square with inscribed circle and random points.
    max_points: cap how many dots we render to avoid slowdown.
    """
    ax.set_facecolor(BG_COLOR)
    ax.set_xlim(-1.15, 1.15)
    ax.set_ylim(-1.15, 1.15)
    ax.set_aspect("equal")

    # Grid
    ax.grid(color=GRID_COLOR, linewidth=0.5, zorder=0)
    for spine in ax.spines.values():
        spine.set_edgecolor("#00ffcc44")
    ax.tick_params(colors="#88aacc", labelsize=7)

    # Unit square border
    square = plt.Rectangle((-1, -1), 2, 2,
                            linewidth=1.5, edgecolor="#335566",
                            facecolor="none", zorder=2)
    ax.add_patch(square)

    # Inscribed unit circle
    circle = Circle((0, 0), 1.0,
                     linewidth=2, edgecolor=CIRCLE_COLOR,
                     facecolor="none", linestyle="--", zorder=3)
    ax.add_patch(circle)

    # Points — cap to avoid too many dots
    x_in  = snapshot.get("x_in",  np.array([]))
    y_in  = snapshot.get("y_in",  np.array([]))
    x_out = snapshot.get("x_out", np.array([]))
    y_out = snapshot.get("y_out", np.array([]))

    if len(x_in) > max_points:
        idx = np.random.choice(len(x_in), max_points, replace=False)
        x_in, y_in = x_in[idx], y_in[idx]
    if len(x_out) > max_points:
        idx = np.random.choice(len(x_out), max_points, replace=False)
        x_out, y_out = x_out[idx], y_out[idx]

    ax.scatter(x_in, y_in,   s=1.5, color=INSIDE_COLOR,  alpha=0.6, zorder=4)
    ax.scatter(x_out, y_out, s=1.5, color=OUTSIDE_COLOR, alpha=0.6, zorder=4)

    # Legend patches
    in_patch  = mpatches.Patch(color=INSIDE_COLOR,  label="Inside circle")
    out_patch = mpatches.Patch(color=OUTSIDE_COLOR, label="Outside circle")
    ax.legend(handles=[in_patch, out_patch], loc="upper right",
              fontsize=7, facecolor="#0d0d1a",
              edgecolor="#00ffcc44", labelcolor="#e0e0f0")

    # π estimate label on chart
    pi_est = snapshot.get("pi_estimate", 0.0)
    ax.set_title(
        f"π ≈ {pi_est:.6f}",
        color=TEXT_COLOR, fontfamily="monospace", fontsize=11
    )
    ax.set_xlabel("x", color="#88aacc", fontsize=8)
    ax.set_ylabel("y", color="#88aacc", fontsize=8)


def draw_convergence(ax: plt.Axes, snapshot: dict):
    """Draw the convergence of the π estimate over time."""
    ax.set_facecolor(BG_COLOR)
    pi_history    = snapshot.get("pi_history", [])
    total_history = snapshot.get("total_history", [])

    if len(pi_history) < 2:
        ax.text(0.5, 0.5, "Add points to see convergence",
                ha="center", va="center", color="#88aacc",
                fontfamily="monospace", transform=ax.transAxes)
        ax.set_facecolor(BG_COLOR)
        return

    x = total_history
    y = pi_history

    ax.plot(x, y, color="#00ccff", linewidth=1.2, zorder=4, label="π estimate")
    ax.axhline(y=np.pi, color=PI_LINE_COLOR, linewidth=1.2,
               linestyle="--", zorder=3, label=f"π = {np.pi:.6f}")
    ax.fill_between(x, y, np.pi, alpha=0.12, color="#00ccff")

    ax.set_xlabel("Total Points", color="#88aacc", fontsize=8)
    ax.set_ylabel("π Estimate", color="#88aacc", fontsize=8)
    ax.set_title("Convergence of π Estimate", color=TEXT_COLOR,
                 fontfamily="monospace", fontsize=10)

    ax.tick_params(colors="#88aacc", labelsize=7)
    for spine in ax.spines.values():
        spine.set_edgecolor("#00ffcc44")
    ax.grid(color=GRID_COLOR, linewidth=0.5)
    ax.legend(fontsize=7, facecolor="#0d0d1a",
              edgecolor="#00ffcc44", labelcolor="#e0e0f0")