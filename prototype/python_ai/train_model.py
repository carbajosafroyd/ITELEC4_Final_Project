"""Synthetic data generator and RandomForest trainer for SiklabSafe AI."""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"

FEATURE_COLS = [
    "temp_c",
    "humidity",
    "temp_slope",
    "mq2_raw",
    "mq2_slope",
    "curr_rms",
    "curr_var",
    "secs_since_pir",
]

CLASS_NAMES = {
    0: "Idle",
    1: "Safe Active Cooking",
    2: "Unattended Overheat",
    3: "LPG Leak / Arc Fault",
}


def generate_synthetic_dataset(n_per_class: int = 600, seed: int = 42) -> pd.DataFrame:
    """Create physics-guided synthetic kitchen telemetry across 4 hazard classes."""
    rng = np.random.default_rng(seed)
    frames: list[pd.DataFrame] = []

    # 0: Idle Kitchen
    frames.append(
        pd.DataFrame(
            {
                "temp_c": rng.uniform(26.0, 31.5, n_per_class),
                "humidity": rng.uniform(52.0, 72.0, n_per_class),
                "temp_slope": rng.normal(0.0, 0.03, n_per_class),
                "mq2_raw": rng.uniform(200, 480, n_per_class),
                "mq2_slope": rng.normal(0.0, 4.0, n_per_class),
                "curr_rms": rng.uniform(0.05, 0.35, n_per_class),
                "curr_var": rng.uniform(0.001, 0.02, n_per_class),
                "secs_since_pir": rng.uniform(0.0, 120.0, n_per_class),
                "label": 0,
            }
        )
    )

    # 1: Safe Active Cooking (cook present, humid steam, moderate temp/smoke)
    frames.append(
        pd.DataFrame(
            {
                "temp_c": rng.uniform(32.0, 46.0, n_per_class),
                "humidity": rng.uniform(62.0, 88.0, n_per_class),
                "temp_slope": rng.uniform(0.02, 0.45, n_per_class),
                "mq2_raw": rng.uniform(420, 1250, n_per_class),
                "mq2_slope": rng.uniform(-5.0, 35.0, n_per_class),
                "curr_rms": rng.uniform(0.4, 3.2, n_per_class),
                "curr_var": rng.uniform(0.005, 0.06, n_per_class),
                "secs_since_pir": rng.uniform(0.0, 8.0, n_per_class),
                "label": 1,
            }
        )
    )

    # 2: Unattended Overheat (cook walked away, climbing heat & smoke, drier air)
    frames.append(
        pd.DataFrame(
            {
                "temp_c": rng.uniform(38.0, 68.0, n_per_class),
                "humidity": rng.uniform(30.0, 58.0, n_per_class),
                "temp_slope": rng.uniform(0.25, 1.30, n_per_class),
                "mq2_raw": rng.uniform(850, 2400, n_per_class),
                "mq2_slope": rng.uniform(15.0, 110.0, n_per_class),
                "curr_rms": rng.uniform(0.4, 3.4, n_per_class),
                "curr_var": rng.uniform(0.005, 0.08, n_per_class),
                "secs_since_pir": rng.uniform(12.0, 180.0, n_per_class),
                "label": 2,
            }
        )
    )

    # 3: LPG Leak (half) + Electrical Arc Fault (half)
    half = n_per_class // 2
    lpg_df = pd.DataFrame(
        {
            "temp_c": rng.uniform(26.0, 36.0, half),
            "humidity": rng.uniform(48.0, 72.0, half),
            "temp_slope": rng.normal(0.0, 0.05, half),
            "mq2_raw": rng.uniform(1750, 3600, half),
            "mq2_slope": rng.uniform(55.0, 280.0, half),
            "curr_rms": rng.uniform(0.05, 1.5, half),
            "curr_var": rng.uniform(0.001, 0.04, half),
            "secs_since_pir": rng.uniform(0.0, 150.0, half),
            "label": 3,
        }
    )
    arc_df = pd.DataFrame(
        {
            "temp_c": rng.uniform(26.0, 44.0, n_per_class - half),
            "humidity": rng.uniform(45.0, 75.0, n_per_class - half),
            "temp_slope": rng.uniform(-0.05, 0.25, n_per_class - half),
            "mq2_raw": rng.uniform(250, 1100, n_per_class - half),
            "mq2_slope": rng.normal(0.0, 10.0, n_per_class - half),
            "curr_rms": rng.uniform(1.4, 5.2, n_per_class - half),
            "curr_var": rng.uniform(0.24, 1.30, n_per_class - half),
            "secs_since_pir": rng.uniform(0.0, 150.0, n_per_class - half),
            "label": 3,
        }
    )
    frames.extend([lpg_df, arc_df])

    df = pd.concat(frames, ignore_index=True).sample(frac=1.0, random_state=seed).reset_index(drop=True)
    return df


def train_and_save() -> dict:
    """Train RandomForestClassifier, evaluate on held-out split, and export artifacts."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    df = generate_synthetic_dataset(n_per_class=600, seed=42)
    dataset_path = DATA_DIR / "siklabsafe_dataset.csv"
    df.to_csv(dataset_path, index=False)

    X = df[FEATURE_COLS]
    y = df["label"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=42
    )

    clf = RandomForestClassifier(
        n_estimators=120,
        max_depth=12,
        min_samples_leaf=2,
        random_state=42,
    )
    clf.fit(X_train, y_train)

    y_pred = clf.predict(X_test)
    acc = float(accuracy_score(y_test, y_pred))
    report = classification_report(
        y_test,
        y_pred,
        target_names=[CLASS_NAMES[i] for i in sorted(CLASS_NAMES)],
        output_dict=True,
    )
    cm = confusion_matrix(y_test, y_pred).tolist()
    importances = {col: round(float(val), 4) for col, val in zip(FEATURE_COLS, clf.feature_importances_)}

    model_path = MODELS_DIR / "siklabsafe_rf.joblib"
    joblib.dump(clf, model_path)

    metrics = {
        "accuracy": round(acc, 4),
        "samples_total": int(len(df)),
        "train_samples": int(len(X_train)),
        "test_samples": int(len(X_test)),
        "feature_importances": importances,
        "confusion_matrix": cm,
        "classification_report": report,
    }
    (MODELS_DIR / "model_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    print(f"Dataset saved to: {dataset_path} ({len(df)} rows)")
    print(f"Model saved to:   {model_path}")
    print(f"Test Accuracy:    {acc * 100:.2f}%")
    print("Feature Importances:", json.dumps(importances, indent=2))
    return metrics


if __name__ == "__main__":
    train_and_save()
