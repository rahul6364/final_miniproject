# Scholarship Recommender – Simple Guide

AI-powered app that helps students find scholarships matching their profile. You can:
- Train an ML model on prepared data
- Run a Streamlit web app with a built-in demo database
- Or run a Streamlit app backed by a real SQLite DB populated from your Excel files

---

## 1) What’s in this project

- `production/enhanced_app.py`: Streamlit app using an in-code demo scholarship list + ML model
- `production/complete_app.py`: Streamlit app using a local SQLite DB (`scholarships.db`) + ML model
- `production/real_app.py`: Streamlit app that imports scholarships from Excel files into `scholarships_real.db`
- `final_ml_model.py`: Trains the ML model from `clean_ml_data.csv` and saves it as `final_scholarship_model.pkl`
- `clean_ml_data.csv`: Cleaned training data with a `target` column
- `requirements.txt`: Python dependencies
- `scholarships_real.db` / `production/scholarships.db`: SQLite databases used by the apps

---

## 2) Prerequisites

- Python 3.10+ (tested with 3.12)
- pip
- On Windows, use "Command Prompt" or "PowerShell" or Git Bash (your shell is Git Bash)

---

## 3) Setup

1. Open a terminal in the project folder
   - Folder: `scholarship_recommender`
2. Create and activate a virtual environment
   - Windows (PowerShell):
     ```bash
     python -m venv env
     .\\env\\Scripts\\activate
     ```
   - Windows (Git Bash):
     ```bash
     python -m venv env
     source env/Scripts/activate
     ```
3. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```

---

## 4) Train the ML model (optional but recommended)

This trains a Random Forest on `clean_ml_data.csv` and saves `final_scholarship_model.pkl`.

```bash
python final_ml_model.py
```

After training, you should see files like:
- `final_scholarship_model.pkl` (saved model)
- `model_evaluation.png` (plots)

If you don’t have `clean_ml_data.csv`, check `development/check_data.py` to see how it was produced from `ml_ready_data.csv`.

---

## 5) Run the apps

Pick one of these options.

A) Demo app with built‑in scholarships
- Uses file: `production/enhanced_app.py`
- Needs a model file: either `production/scholarship_model_quick.pkl` (already present) or the trained `final_scholarship_model.pkl`
```bash
streamlit run production/enhanced_app.py
```

B) Local DB app (simple admin + SQLite)
- Uses file: `production/complete_app.py`
- Uses `production/scholarships.db` (auto‑created with sample data on first run)
- Loads model from `scholarship_model_quick.pkl` if found; falls back gracefully
```bash
streamlit run production/complete_app.py
```

C) Real data app (import from Excel → SQLite)
- Uses file: `production/real_app.py`
- Put your Excel files in the `data/` folder (e.g., `.xlsx`, `.xls`)
- On first run, click "Import Excel Files" in the UI to populate `scholarships_real.db`
```bash
streamlit run production/real_app.py
```

Then open the URL shown by Streamlit (usually http://localhost:8501).

---

## 6) How the recommendation works (high level)

- You enter your profile: gender, community, religion, location, disability, sports, and income
- The app finds scholarships matching basic rules (income <= max, category/gender eligible, etc.)
- If an ML model is loaded, the app multiplies the rule‑based score by the model’s probability to rank results better

Files to see the logic:
- `production/enhanced_app.py` → in‑memory list + match scoring + ML boost
- `production/complete_app.py` → SQLite filtering + match scoring + ML boost
- `production/real_app.py` → Excel import to SQLite + filtering + scoring + ML boost

---

## 7) Common commands

- Create venv (Windows, Git Bash):
  ```bash
  python -m venv env && source env/Scripts/activate
  ```
- Install deps:
  ```bash
  pip install -r requirements.txt
  ```
- Train model:
  ```bash
  python final_ml_model.py
  ```
- Run demo app:
  ```bash
  streamlit run production/enhanced_app.py
  ```
- Run DB app:
  ```bash
  streamlit run production/complete_app.py
  ```
- Run real data app:
  ```bash
  streamlit run production/real_app.py
  ```

---

## 8) Troubleshooting

- Streamlit says model not found
  - Train the model: `python final_ml_model.py`
  - Or ensure `production/scholarship_model_quick.pkl` exists (it is included)
- Database locked
  - Close other apps using the DB, rerun. `real_app.py` uses WAL mode to reduce locks
- Excel import found 0 files
  - Put your `.xlsx` or `.xls` files inside the `data/` folder, then import again
- Wrong Python version
  - Use Python 3.10–3.12

---

## 9) Credits

- Built by: Rahul K U (4SF23CS163), Nandan V Poojary (4SF23CS126), Rohit L (4SF23CS171), Likhith Gowda (4SF23CS092)
- Guide: Dr. Shreema B Shetty, Dept. of CSE, SCEM
