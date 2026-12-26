from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

from .model import MODEL_PATH


DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "cupid_differences_A_B_4.csv"
SCORE_DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "cupid_algorithm_dataset.csv"


def train_regression_model(
    data_path: Path | str = DATA_PATH,
    score_data_path: Path | str = SCORE_DATA_PATH,
    model_path: Path | str = MODEL_PATH,
    n_estimators: int = 200,
) -> RandomForestRegressor:
    """Train on classification's engineered features and attach numeric scores by pair_id."""
    if n_estimators < 1:
        raise ValueError("n_estimators must be at least 1.")

    print(f"Loading engineered features from {data_path}...", flush=True)
    data = pd.read_csv(data_path)
    required_features = {"pair_id", "compatible"}
    missing_features = required_features.difference(data.columns)
    if missing_features:
        raise ValueError(
            f"Dataset {data_path} is missing required columns: {sorted(missing_features)}."
        )

    score_data = pd.read_csv(
        score_data_path,
        usecols=["pair_id", "compatible", "compatibility_score"],
    )
    data = data.merge(
        score_data,
        on="pair_id",
        how="left",
        validate="one_to_one",
        suffixes=("", "_source"),
    )
    if data["compatibility_score"].isna().any():
        raise ValueError("Some engineered pairs do not have a compatibility_score.")
    if data["compatible"].ne(data["compatible_source"]).any():
        raise ValueError("Engineered pair labels do not match the score source by pair_id.")

    feature_data = data.drop(
        columns=["pair_id", "compatible", "compatible_source", "compatibility_score"]
    )
    features = pd.get_dummies(feature_data)
    target = pd.to_numeric(data["compatibility_score"], errors="raise")
    if target.isna().any():
        raise ValueError("The compatibility_score target cannot contain missing values.")

    x_train, x_test, y_train, y_test = train_test_split(
        features,
        target,
        test_size=0.25,
        random_state=42,
    )
    model = RandomForestRegressor(
        n_estimators=n_estimators,
        max_depth=12,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1,
        verbose=1,
    )
    print(
        f"Training {n_estimators} trees on {len(x_train):,} pairs "
        f"with {features.shape[1]} features; validating on {len(x_test):,} pairs...",
        flush=True,
    )
    model.fit(x_train, y_train)
    model.set_params(verbose=0)

    predictions = model.predict(x_test)
    metrics = {
        "mae": float(mean_absolute_error(y_test, predictions)),
        "rmse": float(mean_squared_error(y_test, predictions) ** 0.5),
        "r2": float(r2_score(y_test, predictions)),
    }
    print(
        "Validation metrics: "
        f"MAE = {metrics['mae']:.2f}, "
        f"RMSE = {metrics['rmse']:.2f}, "
        f"R2 = {metrics['r2']:.3f}",
        flush=True,
    )

    output_path = Path(model_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "modele": model,
            "colonnes": features.columns.tolist(),
            "validation_metrics": metrics,
        },
        output_path,
    )
    print(f"Saved compatibility score regressor to {output_path}", flush=True)
    return model


if __name__ == "__main__":
    train_regression_model()
