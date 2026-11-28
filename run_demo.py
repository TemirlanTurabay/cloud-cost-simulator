# run_demo.py
# Runs 3 example scenarios (small, medium, large) without the web app.
# For each one it saves an Excel file and 2 charts in output/,
# and writes all results into output/results_summary.txt.
#
# Run it with:  python run_demo.py

import os
from datetime import datetime

import charts
import cost_model
import excel_export

OUTPUT_FOLDER = excel_export.OUTPUT_FOLDER
SUMMARY_FILE = os.path.join(OUTPUT_FOLDER, "results_summary.txt")

# (name, CPU hours, storage GB, bandwidth GB)
SCENARIOS = [
    ("small", 50, 20, 10),
    ("medium", 200, 100, 50),
    ("large", 1000, 500, 300),
]


def run_scenario(name, cpu, storage, bandwidth):
    """Calculate one scenario, save its files, and return a text summary."""
    cost = cost_model.calculate_cost(cpu, storage, bandwidth)
    months = cost_model.simulate_months(cpu, storage, bandwidth)
    six_month_total = round(sum(m["total_cost"] for m in months), 2)

    # Save the Excel file and the 2 charts in output/
    excel_file = f"{name}_costs.xlsx"
    pie_file = f"{name}_pie_chart.png"
    line_file = f"{name}_line_chart.png"

    excel_export.create_excel(months, excel_file)
    charts.create_pie_chart(cost, pie_file, folder=OUTPUT_FOLDER)
    charts.create_line_chart(months, line_file, folder=OUTPUT_FOLDER)

    # Build the text for this scenario
    lines = [
        f"=== {name.upper()} scenario ===",
        f"Inputs: CPU hours={cpu}, storage GB={storage}, bandwidth GB={bandwidth}",
        "",
        "This month:",
        f"  Compute:   ${cost['compute_cost']:.2f}",
        f"  Storage:   ${cost['storage_cost']:.2f}",
        f"  Bandwidth: ${cost['bandwidth_cost']:.2f}",
        f"  TOTAL:     ${cost['total_cost']:.2f}",
        "",
        "Next 6 months (usage grows 10% per month):",
        f"  {'Month':<6}{'Compute':>10}{'Storage':>10}{'Bandwidth':>11}{'Total':>10}",
    ]
    for m in months:
        lines.append(
            f"  {m['month']:<6}{m['compute_cost']:>10.2f}{m['storage_cost']:>10.2f}"
            f"{m['bandwidth_cost']:>11.2f}{m['total_cost']:>10.2f}"
        )
    lines += [
        f"  6-month TOTAL: ${six_month_total:.2f}",
        "",
        f"Files: {excel_file}, {pie_file}, {line_file}",
        "",
    ]
    return "\n".join(lines)


def main():
    header = [
        "Cloud Cost Simulator - demo results",
        f"Created: {datetime.now():%Y-%m-%d %H:%M:%S}",
        f"Prices: CPU ${cost_model.CPU_PRICE_PER_HOUR}/hour, "
        f"storage ${cost_model.STORAGE_PRICE_PER_GB}/GB/month, "
        f"bandwidth ${cost_model.BANDWIDTH_PRICE_PER_GB}/GB "
        f"(first {cost_model.FREE_BANDWIDTH_GB} GB free)",
        "",
    ]
    sections = ["\n".join(header)]

    for name, cpu, storage, bandwidth in SCENARIOS:
        print(f"Running {name} scenario...")
        sections.append(run_scenario(name, cpu, storage, bandwidth))

    summary = "\n".join(sections)

    with open(SUMMARY_FILE, "w", encoding="utf-8") as f:
        f.write(summary)

    print()
    print(summary)
    print(f"Summary saved to {SUMMARY_FILE}")


if __name__ == "__main__":
    main()
