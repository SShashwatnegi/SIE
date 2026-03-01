import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
import pickle

DATA_PATH = "data/telemetry.csv"
MODEL_PATH = "ml/sie_regression.pkl"


def load_data():
    df = pd.read_csv(DATA_PATH)

    # Drop unused columns safely
    df = df.drop(columns=["timestamp", "phase"], errors="ignore")

    # Convert all relevant columns to numeric
    cols = [
        "cpu_usage", "ram_usage", "thread_count",
        "cpu_temp", "cpu_power",
        "pcore_avg_freq", "pcore_freq_std"
    ]

    for c in cols:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    print("Initial dataset size:", len(df))

    df = df.dropna()

    df["time_index"] = np.arange(len(df))

    # Lag features
    df["cpu_lag_1"] = df["cpu_usage"].shift(1)
    df["cpu_lag_2"] = df["cpu_usage"].shift(2)
    df["thread_lag_1"] = df["thread_count"].shift(1)
    df["temp_lag_1"] = df["cpu_temp"].shift(1)
    df["power_lag_1"] = df["cpu_power"].shift(1)

    # Target: short horizon CPU prediction
    df["future_cpu_usage"] = df["cpu_usage"].shift(-2)

    df = df.dropna()

    print("Dataset size after cleaning:", len(df))

    return df

def train_model(df):
    features = [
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
    target = "future_cpu_usage"

    X = df[features]
    y = df[target]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, shuffle=False
    )

    model = LinearRegression()
    model.fit(X_train, y_train)

    score = model.score(X_test, y_test)

    print(f"Model R² score: {score:.4f}")

    return model


def save_model(model):
    with open(MODEL_PATH, "wb") as f:
        pickle.dump(model, f)

    print("Model saved to ml/sie_regression.pkl")


if __name__ == "__main__":
    df = load_data()
    model = train_model(df)
    save_model(model)