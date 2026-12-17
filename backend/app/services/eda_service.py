import pandas as pd
import numpy as np


def build_eda_summary(df: pd.DataFrame, x_col: str | None = None, y_col: str | None = None) -> dict:
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = [c for c in df.columns if c not in numeric_cols]

    # Correlation matrix
    correlation = []
    if len(numeric_cols) >= 2:
        corr_df = df[numeric_cols].corr().fillna(0).round(3)
        for col in corr_df.columns:
            row = {"feature": col}
            for target in corr_df.columns:
                row[target] = float(corr_df.loc[col, target])
            correlation.append(row)

    # Histogram for selected numeric column
    selected_num = x_col if x_col in numeric_cols else (numeric_cols[0] if numeric_cols else None)
    histogram = []
    if selected_num:
        s = df[selected_num].dropna()
        if not s.empty:
            counts, edges = np.histogram(s, bins=12)
            for i in range(len(counts)):
                histogram.append({
                    "bin": f"{round(float(edges[i]), 1)}–{round(float(edges[i+1]), 1)}",
                    "count": int(counts[i]),
                })

    # Bar chart for categorical column
    selected_cat = x_col if x_col in cat_cols else (cat_cols[0] if cat_cols else None)
    category_counts = []
    if selected_cat:
        vc = df[selected_cat].astype(str).value_counts().head(10)
        category_counts = [{"name": k, "value": int(v)} for k, v in vc.items()]

    # Scatter sample
    scatter = []
    sx = x_col if x_col in numeric_cols else (numeric_cols[0] if len(numeric_cols) >= 1 else None)
    sy = y_col if y_col in numeric_cols else (numeric_cols[1] if len(numeric_cols) >= 2 else sx)
    if sx and sy:
        sample = df[[sx, sy]].dropna().head(150)
        scatter = [{"x": float(r[sx]), "y": float(r[sy])} for _, r in sample.iterrows()]

    return {
        "numeric_columns": numeric_cols,
        "categorical_columns": cat_cols,
        "selected_numeric": selected_num,
        "selected_categorical": selected_cat,
        "histogram": histogram,
        "category_counts": category_counts,
        "correlation": correlation,
        "scatter": scatter,
        "scatter_axes": {"x": sx, "y": sy},
    }