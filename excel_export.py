# excel_export.py
# Builds an Excel (.xlsx) file with the cost breakdown
# so the user can download and share the results.

import os

import pandas as pd
from openpyxl.styles import Font

import cost_model

# The "output" folder sits next to this file, no matter where the app is started from
OUTPUT_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")


def create_excel(monthly_results, filename):
    """Save the monthly results and the price list to an Excel file.

    monthly_results: the list returned by cost_model.simulate_months()
    filename: name of the file, e.g. "cloud_costs.xlsx"
    Returns the full path of the saved file.
    """
    # Make sure the output folder exists
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)
    path = os.path.join(OUTPUT_FOLDER, filename)

    # --- Sheet 1: Monthly Bill ---
    bill = pd.DataFrame(monthly_results)

    # Pick the columns in a fixed order and give them friendly names
    bill = bill[[
        "month", "cpu_hours", "storage_gb", "bandwidth_gb",
        "compute_cost", "storage_cost", "bandwidth_cost", "total_cost",
    ]]
    bill.columns = [
        "Month", "CPU Hours", "Storage GB", "Bandwidth GB",
        "Compute Cost ($)", "Storage Cost ($)", "Bandwidth Cost ($)", "Total Cost ($)",
    ]

    # Add a TOTAL row that sums every column except "Month"
    totals = bill.drop(columns="Month").sum().round(2).to_dict()
    totals["Month"] = "TOTAL"
    bill = pd.concat([bill, pd.DataFrame([totals])], ignore_index=True)

    # --- Sheet 2: Prices ---
    prices = pd.DataFrame([
        ["CPU", cost_model.CPU_PRICE_PER_HOUR, "per CPU hour"],
        ["Storage", cost_model.STORAGE_PRICE_PER_GB, "per GB per month"],
        ["Bandwidth", cost_model.BANDWIDTH_PRICE_PER_GB, "per GB"],
        ["Free bandwidth", cost_model.FREE_BANDWIDTH_GB, "GB free each month"],
    ], columns=["Item", "Price ($)", "Unit"])

    # Write both sheets to the same file
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        bill.to_excel(writer, sheet_name="Monthly Bill", index=False)
        prices.to_excel(writer, sheet_name="Prices", index=False)

        bold = Font(bold=True)

        for sheet in writer.sheets.values():
            # Make the header row bold
            for cell in sheet[1]:
                cell.font = bold

            # Make columns wide enough to read the headers
            for column in sheet.columns:
                width = max(len(str(cell.value)) for cell in column) + 2
                sheet.column_dimensions[column[0].column_letter].width = width

        # Make the TOTAL row (the last row) bold too
        bill_sheet = writer.sheets["Monthly Bill"]
        for cell in bill_sheet[bill_sheet.max_row]:
            cell.font = bold

    return path


# --- Small test: run "python excel_export.py" to create an example file ---
if __name__ == "__main__":
    results = cost_model.simulate_months(cpu_hours=720, storage_gb=100, bandwidth_gb=50)
    saved = create_excel(results, "example_costs.xlsx")
    print("Saved:", saved)
