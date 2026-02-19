# 🎫 Hybrid Simulation System
## Railway Ticket Booking Counter — FEL Discrete-Event Simulation

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.x-red?logo=streamlit)
![NumPy](https://img.shields.io/badge/NumPy-1.24+-green?logo=numpy)
![Matplotlib](https://img.shields.io/badge/Matplotlib-3.7+-orange)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

A visual, interactive simulation application combining two simulation paradigms:

- **Railway Ticket Booking Counter** — proper discrete-event simulation (DES) using a Future Event List (FEL) priority queue
- **Monte Carlo π Estimation** — random sampling to estimate the value of π

Built with Python and deployed as a browser-based app using Streamlit.

---

## 📸 Screenshots

| Station Animation | Live Charts |
|---|---|
| ![Station](docs/station.png) | ![Charts](docs/charts.png) |

---

## 🚀 Features

### Railway Ticket Counter (DES)
- ✅ Future Event List (FEL) using `heapq` priority queue
- ✅ Four event types: `ARRIVAL`, `SERVICE_START`, `SERVICE_END`, `TRAIN_DEPARTURE`
- ✅ 1–5 configurable ticket windows (dynamic server count)
- ✅ Passenger colour states driven purely by events:
  - 🔵 **Blue** → Waiting in queue
  - 🔴 **Red** → Currently being served
  - 🟢 **Green** → Service completed
  - ⚫ **Grey** → Left on train departure
- ✅ Counter BUSY 🟠 / IDLE 🟢 indicators synchronised to events
- ✅ Live Future Event List table (next 15 events, sorted)
- ✅ Scrollable event log (newest first)
- ✅ Per-window status table (status, served count, time remaining)
- ✅ Queue length vs time chart
- ✅ Average wait time vs time chart
- ✅ Speed modes: Step / Slow / Normal / Fast
- ✅ Step Mode — process one event per click (educational)

### Monte Carlo π Estimation
- ✅ Random point sampling in unit square
- ✅ Inside/outside circle classification
- ✅ Running π estimate with convergence graph
- ✅ Adjustable batch size and point limit

---

## 🗂️ Project Structure

```
hybrid_sim/
├── app.py                        # Entry point — Streamlit page config + tabs
├── requirements.txt
├── simulation/
│   ├── __init__.py
│   ├── engine.py                 # FEL engine, Event/Passenger/Counter dataclasses
│   ├── visualizer.py             # Matplotlib station canvas
│   └── railway_ui.py             # Streamlit UI for railway tab
├── monte_carlo/
│   ├── __init__.py
│   ├── pi_estimator.py           # Monte Carlo π logic
│   ├── pi_visualizer.py          # Matplotlib scatter + convergence plots
│   └── pi_ui.py                  # Streamlit UI for Monte Carlo tab
└── utils/
    ├── __init__.py
    └── helpers.py                # Shared utility functions
```

---

## ⚙️ Installation

**1. Clone the repository**
```bash
git clone https://github.com/CELINE-CARVALHO/Hybrid-Simulation-System-Railway-Ticket-Booking-Counter-FEL-Discrete-Event-Simulation.git
cd Hybrid-Simulation-System-Railway-Ticket-Booking-Counter-FEL-Discrete-Event-Simulation
```

**2. Create a virtual environment (recommended)**
```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS/Linux
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Run the app**
```bash
streamlit run app.py
```

The app will open automatically at `http://localhost:8501`

---

## 📦 Requirements

```
streamlit
numpy
pandas
matplotlib
```

---

## 🎛️ How to Use

### Railway Simulation Tab
| Control | Description |
|---|---|
| **Number of Ticket Windows** | Slider 1–5. Changes server count and resets simulation. |
| **Crowd Level** | Slider 1–5. Controls arrival rate and service time range. |
| **Simulation Speed** | Step / Slow / Normal / Fast |
| **▶ Start** | Begin continuous simulation |
| **⏸ Pause** | Pause without resetting |
| **⏭ Step ×1** | Process exactly one FEL event (Step Mode) |
| **↺ Reset** | Reset to initial state |

### Monte Carlo Tab
| Control | Description |
|---|---|
| **Points per batch** | Points generated per rerun |
| **Max total points** | Stop condition |
| **Max dots on scatter** | Performance limit for plot |

---

## 🧠 Simulation Design

### Why FEL instead of time-step?

| Issue | Time-Step | FEL (this project) |
|---|---|---|
| Clock precision | Rounded to nearest dt | Exact event time |
| Event ordering | Arbitrary within tick | Strict chronological |
| State lag | Up to 1 tick behind | Atomic — zero lag |
| Passenger colours | Animation-frame-based | Event-triggered only |
| Counter busy/idle | Polled | Set inside handler |

### Event Flow

```
ARRIVAL
  → Create passenger (blue)
  → Add to FIFO queue
  → Schedule next ARRIVAL
  → If server free → schedule SERVICE_START

SERVICE_START
  → Remove from queue
  → Passenger = serving (red)
  → Counter = BUSY (orange)
  → Schedule SERVICE_END

SERVICE_END
  → Passenger = done (green)
  → Counter = IDLE (green)
  → Record wait time
  → If queue not empty → schedule SERVICE_START

TRAIN_DEPARTURE
  → Remove random subset from queue (grey)
  → Log 🔔 event
  → Schedule next TRAIN_DEPARTURE
```

---

## 📊 Sample Results

| Windows | Avg Queue Length | Avg Wait Time | Throughput / 100 events |
|---|---|---|---|
| 1 | 14–18 | 28–35s | 8–12 |
| 2 | 5–9 | 12–18s | 20–26 |
| 3 | 1–3 | 3–6s | 32–40 |
| 5 | 0–1 | 0–2s | 45–60 |

*Observed at Crowd Level 3 across multiple simulation runs.*

---

## 📚 References

1. Banks et al. (2010). *Discrete-Event System Simulation* (5th ed.). Pearson.
2. Law, A. M. (2015). *Simulation Modeling and Analysis* (5th ed.). McGraw-Hill.
3. Rubinstein & Kroese (2017). *Simulation and the Monte Carlo Method* (3rd ed.). Wiley.
4. Streamlit Documentation — https://docs.streamlit.io

---

## 👩‍💻 Author

**Celine Carvalho**
Mini Project — Simulation and Modeling | 2024–2025

---

## 📄 License

This project is for academic purposes.
