"""
Streamlit UI for the Monte Carlo π Estimation tab.
"""

import time
import numpy as np
import matplotlib.pyplot as plt
import streamlit as st

from monte_carlo.pi_estimator import MonteCarloPI
from monte_carlo.pi_visualizer import draw_scatter, draw_convergence, BG_COLOR


def render_monte_carlo_tab():
    """Render the complete Monte Carlo π estimation tab."""

    st.markdown("### 🔵 Monte Carlo π Estimation")
    st.markdown(
        "Randomly generates points in a unit square. "
        "The fraction inside the inscribed circle estimates π via: "
        "**π ≈ 4 × (inside / total)**"
    )

    # ── Controls in sidebar ───────────────────────────────────────────────────
    with st.sidebar:
        st.markdown("---")
        st.markdown("## 🎛️ Monte Carlo Controls")
        points_per_batch = st.slider(
            "Points per batch", min_value=10, max_value=5000,
            value=200, step=10,
            help="Points added per animation step"
        )
        max_total = st.slider(
            "Max total points", min_value=1000, max_value=200000,
            value=50000, step=1000,
            help="Simulation stops after this many points"
        )
        scatter_cap = st.slider(
            "Max dots on scatter plot", min_value=500, max_value=5000,
            value=2000, step=100,
            help="Cap rendering to avoid slow charts"
        )

    # ── Session state ─────────────────────────────────────────────────────────
    if "mc_sim" not in st.session_state:
        st.session_state.mc_sim = MonteCarloPI()
        st.session_state.mc_running = False

    mc: MonteCarloPI = st.session_state.mc_sim

    # ── Buttons ───────────────────────────────────────────────────────────────
    col1, col2, col3 = st.columns(3)
    with col1:
        start_btn = st.button("▶ Start", use_container_width=True, key="mc_start")
    with col2:
        pause_btn = st.button("⏸ Pause", use_container_width=True, key="mc_pause")
    with col3:
        reset_btn = st.button("↺ Reset", use_container_width=True, key="mc_reset")

    if start_btn:
        st.session_state.mc_running = True
    if pause_btn:
        st.session_state.mc_running = False
    if reset_btn:
        st.session_state.mc_sim = MonteCarloPI()
        st.session_state.mc_running = False
        mc = st.session_state.mc_sim

    # ── Advance simulation ─────────────────────────────────────────────────────
    if st.session_state.mc_running and mc.total_points < max_total:
        mc.add_points(points_per_batch)
    elif mc.total_points >= max_total:
        st.session_state.mc_running = False

    # ── Snapshot ──────────────────────────────────────────────────────────────
    snap = mc.get_snapshot()

    # ── Metric cards ──────────────────────────────────────────────────────────
    m1, m2, m3, m4, m5 = st.columns(5)

    with m1:
        st.markdown(
            f'<div class="metric-card">'
            f'<div class="metric-label">Total Points</div>'
            f'<div class="metric-value">{snap["total"]:,}</div>'
            f'</div>', unsafe_allow_html=True
        )
    with m2:
        st.markdown(
            f'<div class="metric-card">'
            f'<div class="metric-label">Inside Circle</div>'
            f'<div class="metric-value">{snap["inside"]:,}</div>'
            f'</div>', unsafe_allow_html=True
        )
    with m3:
        pi_str = f'{snap["pi_estimate"]:.6f}' if snap["total"] > 0 else "—"
        st.markdown(
            f'<div class="metric-card">'
            f'<div class="metric-label">π Estimate</div>'
            f'<div class="metric-value" style="font-size:1.4rem">{pi_str}</div>'
            f'</div>', unsafe_allow_html=True
        )
    with m4:
        err_str = f'{snap["error"]:.6f}' if snap["total"] > 0 else "—"
        st.markdown(
            f'<div class="metric-card">'
            f'<div class="metric-label">Error</div>'
            f'<div class="metric-value" style="font-size:1.4rem">{err_str}</div>'
            f'</div>', unsafe_allow_html=True
        )
    with m5:
        err_pct = f'{snap["error_pct"]:.4f}%' if snap["total"] > 0 else "—"
        st.markdown(
            f'<div class="metric-card">'
            f'<div class="metric-label">Error %</div>'
            f'<div class="metric-value" style="font-size:1.4rem">{err_pct}</div>'
            f'</div>', unsafe_allow_html=True
        )

    st.markdown("")

    # ── Two-column: scatter | convergence ─────────────────────────────────────
    left_col, right_col = st.columns(2)

    with left_col:
        st.markdown("##### 🎯 Point Scatter (last batch)")
        fig_s, ax_s = plt.subplots(figsize=(5, 5))
        fig_s.patch.set_facecolor(BG_COLOR)
        draw_scatter(ax_s, snap, max_points=scatter_cap)
        st.pyplot(fig_s, use_container_width=True)
        plt.close(fig_s)

    with right_col:
        st.markdown("##### 📈 π Convergence Over Time")
        fig_c, ax_c = plt.subplots(figsize=(5, 5))
        fig_c.patch.set_facecolor(BG_COLOR)
        draw_convergence(ax_c, snap)
        st.pyplot(fig_c, use_container_width=True)
        plt.close(fig_c)

    # ── Progress bar toward max_total ─────────────────────────────────────────
    if max_total > 0:
        progress = min(1.0, snap["total"] / max_total)
        st.progress(progress, text=f"Progress: {snap['total']:,} / {max_total:,} points")

    # ── True π reference ──────────────────────────────────────────────────────
    st.info(f"True π = {np.pi:.10f}   |   "
            f"Formula: π ≈ 4 × (inside_count / total_count)")

    # ── Auto-rerun ────────────────────────────────────────────────────────────
    if st.session_state.mc_running and mc.total_points < max_total:
        time.sleep(0.1)
        st.rerun()