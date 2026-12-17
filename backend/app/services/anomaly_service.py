import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler


def detect_anomalies(df: pd.DataFrame, contamination: float = 0.05) -> dict:
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if not numeric_cols:
        raise ValueError("Dataset must contain at least one numeric column for anomaly detection.")

    X_raw = df[numeric_cols].copy()
    imputer = SimpleImputer(strategy="median")
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(imputer.fit_transform(X_raw))

    iso = IsolationForest(contamination=contamination, random_state=42)
    preds = iso.fit_predict(X_scaled)
    scores = iso.decision_function(X_scaled)

    is_anomaly = preds == -1
    anomaly_count = int(is_anomaly.sum())
    total = int(len(df))
    anomaly_pct = round((anomaly_count / max(total, 1)) * 100, 2)

    df_out = df.copy()
    df_out["_anomaly_score"] = np.round(scores, 4)
    anomalous_rows = (
        df_out[is_anomaly]
        .sort_values("_anomaly_score")
        .head(25)
        .replace({np.nan: None})
        .to_dict(orient="records")
    )

    return {
        "total_records": total,
        "normal_records": total - anomaly_count,
        "anomaly_count": anomaly_count,
        "anomaly_percentage": anomaly_pct,
        "features_used": numeric_cols,
        "note": "Detected anomalies are statistically unusual observations, not necessarily fraudulent or erroneous.",
        "anomalous_records": anomalous_rows,
    }