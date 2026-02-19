"""
Hybrid Simulation System
Entry point: streamlit run app.py
"""

import streamlit as st

st.set_page_config(
    page_title="Hybrid Simulation System",
    page_icon="🚂",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Rajdhani:wght@400;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Rajdhani', sans-serif;
}

.stApp {
    background: #0d0d1a;
    color: #e0e0f0;
}

h1, h2, h3 {
    font-family: 'Share Tech Mono', monospace;
    color: #00ffcc;
    text-shadow: 0 0 12px #00ffcc88;
}

.metric-card {
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
    border: 1px solid #00ffcc44;
    border-radius: 8px;
    padding: 1rem;
    text-align: center;
    box-shadow: 0 0 16px #00ffcc22;
}

.metric-label {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.75rem;
    color: #88aacc;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.metric-value {
    font-family: 'Share Tech Mono', monospace;
    font-size: 2rem;
    color: #00ffcc;
    text-shadow: 0 0 8px #00ffcc;
}

.stButton>button {
    background: linear-gradient(135deg, #00ffcc22, #0088ff22);
    border: 1px solid #00ffcc88;
    color: #00ffcc;
    font-family: 'Share Tech Mono', monospace;
    letter-spacing: 1px;
    border-radius: 4px;
    transition: all 0.2s;
}

.stButton>button:hover {
    background: linear-gradient(135deg, #00ffcc44, #0088ff44);
    border-color: #00ffcc;
    box-shadow: 0 0 12px #00ffcc66;
}

.stSlider label {
    color: #88aacc;
    font-family: 'Share Tech Mono', monospace;
}

div[data-testid="stSidebar"] {
    background: #0a0a18;
    border-right: 1px solid #00ffcc22;
}

.tab-header {
    font-family: 'Share Tech Mono', monospace;
    font-size: 1.1rem;
    color: #00ffcc;
    padding: 0.5rem 0;
    border-bottom: 2px solid #00ffcc44;
    margin-bottom: 1rem;
}
</style>
""", unsafe_allow_html=True)

st.markdown("# 🚂 HYBRID SIMULATION SYSTEM")
st.markdown("---")

tab1, tab2 = st.tabs(["🎫 Railway Ticket Counter", "🔵 Monte Carlo π Estimation"])

with tab1:
    from simulation.railway_ui import render_railway_tab
    render_railway_tab()

with tab2:
    from monte_carlo.pi_ui import render_monte_carlo_tab
    render_monte_carlo_tab()