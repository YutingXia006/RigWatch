"""
RigWatch: IsolationForest Anomalie-Erkennung
Trainiert auf sensor_data.csv, speichert Model + Scaler via MLflow
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
import mlflow
from mlflow import sklearn as mlflow_sklearn
import joblib
import os
import json
from datetime import datetime
from rigwatch_ml.features import (
    FEATURE_NAMES, MODEL_PATH, META_PATH, DATA_PATH,
    CONTAMINATION, N_ESTIMATORS, RANDOM_STATE,
    MLFLOW_TRACKING_URI, EXPERIMENT_NAME, REGISTERED_MODEL,
)

# ─── Main ─────────────────────────────────────────────────────────────────────

def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    print(f"Daten geladen: {len(df)} Zeilen, Spalten: {list(df.columns)}")

    # Fehlende Werte prüfen
    missing = df[FEATURE_NAMES].isnull().sum()
    if missing.any():
        print(f"Fehlende Werte gefunden:\n{missing[missing > 0]}")
        df[FEATURE_NAMES] = df[FEATURE_NAMES].fillna(df[FEATURE_NAMES].median())
        print("Fehlende Werte mit Median aufgefüllt")

    return df


def build_pipeline() -> Pipeline:
    """StandardScaler + IsolationForest als sklearn Pipeline"""
    return Pipeline([
        ("scaler", StandardScaler()),
        ("model",  IsolationForest(
            contamination=CONTAMINATION,
            n_estimators=N_ESTIMATORS,
            random_state=RANDOM_STATE,
        )),
    ])


def evaluate(pipeline: Pipeline, X: pd.DataFrame) -> dict:
    """Basisevaluation: Anomalie-Rate und Score-Statistiken"""
    predictions  = pipeline.predict(X)          # 1 = normal, -1 = Anomalie
    scores       = pipeline.decision_function(X) # je negativer, desto anomaler

    n_anomalies = int(np.sum(predictions == -1))
    anomaly_rate = round(n_anomalies / len(predictions) * 100, 2)

    metrics = {
        "n_total":      len(predictions),
        "n_anomalies":  n_anomalies,
        "anomaly_rate": anomaly_rate,
        "score_mean":   round(float(scores.mean()), 4),
        "score_std":    round(float(scores.std()),  4),
        "score_min":    round(float(scores.min()),  4),
        "score_max":    round(float(scores.max()),  4),
    }

    print(f"\n[Evaluation]")
    for k, v in metrics.items():
        print(f"  {k:20s}: {v}")

    return metrics


def main():
    # Daten laden
    df = load_data(DATA_PATH)
    X  = df[FEATURE_NAMES]

    # MLflow Setup
    mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
    mlflow.set_experiment(EXPERIMENT_NAME)

    with mlflow.start_run(run_name=f"isolation_forest_{datetime.now().strftime('%Y%m%d_%H%M%S')}") as run:

        # Parameter loggen
        mlflow.log_params({
            "contamination": CONTAMINATION,
            "n_estimators":  N_ESTIMATORS,
            "random_state":  RANDOM_STATE,
            "n_features":    len(FEATURE_NAMES),
            "n_samples":     len(X),
            "features":      str(FEATURE_NAMES),
        })

        # Training
        print("\nStarte Training...")
        pipeline = build_pipeline()
        pipeline.fit(X)
        print("Training abgeschlossen")

        # Evaluation
        metrics = evaluate(pipeline, X)
        mlflow.log_metrics(metrics)

        # Model speichern
        os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)

        # Via MLflow (für Model Registry)
        mlflow_sklearn.log_model(
            sk_model       = pipeline,
            artifact_path  = "isolation_forest",
            registered_model_name = REGISTERED_MODEL,
            input_example  = X.iloc[[0]],
        )

        # Lokal als Backup (für FastAPI direkter Zugriff)
        local_model_path = MODEL_PATH
        joblib.dump(pipeline, local_model_path)
        print(f"Model lokal gespeichert: {local_model_path}")

        # Feature-Namen für FastAPI speichern
        feature_meta = {
            "features":      FEATURE_NAMES,
            "contamination": CONTAMINATION,
            "trained_at":    datetime.now().isoformat(),
            "n_samples":     len(X),
        }
        meta_path = META_PATH
        with open(meta_path, "w") as f:
            json.dump(feature_meta, f, indent=2)
        print(f"Metadaten gespeichert: {meta_path}")

        # Beispiel-Anomalien anzeigen
        df["anomaly_score"] = pipeline.decision_function(X)
        df["is_anomaly"]    = pipeline.predict(X) == -1

        anomalies = df[df["is_anomaly"]].sort_values("anomaly_score").head(5)
        if not anomalies.empty:
            print(f"\n[Top 5 Anomalien]")
            print(anomalies[FEATURE_NAMES + ["anomaly_score"]].to_string(index=False))

        run_id = run.info.run_id
        print(f"\nMLflow Run ID: {run_id}")


if __name__ == "__main__":
    main()