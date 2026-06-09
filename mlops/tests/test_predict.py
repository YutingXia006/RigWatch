"""
Tests fuer rigwatch_ml/predict.py
"""

import pytest
import pandas as pd
from sklearn.pipeline import Pipeline

from rigwatch_ml.predict import load_model, build_input, predict
from rigwatch_ml.features import FEATURE_NAMES, MODEL_PATH


# ─── Fixtures ─────────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def pipeline():
    return load_model(MODEL_PATH)


@pytest.fixture
def normal_input():
    return {
        "cpu_package_temp":     50.0,
        "cpu_total_load":       4.0,
        "gpu_temperature":      44.0,
        "gpu_utilization":      12.0,
        "physical_memory_load": 56.0,
    }


@pytest.fixture
def anomaly_input():
    return {
        "cpu_package_temp":     100.0,
        "cpu_total_load":       25.0,
        "gpu_temperature":      62.0,
        "gpu_utilization":      6.0,
        "physical_memory_load": 81.0,
    }


# ─── build_input Tests ────────────────────────────────────────────────────────

def test_build_input_returns_dataframe(normal_input):
    df = build_input(normal_input)
    assert isinstance(df, pd.DataFrame)


def test_build_input_correct_columns(normal_input):
    df = build_input(normal_input)
    assert list(df.columns) == FEATURE_NAMES


def test_build_input_single_row(normal_input):
    df = build_input(normal_input)
    assert len(df) == 1


def test_build_input_float64(normal_input):
    df = build_input(normal_input)
    assert all(df[col].dtype == "float64" for col in FEATURE_NAMES)


# ─── load_model Tests ─────────────────────────────────────────────────────────

def test_load_model_returns_pipeline(pipeline):
    assert isinstance(pipeline, Pipeline)


def test_pipeline_has_scaler(pipeline):
    assert "scaler" in pipeline.named_steps


def test_pipeline_has_model(pipeline):
    assert "model" in pipeline.named_steps


# ─── predict Tests ────────────────────────────────────────────────────────────

def test_predict_returns_dict(pipeline, normal_input):
    result = predict(pipeline, normal_input)
    assert isinstance(result, dict)


def test_predict_has_required_keys(pipeline, normal_input):
    result = predict(pipeline, normal_input)
    assert "is_anomaly" in result
    assert "anomaly_score" in result
    assert "label" in result


def test_predict_is_anomaly_is_bool(pipeline, normal_input):
    result = predict(pipeline, normal_input)
    assert isinstance(result["is_anomaly"], bool)


def test_predict_score_is_float(pipeline, normal_input):
    result = predict(pipeline, normal_input)
    assert isinstance(result["anomaly_score"], float)


def test_predict_label_valid(pipeline, normal_input):
    result = predict(pipeline, normal_input)
    assert result["label"] in ["normal", "anomaly"]


def test_predict_normal_input(pipeline, normal_input):
    result = predict(pipeline, normal_input)
    assert result["is_anomaly"] is False
    assert result["label"] == "normal"


def test_predict_anomaly_input(pipeline, anomaly_input):
    result = predict(pipeline, anomaly_input)
    assert result["is_anomaly"] is True
    assert result["label"] == "anomaly"


def test_predict_label_matches_is_anomaly(pipeline, normal_input):
    result = predict(pipeline, normal_input)
    if result["is_anomaly"]:
        assert result["label"] == "anomaly"
    else:
        assert result["label"] == "normal"