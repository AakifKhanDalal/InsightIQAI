import pandas as pd
import numpy as np


def profile_dataframe(df: pd.DataFrame) -> dict:
    rows, cols = df.shape
    total_cells = max(rows * cols, 1)
    missing_total = int(df.isna().sum().sum())
    dup_count = int(df.duplicated().sum())
    missing_pct = round((missing_total / total_cells) * 100, 2)
    dup_pct = round((dup_count / max(rows, 1)) * 100, 2)

    numeric_stats = {}
    outliers = {}
    for col in df.select_dtypes(include=[np.number]).columns:
        s = df[col].dropna()
        if s.empty:
            continue
        q1, q3 = float(s.quantile(0.25)), float(s.quantile(0.75))
        iqr = q3 - q1
        lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        outlier_count = int(((s < lower) | (s > upper)).sum())
        outliers[col] = outlier_count
        mode_val = s.mode()
        numeric_stats[col] = {
            "mean": round(float(s.mean()), 4),
            "median": round(float(s.median()), 4),
            "mode": round(float(mode_val.iloc[0]), 4) if not mode_val.empty else None,
            "std": round(float(s.std()), 4) if len(s) > 1 else 0.0,
            "variance": round(float(s.var()), 4) if len(s) > 1 else 0.0,
            "min": round(float(s.min()), 4),
            "max": round(float(s.max()), 4),
            "q1": round(q1, 4),
            "q3": round(q3, 4),
            "iqr": round(iqr, 4),
            "missing": int(df[col].isna().sum()),
            "outliers": outlier_count,
        }

    categorical_stats = {}
    high_cardinality = []
    for col in df.select_dtypes(exclude=[np.number, "datetime", "datetimetz"]).columns:
        s = df[col].dropna().astype(str)
        nunique = int(s.nunique())
        if nunique > 50:
            high_cardinality.append(col)
        vc = s.value_counts().head(8).to_dict()
        categorical_stats[col] = {
            "unique_values": nunique,
            "top_category": next(iter(vc), None),
            "top_count": next(iter(vc.values()), 0),
            "missing": int(df[col].isna().sum()),
            "distribution": vc,
        }

    constant_cols = [c for c in df.columns if df[c].nunique(dropna=True) <= 1]
    quality_score = max(0.0, min(100.0, round(100 - (missing_pct * 1.8) - (dup_pct * 1.2) - (len(constant_cols) * 4), 1)))

    recommendations = []
    if missing_pct > 0:
        recommendations.append(f"Impute or remove missing values ({missing_pct}% of cells are empty).")
    if dup_count > 0:
        recommendations.append(f"Drop {dup_count} duplicate rows ({dup_pct}%) before training models.")
    if constant_cols:
        recommendations.append(f"Remove constant columns with no variance: {', '.join(constant_cols)}.")
    if high_cardinality:
        recommendations.append(f"Apply target or frequency encoding to high-cardinality columns: {', '.join(high_cardinality)}.")
    if not recommendations:
        recommendations.append("Dataset quality is strong. Ready for EDA and AutoML.")

    return {
        "overview": {
            "total_rows": rows,
            "total_columns": cols,
            "memory_usage_kb": round(float(df.memory_usage(deep=True).sum() / 1024), 2),
            "missing_values": missing_total,
            "missing_percentage": missing_pct,
            "duplicate_rows": dup_count,
            "duplicate_percentage": dup_pct,
            "constant_columns": constant_cols,
            "high_cardinality_columns": high_cardinality,
        },
        "quality_score": quality_score,
        "numeric_stats": numeric_stats,
        "categorical_stats": categorical_stats,
        "outliers": outliers,
        "recommendations": recommendations,
    }