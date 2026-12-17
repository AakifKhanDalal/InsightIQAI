import time
import joblib
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression, LinearRegression, Ridge
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
from sklearn.ensemble import (
    RandomForestClassifier,
    RandomForestRegressor,
    GradientBoostingClassifier,
    GradientBoostingRegressor,
)
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    r2_score,
    confusion_matrix,
)

ARTIFACTS_DIR = Path("model_artifacts")
ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)


def infer_problem_type(series: pd.Series) -> str:
    if series.dtype == "object" or str(series.dtype) == "category" or series.nunique(dropna=True) <= 10:
        return "classification"
    return "regression"


def _extract_feature_importance(pipeline: Pipeline, numeric_cols: list, cat_cols: list) -> dict:
    model = pipeline.named_steps["model"]
    preprocessor = pipeline.named_steps["prep"]
    feature_names = list(numeric_cols)
    if cat_cols:
        ohe = preprocessor.named_transformers_["cat"].named_steps["ohe"]
        feature_names.extend(ohe.get_feature_names_out(cat_cols).tolist())

    if hasattr(model, "feature_importances_"):
        importances = model.feature_importances_
    elif hasattr(model, "coef_"):
        coef = np.abs(model.coef_)
        importances = coef.mean(axis=0) if coef.ndim > 1 else coef
    else:
        return {}

    pairs = sorted(
        zip(feature_names, [round(float(v), 4) for v in importances]),
        key=lambda x: x[1],
        reverse=True,
    )[:12]
    return {k: v for k, v in pairs}


def train_automl(
    df: pd.DataFrame,
    target_column: str,
    feature_columns: list[str] | None,
    problem_type: str | None,
    user_id: int,
    dataset_id: int,
) -> list[dict]:
    df = df.dropna(subset=[target_column]).drop_duplicates().copy()
    if feature_columns:
        X = df[feature_columns]
    else:
        X = df.drop(columns=[target_column])
    y = df[target_column]

    task = problem_type or infer_problem_type(y)
    numeric_cols = X.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = [c for c in X.columns if c not in numeric_cols]

    transformers = []
    if numeric_cols:
        transformers.append(
            ("num", Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())]), numeric_cols)
        )
    if cat_cols:
        transformers.append(
            ("cat", Pipeline([("imputer", SimpleImputer(strategy="most_frequent")), ("ohe", OneHotEncoder(handle_unknown="ignore"))]), cat_cols)
        )
    preprocessor = ColumnTransformer(transformers)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    if task == "classification":
        models = {
            "Logistic Regression": LogisticRegression(max_iter=500),
            "Decision Tree": DecisionTreeClassifier(random_state=42),
            "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42),
            "Gradient Boosting": GradientBoostingClassifier(random_state=42),
        }
    else:
        models = {
            "Linear Regression": LinearRegression(),
            "Ridge Regression": Ridge(),
            "Decision Tree Regressor": DecisionTreeRegressor(random_state=42),
            "Random Forest Regressor": RandomForestRegressor(n_estimators=100, random_state=42),
            "Gradient Boosting Regressor": GradientBoostingRegressor(random_state=42),
        }

    results = []
    for name, est in models.items():
        pipe = Pipeline([("prep", preprocessor), ("model", est)])
        start = time.perf_counter()
        pipe.fit(X_train, y_train)
        duration = round(time.perf_counter() - start, 3)
        preds = pipe.predict(X_test)

        if task == "classification":
            metrics = {
                "accuracy": round(float(accuracy_score(y_test, preds)), 4),
                "precision": round(float(precision_score(y_test, preds, average="weighted", zero_division=0)), 4),
                "recall": round(float(recall_score(y_test, preds, average="weighted", zero_division=0)), 4),
                "f1_score": round(float(f1_score(y_test, preds, average="weighted", zero_division=0)), 4),
                "confusion_matrix": confusion_matrix(y_test, preds).tolist(),
            }
            primary = metrics["f1_score"]
        else:
            mse = float(mean_squared_error(y_test, preds))
            metrics = {
                "mae": round(float(mean_absolute_error(y_test, preds)), 4),
                "mse": round(mse, 4),
                "rmse": round(float(np.sqrt(mse)), 4),
                "r2_score": round(float(r2_score(y_test, preds)), 4),
            }
            primary = metrics["r2_score"]

        safe_name = name.lower().replace(" ", "_")
        artifact_path = ARTIFACTS_DIR / f"u{user_id}_d{dataset_id}_{safe_name}.joblib"
        joblib.dump(pipe, artifact_path)

        results.append({
            "name": name,
            "algorithm": name,
            "problem_type": task,
            "target_column": target_column,
            "feature_columns": X.columns.tolist(),
            "metrics_json": metrics,
            "feature_importance_json": _extract_feature_importance(pipe, numeric_cols, cat_cols),
            "training_duration_sec": duration,
            "artifact_path": str(artifact_path),
            "primary_score": primary,
        })

    if results:
        best = max(results, key=lambda r: r["primary_score"])
        for r in results:
            r["is_best"] = r is best
            r.pop("primary_score", None)
    return results