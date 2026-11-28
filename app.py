# app.py
# The Flask web app: shows the input form, runs the cost calculation,
# and displays the results page with charts and an Excel download.

import logging
import math
import os
import time

from flask import Flask, render_template, request, send_file

import charts
import cost_model
import excel_export

app = Flask(__name__)

EXCEL_FILENAME = "cloud_costs.xlsx"

# Create the folders for charts and Excel files when the app starts
# (they may not exist on a fresh server)
os.makedirs(charts.STATIC_FOLDER, exist_ok=True)
os.makedirs(excel_export.OUTPUT_FOLDER, exist_ok=True)

# --- Logging ---
# Every message goes to 2 places:
#   1. the file logs/app.log (so we keep a history)
#   2. the console (so it shows up in the terminal and in Render's Logs tab)
LOG_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
os.makedirs(LOG_FOLDER, exist_ok=True)
LOG_FILE = os.path.join(LOG_FOLDER, "app.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",  # date time | level | message
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("cloud_cost_simulator")

# The three form fields: (field name, friendly label)
FIELDS = [
    ("cpu_hours", "CPU hours"),
    ("storage_gb", "Storage (GB)"),
    ("bandwidth_gb", "Bandwidth (GB)"),
]


def read_inputs(form):
    """Check the form values.

    Returns (numbers, errors): numbers is a dict of floats,
    errors is a list of friendly messages (empty if all is fine).
    """
    numbers = {}
    errors = []

    for name, label in FIELDS:
        text = form.get(name, "").strip()

        if text == "":
            errors.append(f"Please enter a value for {label}.")
            continue

        try:
            value = float(text)
        except ValueError:
            errors.append(f"{label} must be a number (you typed \"{text}\").")
            continue

        # float() also accepts "nan" and "inf", which make no sense here
        if math.isnan(value) or math.isinf(value):
            errors.append(f"{label} must be a normal number.")
        elif value < 0:
            errors.append(f"{label} cannot be negative.")
        else:
            numbers[name] = value

    return numbers, errors


@app.route("/")
def index():
    """Show the empty form."""
    return render_template("index.html", fields=FIELDS, values={}, errors=[])


@app.route("/calculate", methods=["POST"])
def calculate():
    """Check the inputs, run the numbers, and show the results."""
    numbers, errors = read_inputs(request.form)

    # If something is wrong, show the form again with the messages
    # and keep what the user typed so they can fix it
    if errors:
        logger.warning("Invalid input %s -> %s", dict(request.form), " ".join(errors))
        return render_template("index.html", fields=FIELDS,
                               values=request.form, errors=errors), 400

    cpu = numbers["cpu_hours"]
    storage = numbers["storage_gb"]
    bandwidth = numbers["bandwidth_gb"]

    try:
        # 1. Cost for one month, and the 6-month simulation
        cost = cost_model.calculate_cost(cpu, storage, bandwidth)
        months = cost_model.simulate_months(cpu, storage, bandwidth)

        # 2. Charts (saved in static/) and the Excel file (saved in output/)
        pie_chart = charts.create_pie_chart(cost)
        line_chart = charts.create_line_chart(months)
        excel_export.create_excel(months, EXCEL_FILENAME)
    except Exception:
        # Log the full error details, but show the user a short, friendly message
        logger.exception("Calculation failed for inputs %s", numbers)
        return render_template(
            "index.html", fields=FIELDS, values=request.form,
            errors=["Sorry, something went wrong. Please try again."],
        ), 500

    six_month_total = round(sum(m["total_cost"] for m in months), 2)
    logger.info(
        "Calculation: cpu_hours=%g storage_gb=%g bandwidth_gb=%g -> "
        "total_cost=$%.2f (6-month total $%.2f)",
        cpu, storage, bandwidth, cost["total_cost"], six_month_total,
    )

    # 3. Show the results page.
    # The version number makes the browser load the new chart images
    # instead of showing old ones from its cache.
    return render_template(
        "result.html",
        inputs=numbers,
        cost=cost,
        months=months,
        six_month_total=six_month_total,
        pie_chart=pie_chart,
        line_chart=line_chart,
        version=int(time.time()),
    )


@app.route("/download")
def download():
    """Send the Excel file to the browser."""
    path = os.path.join(excel_export.OUTPUT_FOLDER, EXCEL_FILENAME)

    if not os.path.exists(path):
        logger.warning("Download requested but no Excel file exists yet")
        return render_template(
            "index.html", fields=FIELDS, values={},
            errors=["No Excel file yet. Please run a calculation first."],
        ), 404

    logger.info("Excel file downloaded")
    return send_file(path, as_attachment=True, download_name=EXCEL_FILENAME)


if __name__ == "__main__":
    # Hosting services like Render tell the app which port to use in PORT.
    # On your own computer PORT is not set, so we use 5000.
    port = int(os.environ.get("PORT", 5000))

    # debug=True reloads the app when you save a file (for learning only).
    # On Render the app is started by gunicorn instead, so this block doesn't run there.
    app.run(host="0.0.0.0", port=port, debug=True)
