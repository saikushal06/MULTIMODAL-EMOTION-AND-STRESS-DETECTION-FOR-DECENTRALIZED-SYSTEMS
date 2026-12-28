import io

import pytest
from fastapi.testclient import TestClient

from backend import app as app_module


@pytest.fixture()
def client():
    app_module.models.clear()
    app_module.calibrations.clear()
    return TestClient(app_module.app)


def training_csv(rows=80):
    headers = [
        "heart_rate", "hrv", "interaction_count", "activity_change",
        "text", "stress_label", "emotion_label",
    ]
    lines = [",".join(headers)]
    for index in range(rows):
        stressed = index % 2
        pulse = 105 + index % 5 if stressed else 65 + index % 5
        variability = 20 + index % 4 if stressed else 60 + index % 4
        interactions = 30 + index % 6 if stressed else 8 + index % 4
        text = '"overwhelmed and worried"' if stressed else '"calm and steady"'
        lines.append(
            f"{pulse},{variability},{interactions},{stressed * 4},{text},"
            f"{'high' if stressed else 'low'},{'anxious' if stressed else 'calm'}"
        )
    return ("\n".join(lines)).encode()


def train(client):
    response = client.post(
        "/api/train",
        data={"confirm_consent": "true", "settings": '{"seed": 42, "test_size": 0.25}'},
        files={"file": ("sample.csv", io.BytesIO(training_csv()), "text/csv")},
    )
    assert response.status_code == 200, response.text
    return response.json()


def test_training_evaluation_and_missing_modality_fusion(client):
    result = train(client)
    assert result["raw_data_retained"] is False
    assert set(result["targets"]) == {"stress", "emotion"}
    stress_evaluation = result["targets"]["stress"]["evaluation"]
    assert "adaptive_late_fusion" in stress_evaluation
    assert "physiological" in stress_evaluation
    assert "per_class" in stress_evaluation["adaptive_late_fusion"]["metrics"]

    estimate = client.post(
        f"/api/predict/{result['model_id']}",
        json={
            "consent": True,
            "purpose": "personal educational model experiment",
            "stress": True,
            "emotion": True,
            "heart_rate": 105,
            "hrv": 22,
        },
    )
    assert estimate.status_code == 200
    body = estimate.json()
    assert body["privacy"].endswith("not persisted.")
    assert body["estimates"]["stress"]["modalities_used"] == ["physiological"]
    assert 0 <= body["estimates"]["stress"]["confidence"] <= 1
    assert "non-diagnostic" in body["disclaimer"].lower()

    no_modalities = client.post(
        f"/api/predict/{result['model_id']}",
        json={"consent": True, "purpose": "personal educational model experiment"},
    )
    assert no_modalities.status_code == 422


def test_missing_consent_input_and_unknown_model_are_rejected(client):
    model = train(client)
    payload = {
        "consent": False,
        "purpose": "research demo evaluation",
        "heart_rate": 70,
        "stress": True,
    }
    assert client.post(f"/api/predict/{model['model_id']}", json=payload).status_code == 403
    payload["consent"] = True
    payload.pop("heart_rate")
    assert client.post(f"/api/predict/{model['model_id']}", json=payload).status_code == 422
    assert client.post(
        "/api/predict/missing",
        json={"consent": True, "purpose": "research demo evaluation", "heart_rate": 80},
    ).status_code == 404


def test_calibration_requires_opt_in_and_can_be_deleted(client):
    samples = [
        {"heart_rate": 72, "text": "calm and steady"},
        {"heart_rate": 76},
        {"interaction_count": 4},
    ]
    payload = {"consent": False, "opt_in": True, "pseudonymous_user": "local-code-001", "samples": samples}
    assert client.post("/api/calibration", json=payload).status_code == 403
    payload["consent"] = True
    result = client.post("/api/calibration", json=payload)
    assert result.status_code == 200
    weights = result.json()["modality_quality_weights"]
    assert weights["physiological"] == pytest.approx(2 / 3, abs=0.0001)
    assert weights["behavioral"] == pytest.approx(1 / 3, abs=0.0001)
    assert weights["linguistic"] == pytest.approx(1 / 3, abs=0.0001)
    assert client.delete("/api/calibration/local-code-001").status_code == 200
    assert client.delete("/api/calibration/local-code-001").status_code == 404


def test_rejects_bad_dataset_and_missing_labelled_classes(client):
    assert client.post(
        "/api/train",
        files={"file": ("x.csv", io.BytesIO(b"a,b\n1,2\n"), "text/csv")},
    ).status_code == 403
    assert client.post(
        "/api/train",
        data={"confirm_consent": "true"},
        files={"file": ("x.txt", io.BytesIO(b"x"), "text/plain")},
    ).status_code == 415
    tiny = b"heart_rate,stress_label\n70,low\n80,high\n"
    response = client.post(
        "/api/train",
        data={"confirm_consent": "true"},
        files={"file": ("tiny.csv", io.BytesIO(tiny), "text/csv")},
    )
    assert response.status_code == 422


def test_dashboard_and_model_card_endpoints(client):
    assert "WELLBEING" in client.get("/").text
    assert client.get("/static/app.js").status_code == 200
    assert client.get("/health").json()["status"] == "ok"
