"""
Railway station visualizer — event-driven passenger colors.

Passenger dot colors are bound to simulation state, set only by events:
  queuing  → BLUE   (#00ccff)  — set on ARRIVAL
  serving  → RED    (#ff4444)  — set on SERVICE_START
  done     → GREEN  (#00ee66)  — set on SERVICE_END
  left     → GREY   (#888888)  — set on TRAIN_DEPARTURE

Counter border color:
  busy  → ORANGE (#ff6600)  — set on SERVICE_START
  idle  → GREEN  (#00cc66)  — set on SERVICE_END
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle
from typing import List, Tuple, Optional


BG_COLOR    = "#0d0d1a"
GRID_COLOR  = "#1a1a2e"
TEXT_COLOR  = "#00ffcc"
TRACK_COLOR = "#334455"
TRAIN_COLOR = "#336699"

# Passenger state → color
STATE_COLOR = {
    "queuing": "#00ccff",   # blue
    "serving": "#ff4444",   # red
    "done":    "#00ee66",   # green
    "left":    "#666688",   # grey
}

COUNTER_FILL_IDLE   = "#0a2a1a"
COUNTER_FILL_BUSY   = "#2a1200"
COUNTER_FILL_FLASH  = "#3a2200"   # slightly brighter on SERVICE_START flash
COUNTER_BORDER_IDLE = "#00cc66"
COUNTER_BORDER_BUSY = "#ff6600"


def draw_station(ax: plt.Axes, snapshot: dict):
    """Full station render for one frame."""
    ax.set_facecolor(BG_COLOR)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.set_aspect("equal")
    ax.axis("off")

    # Grid
    for x in np.arange(0, 10.5, 0.5):
        ax.axvline(x, color=GRID_COLOR, linewidth=0.3, zorder=0)
    for y in np.arange(0, 8.5, 0.5):
        ax.axhline(y, color=GRID_COLOR, linewidth=0.3, zorder=0)

    # Station outline
    ax.add_patch(FancyBboxPatch(
        (0.2, 0.5), 9.6, 7.2, boxstyle="round,pad=0.1",
        linewidth=1.5, edgecolor="#00ffcc44", facecolor="#10101f", zorder=1
    ))

    ax.text(5, 7.65, "RAILWAY BOOKING STATION", ha="center", va="center",
            fontsize=10, color=TEXT_COLOR, fontweight="bold",
            fontfamily="monospace", zorder=10)

    # Legend strip
    for state, color, label in [
        ("queuing", "#00ccff", "WAITING"),
        ("serving", "#ff4444", "SERVING"),
        ("done",    "#00ee66", "DONE"),
        ("left",    "#666688", "LEFT"),
    ]:
        pass   # drawn below in legend bar

    _draw_legend(ax)

    # Platform + train
    ax.add_patch(FancyBboxPatch(
        (0.3, 0.6), 9.4, 0.55, boxstyle="square,pad=0",
        facecolor=TRACK_COLOR, edgecolor="#556677", linewidth=1, zorder=2
    ))
    ax.text(5, 0.875, "  PLATFORM  ", ha="center", va="center",
            fontsize=7, color="#88aacc", fontfamily="monospace", zorder=5)

    ti   = snapshot.get("train_interval", 20.0)
    nt   = snapshot.get("next_train_in",  ti)
    frac = 1.0 - (nt / max(ti, 1.0))
    tx   = max(0.9, min(9.1 - 7.8 * frac, 9.1))
    _draw_train(ax, tx, 0.875)

    # Counters
    counters  = snapshot.get("counters", [])
    positions = _counter_positions(len(counters))
    for i, (cx, cy) in enumerate(positions):
        ci = counters[i] if i < len(counters) else {}
        _draw_counter(ax, cx, cy, i, ci)

    # Queue barriers
    ax.plot([1.0, 9.0], [4.10, 4.10], color="#445566",
            linewidth=1.5, linestyle="--", zorder=3)
    ax.plot([1.0, 9.0], [3.55, 3.55], color="#445566",
            linewidth=1.5, linestyle="--", zorder=3)
    ax.text(0.5, 3.82, "QUEUE", ha="center", va="center",
            fontsize=6, color="#88aacc", fontfamily="monospace",
            rotation=90, zorder=5)

    # Queued passengers (blue)
    q_passengers = snapshot.get("queue_passengers", [])
    max_show = 24
    for idx, p in enumerate(q_passengers[:max_show]):
        row = idx // 14
        col = idx % 14
        px  = 1.35 + col * 0.54
        py  = 3.87 - row * 0.30
        if 1.1 <= px <= 9.2:
            _draw_passenger(ax, px, py, p.state, p.id,
                            label=f"+{p.wait_shown:.0f}s" if p.wait_shown > 0 else "",
                            pos_num=p.queue_position + 1)

    overflow = len(q_passengers) - max_show
    if overflow > 0:
        ax.text(9.1, 3.82, f"+{overflow}", ha="center", va="center",
                fontsize=7, color="#ffaa44", fontfamily="monospace", zorder=10)

    # Passengers at counters (red)
    for i, ci in enumerate(counters):
        if ci.get("busy") and i < len(positions):
            cx, cy = positions[i]
            p_id = ci.get("passenger_id")
            t_rem = ci.get("time_remaining", 0.0)
            _draw_passenger(ax, cx, cy - 0.60, "serving", p_id,
                            label=f"⏱{t_rem:.1f}s")

    # Departing (green) — last few done passengers
    done_list = snapshot.get("done_passengers", [])
    for idx, p in enumerate(done_list[-4:]):
        dx = 7.5 + idx * 0.45
        _draw_passenger(ax, dx, 1.55, "done", p.id)

    # Stats panel
    _draw_stats_panel(ax, snapshot)


def _draw_legend(ax: plt.Axes):
    entries = [
        ("#00ccff", "WAITING"),
        ("#ff4444", "SERVING"),
        ("#00ee66", "DONE"),
        ("#666688", "LEFT"),
    ]
    for i, (col, label) in enumerate(entries):
        cx = 7.2 + i * 0.68
        ax.add_patch(Circle((cx, 7.30), 0.10, color=col, zorder=8))
        ax.text(cx + 0.16, 7.30, label, va="center", fontsize=4.5,
                color="#aabbcc", fontfamily="monospace", zorder=9)


def _counter_positions(n: int) -> List[Tuple[float, float]]:
    if n == 0: return []
    if n == 1: return [(5.0, 5.85)]
    margin  = 1.3
    spacing = (10.0 - 2 * margin) / (n - 1)
    return [(margin + i * spacing, 5.85) for i in range(n)]


def _draw_train(ax: plt.Axes, x: float, y: float):
    ax.add_patch(FancyBboxPatch(
        (x - 0.70, y - 0.16), 1.40, 0.32,
        boxstyle="round,pad=0.02",
        facecolor=TRAIN_COLOR, edgecolor="#aaccff", linewidth=1, zorder=4
    ))
    for wx in [x - 0.46, x - 0.06, x + 0.24]:
        ax.add_patch(FancyBboxPatch(
            (wx, y - 0.07), 0.18, 0.13,
            boxstyle="square,pad=0",
            facecolor="#aaddff", edgecolor="#336699", linewidth=0.5, zorder=5
        ))
    ax.text(x - 0.60, y + 0.05, "TRAIN", fontsize=4,
            color="#ffffff", fontfamily="monospace", zorder=6)


def _draw_counter(ax: plt.Axes, x: float, y: float, idx: int, ci: dict):
    """Draw one counter window.  Color is always read from ci['busy']."""
    busy  = bool(ci.get("busy", False))
    flash = bool(ci.get("flash", False))

    if busy:
        fill   = COUNTER_FILL_FLASH if flash else COUNTER_FILL_BUSY
        border = COUNTER_BORDER_BUSY
        s_text = "● BUSY"
        s_col  = "#ff6600"
    else:
        fill   = COUNTER_FILL_IDLE
        border = COUNTER_BORDER_IDLE
        s_text = "○ IDLE"
        s_col  = "#00cc66"

    ax.add_patch(FancyBboxPatch(
        (x - 0.82, y - 0.62), 1.64, 1.40,
        boxstyle="round,pad=0.06",
        facecolor=fill, edgecolor=border, linewidth=3.0, zorder=5
    ))

    ax.text(x, y + 0.58, "👤",       fontsize=9,  ha="center", va="center", zorder=10)
    ax.text(x, y + 0.30, f"WIN {idx+1}",
            fontsize=6.5, color=TEXT_COLOR, fontweight="bold",
            ha="center", fontfamily="monospace", zorder=10)
    ax.text(x, y + 0.05, s_text,
            fontsize=7, color=s_col, ha="center", fontfamily="monospace", zorder=10)

    if busy:
        t_rem = float(ci.get("time_remaining", 0.0))
        ax.text(x, y - 0.22, f"⏱ {t_rem:.1f}s",
                fontsize=6, color="#ffcc44", ha="center",
                fontfamily="monospace", zorder=10)

    ax.text(x, y - 0.46, f"served:{ci.get('total_served', 0)}",
            fontsize=5.5, color="#88aacc", ha="center",
            fontfamily="monospace", zorder=10)


def _draw_passenger(ax: plt.Axes, x: float, y: float,
                    state: str, pid: Optional[int],
                    label: str = "", pos_num: Optional[int] = None):
    """
    Draw one passenger dot.
    color = STATE_COLOR[state]  — always driven by simulation event, not animation.
    """
    color = STATE_COLOR.get(state, "#888888")
    ax.add_patch(Circle((x, y), 0.145, color=color, zorder=6))
    if pid is not None:
        ax.text(x, y, str(pid % 100), ha="center", va="center",
                fontsize=4, color="#000000", fontweight="bold",
                fontfamily="monospace", zorder=7)
    # Queue position number above dot
    if pos_num is not None:
        ax.text(x, y + 0.22, str(pos_num), ha="center", va="center",
                fontsize=4, color="#ccddff", fontfamily="monospace", zorder=8)
    # Wait time / time-remaining label
    if label:
        ax.text(x, y - 0.24, label, ha="center", va="center",
                fontsize=4, color="#ffdd88", fontfamily="monospace", zorder=8)


def _draw_stats_panel(ax: plt.Axes, snapshot: dict):
    clock     = snapshot.get("clock", 0)
    q_len     = snapshot.get("queue_length", 0)
    total_arr = snapshot.get("total_arrivals", 0)
    total_srv = snapshot.get("total_served", 0)
    avg_wait  = snapshot.get("avg_wait", 0)
    trains    = snapshot.get("train_count", 0)
    next_t    = snapshot.get("next_train_in", 20)
    left      = snapshot.get("total_left", 0)
    counters  = snapshot.get("counters", [])
    busy_c    = sum(1 for c in counters if bool(c.get("busy", False)))

    ax.add_patch(FancyBboxPatch(
        (0.30, 1.40), 3.35, 2.55,
        boxstyle="round,pad=0.1",
        facecolor="#060612", edgecolor="#00ffcc55", linewidth=1.2, zorder=8
    ))

    lines = [
        f"CLOCK  : {clock:>6.2f}s",
        f"QUEUE  : {q_len:>6d}",
        f"WINDOWS: {busy_c}/{len(counters)} busy",
        f"ARRIVED: {total_arr:>6d}",
        f"SERVED : {total_srv:>6d}",
        f"LEFT   : {left:>6d}",
        f"AVG WT : {avg_wait:>5.1f}s",
        f"TRAINS : {trains:>6d}",
        f"NEXT   : {next_t:>5.1f}s",
    ]
    for i, line in enumerate(lines):
        ax.text(0.48, 3.73 - i * 0.265, line, ha="left", va="center",
                fontsize=6.2, color=TEXT_COLOR,
                fontfamily="monospace", zorder=10)