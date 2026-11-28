# test_app.py
# Simple automatic tests for the billing math, the input checks and the web pages.
#
# Run them with:  python -m unittest -v test_app

import os
import tempfile
import unittest

from openpyxl import load_workbook

import app as web
import cost_model
import excel_export


class TestCostModel(unittest.TestCase):
    """Checks the billing calculations."""

    def test_example_month(self):
        # 720*0.05 = 36, 100*0.02 = 2, (50-10)*0.09 = 3.6
        cost = cost_model.calculate_cost(720, 100, 50)
        self.assertEqual(cost["compute_cost"], 36.0)
        self.assertEqual(cost["storage_cost"], 2.0)
        self.assertEqual(cost["bandwidth_cost"], 3.6)
        self.assertEqual(cost["total_cost"], 41.6)

    def test_free_bandwidth(self):
        # 10 GB or less of bandwidth costs nothing
        self.assertEqual(cost_model.calculate_cost(0, 0, 10)["bandwidth_cost"], 0)
        self.assertEqual(cost_model.calculate_cost(0, 0, 5)["bandwidth_cost"], 0)

    def test_zero_usage(self):
        self.assertEqual(cost_model.calculate_cost(0, 0, 0)["total_cost"], 0)

    def test_simulation_grows_10_percent(self):
        months = cost_model.simulate_months(100, 50, 30)
        self.assertEqual(len(months), 6)
        # Month 1 is the starting usage, month 2 is 10% more
        self.assertEqual(months[0]["total_cost"], 7.8)
        self.assertAlmostEqual(months[1]["cpu_hours"], 110)
        # Costs never go down
        totals = [m["total_cost"] for m in months]
        self.assertEqual(totals, sorted(totals))


class TestExcelExport(unittest.TestCase):
    """Checks the Excel file (saved in a temporary folder, not in output/)."""

    def test_sheets_and_total_row(self):
        with tempfile.TemporaryDirectory() as tmp:
            old_folder = excel_export.OUTPUT_FOLDER
            excel_export.OUTPUT_FOLDER = tmp
            try:
                months = cost_model.simulate_months(720, 100, 50)
                path = excel_export.create_excel(months, "test.xlsx")
                wb = load_workbook(path)
            finally:
                excel_export.OUTPUT_FOLDER = old_folder

            self.assertEqual(wb.sheetnames, ["Monthly Bill", "Prices"])
            sheet = wb["Monthly Bill"]
            last_row = [c.value for c in sheet[sheet.max_row]]
            self.assertEqual(last_row[0], "TOTAL")
            self.assertEqual(last_row[-1], 322.52)
            self.assertTrue(sheet["A1"].font.b)  # header is bold
            wb.close()


class TestInputChecks(unittest.TestCase):
    """Checks the form validation."""

    def test_good_input(self):
        numbers, errors = web.read_inputs(
            {"cpu_hours": "100", "storage_gb": "50.5", "bandwidth_gb": "0"})
        self.assertEqual(errors, [])
        self.assertEqual(numbers["storage_gb"], 50.5)

    def test_bad_inputs(self):
        _, errors = web.read_inputs(
            {"cpu_hours": "abc", "storage_gb": "-5", "bandwidth_gb": ""})
        self.assertEqual(len(errors), 3)
        self.assertIn("must be a number", errors[0])
        self.assertIn("cannot be negative", errors[1])
        self.assertIn("Please enter a value", errors[2])

    def test_nan_and_inf(self):
        _, errors = web.read_inputs(
            {"cpu_hours": "nan", "storage_gb": "inf", "bandwidth_gb": "1"})
        self.assertEqual(len(errors), 2)


class TestWebPages(unittest.TestCase):
    """Checks the Flask pages with Flask's test client (no real server needed)."""

    def setUp(self):
        self.client = web.app.test_client()

    def test_home_page(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Calculate", response.get_data(as_text=True))

    def test_calculate_and_download(self):
        response = self.client.post(
            "/calculate",
            data={"cpu_hours": "100", "storage_gb": "50", "bandwidth_gb": "30"})
        html = response.get_data(as_text=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn("$7.80", html)    # this month
        self.assertIn("$61.73", html)   # 6-month total

        download = self.client.get("/download")
        self.assertEqual(download.status_code, 200)
        self.assertIn("cloud_costs.xlsx", download.headers["Content-Disposition"])
        download.close()

    def test_bad_input_shows_error(self):
        response = self.client.post(
            "/calculate",
            data={"cpu_hours": "-1", "storage_gb": "x", "bandwidth_gb": "30"})
        html = response.get_data(as_text=True)
        self.assertEqual(response.status_code, 400)
        self.assertIn("cannot be negative", html)

    def test_calculation_is_logged(self):
        self.client.post(
            "/calculate",
            data={"cpu_hours": "100", "storage_gb": "50", "bandwidth_gb": "30"})
        with open(web.LOG_FILE, encoding="utf-8") as f:
            log_text = f.read()
        self.assertIn("cpu_hours=100 storage_gb=50 bandwidth_gb=30 -> total_cost=$7.80", log_text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
