"""
FastAPI Service für Anomalie-Erkennung.
Lädt das trainierte IsolationForest Model und stellt Endpoints bereit.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from sklearn.pipeline import Pipeline
from prometheus_fastapi_instrumentator import Instrumentator
from rigwatch_ml.predict import load_model, predict
from rigwatch_ml.features import FEATURE_NAMES, MODEL_PATH


# ─── Startup / Shutdown ───────────────────────────────────────────────────────

ml_model: dict = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Model beim Start laden
    print(f"Lade Model von {MODEL_PATH}...")
    ml_model["pipeline"] = load_model(MODEL_PATH)
    print("Model geladen.")
    yield
    # Cleanup beim Shutdown
    ml_model.clear()


# ─── App ──────────────────────────────────────────────────────────────────────

app = FastAPI(
    title="RigWatch Anomaly Detection API",
    description="IsolationForest basierte Anomalie-Erkennung fuer Hardware-Sensordaten.",
    version="1.0.0",
    lifespan=lifespan,
)

Instrumentator().instrument(app).expose(app)

# ─── Schemas ──────────────────────────────────────────────────────────────────

class SensorInput(BaseModel):
    cpu_package_temp:     float = Field(..., description="CPU Package Temperatur in Grad Celsius")
    cpu_total_load:       float = Field(..., description="CPU Gesamtauslastung in Prozent")
    gpu_temperature:      float = Field(..., description="GPU Temperatur in Grad Celsius")
    gpu_utilization:      float = Field(..., description="GPU Auslastung in Prozent")
    physical_memory_load: float = Field(..., description="RAM Auslastung in Prozent")

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "cpu_package_temp":     96.0,
                "cpu_total_load":       37.0,
                "gpu_temperature":      64.0,
                "gpu_utilization":      91.0,
                "physical_memory_load": 90.0,
            }]
        }
    }


class PredictionOutput(BaseModel):
    is_anomaly:    bool
    anomaly_score: float
    label:         str


# ─── Endpoints ────────────────────────────────────────────────────────────────

@app.get("/health")
def health():
    """Prüft ob die API und das Model bereit sind."""
    model_loaded = "pipeline" in ml_model
    return {
        "status":       "ok" if model_loaded else "model not loaded",
        "model_loaded": model_loaded,
        "features":     FEATURE_NAMES,
    }


@app.post("/predict", response_model=PredictionOutput)
def predict_anomaly(input: SensorInput) -> PredictionOutput:
    """
    Nimmt einen Satz Sensordaten und gibt zurück ob es eine Anomalie ist.
    """
    pipeline = ml_model.get("pipeline")
    if not isinstance(pipeline, Pipeline):
        raise HTTPException(status_code=503, detail="Model nicht geladen.")

    result = predict(pipeline, input.model_dump())
    return PredictionOutput(**result)


@app.get("/model/info")
def model_info():
    """Gibt Infos über das geladene Model zurück."""
    import json
    from rigwatch_ml.features import META_PATH
    try:
        with open(META_PATH) as f:
            meta = json.load(f)
        return meta
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="model_meta.json nicht gefunden.")