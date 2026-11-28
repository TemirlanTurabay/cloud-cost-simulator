# Cloud Cost Simulator

A simple Flask web app that estimates a monthly cloud bill, simulates 6 months of 10% usage growth, draws charts, and exports the results to Excel.

**Live demo:** https://cloud-cost-simulator.onrender.com
(free plan: the first visit after a quiet period can take 30–60 seconds to wake up)

## Example prices

| Item | Price |
|---|---|
| CPU | $0.05 per CPU hour |
| Storage | $0.02 per GB per month |
| Bandwidth | $0.09 per GB (first 10 GB free) |

## Folders and files

| Folder / file | What is inside |
|---|---|
| `app.py` | Flask web app: form, input checks, results page, Excel download, logging |
| `cost_model.py` | All billing calculations (`calculate_cost`, `simulate_months`) |
| `charts.py` | Matplotlib pie chart and line chart |
| `excel_export.py` | Excel file with "Monthly Bill" and "Prices" sheets |
| `run_demo.py` | Runs 3 example scenarios (small, medium, large) |
| `test_app.py` | 12 automatic tests (math, Excel, input checks, web pages, logging) |
| `requirements.txt` | Python packages: flask, pandas, openpyxl, matplotlib, gunicorn |
| `render.yaml` | Render deployment settings (build and start commands) |
| `.gitignore` | Files git should skip (`.venv/`, `__pycache__/`, `static/*.png`) |
| `templates/` | HTML pages: `index.html` (input form) and `result.html` (results) |
| `static/` | Chart images made by the web app (created on every calculation) |
| `output/` | Demo results: `small/medium/large_costs.xlsx`, their pie and line charts, `results_summary.txt`, and Excel files from the web app |
| `logs/` | `app.log` (app activity), `local_run_log.txt` (demo + test run), `render_events_log.txt` (Render deploy events) |
| `screenshots/` | 8 screenshots: project files, local run, GitHub repo, Render settings, Render logs, website form, website result, Excel output |

## How to reproduce

### 1. Install (Windows PowerShell)

```
git clone https://github.com/TemirlanTurabay/cloud-cost-simulator.git
cd cloud-cost-simulator
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

On macOS/Linux use `python3 -m venv .venv` and `source .venv/bin/activate`.

### 2. Run locally

```
python app.py
```

Open http://127.0.0.1:5000, enter CPU hours, storage GB and bandwidth GB, and click **Calculate**.
Example: CPU=100, storage=50, bandwidth=30 gives a total of **$7.80** this month.
Press Ctrl+C to stop. Activity is written to `logs/app.log`.

### 3. Run the demo and the tests

```
python run_demo.py
python -m unittest -v test_app
```

`run_demo.py` saves 3 Excel files, 6 charts and `results_summary.txt` in `output/`.

| Scenario | CPU / Storage / Bandwidth | This month | 6-month total |
|---|---|---|---|
| Small | 50 / 20 / 10 | $2.90 | $23.92 |
| Medium | 200 / 100 / 50 | $15.60 | $121.91 |
| Large | 1000 / 500 / 300 | $86.10 | $665.86 |

### 4. Deploy on Render

1. Push this repository to GitHub.
2. In the Render dashboard choose **New → Blueprint** and select the repository.
3. Render reads `render.yaml`:
   - build command: `pip install -r requirements.txt`
   - start command: `gunicorn app:app` (gunicorn uses the `PORT` Render provides)
4. Click **Apply** and wait for "Your service is live". Logs appear in the **Logs** tab.
