import os
import pandas as pd
from sklearn.preprocessing import StandardScaler
import joblib

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_SCRIPT_DIR)

FEATURE_COLS = [
    "gpu_power",
    "gpu_clock",
    "gpu_temp",
    "intensity",
    "lag_1_power",
    "lag_2_power",
    "lag_1_clock",
]
TARGET_COL = "future_gpu_power"
DEFAULT_CSV = os.path.join(_ROOT, "data", "gpu_telemetry.csv")
DEFAULT_SCALER = os.path.join(_SCRIPT_DIR, "scaler.pkl")
DEFAULT_PROCESSED = os.path.join(_SCRIPT_DIR, "processed_data.pkl")


def load_data(path=None):
    path = path or DEFAULT_CSV
    df = pd.read_csv(path)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values("timestamp").reset_index(drop=True)
    return df


def add_lag_features(df):
    df = df.copy()
    df["lag_1_power"] = df["gpu_power"].shift(1)
    df["lag_2_power"] = df["gpu_power"].shift(2)
    df["lag_1_clock"] = df["gpu_clock"].shift(1)
    df["future_gpu_power"] = df["gpu_power"].shift(-1)
    return df


def prepare_xy(df):
    df = add_lag_features(df)
    df = df.dropna()
    X = df[FEATURE_COLS]
    y = df[TARGET_COL]
    return X, y, df


def run(path_csv=None, path_scaler=None, path_processed=None, save_df=False):
    path_csv = path_csv or DEFAULT_CSV
    path_scaler = path_scaler or DEFAULT_SCALER
    path_processed = path_processed or DEFAULT_PROCESSED

    os.makedirs(os.path.dirname(path_scaler) or ".", exist_ok=True)

    df = load_data(path_csv)
    X, y, df_clean = prepare_xy(df)

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    X_scaled_df = pd.DataFrame(X_scaled, columns=FEATURE_COLS, index=X.index)

    joblib.dump(scaler, path_scaler)

    out = {"X": X_scaled_df, "y": y, "feature_names": FEATURE_COLS}
    if save_df:
        out["df"] = df_clean
    joblib.dump(out, path_processed)

    return X_scaled_df, y, scaler


if __name__ == "__main__":
    run(save_df=False)
    print("Preprocess done. scaler.pkl and processed_data.pkl saved.")
