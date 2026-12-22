from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SQL = ROOT / "sql"
DATA = ROOT / "data/processed"
DATABASE = DATA / "superstore.db"


def reports(db, filename):
    statement = ""
    for line in (SQL / filename).read_text(encoding="utf-8").splitlines(True):
        statement += line
        if sqlite3.complete_statement(statement):
            result = db.execute(statement).fetchall()
            if not result:
                raise ValueError(f"Empty result in {filename}")
            yield result
            statement = ""
    if statement.strip():
        raise ValueError(f"Unfinished SQL in {filename}")


def validate(db):
    if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
        raise ValueError("SQLite integrity check failed")
    if db.execute("PRAGMA foreign_key_check").fetchall():
        raise ValueError("Orphan fact rows")

    source_count = db.execute("SELECT COUNT(*) FROM superstore_cleaned").fetchone()[0]
    fact_count = db.execute("SELECT COUNT(*) FROM fact_orders").fetchone()[0]
    matching = db.execute("""
        SELECT COUNT(*) FROM fact_orders f
        JOIN superstore_cleaned o ON o.row_id = f.order_line_key
        JOIN dim_product p ON f.product_key = p.product_key
        JOIN dim_location l ON f.location_key = l.location_key
        WHERE (p.product_id, p.product_name, p.category, p.sub_category)
            = (o.product_id, o.product_name, o.category, o.sub_category)
          AND l.postal_code = o.postal_code AND f.customer_key = o.customer_id
          AND f.order_id = o.order_id AND f.returned = o.returned
          AND f.sales = o.sales AND f.profit = o.profit AND f.quantity = o.quantity
    """).fetchone()[0]
    if not source_count == fact_count == matching:
        raise ValueError(f"Check source, fact and matched line counts: {source_count}, {fact_count}, {matching}")

    direct = list(reports(db, "analysis_queries.sql"))
    star = list(reports(db, "02_star_schema_reporting_queries.sql"))
    if (len(direct), len(star)) != (10, 7):
        raise ValueError("Expected 10 detail and 7 star schema queries")
    if direct[0][0][:-1] != star[0][0][:-1]:
        raise ValueError("KPI totals disagree")
    for label, left, right in [
        ("month", direct[1], star[1]),
        ("subcategory", direct[3], star[2]),
        ("region", direct[4], star[3]),
    ]:
        if sorted(left) != sorted(right):
            raise ValueError(f"Details disagree by {label}")

    kpi = pd.read_csv(DATA / "summary_kpis.csv").iloc[0]
    expected = (round(kpi.total_sales, 2), round(kpi.total_profit, 2), round(kpi.profit_margin, 4),
                kpi.total_quantity, kpi.order_count, kpi.customer_count,
                round(kpi.avg_shipping_days, 2), round(kpi.order_return_rate, 4))
    if star[0][0] != expected or direct[0][0][-1] != round(kpi.returned_lines / source_count, 4):
        raise ValueError("Check database results against summary_kpis.csv")
    print(f"{matching:,} lines reconciled | {len(direct) + len(star)} queries passed")
    print(f"Sales ${kpi.total_sales:,.2f} | Profit ${kpi.total_profit:,.2f} | Margin {kpi.profit_margin:.2%}")


def main():
    orders = pd.read_csv(DATA / "superstore_cleaned.csv", dtype={"postal_code": str})
    with TemporaryDirectory(dir=DATA) as tmp:
        output = Path(tmp) / DATABASE.name
        with closing(sqlite3.connect(output)) as db:
            orders.to_sql("superstore_cleaned", db, index=False)
            db.execute("CREATE UNIQUE INDEX source_row_id ON superstore_cleaned (row_id)")
            db.executescript((SQL / "01_create_star_schema.sql").read_text(encoding="utf-8"))
            validate(db)
        output.replace(DATABASE)


if __name__ == "__main__":
    main()
