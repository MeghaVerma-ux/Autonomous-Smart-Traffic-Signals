
import os
import csv
import streamlit as st
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(ROOT, "Results")

st.set_page_config(
    page_title="Autonomous Smart Traffic Signals",
    page_icon="🚦",
    layout="wide"
)

st.title("🚦 Autonomous Smart Traffic Signals")
st.caption("Traffic Signal Control using Adaptive Logic and Q-Learning")

@st.cache_data
def load_results():
    files = {
        "Fixed-time": "fixed_results.csv",
        "Adaptive": "adaptive_results.csv",
        "Q-Learning": "q_learning_results.csv",
    }

    rows = []

    for controller, filename in files.items():
        path = os.path.join(RESULTS, filename)

        if os.path.exists(path):
            with open(path, newline="") as f:
                row = next(csv.DictReader(f))
                row["Controller"] = controller
                rows.append(row)

    return pd.DataFrame(rows)

df = load_results()

if df.empty:
    st.error("No results found. Run the traffic experiments first.")
    st.stop()

for col in [
    "arrived", "teleports",
    "average_waiting_measure", "average_queue"
]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

st.subheader("📊 Performance Overview")

a, b, c = st.columns(3)

with a:
    st.metric("Controllers Compared", len(df))

with b:
    st.metric(
        "Lowest Recorded Waiting Measure",
        f"{df['average_waiting_measure'].min():.2f}"
    )

with c:
    st.metric(
        "Lowest Recorded Average Queue",
        f"{df['average_queue'].min():.2f}"
    )

st.subheader("📋 Experiment Results")
st.dataframe(df, use_container_width=True, hide_index=True)

st.subheader("⏱️ Average Waiting Measure")
st.bar_chart(
    df.set_index("Controller")[["average_waiting_measure"]]
)

st.subheader("🚗 Average Queue")
st.bar_chart(
    df.set_index("Controller")[["average_queue"]]
)

st.subheader("📈 Generated Comparison Graphs")

for filename, title in [
    ("average_waiting_comparison.png", "Waiting Measure Comparison"),
    ("average_queue_comparison.png", "Queue Comparison"),
]:
    path = os.path.join(RESULTS, filename)

    if os.path.exists(path):
        st.markdown(f"**{title}**")
        st.image(path, use_container_width=True)

st.info(
    "These are preliminary single-run results. "
    "More repeated experiments are needed for a reliable comparison."
)

st.caption("Project: Autonomous Smart Traffic Signals | SUMO + Python + TraCI")
