import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="GR Cup – Sebring Lap Analyzer", layout="wide")
st.title("🏁 GR Cup – Sebring Lap Analyzer")

st.write(
    "Upload a **telemetry CSV** like `sebring_lap_end_time_R1.csv` to analyze "
    "lap times, build a leaderboard, and visualize performance."
)

uploaded_file = st.file_uploader("Upload CSV", type=["csv"])

if uploaded_file is None:
    st.info("Please upload `sebring_lap_end_time_R1.csv` (or similar) to start.")
    st.stop()

# -----------------------------
# LOAD & VALIDATE DATA
# -----------------------------
df = pd.read_csv(uploaded_file)

required_cols = {"timestamp", "vehicle_id", "lap"}
if not required_cols.issubset(df.columns):
    st.error(
        "CSV does not contain required columns: "
        "`timestamp`, `vehicle_id`, `lap`.\n\n"
        "Found columns: " + ", ".join(df.columns)
    )
    st.stop()

st.subheader("📊 Raw Data Preview")
st.dataframe(df.head())

# -----------------------------
# CLEAN & PREPARE
# -----------------------------
# Parse timestamps
df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
df["lap"] = pd.to_numeric(df["lap"], errors="coerce")

df = df.dropna(subset=["timestamp", "vehicle_id", "lap"])
df = df.sort_values(["vehicle_id", "timestamp"])

# Compute lap times as diff in timestamp per vehicle
df["lap_time_sec"] = (
    df.groupby("vehicle_id")["timestamp"]
    .diff()
    .dt.total_seconds()
)

# Drop first rows per vehicle (no previous lap) or bad values
df = df.dropna(subset=["lap_time_sec"])
df = df[df["lap_time_sec"] > 0]

if df.empty:
    st.error("No valid lap times found after processing. Check that you used the lap-time CSV.")
    st.stop()

# -----------------------------
# SIDEBAR SETTINGS
# -----------------------------
st.sidebar.header("Filters")

vehicles = sorted(df["vehicle_id"].unique().tolist())
selected_vehicle = st.sidebar.selectbox("Select car (vehicle_id)", vehicles)

min_laps = int(df["lap"].min())
max_laps = int(df["lap"].max())

lap_range = st.sidebar.slider(
    "Lap range to display",
    min_value=min_laps,
    max_value=max_laps,
    value=(min_laps, max_laps)
)

# -----------------------------
# LEADERBOARD
# -----------------------------
st.subheader("🏆 Leaderboard – Best Lap per Car")

leaderboard = (
    df.groupby("vehicle_id")["lap_time_sec"]
    .min()
    .sort_values()
)
leaderboard_df = leaderboard.reset_index()
leaderboard_df.columns = ["Car (vehicle_id)", "Best Lap Time (sec)"]

st.dataframe(leaderboard_df)

if not leaderboard_df.empty:
    winner_row = leaderboard_df.iloc[0]
    st.success(
        f"Fastest car: **{winner_row['Car (vehicle_id)']}** "
        f"with **{winner_row['Best Lap Time (sec)']:.3f} sec**"
    )

# -----------------------------
# LAP TIME GRAPH FOR SELECTED CAR
# -----------------------------
st.subheader(f"📈 Lap Time Trend – {selected_vehicle}")

car_df = df[df["vehicle_id"] == selected_vehicle].copy()
car_df = car_df[
    (car_df["lap"] >= lap_range[0]) &
    (car_df["lap"] <= lap_range[1])
]

if car_df.empty:
    st.warning("No laps in this range for the selected car.")
else:
    # Average lap time per lap (in case multiple events per lap)
    lap_summary = (
        car_df.groupby("lap")["lap_time_sec"]
        .mean()
        .reset_index()
        .sort_values("lap")
    )

    col1, col2, col3 = st.columns(3)
    col1.metric("Laps counted", len(lap_summary))
    col2.metric("Best lap (sec)", f"{lap_summary['lap_time_sec'].min():.3f}")
    col3.metric("Avg lap (sec)", f"{lap_summary['lap_time_sec'].mean():.3f}")

    fig, ax = plt.subplots()
    ax.plot(lap_summary["lap"], lap_summary["lap_time_sec"], marker="o")
    ax.set_xlabel("Lap")
    ax.set_ylabel("Lap Time (sec)")
    ax.set_title(f"Lap Times for {selected_vehicle}")
    ax.grid(True)

    st.pyplot(fig)

    st.markdown("### Lap details")
    st.dataframe(lap_summary.rename(columns={"lap": "Lap", "lap_time_sec": "Lap Time (sec)"}))