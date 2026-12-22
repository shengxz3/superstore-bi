from pathlib import Path
from shutil import copytree
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


class PipelineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name)
        for directory in ("scripts", "sql", "data/raw"):
            copytree(ROOT / directory, cls.root / directory)
        subprocess.run([sys.executable, "scripts/build.py"], cwd=cls.root, check=True)
        cls.db = sqlite3.connect(cls.root / "data/processed/superstore.db")
        cls.addClassCleanup(cls.db.close)

    def test_workbook_totals(self):
        sheets = pd.read_excel(self.root / "data/raw/sample_superstore.xls", sheet_name=None)
        orders = sheets["Orders"]
        returned = orders["Order ID"].isin(sheets["Returns"]["Order ID"])
        rows, unique_orders, sales, profit, flagged_orders, flagged_lines = self.db.execute("""
            SELECT COUNT(*), COUNT(DISTINCT order_id), SUM(sales), SUM(profit),
                   COUNT(DISTINCT CASE WHEN returned THEN order_id END), SUM(returned)
            FROM fact_orders
        """).fetchone()
        self.assertEqual(rows, len(orders))
        self.assertEqual(unique_orders, orders["Order ID"].nunique())
        self.assertAlmostEqual(sales, orders.Sales.sum(), places=5)
        self.assertAlmostEqual(profit, orders.Profit.sum(), places=5)
        self.assertEqual(flagged_orders, sheets["Returns"]["Order ID"].nunique())
        self.assertEqual(flagged_lines, returned.sum())

    def test_product_mapping_survives_rebuild(self):
        self.db.executescript((self.root / "sql/01_create_star_schema.sql").read_text())
        self.assertEqual(self.db.execute("PRAGMA foreign_key_check").fetchall(), [])
        self.assertEqual(self.db.execute("""
            SELECT COUNT(*), COUNT(DISTINCT product_id) FROM dim_product
        """).fetchone(), (1894, 1862))
        missing = self.db.execute("""
            SELECT row_id, product_id, product_name FROM superstore_cleaned
            EXCEPT
            SELECT f.order_line_key, p.product_id, p.product_name
            FROM fact_orders f JOIN dim_product p USING (product_key)
        """).fetchall()
        self.assertEqual(missing, [])

    def test_postal_codes_and_outputs(self):
        codes = self.db.execute("""
            SELECT postal_code FROM dim_location WHERE country_region = 'United States'
        """).fetchall()
        self.assertTrue(codes)
        self.assertTrue(all(len(code) == 5 and code.isdigit() for code, in codes))
        self.assertEqual(len(list((self.root / "data/processed").glob("*.csv"))), 10)
        for image in ("overview", "central", "east", "south", "west"):
            self.assertTrue((self.root / "dashboard" / f"{image}.png").is_file())
