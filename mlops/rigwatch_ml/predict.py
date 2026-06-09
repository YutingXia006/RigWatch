"""
Lädt das trainierte Model und macht Predictions.
Wird von FastAPI importiert.
"""

import joblib
import pandas as pd
from sklearn.pipeline import Pipeline
from rigwatch_ml.features import FEATURE_NAMES, MODEL_PATH


def load_model(path: str = MODEL_PATH) -> Pipeline:
    """Lädt das lokal gespeicherte Model."""
    return joblib.load(path)


def build_input(data: dict) -> pd.DataFrame:
    """
    Wandelt einen Dict mit Sensorwerten in einen DataFrame um.
    Stellt sicher dass alle Features vorhanden und float64 sind.

    Beispiel Input:
        {
            "cpu_package_temp": 72.0,
            "cpu_total_load": 45.0,
            "gpu_temperature": 68.0,
            "gpu_utilization": 80.0,
            "physical_memory_load": 61.0,
        }
    """
    df = pd.DataFrame([data], columns=FEATURE_NAMES)
    df = df.astype("float64")
    return df


def predict(pipeline: Pipeline, data: dict) -> dict:
    """
    Macht eine Prediction fuer einen einzelnen Datenpunkt.

    Gibt zurueck:
        is_anomaly    - True wenn Anomalie erkannt
        anomaly_score - je negativer, desto anomaler
        label         - "anomaly" oder "normal"
    """
    X = build_input(data)

    prediction = pipeline.predict(X)[0]           # 1 = normal, -1 = Anomalie
    score      = pipeline.decision_function(X)[0]

    is_anomaly = prediction == -1

    return {
        "is_anomaly":    bool(is_anomaly),
        "anomaly_score": round(float(score), 4),
        "label":         "anomaly" if is_anomaly else "normal",
    }


if __name__ == "__main__":
    # Schnelltest ohne FastAPI
    pipeline = load_model()

    # Normal -- Idle
    normal = {
        "cpu_package_temp":     50.0,
        "cpu_total_load":       4.0,
        "gpu_temperature":      44.0,
        "gpu_utilization":      12.0,
        "physical_memory_load": 56.0,
    }

    # Normal -- Last
    normal_load = {
        "cpu_package_temp":     96.0,
        "cpu_total_load":       37.0,
        "gpu_temperature":      64.0,
        "gpu_utilization":      91.0,
        "physical_memory_load": 90.0,
    }

    # Anomalie -- hohe CPU Temp aber kaum GPU Last, inkonsistent
    anomaly = {
        "cpu_package_temp":     100.0,
        "cpu_total_load":       25.0,
        "gpu_temperature":      62.0,
        "gpu_utilization":      6.0,
        "physical_memory_load": 81.0,
    }

    print("Normal:")
    print(predict(pipeline, normal))

    print("Normal + Last:")
    print(predict(pipeline, normal_load))

    print("Anomalie:")
    print(predict(pipeline, anomaly))