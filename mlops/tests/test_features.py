"""
Tests fuer rigwatch_ml/features.py
"""

from rigwatch_ml.features import (
    FEATURE_NAMES,
    MODEL_PATH,
    META_PATH,
    DATA_PATH,
    CONTAMINATION,
    N_ESTIMATORS,
    RANDOM_STATE,
    MLFLOW_TRACKING_URI,
    EXPERIMENT_NAME,
    REGISTERED_MODEL,
)


def test_feature_names_is_list():
    assert isinstance(FEATURE_NAMES, list)


def test_feature_names_not_empty():
    assert len(FEATURE_NAMES) > 0


def test_feature_names_are_strings():
    assert all(isinstance(f, str) for f in FEATURE_NAMES)


def test_expected_features_present():
    expected = [
        "cpu_package_temp",
        "cpu_total_load",
        "gpu_temperature",
        "gpu_utilization",
        "physical_memory_load",
    ]
    assert FEATURE_NAMES == expected


def test_contamination_range():
    assert 0 < CONTAMINATION < 1


def test_n_estimators_positive():
    assert N_ESTIMATORS > 0


def test_paths_are_strings():
    assert isinstance(MODEL_PATH, str)
    assert isinstance(META_PATH, str)
    assert isinstance(DATA_PATH, str)


def test_mlflow_config_are_strings():
    assert isinstance(MLFLOW_TRACKING_URI, str)
    assert isinstance(EXPERIMENT_NAME, str)
    assert isinstance(REGISTERED_MODEL, str)