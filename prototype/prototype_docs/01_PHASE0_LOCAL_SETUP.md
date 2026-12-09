# Phase 0 — Automated Local Python & ML Setup

**Goal:** Set up your local Python environment, install all required libraries, train the `RandomForestClassifier` model, and verify everything runs cleanly before touching `app.tinkered.ai`.

---

## Step 1: Run the Automated Setup Script
Open PowerShell in `C:\Users\Admin\Documents\3rdYearProjects\ITELEC4_Final_Project\prototype` and run:

```powershell
cd C:\Users\Admin\Documents\3rdYearProjects\ITELEC4_Final_Project\prototype
.\setup.ps1
```

### What `setup.ps1` Automates for You:
1. Checks that `Python 3.13+` is available.
2. Creates an isolated virtual environment at `prototype\python_ai\.venv`.
3. Installs `scikit-learn`, `pandas`, `numpy`, `joblib`, `paho-mqtt`, `streamlit`, and `plotly` from `requirements.txt`.
4. Runs `train_model.py`, which:
   - Generates a balanced synthetic dataset (`data/siklabsafe_dataset.csv`) with **2,400 samples** across the 4 kitchen states:
     - `0`: **Idle**
     - `1`: **Safe Active Cooking** (`PIR = 1`, moderate temp/humidity rise, mild cooking steam/smoke)
     - `2`: **Unattended Overheat** (`PIR = 0` for extended intervals, positive `temp_slope`, rising `mq2_raw`)
     - `3`: **LPG Leak / Electrical Arc Fault** (sharp `mq2` jump without cooking OR high `curr_var` from `ACS712`)
   - Trains a `RandomForestClassifier` (`n_estimators=120`, `random_state=42`).
   - Saves `models/siklabsafe_rf.joblib` and `models/model_metrics.json`.

---

## Step 2: Verify Output
When `setup.ps1` finishes, you should see:
- `Model saved to models/siklabsafe_rf.joblib`
- Accuracy & classification report printed cleanly (keep a screenshot or copy `models/model_metrics.json` for Member 3's **Proposal Section / Prototype Evaluation**!).

---

## Troubleshooting
- **PowerShell script execution policy error:** Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, then re-run `.\setup.ps1`.
- **Slow pip install:** Wait for wheel downloads to complete; all packages in `requirements.txt` support Python 3.13 prebuilt wheels.
