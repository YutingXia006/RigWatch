"""
Zentrale Stelle für alle Feature-Namen und Konstanten.
Wird von train.py und predict.py importiert.
"""

# Feature-Reihenfolge muss mit der Trainingsdaten-Reihenfolge übereinstimmen
FEATURE_NAMES = [
    "cpu_package_temp",
    "cpu_total_load",
    "gpu_temperature",
    "gpu_utilization",
    "physical_memory_load",
]

# Pfade
MODEL_PATH = "models/isolation_forest.pkl"
META_PATH  = "models/model_meta.json"
DATA_PATH  = "data/sensor_data.csv"

# Training
CONTAMINATION = 0.05
N_ESTIMATORS  = 100
RANDOM_STATE  = 42

# MLflow
MLFLOW_TRACKING_URI = "http://localhost:5000"
EXPERIMENT_NAME     = "rigwatch-anomaly-detection"
REGISTERED_MODEL    = "rigwatch-anomaly-detector"