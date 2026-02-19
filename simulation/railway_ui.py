"""
Streamlit UI — Railway Ticket Booking Counter (FEL-based DES).

Speed modes process events, not animation frames:
  Step Mode  — one event per button click
  Slow       — 1 event / tick,  0.6s sleep
  Normal     — 3 events / tick, 0.25s sleep
  Fast       — 8 events / tick, 0.10s sleep

New panels:
  • Future Event List table (live, highlighted next event)
  • Scrollable event log
  • Per-window status table
"""

import time
import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd

from simulation.engine import RailwaySimulation
from simulation.visualizer import draw_station, BG_COLOR

TEXT_COLOR = "#00ffcc"

# (events_per_tick, sleep_seconds)
SPEED_MODES = {
    "Step Mode  (one event at a time)": (0,  0.0),
    "Slow       (educational)":         (1,  0.60),
    "Normal     (steady pace)":         (3,  0.25),
    "Fast       (overview)":            (8,  0.10),
}

EVENT_COLORS = {
    "ARRIVAL":          "#00ccff",
    "SERVICE_START":    "#ff4444",
    "SERVICE_END":      "#00ee66",
    "TRAIN_DEPARTURE":  "#ffaa00",
}


# ─────────────────────────────────────────────────────────────────────────────
def render_railway_tab():
    st.markdown("### 🎫 Railway Ticket Booking Counter — FEL Discrete-Event Simulation")

    # ── Sidebar ───────────────────────────────────────────────────────────────
    with st.sidebar:
        st.markdown("## 🎛️ Railway Controls")

        num_counters = st.slider("Number of Ticket Windows", 1, 5, 2,
                                 help="Dynamically changes server count")
        crowd_level  = st.slider("Crowd Level", 1, 5, 3,
                                 help="1=quiet  5=very busy")
        speed_label  = st.selectbox("Simulation Speed",
                                    list(SPEED_MODES.keys()), index=1)
        events_per_tick, sleep_time = SPEED_MODES[speed_label]
        step_mode = (events_per_tick == 0)

    # ── Session state ─────────────────────────────────────────────────────────
    if "rs" not in st.session_state:
        st.session_state.rs       = RailwaySimulation(crowd_level, num_counters)
        st.session_state.running  = False
        st.session_state.history  = []
        st.session_state.last_nc  = num_counters
        st.session_state.last_cl  = crowd_level

    sim: RailwaySimulation = st.session_state.rs

    # Auto-reset when settings change
    if (num_counters != st.session_state.last_nc or
            crowd_level != st.session_state.last_cl):
        sim = RailwaySimulation(crowd_level, num_counters)
        st.session_state.rs       = sim
        st.session_state.running  = False
        st.session_state.history  = []
        st.session_state.last_nc  = num_counters
        st.session_state.last_cl  = crowd_level
        st.info("⚙️ Settings changed — simulation reset.")

    # ── Control row ───────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        if st.button("▶ Start", use_container_width=True, key="rs_start"):
            st.session_state.running = True
    with c2:
        if st.button("⏸ Pause", use_container_width=True, key="rs_pause"):
            st.session_state.running = False
    with c3:
        step_clicked = st.button("⏭ Step ×1", use_container_width=True,
                                 key="rs_step",
                                 help="Process exactly one event (Step Mode)")
    with c4:
        if st.button("↺ Reset", use_container_width=True, key="rs_reset"):
            st.session_state.rs       = RailwaySimulation(crowd_level, num_counters)
            st.session_state.running  = False
            st.session_state.history  = []
            sim = st.session_state.rs

    # ── Advance simulation ────────────────────────────────────────────────────
    if step_mode:
        # Only advance on explicit Step click; Start/Pause do nothing in step mode
        if step_clicked:
            sim.step_event()
    else:
        if st.session_state.running:
            for _ in range(events_per_tick):
                sim.step_event()

    # ── Snapshot ──────────────────────────────────────────────────────────────
    snap     = sim.get_snapshot()
    counters = snap["counters"]
    num_c    = len(counters)
    busy_c   = sum(1 for c in counters if c.get("busy"))

    # History for charts
    hist = st.session_state.history
    hist.append({
        "time":         snap["clock"],
        "queue_length": snap["queue_length"],
        "avg_wait":     snap["avg_wait"],
        "total_served": snap["total_served"],
    })
    if len(hist) > 400:
        st.session_state.history = hist[-400:]

    # ── Metric cards ──────────────────────────────────────────────────────────
    m1, m2, m3, m4, m5 = st.columns(5)
    def card(col, label, value):
        col.markdown(
            f'<div class="metric-card">'
            f'<div class="metric-label">{label}</div>'
            f'<div class="metric-value">{value}</div>'
            f'</div>', unsafe_allow_html=True
        )
    card(m1, "Queue", snap["queue_length"])
    card(m2, "Windows", f"{busy_c}/{num_c}")
    card(m3, "Served",  snap["total_served"])
    card(m4, "Avg Wait", f"{snap['avg_wait']:.1f}s")
    card(m5, "Train #",  snap["train_count"])

    st.markdown("")

    # ── Main area: [station | FEL + log] ─────────────────────────────────────
    left_col, right_col = st.columns([3, 2])

    with left_col:
        fig, ax = plt.subplots(figsize=(8, 6))
        fig.patch.set_facecolor(BG_COLOR)
        draw_station(ax, snap)
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

    with right_col:
        # ── Future Event List ────────────────────────────────────────────────
        st.markdown("##### 📋 Future Event List (FEL)")
        fel_rows = sim.fel_table()
        last_ev  = snap.get("last_event")

        if fel_rows:
            df_fel = pd.DataFrame(fel_rows)
            # Highlight next (first) event
            def style_fel(row):
                idx = row.name
                if idx == 0:
                    return ["background-color: #1a2a1a; color: #00ffcc"] * len(row)
                ev_type = row.get("Event Type", "")
                color   = EVENT_COLORS.get(ev_type, "#88aacc")
                return [f"color: {color}"] * len(row)

            styled = df_fel.style.apply(style_fel, axis=1)
            st.dataframe(styled, use_container_width=True, height=250)
        else:
            st.info("FEL is empty.")

        # ── Event log ────────────────────────────────────────────────────────
        st.markdown("##### 📜 Event Log")
        if sim.event_log:
            # Show latest 12 entries, newest first
            log_text = "\n".join(reversed(sim.event_log[-12:]))
            st.code(log_text, language=None)
        else:
            st.info("No events processed yet.")

        # ── Per-window table ─────────────────────────────────────────────────
        st.markdown("##### 🪟 Window Status")
        rows = []
        for c in counters:
            rows.append({
                "Window":   f"Win {c['id']+1}",
                "Status":   "BUSY 🟠" if c.get("busy") else "IDLE 🟢",
                "Served":   c.get("total_served", 0),
                "Time Left": f"{c.get('time_remaining', 0):.1f}s" if c.get("busy") else "—",
            })
        st.dataframe(
            pd.DataFrame(rows).set_index("Window"),
            use_container_width=True,
            height=min(40 * num_c + 40, 220),
        )

    # ── Charts row ────────────────────────────────────────────────────────────
    st.markdown("##### 📊 Live Charts")
    if len(hist) > 2:
        df  = pd.DataFrame(hist).set_index("time")
        ch1, ch2 = st.columns(2)

        for col, field, color, ylabel in [
            (ch1, "queue_length", "#00ccff", "Queue Length"),
            (ch2, "avg_wait",     "#ffaa00", "Avg Wait (s)"),
        ]:
            fig2, ax2 = plt.subplots(figsize=(4, 2.5))
            fig2.patch.set_facecolor(BG_COLOR)
            ax2.set_facecolor(BG_COLOR)
            ax2.plot(df.index, df[field], color=color, linewidth=1.4)
            ax2.fill_between(df.index, df[field], alpha=0.18, color=color)
            ax2.set_ylabel(ylabel, color="#88aacc", fontsize=8)
            ax2.set_xlabel("Sim Clock (s)", color="#88aacc", fontsize=7)
            ax2.tick_params(colors="#88aacc", labelsize=6)
            ax2.spines[:].set_color("#333355")
            ax2.grid(color=GRID_COLOR, linewidth=0.5)
            col.pyplot(fig2, use_container_width=True)
            plt.close(fig2)
    else:
        st.info("▶ Start the simulation to see live charts.")

    # ── Status bar ────────────────────────────────────────────────────────────
    mode_str = "STEP" if step_mode else ("RUNNING" if st.session_state.running else "PAUSED")
    last_ev_str = ""
    if last_ev := snap.get("last_event"):
        last_ev_str = (f"| Last event: {last_ev.event_type}"
                       f" @ t={last_ev.time:.2f}")
    st.caption(
        f"{'🟢' if st.session_state.running or step_mode else '🔴'} {mode_str}  "
        f"| Clock: {snap['clock']:.2f}s  "
        f"| Events in FEL: {len(sim._fel)}  "
        f"{last_ev_str}"
    )

    # ── Auto-rerun ────────────────────────────────────────────────────────────
    if not step_mode and st.session_state.running:
        time.sleep(sleep_time)
        st.rerun()


GRID_COLOR = "#1a1a2e"