import pandas as pd
import numpy as np
import pickle

MODEL_PATH = "ml/sie_regression.pkl"
DATA_PATH = "data/telemetry.csv"


class SIEPredictor:
    def __init__(self):
        with open(MODEL_PATH, "rb") as f:
            self.model = pickle.load(f)

    def reload_model(self):
        with open(MODEL_PATH, "rb") as f:
            self.model = pickle.load(f)

    def _prepare_features(self, df):
        df = df.copy()

        # Convert numeric
        cols = [
            "cpu_usage", "ram_usage", "thread_count",
            "cpu_temp", "cpu_power",
            "pcore_avg_freq", "pcore_freq_std"
        ]

        for c in cols:
            df[c] = pd.to_numeric(df[c], errors="coerce")

        df = df.dropna()

        df["time_index"] = np.arange(len(df))

        if len(df) < 3:
            return None

        df["cpu_lag_1"] = df["cpu_usage"].shift(1)
        df["cpu_lag_2"] = df["cpu_usage"].shift(2)
        df["thread_lag_1"] = df["thread_count"].shift(1)
        df["temp_lag_1"] = df["cpu_temp"].shift(1)
        df["power_lag_1"] = df["cpu_power"].shift(1)

        df = df.dropna()

        latest = df.iloc[-1]

        features = [
        latest["time_index"],
        latest["thread_count"],
        latest["cpu_usage"],
        latest["cpu_temp"],
        latest["cpu_power"],
        latest["pcore_avg_freq"],
        latest["pcore_freq_std"],
        latest["cpu_lag_1"],
        latest["cpu_lag_2"],
        latest["thread_lag_1"],
        latest["temp_lag_1"],
        latest["power_lag_1"],
    ]

        feature_names = [
            "time_index",
            "thread_count",
            "cpu_usage",
            "cpu_temp",
            "cpu_power",
            "pcore_avg_freq",
            "pcore_freq_std",
            "cpu_lag_1",
            "cpu_lag_2",
            "thread_lag_1",
            "temp_lag_1",
            "power_lag_1",
        ]

        return pd.DataFrame([features], columns=feature_names)

    def predict_future_cpu(self):
        self.reload_model()
        try:
            df = pd.read_csv(DATA_PATH)

            features = self._prepare_features(df)

            if features is None:
                return None

            prediction = self.model.predict(features)[0]
            return float(prediction)

        except Exception:
            return None