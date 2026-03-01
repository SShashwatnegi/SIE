import os
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROCESSED_PATH = os.path.join(_SCRIPT_DIR, "processed_data.pkl")
MODEL_PATH = os.path.join(_SCRIPT_DIR, "model.pkl")


def load_processed(path=None):
    path = path or PROCESSED_PATH
    return joblib.load(path)


def train(path_processed=None, path_model=None):
    path_processed = path_processed or PROCESSED_PATH
    path_model = path_model or MODEL_PATH

    data = load_processed(path_processed)
    X = data["X"]
    y = data["y"]

    if isinstance(X, pd.DataFrame):
        X = X.values
    if hasattr(y, "values"):
        y = y.values

    model = RandomForestRegressor(random_state=42)
    model.fit(X, y)

    pred = model.predict(X)
    r2 = r2_score(y, pred)
    mae = mean_absolute_error(y, pred)
    rmse = np.sqrt(mean_squared_error(y, pred))

    print(f"R²:   {r2:.4f}")
    print(f"MAE:  {mae:.4f}")
    print(f"RMSE: {rmse:.4f}")

    os.makedirs(os.path.dirname(path_model) or ".", exist_ok=True)
    joblib.dump(model, path_model)
    return model


if __name__ == "__main__":
    train()
