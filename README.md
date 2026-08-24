# Superstore Business Intelligence Dashboard

Portfolio BI project for Data Analyst and BI Analyst internship applications.

## Project Overview

This project analyzes Superstore sales, profit, customers, products, regions, discounts, shipping efficiency, and return patterns. The workflow starts from a raw Excel workbook, cleans and enriches the order-level data with Python and pandas, and exports Tableau-ready CSV tables for dashboard development.

The original raw workbook is preserved unchanged at `data/raw/sample_superstore.xls`.

## Dataset Summary

Raw workbook sheets:

| Sheet | Rows | Columns | Purpose |
|---|---:|---:|---|
| Orders | 10,194 | 21 | Order-line transactions with dates, customers, products, geography, sales, quantity, discounts, and profit. |
| People | 4 | 2 | Region-to-regional-manager lookup table. |
| Returns | 296 | 2 | Returned order lookup table. |

Processed outputs are stored in `data/processed/`:

| File | Rows | Purpose |
|---|---:|---|
| `superstore_cleaned.csv` | 10,194 | Cleaned order-line table for detailed Tableau analysis. |
| `summary_kpis.csv` | 1 | Overall project KPI totals. |
| `summary_by_month.csv` | 48 | Monthly sales, profit, returns, and shipping metrics. |
| `summary_by_category.csv` | 3 | Category-level performance. |
| `summary_by_subcategory.csv` | 17 | Sub-category performance. |
| `summary_by_region.csv` | 4 | Regional and manager performance. |
| `summary_by_state.csv` | 59 | State/province performance. |
| `summary_by_segment.csv` | 3 | Customer segment performance. |
| `summary_by_discount_bucket.csv` | 4 | Discount bucket performance. |
| `summary_returns.csv` | 2 | Returned versus not-returned order-line performance. |

## Data Cleaning Steps

The pipeline in `scripts/build_processed_data.py` performs these steps:

- Reads `Orders`, `People`, and `Returns` from `data/raw/sample_superstore.xls`.
- Standardizes column names to `snake_case`.
- Converts `order_date` and `ship_date` to datetime.
- Converts `postal_code` to text to preserve numeric and Canadian-style postal codes.
- Creates `shipping_days` as `ship_date - order_date`.
- Creates `profit_margin` as `profit / sales`.
- Creates `discount_bucket` with `No Discount`, `Low Discount`, `Medium Discount`, and `High Discount`.
- Joins `Returns` to `Orders` by `order_id` and creates the binary `returned` flag.
- Joins `People` to `Orders` by `region` and adds `regional_manager`.
- Exports one cleaned order-line CSV and nine Tableau-ready summary CSVs.

## Data Quality Notes

- No missing values were found in the raw workbook inspection.
- No full duplicate rows were found in the inspected sheets.
- `Row ID` is unique in Orders.
- `Postal Code` contains mixed numeric and text values, so it is treated as text.
- There are 11 repeated `order_id` plus `product_id` combinations. These may be legitimate repeated product lines, but they should be reviewed before any product-line deduplication.
- There are 1,901 negative-profit order lines. These are important business signals rather than automatic data errors.
- Shipping days are non-negative in the inspected data.
- All returned order IDs match at least one order.

## Key Metrics

From `summary_kpis.csv`:

| Metric | Value |
|---|---:|
| Total sales | $2,326,534.35 |
| Total profit | $292,296.81 |
| Overall profit margin | 12.56% |
| Quantity sold | 38,654 |
| Distinct orders | 5,111 |
| Distinct customers | 804 |
| Returned orders | 296 |
| Returned order rate | 5.79% |
| Returned order lines | 800 |
| Average shipping days | 3.96 |

## Key Business Insights

### Category and Sub-Category Profitability

- Technology is the strongest category by profit: $146,543.38 profit on $839,893.28 sales, with a 17.45% profit margin.
- Office Supplies is also strong: $126,023.44 profit on $731,893.31 sales, with a 17.22% margin.
- Furniture generates high sales, $754,747.76, but only $19,730.00 in profit, with a weak 2.61% margin.
- Top sub-categories by profit are Copiers ($56,093.94), Phones ($45,050.83), Accessories ($41,936.64), Paper ($34,511.51), and Binders ($31,426.10).
- Bottom sub-categories by profit are Tables (-$17,753.21), Bookcases (-$3,632.07), and Supplies (-$1,171.39). Tables are the clearest profitability concern, with a -8.53% margin.

### Region and State Performance

- West is the top region by profit: $110,798.82, with $739,813.61 in sales and a 14.98% margin.
- East is second: $94,883.26 profit and a 13.71% margin.
- Central is the weakest region by profit margin: $39,865.31 profit on $503,170.67 sales, with a 7.92% margin.
- Top states by profit are California ($76,381.39), New York ($74,038.55), Washington ($33,402.65), Michigan ($24,463.19), and Virginia ($18,597.95).
- Worst states by profit are Texas (-$25,729.36), Ohio (-$16,971.38), Pennsylvania (-$15,559.96), Illinois (-$12,607.89), and North Carolina (-$7,490.91).

### Discount Impact

- No Discount orders produce the strongest economics: $326,718.59 profit and a 29.56% margin.
- Low Discount orders remain profitable: $101,598.91 profit and an 11.86% margin.
- Medium Discount orders lose money: -$58,990.50 profit and a -19.67% margin.
- High Discount orders are the most damaging: -$77,030.19 profit and a -118.71% margin.
- The dashboard should make discounting a major focus because profit turns negative once orders move beyond the low discount bucket.

### Returns

- The dataset has 296 returned orders, equal to a 5.79% returned order rate.
- Returned order lines total 800 out of 10,194 order lines.
- Returned lines have $180,504.28 in sales and $23,232.36 in profit.
- Return rate by order line is highest in the West region at 15.06%, compared with East at 4.99%, South at 4.26%, and Central at 3.94%.
- Technology has the highest category return rate by order line at 8.36%, followed by Furniture at 7.77% and Office Supplies at 7.72%.
- Machines have the highest sub-category return rate by order line at 11.11%, followed by Tables at 9.20%.

### Shipping

- Average shipping time across all order lines is 3.96 days.
- Same Day averages 0.04 shipping days, First Class averages 2.18 days, Second Class averages 3.24 days, and Standard Class averages 5.00 days.
- Standard Class represents the largest volume: 6,120 order lines and 3,068 distinct orders.
- Shipping days by ship mode are available from `superstore_cleaned.csv`; the current summary exports do not include a separate `summary_by_ship_mode.csv`.

## Dashboard Recommendations

Build a Tableau workbook with four dashboard pages:

1. Executive Overview
   - KPI cards for sales, profit, profit margin, orders, customers, returned order rate, and average shipping days.
   - Monthly sales and profit trend.
   - Profit by region and state.

2. Product Profitability
   - Category and sub-category profit bars.
   - Highlight loss-making sub-categories such as Tables, Bookcases, and Supplies.
   - Compare sales versus profit margin to show high-revenue but low-margin areas.

3. Discount and Margin Analysis
   - Discount bucket performance chart.
   - Profit margin by discount bucket.
   - Negative-profit analysis by category, sub-category, and discount bucket.

4. Returns and Operations
   - Return rate by region, category, and sub-category.
   - Returned versus not-returned sales and profit.
   - Shipping days by ship mode using `superstore_cleaned.csv`.

## BI Data Model

The project includes a SQLite-compatible star schema design for BI reporting:

- `fact_orders`
- `dim_customer`
- `dim_product`
- `dim_location`
- `dim_date`
- `dim_shipping`
- `dim_returns`

See `data_model.md` for table definitions, relationships, and loading notes. The SQL build script is `sql/01_create_star_schema.sql`, with example reporting queries in `sql/02_star_schema_reporting_queries.sql`.

## How to Run the Project

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Inspect the raw workbook:

```bash
python scripts/inspect_workbook.py
```

3. Build processed CSV files:

```bash
python scripts/build_processed_data.py
```

4. Use the CSV files in `data/processed/` as Tableau data sources.

5. Optional: Use `sql/analysis_queries.sql` as SQLite-compatible analysis logic after loading the processed CSV data into SQLite.

## Resume Bullet Points

- Built an end-to-end BI portfolio project using Python, pandas, Tableau-ready CSV outputs, and SQL-compatible analysis logic to analyze 10,194 Superstore order lines.
- Cleaned and enriched raw Excel data by standardizing fields, calculating shipping days and profit margin, bucketing discounts, and joining returns and regional manager lookup data.
- Identified $2.33M in sales, $292.3K in profit, a 12.56% overall margin, and key profitability risks in high-discount orders, Furniture, Tables, and underperforming states.
- Designed dashboard-ready summary tables for KPI tracking, monthly trends, product profitability, regional performance, discount impact, return patterns, and shipping efficiency.
