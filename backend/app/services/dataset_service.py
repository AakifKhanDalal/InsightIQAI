import os
import pandas as pd
import numpy as np
from pathlib import Path

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def load_dataframe(file_path: str) -> pd.DataFrame:
    ext = Path(file_path).suffix.lower()
    if ext == ".csv":
        return pd.read_csv(file_path)
    elif ext in {".xlsx", ".xls"}:
        return pd.read_excel(file_path)
    raise ValueError(f"Unsupported file extension: {ext}")


def sanitize_records(df: pd.DataFrame, limit: int = 50) -> list[dict]:
    subset = df.head(limit).replace({np.nan: None, np.inf: None, -np.inf: None})
    return subset.to_dict(orient="records")


def extract_metadata(df: pd.DataFrame) -> dict:
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    datetime_cols = df.select_dtypes(include=["datetime", "datetimetz"]).columns.tolist()
    categorical_cols = [c for c in df.columns if c not in numeric_cols and c not in datetime_cols]
    missing_counts = {col: int(df[col].isna().sum()) for col in df.columns}
    constant_cols = [col for col in df.columns if df[col].nunique(dropna=True) <= 1]

    return {
        "columns": df.columns.tolist(),
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
        "numeric_columns": numeric_cols,
        "categorical_columns": categorical_cols,
        "datetime_columns": datetime_cols,
        "missing_values": missing_counts,
        "total_missing": int(sum(missing_counts.values())),
        "duplicate_rows": int(df.duplicated().sum()),
        "constant_columns": constant_cols,
        "memory_usage_kb": round(float(df.memory_usage(deep=True).sum() / 1024), 2),
    }


def generate_sample_datasets(user_id: int) -> list[dict]:
    rng = np.random.default_rng(42)
    samples = []

    # 1. Retail Sales Dataset
    n = 300
    retail = pd.DataFrame({
        "Region": rng.choice(["North", "South", "East", "West"], n),
        "Category": rng.choice(["Electronics", "Apparel", "Home", "Grocery"], n),
        "Units_Sold": rng.integers(1, 50, n),
        "Unit_Price": np.round(rng.uniform(15, 450, n), 2),
        "Discount": np.round(rng.uniform(0, 0.25, n), 2),
        "Customer_Rating": np.round(rng.uniform(2.5, 5.0, n), 1),
    })
    retail["Revenue"] = np.round(retail["Units_Sold"] * retail["Unit_Price"] * (1 - retail["Discount"]), 2)
    p1 = UPLOAD_DIR / f"sample_retail_{user_id}.csv"
    retail.to_csv(p1, index=False)
    samples.append(("Retail Sales (Demo)", "Regional retail sales with revenue & discounts", p1, retail))

    # 2. Customer Churn Dataset
    churn = pd.DataFrame({
        "Tenure_Months": rng.integers(1, 72, n),
        "Monthly_Charges": np.round(rng.uniform(25, 120, n), 2),
        "Support_Tickets": rng.integers(0, 8, n),
        "Contract_Type": rng.choice(["Month-to-Month", "One Year", "Two Year"], n),
        "Payment_Method": rng.choice(["Credit Card", "Bank Transfer", "UPI", "Cash"], n),
    })
    prob = (churn["Support_Tickets"] * 0.12) + (churn["Monthly_Charges"] / 400) - (churn["Tenure_Months"] / 180)
    churn["Churn"] = (prob + rng.normal(0, 0.15, n) > 0.45).astype(int)
    p2 = UPLOAD_DIR / f"sample_churn_{user_id}.csv"
    churn.to_csv(p2, index=False)
    samples.append(("Customer Churn (Demo)", "Telecom churn dataset for classification AutoML", p2, churn))

    return [
        {
            "name": name,
            "description": desc,
            "file_name": path.name,
            "file_path": str(path),
            "file_type": "csv",
            "file_size_bytes": os.path.getsize(path),
            "row_count": int(len(df)),
            "column_count": int(len(df.columns)),
            "metadata_json": extract_metadata(df),
            "is_sample": True,
        }
        for name, desc, path, df in samples
    ]