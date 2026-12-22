# Superstore sales and profitability

**Furniture accounts for 32.44% of sales but only 6.75% of profit.** I used the Sample Superstore workbook to trace that gap from category totals to the order lines behind it. The analysis covers 10,194 lines across 5,111 orders placed in 2023–2026.

[Regional dashboards](dashboard/README.md) · [Data model](data_model.md) · [Reporting SQL](sql/02_star_schema_reporting_queries.sql) · [Source workbook](data/raw/sample_superstore.xls)

![Superstore overview with quarterly sales, category margins, profit by discount and order returns by shipping method](dashboard/overview.png)

## Where the margin goes

Furniture earned a **2.61% margin**, compared with 17.22% for Office Supplies and 17.45% for Technology. Tables accounted for the largest subcategory loss. [Splitting those lines by discount](data_model.md#recreate-the-tables-comparison) shows where to investigate.

| Table sales by line discount | Lines | Sales | Profit |
|---|---:|---:|---:|
| Up to 20%, including full price | 148 | &#36;117,342.81 | &#36;13,036.53 |
| Above 20% | 178 | &#36;90,677.37 | −&#36;30,789.73 |
| All tables | 326 | &#36;208,020.18 | −&#36;17,753.21 |

Across all categories, the 1,415 lines discounted above 20% lost &#36;136,020.69. Product mix and geography can affect both pricing and profit. A useful next step is to compare the same items within a region before changing discount policy.

Returns deserve a separate look. The [West](dashboard/west.png) had the highest profit (&#36;110,798.82) and the highest order return rate (189 of 1,635 orders, or 11.56%). The workbook flags returned orders without specifying refunds or individual returned items. Profit here uses the amounts recorded in the workbook.

## Reproduce the dashboard

From the repository root, use a fresh Python 3.12 environment. The Excel file is included. SQLite comes with Python.

```bash
python -m pip install -r requirements.txt
python scripts/build.py
```

The build reads the three workbook sheets, refreshes the [ten CSVs](data/processed), creates a local SQLite database, runs all 17 reporting queries and renders five PNGs. Running it again replaces generated outputs. The source workbook stays unchanged.

For an interactive desktop view, run `python scripts/dashboard.py --show`. Use the left and right arrows to switch regions and **0** to return to the full sample. The [dashboard guide](dashboard/README.md) includes the static views and metric definitions.

## Checks behind the numbers

- **Totals.** Sales of &#36;2,326,534.35 and profit of &#36;292,296.81 give a 12.56% margin. The build compares the CSV totals with both the staging table and the star schema.
- **Product identity.** 32 product IDs each map to two names. The product dimension preserves all 1,894 combinations of ID, name, category and subcategory. A line-level check verifies the original descriptions after the join.
- **Return rates.** 296 of 5,111 orders were flagged (5.79%). The same flags cover 800 of 10,194 lines (7.85%). The dashboard uses distinct orders.

[Inspect the source sheets](scripts/inspect_workbook.py) · [Run the detail queries](sql/analysis_queries.sql) · [Review validation checks](scripts/build_database.py)

To test a clean rebuild from the workbook alone, run `python -m unittest discover -s tests -v`. The tests use a temporary directory and check the original totals, product mappings, postal codes and rendered files.
