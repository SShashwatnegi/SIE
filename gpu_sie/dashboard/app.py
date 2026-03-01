"""
GPU SIE Dashboard — Real-time GPU telemetry and power prediction.
Advanced smooth monitoring with carbon tracking.
"""

import os
import pandas as pd
import numpy as np
import streamlit as st
import joblib
from streamlit_autorefresh import st_autorefresh

# Plotly for smooth charts
try:
    import plotly.graph_objects as go
    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False


# ---------------- CONFIG ----------------
DATA_PATH = "data/gpu_telemetry.csv"
MODEL_PATH = "ml/model.pkl"
SCALER_PATH = "ml/scaler.pkl"

FEATURE_COLS = [
    "gpu_power", "gpu_clock", "gpu_temp", "intensity",
    "lag_1_power", "lag_2_power", "lag_1_clock",
]

ROLLING_MINUTES = 20
LIVE_WINDOW_SECONDS = 60
LAST_N_PREDICTIONS = 25
POWER_WARNING_THRESHOLD = 85

# ✅ SAFE REFRESH
REFRESH_MS = 1200
REFRESH_SEC = REFRESH_MS / 1000.0

CHART_HEIGHT = 240


# ---------------- HELPERS ----------------
def _resolve(path):
    if os.path.exists(path):
        return path
    alt = os.path.join(os.path.dirname(__file__), "..", path)
    return alt if os.path.exists(alt) else path


@st.cache_resource
def load_model_and_scaler():
    model_path = _resolve(MODEL_PATH)
    scaler_path = _resolve(SCALER_PATH)
    if not os.path.exists(model_path) or not os.path.exists(scaler_path):
        return None, None
    return joblib.load(model_path), joblib.load(scaler_path)


def load_telemetry():
    path = _resolve(DATA_PATH)
    if not os.path.exists(path):
        return pd.DataFrame()

    df = pd.read_csv(path)
    if df.empty:
        return df

    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values("timestamp").reset_index(drop=True)
    return df


def rolling_window(df, minutes=ROLLING_MINUTES):
    if df.empty:
        return df
    cutoff = df["timestamp"].max() - pd.Timedelta(minutes=minutes)
    return df[df["timestamp"] >= cutoff].copy()


def rolling_window_seconds(df, seconds=LIVE_WINDOW_SECONDS):
    if df.empty:
        return df
    cutoff = df["timestamp"].max() - pd.Timedelta(seconds=seconds)
    return df[df["timestamp"] >= cutoff].copy()


def add_lag_features(df):
    df = df.copy()
    df["lag_1_power"] = df["gpu_power"].shift(1)
    df["lag_2_power"] = df["gpu_power"].shift(2)
    df["lag_1_clock"] = df["gpu_clock"].shift(1)
    return df


def predict_live(model, scaler, df):
    df = add_lag_features(df)
    df = df.dropna(subset=FEATURE_COLS)
    if df.empty:
        return df, np.array([])

    X = df[FEATURE_COLS]
    X_scaled = scaler.transform(X)
    pred = model.predict(X_scaled)
    return df, pred


def _plotly_line(df, x_col, y_cols, title=""):
    fig = go.Figure()
    for col in y_cols:
        fig.add_trace(go.Scattergl(
            x=df[x_col],
            y=df[col],
            mode="lines",
            name=col
        ))
    fig.update_layout(height=CHART_HEIGHT, title=title)
    return fig


# Fragment refresh if available
_fragment = getattr(st, "fragment", None)
_live_decorator = (
    _fragment(run_every=REFRESH_SEC)
    if _fragment and callable(_fragment)
    else lambda f: f
)


@_live_decorator
def _live_section(model, scaler):

    df_raw = load_telemetry()
    if df_raw.empty:
        st.info("No telemetry data yet. Run main_gpu.py")
        return

    df_full = rolling_window(df_raw)
    df_ready, pred = predict_live(model, scaler, df_full)

    if df_ready.empty or len(pred) == 0:
        st.info("Waiting for enough data...")
        return

    df_ready = df_ready.copy()
    df_ready["predicted_power"] = pred[: len(df_ready)]
    df_ready["prediction_error"] = df_ready["gpu_power"] - df_ready["predicted_power"]

    df_live = rolling_window_seconds(df_ready)

    # Latest values
    last_actual = float(df_ready["gpu_power"].iloc[-1])
    last_pred = float(pred[-1])
    last_temp = float(df_ready["gpu_temp"].iloc[-1])

    last_co2e_grams = float(df_ready["co2e_grams"].iloc[-1]) if "co2e_grams" in df_ready.columns else 0.0
    last_energy = float(df_ready["energy_kwh"].iloc[-1]) if "energy_kwh" in df_ready.columns else 0.0

    status = "WARNING" if last_pred > POWER_WARNING_THRESHOLD else "STABLE"

    # ---------------- METRICS ----------------
    m1, m2, m3, m4, m5, m6 = st.columns(6)

    m1.metric("Current Power (W)", f"{last_actual:.1f}")
    m2.metric("Predicted (W)", f"{last_pred:.1f}")
    m3.metric("Temp (°C)", f"{last_temp:.0f}")
    m4.metric("Status", status)
    m5.metric("🌍 CO₂e (g)", f"{last_co2e_grams:.6f}")
    m6.metric("⚡ Energy (kWh)", f"{last_energy:.6f}")

    if status == "WARNING":
        st.error("High predicted power — throttling risk")
    else:
        st.success("Power stable")

    st.markdown("---")

    # ---------------- LIVE CHARTS ----------------
    if HAS_PLOTLY and len(df_live) > 2:

        col1, col2 = st.columns(2)

        with col1:
            st.plotly_chart(
                _plotly_line(df_live, "timestamp", ["gpu_power"], "GPU Power"),
                use_container_width=True,
                key="live_power"
            )

        with col2:
            st.plotly_chart(
                _plotly_line(
                    df_live,
                    "timestamp",
                    ["gpu_power", "predicted_power"],
                    "Power vs Predicted"
                ),
                use_container_width=True,
                key="live_pred"
            )

        if "co2_kg" in df_live.columns:
            st.plotly_chart(
                _plotly_line(
                    df_live,
                    "timestamp",
                    ["co2_kg"],
                    "CO₂ Emission"
                ),
                use_container_width=True,
                key="live_co2"
            )

    # ---------------- PREDICTION STREAM ----------------
    st.markdown("---")
    st.subheader("Prediction Stream")

    n_show = min(LAST_N_PREDICTIONS, len(df_ready))
    stream = df_ready[
        ["timestamp", "gpu_power", "predicted_power", "prediction_error"]
    ].tail(n_show)

    stream["timestamp"] = stream["timestamp"].dt.strftime("%H:%M:%S")
    st.dataframe(stream, use_container_width=True, height=260)


def main():
    st.set_page_config(layout="wide")

    st.title("GPU Sustained Intelligence Engine")

    model, scaler = load_model_and_scaler()
    if model is None or scaler is None:
        st.warning("Model or scaler missing. Run training.")
        st_autorefresh(interval=2000, key="no_model")
        return

    _live_section(model, scaler)

    if not (_fragment and callable(_fragment)):
        st_autorefresh(interval=REFRESH_MS, key="refresh")


if __name__ == "__main__":
    main()