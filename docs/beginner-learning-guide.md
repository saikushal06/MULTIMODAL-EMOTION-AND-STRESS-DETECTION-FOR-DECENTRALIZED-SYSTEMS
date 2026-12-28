# Beginner Learning Guide: Multimodal Wellbeing Project

## 1. Project purpose
This project is a research demo that predicts stress and emotion using multiple signal groups:

- Physiological signals: heart rate, HRV, EDA, respiration, skin temperature
- Behavioral signals: interaction count, activity change, sleep hours, movement level
- Linguistic signals: short text patterns such as positive, negative, and worry words

The app is built to demonstrate adaptive late fusion, which means it combines the available signals and skips missing inputs instead of guessing.

Important: this is not a medical product and not a clinical diagnosis tool. It is a research-only and educational prototype.

---

## 2. What the project does
The application lets a user:

1. Upload a CSV file with labeled examples
2. Train a stress and/or emotion model
3. Evaluate the model using train/test holdout validation
4. Send a new sample for prediction
5. Optionally store only modality completeness information in memory for calibration

The dashboard is built with HTML, CSS, and JavaScript, while the core logic runs on Python with FastAPI and scikit-learn.

---

## 3. Project structure
Inside the project folder, the important files are:

- `README.md` — project overview and instructions
- `requirements.txt` — dependencies needed to run the project
- `backend/app.py` — FastAPI backend and training/prediction logic
- `backend/static/index.html` — dashboard UI structure
- `backend/static/app.js` — browser logic for interactions
- `tests/test_wellbeing.py` — automated tests for the project
- `pytest.ini` — pytest configuration

---

## 4. Required setup
Open a terminal in the project folder and run:

```powershell
cd "C:\Users\saiku\OneDrive\Desktop\Major Project Actual\project-04-multimodal-wellbeing"
C:/Users/saiku/AppData/Local/Microsoft/WindowsApps/python3.11.exe -m pip install -r requirements.txt
```

Then start the app:

```powershell
C:/Users/saiku/AppData/Local/Microsoft/WindowsApps/python3.11.exe -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

Open this in the browser:

```text
http://127.0.0.1:8000
```

---

## 5. Step-by-step beginner operation guide

### Step 1: Open the project page
When the page loads, you will see the main dashboard. It has tabs for:

- Model & evaluation
- Consent-based estimate
- Opt-in calibration
- Model card

This page is your main working area.

### Step 2: Train a demo model
On the “Model & evaluation” section:

1. Click the file chooser
2. Select a CSV dataset
3. Check the consent checkbox
4. Click “Train & evaluate”

The app validates the CSV and then trains models for the available targets such as stress and emotion.

### Step 3: Understand the CSV data format
The CSV should contain at least one target field and one or more feature columns.

Required target columns are:

- `stress_label`
- `emotion_label`

Example columns may include:

- `heart_rate`
- `hrv`
- `interaction_count`
- `activity_change`
- `text`
- `stress_label`
- `emotion_label`

The app expects labels like low/high or calm/anxious depending on your data.

### Step 4: Observe the training result
After training, the app shows:

- model ID
- number of rows used
- training/test split details
- evaluation metrics per modality
- adaptive late fusion result

You can read the metrics such as:

- Macro F1
- Precision
- Recall
- Confusion matrix

This gives you a basic understanding of how each modality performs.

### Step 5: Make a prediction
Go to the “Consent-based estimate” tab.

You will see fields for:

- purpose
- optional pseudonymous code
- stress estimate checkbox
- emotion estimate checkbox
- physiological inputs
- behavioral inputs
- text input

Then do the following:

1. Check the consent box
2. Write a purpose statement
3. Fill in values such as heart rate and HRV
4. Optionally type a short text sample
5. Click “Analyze this sample”

The app returns an estimate and a confidence value.

### Step 6: Understand the prediction logic
When you supply a sample:

- the app converts the input into a feature row
- it checks which modalities are available
- it runs each trained modality model
- it averages the probabilities from available modalities
- it chooses the predicted class with the highest probability

This is the core concept of adaptive late fusion.

### Step 7: Calibration (optional)
The calibration feature is under the “Opt-in calibration” tab.

This feature is not deep personalization. It stores only completeness information for modality groups, such as:

- physiological
- behavioral
- linguistic

It helps measure which signal types are available in the sample set. The app does not store raw samples.

### Step 8: Review the model card
The “Model card” tab explains:

- intended use
- non-diagnostic limits
- data handling
- model limitations

It shows that this is a research demo, not a medical tool.

---

## 6. What happens behind the scenes
The main logic file is [backend/app.py](backend/app.py).

The backend does these tasks:

- validates the uploaded dataset
- converts features and text into model-ready data
- creates a train/test split
- trains modality-specific models
- evaluates model quality
- saves trained models in memory
- performs prediction using current model data

The training uses scikit-learn pipelines and logistic regression classifiers.

---

## 7. Important project rules
These rules are part of the project’s safety and research design:

- Consent is required before training and prediction
- Raw uploaded data is not stored
- Models remain in process memory only
- No diagnosis or action is made automatically
- Use only public or explicitly consented data

---

## 8. Running the tests
You can test the project from the terminal with:

```powershell
C:/Users/saiku/AppData/Local/Microsoft/WindowsApps/python3.11.exe -m pytest -q
```

The project currently passes 5 tests in the automated suite.

---

## 9. Beginner learning outcomes
After working through this project, you should understand:

- how a small full-stack ML demo is structured
- how a web UI communicates with a Python backend
- how a dataset is validated and trained
- how modality fusion works
- how model evaluation is shown to users
- how ethical consent and data handling are built into the app

---

## 10. Best next practices for learning
If you are a beginner, try these exercises:

1. Upload a small CSV with just heart rate and stress label
2. Try a prediction with only physiological data
3. Add text input and compare results
4. Check how missing modality values affect the output
5. Read the model card and understand the project’s research limitations

---

## 11. Summary
This project is a beginner-friendly introduction to:

- machine learning with structured data
- multimodal signal fusion
- FastAPI application design
- browser-based interaction flow
- research ethics in AI systems

It is small enough to learn from, but complete enough to show a realistic end-to-end system.

---

## 12. Quick command list
```powershell
cd "C:\Users\saiku\OneDrive\Desktop\Major Project Actual\project-04-multimodal-wellbeing"
C:/Users/saiku/AppData/Local/Microsoft/WindowsApps/python3.11.exe -m pip install -r requirements.txt
C:/Users/saiku/AppData/Local/Microsoft/WindowsApps/python3.11.exe -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
C:/Users/saiku/AppData/Local/Microsoft/WindowsApps/python3.11.exe -m pytest -q
```

---

## 13. Final advice
Start with the web UI, then go into the backend code. This makes the project easier to understand because you will see the same flow in the browser and in the Python code.

That is the fastest way to learn how the project works.
