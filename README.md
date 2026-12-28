# Project 04 — Multimodal Emotion and Stress Detection

This isolated, consent-based research demo explores adaptive late fusion of
physiological, behavioral, and linguistic features. It trains from
user-supplied public or explicitly consented labeled CSV data, reports
per-modality and fused holdout metrics, skips absent modalities at inference,
and does not retain uploaded rows, raw text, or prediction requests.

## Run locally

```powershell
cd project-04-multimodal-wellbeing
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn backend.app:app --reload
```

Open `http://127.0.0.1:8000` for the dashboard or
`http://127.0.0.1:8000/docs` for the API. Run `pytest` to validate the MVP.

## Training CSV

Include at least one target and one or more feature modalities. The target
fields are `stress_label` and `emotion_label`. Supported numeric features:

| Modality | Feature columns |
|---|---|
| Physiological | `heart_rate`, `hrv`, `eda`, `respiration_rate`, `skin_temperature` |
| Behavioral | `interaction_count`, `activity_change`, `sleep_hours`, `movement_level` |
| Linguistic | `text` |

Use rows labeled by the participant or a suitable consented dataset. Training
requires at least eight labeled examples per target, two label classes, and
two or more examples per class. It uses a reproducible stratified train/test
split (default seed 42, 25% holdout). For each modality and the adaptive
late-fusion combination, the API reports macro F1, per-class precision/recall/F1,
and a confusion matrix. These small-demo metrics are descriptive and not
evidence of clinical or real-world validity.

The linguistic adapter uses simple transparent English word counts, not a
validated language model. Missing modalities are skipped; when multiple
modalities are available, their class probabilities are equally averaged.
Confidence is the maximum fused class probability, not a calibrated measure
of certainty.

## Consent and privacy

`POST /api/train` requires `confirm_consent=true`. Inference requires explicit
consent and a stated purpose. Raw uploaded data and text are processed in
memory and not persisted. A text request is reduced to lexical counts before
inference. Optional calibration requires both consent and opt-in and stores
only modality completeness fractions in process memory; `DELETE
/api/calibration/{pseudonymous_user}` removes them. All models and calibration
state are also process-memory-only and are cleared on restart.

The prototype has no authentication or role-based access control. Use only
public/consented demonstration data; do not expose it on an untrusted network.
It is **not for diagnosis, employment decisions, covert surveillance, or
automated interventions**. Stress/emotion labels and sensor associations are
context-sensitive and can encode cultural, language, disability, and
population biases. Confirm modality definitions and model design against the
complete source presentation before interpreting research results.
