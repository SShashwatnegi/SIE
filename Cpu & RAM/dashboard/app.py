import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import pandas as pd
import time
from ml.predictor import SIEPredictor

DATA_PATH = "data/telemetry.csv"

st.set_page_config(layout="wide")
st.title("🧠 Sustained Intelligence Engine (SIE) Dashboard")
predictor = SIEPredictor()

placeholder = st.empty()

while True:
    try:
        df_raw = pd.read_csv(DATA_PATH)   # used for predictor
        df = df_raw.copy()                # used for charts

        if df.empty:
            st.warning("No telemetry data yet...")
            time.sleep(1)
            continue

        # Convert numeric columns safely
        numeric_cols = [
            "cpu_usage", "ram_usage", "thread_count",
            "cpu_temp", "cpu_power",
            "pcore_avg_freq", "pcore_freq_std"
        ]

        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")

        df = df.dropna()

        latest = df.iloc[-1]

        features = predictor._prepare_features(df_raw)

        if features is not None:
            predicted_cpu = predictor.model.predict(features)[0]
        else:
            predicted_cpu = latest["cpu_usage"]  # fallback

        with placeholder.container():

            st.subheader("📊 Current System State")

            col1, col2, col3, col4 = st.columns(4)

            col1.metric("CPU Usage (%)", f"{latest['cpu_usage']:.1f}")
            col2.metric("CPU Temp (°C)", f"{latest['cpu_temp']:.1f}")
            col3.metric("CPU Power (W)", f"{latest['cpu_power']:.1f}")
            col4.metric("Threads", int(latest["thread_count"]))

            col5, col6, col7 = st.columns(3)

            col5.metric("RAM Usage (%)", f"{latest['ram_usage']:.1f}")
            col6.metric("P-Core Avg Freq (MHz)", f"{latest['pcore_avg_freq']:.0f}")
            col7.metric("Freq Std Dev", f"{latest['pcore_freq_std']:.2f}")

            st.subheader("🧠 AI Prediction Layer")

            colp1, colp2 = st.columns(2)

            colp1.metric("Predicted CPU (+2s)", f"{predicted_cpu:.1f}%")

            # Throttling risk logic
            if predicted_cpu > 90:
                risk = "🔴 HIGH"
            elif predicted_cpu > 75:
                risk = "🟠 MEDIUM"
            else:
                risk = "🟢 LOW"

            colp2.metric("Throttling Risk", risk)

            st.subheader("📈 CPU Usage Over Time")
            st.line_chart(df["cpu_usage"])

            st.subheader("🌡 Temperature Over Time")
            st.line_chart(df["cpu_temp"])

            st.subheader("⚡ Power Over Time")
            st.line_chart(df["cpu_power"])

            st.subheader("🧵 Thread Count Over Time")
            st.line_chart(df["thread_count"])

            st.subheader("📉 Frequency Variance (Throttling Signal)")
            st.line_chart(df["pcore_freq_std"])

        time.sleep(1)

    except Exception as e:
        st.error(f"Error reading telemetry: {e}")
        time.sleep(2)

        st.subheader("🔮 CPU Prediction vs Actual")

        if len(df) > 10:
            df_plot = df.copy()
            df_plot["predicted_cpu"] = df_plot["cpu_usage"].rolling(3).mean()
            st.line_chart(df_plot[["cpu_usage", "predicted_cpu"]])