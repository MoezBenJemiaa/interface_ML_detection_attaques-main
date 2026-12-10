# NetGuard: Network Intrusion Detection with Machine Learning

This project detects cyber-attacks in network traffic. It has two parts:

| Folder | What it is |
|---|---|
| `IoT-Intrusion-Detection-main/` | **Research part**: Jupyter notebooks that explore and clean the CICIDS2017 dataset, then train the models |
| `interface_ML_detection_attaques-main/.../netguard/` | **Demo app (NetGuard)**: a Streamlit web interface that uses the trained models to classify network flows |

---

## How it works

```
CICIDS2017 CSV files (raw network flows)
        │
        ▼
 Data_cleaning.ipynb ─── removes infinite/invalid values, empty rows,
        │                 constant and redundant columns → "Cleaned Data/"
        ▼
 classification-binaire.ipynb ──► binary_model.json   (BENIGN vs MALICIOUS)
 attack-classification.ipynb  ──► attack_model.json   (which of 14 attacks)
        │
        ▼
 NetGuard app (app.py) loads both models and predicts in two steps
```

### 1. The data
The **CICIDS2017** dataset contains network *flows* (one row per connection) recorded over 5 days,
each described by ~70 numeric features: ports, protocol, flow duration, packet counts and sizes,
inter-arrival times (IAT), TCP flags, window sizes, active/idle times, and so on.
Each row has a `Label`: either `BENIGN` (normal traffic) or the name of an attack.

### 2. The models: a two-step cascade
Both models are **XGBoost** classifiers, saved in XGBoost's JSON format in `netguard/modeles/`.

1. **Binary model** (`binary_model.json`) gets the 69 features of a flow and outputs the
   probability that the flow is an attack. If that probability is above the **detection threshold**
   (0.5 by default, adjustable in the app), the flow is `MALICIOUS`; otherwise it is `BENIGN`.
2. **Attack model** (`attack_model.json`) runs **only on flows flagged as malicious** and picks
   one of 14 attack types:
   `Bot`, `DDoS`, `DoS GoldenEye`, `DoS Hulk`, `DoS Slowhttptest`, `DoS slowloris`, `FTP-Patator`,
   `Heartbleed`, `Infiltration`, `PortScan`, `SSH-Patator`, `Web Attack – Brute Force`,
   `Web Attack – Sql Injection`, `Web Attack – XSS`.

The final result is either `BENIGN` or the attack type. The confidence shown is:
- for normal traffic: `1 − P(attack)`
- for an attack: `P(attack) × P(that attack type)`

Reported test-set scores (from the notebooks):
- Binary model: accuracy 99.93 %, precision 0.9966, recall 0.9996, macro F1 0.9988
- Attack model: accuracy 99.93 %, macro precision 0.9728, macro recall 0.9405, macro F1 0.9534

If `attack_model.json` is missing, the app still detects attacks but cannot name them.
Without `binary_model.json` it cannot predict at all.

### 3. The app (NetGuard)
The interface is in French. It has two modes, plus the threshold slider at the top:

- **🧪 Tester un flux (test one flow)**: pick a flow from the sample file (or upload your own CSV),
  see its 69 feature values, and **edit any value by double-clicking it**. The prediction updates
  instantly: a verdict card with a confidence gauge, a bar chart of the most likely classes,
  and the true label when the file has one.
- **📂 Analyser un fichier (analyze a file)**: upload a CSV (or use the sample) and the app classifies
  every row (up to 50,000). It shows totals (flows / normal / attacks), a donut chart of the results,
  a filterable table (true label vs prediction), a detail view when you click a row,
  and a button to **download the predictions as CSV**.

Input CSVs must use the same column names as the cleaned dataset. Missing columns are filled with 0
(the app warns you), extra columns are ignored, and a `Label` column is used only for comparison.

### Files of the app

| File | Role |
|---|---|
| `app.py` | the whole app: model loading, the two-step prediction, and the interface |
| `theme.py` | the pastel style (fonts, colors, result card with circular gauge) |
| `.streamlit/config.toml` | Streamlit theme colors (hidden folder, keep it) |
| `exemple_flux.csv` | 372 real flows from the test set (up to 30 per class), with their `Label` |
| `modeles/` | the two trained XGBoost models |
| `requirements.txt` | Python libraries needed |

---

## How to run it (Windows)

Requires **Python 3.12** (tested with it; install from python.org and tick "Add python.exe to PATH").

Open PowerShell in the `netguard` folder (the one containing `app.py`):

```powershell
cd "C:\Users\Moez\Downloads\New folder\interface_ML_detection_attaques-main\interface_ML_detection_attaques-main\netguard"
```

**First time only**: create the virtual environment and install the libraries. The environment is
already created and installed on this machine, so you can skip this step here.

```powershell
py -3.12 -m venv .venv
```

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**Every time**: start the app:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Your browser opens at **http://localhost:8501**. Press **Ctrl + C** in the terminal to stop it.

> If Streamlit asks for an e-mail on first launch, just press Enter.
> If port 8501 is already in use, the app is already running somewhere: open the link or stop the other terminal.

### Updating the models
Re-run the training notebooks in `IoT-Intrusion-Detection-main/.../Notebooks/`, which save
`binary_model.json` and `attack_model.json`. Copy them into `netguard/modeles/` with the same
names and restart the app.

To run the notebooks, install that folder's `requirements.txt` (adds Jupyter, Matplotlib, Seaborn)
and start `jupyter notebook`.
