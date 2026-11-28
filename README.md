# Cloud Cost Simulator

A simple Flask web app that estimates a monthly cloud bill, simulates 6 months of 10% usage growth, draws charts, and exports the results to Excel.

## Example prices

| Item | Price |
|---|---|
| CPU | $0.05 per CPU hour |
| Storage | $0.02 per GB per month |
| Bandwidth | $0.09 per GB (first 10 GB free) |

## Project structure

| File / folder | Purpose |
|---|---|
| `app.py` | Flask web app (routes and pages) |
| `cost_model.py` | All billing calculations |
| `charts.py` | Matplotlib charts |
| `excel_export.py` | Excel file creation |
| `templates/index.html` | Input form |
| `templates/result.html` | Results page |
| `run_demo.py` | Runs 3 example scenarios (small, medium, large) |
| `test_app.py` | Automatic tests |
| `static/` | Chart images for the web app |
| `output/` | Excel files, demo charts and `results_summary.txt` |
| `logs/` | `app.log` (app activity) and `local_run_log.txt` (demo + test run) |
| `render.yaml` | Deployment settings for Render |

## Run it on your computer (Windows PowerShell)

```
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5000

## Demo and tests

```
python run_demo.py
python -m unittest -v test_app
```

## Deploy on Render

Push this repository to GitHub, then in Render choose **New → Blueprint** and select the repository.
Render reads `render.yaml` and starts the app with `gunicorn app:app`.
