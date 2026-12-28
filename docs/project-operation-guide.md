# Beginner Operation Guide for the Multimodal Wellbeing Project

This guide explains how to run the project step by step in a simple, beginner-friendly way. It is based on the actual browser workflow of the app and focuses on how to operate the project without needing to read all the code.

---

## 1. What this project is

This project is a consent-based research demo that predicts:

- stress
- emotion

It uses three types of signals:

- Physiological: heart rate, HRV, EDA, respiration, skin temperature
- Behavioral: interaction count, activity change, sleep hours, movement level
- Linguistic: short text signals such as calm, worry, or stress-related words

The app is designed to show adaptive late fusion, which means:

- it uses whichever signals are available
- it does not guess when a signal is missing
- it combines model probabilities from available modalities

This is a research demo, not a medical or diagnostic product.

---

## 2. Project structure

Key project items:

- `README.md` — overview and project instructions
- `requirements.txt` — dependencies
- `backend/app.py` — main FastAPI backend and machine learning logic
- `backend/static/index.html` — user interface
- `backend/static/app.js` — frontend interactions
- `tests/test_wellbeing.py` — automated tests
- `demo_training.csv` — sample training dataset

---

## 3. How to start the project

Open PowerShell in the project folder and run:

```powershell
cd "C:\Users\saiku\OneDrive\Desktop\Major Project Actual\project-04-multimodal-wellbeing"
"C:/Users/saiku/AppData/Local/Microsoft/WindowsApps/python3.11.exe" -m pip install -r requirements.txt
"C:/Users/saiku/AppData/Local/Microsoft/WindowsApps/python3.11.exe" -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

Then open in the browser:

```text
http://127.0.0.1:8000/
```

You should see the app titled: `Wellbeing Signals Lab`.

---

## 4. What the home page contains

The dashboard has four tabs:

1. Model & evaluation
2. Consent-based estimate
3. Opt-in calibration
4. Model card

There is also a safety banner showing the app is research-only and non-diagnostic.

---

## 5. Step-by-step beginner flow

### Step 1: Prepare your CSV data

Your dataset must be a CSV file with at least one target column and one or more feature columns.

Required target columns:

- `stress_label`
- `emotion_label`

Typical feature columns include:

- `heart_rate`
- `hrv`
- `interaction_count`
- `activity_change`
- `text`
- `sleep_hours`
- `movement_level`

A simple sample file is already included as `demo_training.csv`.

Example row:

```csv
heart_rate,hrv,interaction_count,activity_change,text,stress_label,emotion_label
105,22,30,4,"overwhelmed and worried","high","anxious"
```

---

### Step 2: Train a model

On the Model & evaluation tab:

1. Click `Choose research CSV`
2. Select your CSV file
3. Check the consent checkbox
4. Click `Train & evaluate →`

The app validates:

- file type
- consent status
- target labels
- minimum number of rows and classes

If the dataset is valid, the app trains a model and shows evaluation results.

---

### Step 3: Understand the evaluation output

After training, the app displays:

- model ID
- row count
- train/test split details
- per-modality evaluation cards
- adaptive late fusion result

The evaluation includes:

- macro F1
- per-class precision
- recall
- F1 score
- confusion matrix

This tells you how well each modality performed and how the combined model did.

Important: these results are only demonstration metrics, not clinical evidence.

---

### Step 4: Make a prediction

Go to the Consent-based estimate tab.

Fill in the form:

1. Check the consent checkbox
2. Write a purpose statement
3. Optionally add a pseudonymous code
4. Select whether to estimate stress and/or emotion
5. Enter values such as heart rate, HRV, or text sample
6. Click `Analyze this sample →`

Example:

- `heart_rate`: 105
- `hrv`: 22
- `text`: "overwhelmed and worried"

The app returns:

- the predicted label
- confidence score
- contributing modalities
- class probabilities

This is a non-diagnostic estimate only.

---

### Step 5: Learn how prediction works

The prediction logic does the following:

1. Builds a feature row from the entered data
2. Checks which modalities are present
3. Runs each modality-specific model
4. Gets class probabilities for each available model
5. Averages the probabilities across active modalities
6. Picks the label with the highest probability

This is called adaptive late fusion.

If a modality is missing, the app simply skips it instead of guessing.

---

### Step 6: Use calibration (optional)

Open the Opt-in calibration tab.

Here you can:

1. enter a pseudonymous code
2. check consent and opt-in
3. add sample JSON values
4. click `Save opt-in completeness profile`

This feature stores only summary completeness information for modality groups such as:

- physiological
- behavioral
- linguistic

It does not store raw sample rows or personal data permanently.

The project keeps this in process memory only.

---

### Step 7: Review the model card

The Model card tab explains:

- intended use
- what the model is not for
- training data handling
- known limitations

This page reminds you that the project is only a research demo and should not be used for diagnosis or decisions like employment screening.

---

## 6. Beginner tips

- Use the included `demo_training.csv` first to understand the workflow.
- Always check the consent box before training or prediction.
- Use public or explicitly consented data only.
- Do not treat the outputs as medical advice.
- If you are testing with missing modalities, the model should still work because it skips unavailable ones.

---

## 7. Common beginner mistakes

### Mistake 1: Missing target columns
The app requires `stress_label` and/or `emotion_label` in the training CSV.

### Mistake 2: No consent
The app blocks training and prediction when consent is not given.

### Mistake 3: Wrong file type
The training endpoint accepts only CSV files.

### Mistake 4: Too-few examples
The project needs enough labeled examples and at least two classes for training.

### Mistake 5: Treating confidence as certainty
The output is a model probability, not a calibrated clinical confidence.

---

## 8. Real project learning outcome

By the end of this exercise, you should understand:

- how a simple AI app is structured
- how CSV data is validated and prepared
- how machine learning models are trained and evaluated
- how multimodal fusion works
- how privacy and consent are handled in a demo app
- how a frontend and backend connect together

---

## 9. Summary

This project is a small but complete AI demo that brings together:

- Python + FastAPI
- scikit-learn model training
- CSV-based evaluation
- browser-based interaction
- consent-aware prediction
- ethical and research-only safeguards

It is a strong beginner project for learning how AI applications are built in real life.

---

## 10. Extra command reference

To run tests:

```powershell
"C:/Users/saiku/AppData/Local/Microsoft/WindowsApps/python3.11.exe" -m pytest -q
```

To run the API manually:

```powershell
"C:/Users/saiku/AppData/Local/Microsoft/WindowsApps/python3.11.exe" -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

To open the app in the browser:

```text
http://127.0.0.1:8000/
```

---

This document is intended as a beginner-friendly learning guide for the actual operation of the project in the browser.
