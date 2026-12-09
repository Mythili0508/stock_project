import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split


def prepare_sales_features(sales_history):
    if not sales_history:
        return None, None
    df = pd.DataFrame(sales_history)
    df["sold_at"] = pd.to_datetime(df["sold_at"])
    df = df.groupby(df["sold_at"].dt.date)["quantity"].sum().reset_index()
    df["day_num"] = np.arange(len(df))
    X = df[["day_num"]].values
    y = df["quantity"].values
    return X, y


class DemandForecaster:
    def __init__(self):
        self.model = LinearRegression()
        self.fit = False

    def train(self, sales_history):
        X, y = prepare_sales_features(sales_history)
        if X is None or len(X) < 3:
            self.fit = False
            return False
        X_train, X_val, y_train, y_val = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        self.model.fit(X_train, y_train)
        self.fit = True
        return True

    def predict_next_days(self, days=7, sales_history=None):
        if not self.fit:
            # fallback moving average if no model
            if not sales_history:
                return [0] * days
            df = pd.DataFrame(sales_history)
            if df.empty:
                return [0] * days
            avg = max(1, int(df["quantity"].mean()))
            return [avg] * days
        df = pd.DataFrame(sales_history)
        df["sold_at"] = pd.to_datetime(df["sold_at"])
        df = df.groupby(df["sold_at"].dt.date)["quantity"].sum().reset_index()
        last_idx = len(df) - 1
        future = []
        for i in range(1, days + 1):
            day_num = np.array([[last_idx + i]])
            future.append(max(0, float(self.model.predict(day_num))))
        return future

    def forecast_summary(self, history, days=7):
        pred = self.predict_next_days(days=days, sales_history=history)
        return {
            "next_7_days_min": int(np.floor(min(pred))),
            "next_7_days_max": int(np.ceil(max(pred))),
            "next_7_days_avg": float(np.mean(pred)),
            "daily": [float(round(x, 2)) for x in pred],
        }
