from __future__ import annotations

import io
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_ROWS = 20_000
MODEL_VERSION = "0.1.0"
MODALITIES = {
    "physiological": ["heart_rate", "hrv", "eda", "respiration_rate", "skin_temperature"],
    "behavioral": ["interaction_count", "activity_change", "sleep_hours", "movement_level"],
    "linguistic": ["text_positive", "text_negative", "text_worry", "text_word_count"],
}
LABEL_COLUMNS = {"stress": "stress_label", "emotion": "emotion_label"}
TEXT_TERMS = {
    "positive": {"calm", "good", "great", "happy", "okay", "safe", "steady", "fine", "relaxed"},
    "negative": {"bad", "sad", "angry", "upset", "overwhelmed", "terrible", "frustrated"},
    "worry": {"anxious", "afraid", "panic", "worried", "stress", "stressed", "can't", "cannot", "pressure"},
}
FEATURE_COLUMNS = set(
    MODALITIES["physiological"] + MODALITIES["behavioral"] + ["text"]
)
app = FastAPI(title="Multimodal Wellbeing Research Demo", version=MODEL_VERSION)
models: dict[str, dict[str, Any]] = {}
calibrations: dict[str, dict[str, Any]] = {}


def _text_features(text: Any) -> dict[str, float]:
    words = re.findall(r"[a-z']+", str(text or "").casefold())
    counts = {name: sum(word in terms for word in words) for name, terms in TEXT_TERMS.items()}
    denominator = max(len(words), 1)
    return {
        "text_positive": counts["positive"] / denominator,
        "text_negative": counts["negative"] / denominator,
        "text_worry": counts["worry"] / denominator,
        "text_word_count": float(len(words)),
    }


def _feature_frame(records: list[dict[str, Any]]) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for record in records:
        unknown = set(record) - FEATURE_COLUMNS
        if unknown:
            raise HTTPException(422, f"Unsupported feature fields: {', '.join(sorted(unknown))}")
        row: dict[str, Any] = {}
        for column in MODALITIES["physiological"] + MODALITIES["behavioral"]:
            value = record.get(column)
            if value is None or (isinstance(value, str) and not value.strip()) or pd.isna(value):
                row[column] = np.nan
            else:
                try:
                    number = float(value)
                except (TypeError, ValueError) as exc:
                    raise HTTPException(422, f"{column} must be numeric.") from exc
                if not np.isfinite(number):
                    raise HTTPException(422, f"{column} must be finite.")
                row[column] = number
        row.update(_text_features(record.get("text")))
        for modality, features in MODALITIES.items():
            row[f"available_{modality}"] = float(
                any(pd.notna(row.get(feature)) for feature in features)
                and (
                    bool(str(record.get("text") or "").strip())
                    if modality == "linguistic"
                    else True
                )
            )
        rows.append(row)
    return pd.DataFrame(rows)


def _pipeline(frame: pd.DataFrame, candidates: list[str]) -> Pipeline:
    features = [column for column in candidates if frame[column].notna().any()]
    if not features:
        raise HTTPException(422, "No usable features remain for this modality.")
    return Pipeline(
        [
            (
                "prepare",
                ColumnTransformer(
                    [
                        (
                            "numeric",
                            Pipeline(
                                [
                                    ("impute", SimpleImputer(strategy="median", add_indicator=True)),
                                    ("scale", StandardScaler()),
                                ]
                            ),
                            features,
                        )
                    ],
                    remainder="drop",
                ),
            ),
            ("classifier", LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42)),
        ]
    )


def _modality_available(features: pd.DataFrame, modality: str) -> pd.Series:
    return features[f"available_{modality}"] > 0


def _fit_models(
    features: pd.DataFrame,
    labels: pd.Series,
    modality_names: list[str],
) -> dict[str, Pipeline]:
    fitted: dict[str, Pipeline] = {}
    for modality in modality_names:
        mask = _modality_available(features, modality)
        if mask.sum() < 4 or labels[mask].nunique() < 2:
            continue
        model = _pipeline(features.loc[mask], MODALITIES[modality])
        model.fit(features.loc[mask, MODALITIES[modality]], labels.loc[mask])
        fitted[modality] = model
    return fitted


def _fused_probabilities(
    features: pd.DataFrame,
    fitted: dict[str, Pipeline],
    modality_weights: dict[str, float] | None = None,
) -> tuple[list[Any], list[dict[str, float]], list[list[str]]]:
    classes = sorted({str(label) for model in fitted.values() for label in model.classes_})
    predictions: list[Any] = []
    confidence_rows: list[dict[str, float]] = []
    contributed_rows: list[list[str]] = []
    for _, row in features.iterrows():
        scores = {label: 0.0 for label in classes}
        total_weight = 0.0
        contributed: list[str] = []
        for modality, model in fitted.items():
            if row[f"available_{modality}"] <= 0:
                continue
            weight = (modality_weights or {}).get(modality, 1.0)
            if weight <= 0:
                continue
            modality_features = pd.DataFrame(
                [{column: row[column] for column in MODALITIES[modality]}]
            )
            probabilities = model.predict_proba(modality_features)[0]
            for label, probability in zip(model.classes_, probabilities):
                scores[str(label)] += float(probability) * weight
            total_weight += weight
            contributed.append(modality)
        if not total_weight:
            raise HTTPException(422, "At least one usable modality is required for every prediction.")
        normalized = {label: value / total_weight for label, value in scores.items()}
        selected = max(normalized, key=normalized.get)
        predictions.append(selected)
        confidence_rows.append(normalized)
        contributed_rows.append(contributed)
    return predictions, confidence_rows, contributed_rows


def _metrics(y_true: pd.Series, predicted: list[Any]) -> dict[str, Any]:
    labels = sorted({str(value) for value in y_true})
    return {
        "macro_f1": float(f1_score(y_true.astype(str), predicted, average="macro", zero_division=0)),
        "per_class": classification_report(
            y_true.astype(str), predicted, labels=labels, output_dict=True, zero_division=0
        ),
        "confusion_matrix": confusion_matrix(y_true.astype(str), predicted, labels=labels).tolist(),
        "class_labels": labels,
    }


def _train_target(
    features: pd.DataFrame,
    labels: pd.Series,
    seed: int,
    test_size: float,
) -> dict[str, Any]:
    mask = labels.notna()
    x = features.loc[mask].reset_index(drop=True)
    y = labels.loc[mask].astype(str).reset_index(drop=True)
    if len(x) < 8 or y.nunique() < 2:
        raise HTTPException(422, "Each target needs at least 8 labeled rows and two classes.")
    if y.value_counts().min() < 2:
        raise HTTPException(422, "Each target class needs at least two examples for stratified evaluation.")
    try:
        indices = np.arange(len(y))
        train_indices, test_indices = train_test_split(
            indices, test_size=test_size, random_state=seed, stratify=y
        )
    except ValueError as exc:
        raise HTTPException(422, f"Could not create a stratified holdout: {exc}") from exc
    x_train, x_test = x.iloc[train_indices], x.iloc[test_indices]
    y_train, y_test = y.iloc[train_indices], y.iloc[test_indices]
    available = [
        modality for modality in MODALITIES
        if int(_modality_available(x_train, modality).sum()) >= 4
    ]
    if not available:
        raise HTTPException(422, "No modality has enough usable training examples.")
    fitted = _fit_models(x_train, y_train, available)
    if not fitted:
        raise HTTPException(422, "Could not train a model for the available modalities.")
    evaluation: dict[str, Any] = {}
    for modality, model in fitted.items():
        mask_test = _modality_available(x_test, modality)
        if mask_test.sum() == 0:
            evaluation[modality] = {"available_test_rows": 0, "metrics": None}
            continue
        predictions = model.predict(x_test.loc[mask_test, MODALITIES[modality]]).astype(str).tolist()
        evaluation[modality] = {
            "available_test_rows": int(mask_test.sum()),
            "metrics": _metrics(y_test.loc[mask_test], predictions),
        }
    valid_masks = pd.concat([_modality_available(x_test, modality) for modality in fitted], axis=1).any(axis=1)
    fused_features = x_test.loc[valid_masks].reset_index(drop=True)
    fused_labels = y_test.loc[valid_masks].reset_index(drop=True)
    fused_predictions, _, _ = _fused_probabilities(fused_features, fitted)
    evaluation["adaptive_late_fusion"] = {
        "available_test_rows": int(valid_masks.sum()),
        "metrics": _metrics(fused_labels, fused_predictions),
    }
    return {
        "models": fitted,
        "evaluation": evaluation,
        "train_rows": len(train_indices),
        "test_rows": len(test_indices),
        "class_labels": sorted(y.unique().tolist()),
    }


class TrainRequest(BaseModel):
    seed: int = Field(default=42, ge=0, le=2_147_483_647)
    test_size: float = Field(default=0.25, gt=0.1, lt=0.5)


class PredictRequest(BaseModel):
    consent: bool
    purpose: str = Field(min_length=10, max_length=300)
    pseudonymous_user: str | None = Field(default=None, min_length=8, max_length=64)
    stress: bool = True
    emotion: bool = True
    heart_rate: float | None = None
    hrv: float | None = None
    eda: float | None = None
    respiration_rate: float | None = None
    skin_temperature: float | None = None
    interaction_count: float | None = None
    activity_change: float | None = None
    sleep_hours: float | None = None
    movement_level: float | None = None
    text: str | None = Field(default=None, max_length=5000)


class CalibrationRequest(BaseModel):
    consent: bool
    opt_in: bool
    pseudonymous_user: str = Field(min_length=8, max_length=64)
    samples: list[dict[str, Any]] = Field(min_length=3, max_length=100)


@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(Path(__file__).parent / "static" / "index.html")


@app.get("/static/{filename}", include_in_schema=False)
def static_file(filename: str) -> FileResponse:
    if filename not in {"app.js", "styles.css"}:
        raise HTTPException(404, "Static file not found.")
    return FileResponse(Path(__file__).parent / "static" / filename)


@app.get("/health")
def health() -> dict[str, Any]:
    return {"status": "ok", "trained_models": len(models), "model_version": MODEL_VERSION}


@app.get("/api/model-card")
def get_model_card() -> dict[str, Any]:
    return model_card()


@app.post("/api/train")
async def train(
    file: UploadFile = File(...),
    settings: str = Form("{}"),
    confirm_consent: bool = Form(False),
) -> dict[str, Any]:
    if not confirm_consent:
        raise HTTPException(403, "Confirm that this is public or consented research data before training.")
    if Path(file.filename or "").suffix.casefold() != ".csv":
        raise HTTPException(415, "Upload a CSV research dataset.")
    content = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "CSV exceeds the 10 MiB limit.")
    try:
        frame = pd.read_csv(io.BytesIO(content))
        parameters = TrainRequest.model_validate_json(settings)
    except (UnicodeDecodeError, pd.errors.ParserError, ValueError) as exc:
        raise HTTPException(400, f"Could not read the training request: {exc}") from exc
    if frame.empty or len(frame) > MAX_ROWS:
        raise HTTPException(400, f"Dataset must contain between 1 and {MAX_ROWS:,} rows.")
    frame.columns = [str(column).strip() for column in frame.columns]
    if frame.columns.duplicated().any():
        raise HTTPException(400, "CSV contains duplicate column names.")
    unknown = set(frame.columns) - set(MODALITIES["physiological"] + MODALITIES["behavioral"] + ["text"] + list(LABEL_COLUMNS.values()))
    if unknown:
        raise HTTPException(400, f"Unsupported CSV columns: {', '.join(sorted(unknown))}")
    feature_columns = [column for column in frame.columns if column in FEATURE_COLUMNS]
    records = frame[feature_columns].where(pd.notna(frame[feature_columns]), None).to_dict(orient="records")
    feature_frame = _feature_frame(records)
    labels_to_train = [key for key, column in LABEL_COLUMNS.items() if column in frame.columns]
    if not labels_to_train:
        raise HTTPException(400, "Include stress_label and/or emotion_label in the dataset.")
    trained: dict[str, Any] = {}
    for target in labels_to_train:
        trained[target] = _train_target(
            feature_frame,
            frame[LABEL_COLUMNS[target]],
            parameters.seed,
            parameters.test_size,
        )
    model_id = uuid.uuid4().hex
    models[model_id] = {
        "targets": {target: value["models"] for target, value in trained.items()},
        "created_at": datetime.now(timezone.utc).isoformat(),
        "labels": {target: value["class_labels"] for target, value in trained.items()},
        "evaluation": {target: value["evaluation"] for target, value in trained.items()},
    }
    return {
        "model_id": model_id,
        "model_version": MODEL_VERSION,
        "trained_at": models[model_id]["created_at"],
        "seed": parameters.seed,
        "test_size": parameters.test_size,
        "row_count": len(frame),
        "targets": {
            target: {
                "classes": trained[target]["class_labels"],
                "train_rows": trained[target]["train_rows"],
                "test_rows": trained[target]["test_rows"],
                "modalities": list(trained[target]["models"]),
                "evaluation": trained[target]["evaluation"],
            }
            for target in trained
        },
        "raw_data_retained": False,
        "model_card": model_card(),
    }


def model_card() -> dict[str, Any]:
    return {
        "intended_use": "Consent-based research and educational demonstrations only.",
        "not_for": ["medical diagnosis", "employment decisions", "covert monitoring", "automated intervention"],
        "labels": "Learned only from user-supplied public or explicitly consented labeled examples.",
        "training_data": "Uploaded dataset; raw records are not persisted by the API.",
        "limitations": [
            "Emotion and stress are context-dependent and cannot be reliably determined from these features alone.",
            "Lexical features are a small English vocabulary, not a validated language model.",
            "Self-reported or supplied labels can be biased and inconsistent.",
            "Confidence is model probability, not calibrated clinical certainty.",
            "Small demo datasets may produce unstable holdout metrics.",
        ],
    }


@app.get("/api/models/{model_id}")
def get_model(model_id: str) -> dict[str, Any]:
    model = models.get(model_id)
    if model is None:
        raise HTTPException(404, "Model not found.")
    return {
        "model_id": model_id,
        "model_version": MODEL_VERSION,
        "trained_at": model["created_at"],
        "targets": model["evaluation"],
        "model_card": model_card(),
    }


def _calibration_weights(user_id: str, modality: str) -> tuple[float, bool]:
    calibration = calibrations.get(user_id)
    if not calibration:
        return 1.0, False
    # Calibration measures opted-in signal quality only; it never stores raw inputs.
    return calibration["quality"].get(modality, 1.0), True


@app.post("/api/predict/{model_id}")
def predict(model_id: str, request: PredictRequest) -> dict[str, Any]:
    if not request.consent:
        raise HTTPException(403, "Explicit consent is required for this research inference.")
    if not request.stress and not request.emotion:
        raise HTTPException(422, "Enable at least one requested estimate.")
    model = models.get(model_id)
    if model is None:
        raise HTTPException(404, "Model not found.")
    record = request.model_dump(exclude={"consent", "purpose", "pseudonymous_user", "stress", "emotion"})
    features = _feature_frame([record])
    results: dict[str, Any] = {}
    requested = [target for target, enabled in (("stress", request.stress), ("emotion", request.emotion)) if enabled]
    for target in requested:
        if target not in model["targets"]:
            raise HTTPException(422, f"No trained {target} model is available.")
        fitted = model["targets"][target]
        weights: dict[str, float] = {}
        for modality in fitted:
            weight, _ = _calibration_weights(request.pseudonymous_user or "", modality)
            weights[modality] = weight
        labels, probability_rows, contributions = _fused_probabilities(features, fitted, weights)
        probabilities = probability_rows[0]
        results[target] = {
            "estimate": labels[0],
            "confidence": round(max(probabilities.values()), 4),
            "class_probabilities": {key: round(value, 4) for key, value in probabilities.items()},
            "modalities_used": contributions[0],
            "fusion": "adaptive late fusion; unavailable/zero-quality modalities are omitted",
            "calibrated": bool(request.pseudonymous_user in calibrations) if request.pseudonymous_user else False,
        }
    return {
        "result_id": uuid.uuid4().hex,
        "model_id": model_id,
        "model_version": MODEL_VERSION,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "purpose": request.purpose,
        "estimates": results,
        "privacy": "Request inputs, raw text, and predictions are not persisted.",
        "disclaimer": "Non-diagnostic research estimate only; do not use for employment decisions, covert surveillance, or automated interventions.",
    }


@app.post("/api/calibration")
def calibrate(request: CalibrationRequest) -> dict[str, Any]:
    if not request.consent or not request.opt_in:
        raise HTTPException(403, "Explicit consent and calibration opt-in are required.")
    features = _feature_frame(request.samples)
    quality: dict[str, float] = {}
    for modality, columns in MODALITIES.items():
        availability = _modality_available(features, modality).mean()
        quality[modality] = round(float(availability), 4)
    calibrations[request.pseudonymous_user] = {
        "quality": quality,
        "sample_count": len(request.samples),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    return {
        "pseudonymous_user": request.pseudonymous_user,
        "calibrated": True,
        "sample_count": len(request.samples),
        "modality_quality_weights": quality,
        "stored_data": "Only modality completeness rates are retained in process memory; raw samples are discarded.",
    }


@app.delete("/api/calibration/{pseudonymous_user}")
def reset_calibration(pseudonymous_user: str) -> dict[str, str]:
    if calibrations.pop(pseudonymous_user, None) is None:
        raise HTTPException(404, "Calibration not found.")
    return {"pseudonymous_user": pseudonymous_user, "status": "deleted"}
