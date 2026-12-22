# Superstore data model

[Build the project](README.md#reproduce-the-dashboard) · [Schema](sql/01_create_star_schema.sql) · [Detail queries](sql/analysis_queries.sql) · [Star queries](sql/02_star_schema_reporting_queries.sql)

## From workbook to fact table

`Orders` contributes one record per order line. `People` maps each region to one manager. `Returns` contains one positive flag per returned order. The [cleaning script](scripts/build_processed_data.py) checks the lookup keys and carries the order flag to every line of that order.

The cleaned CSV loads into `superstore_cleaned`. Both the detail queries and the star schema use this staging table. Each `fact_orders.order_line_key` is a source `row_id`. The model retains 10,194 lines, including 11 repeated order/product pairs and 1,901 lines with negative profit.

| Dimension | Key on the fact | Meaning |
|---|---|---|
| `dim_customer` | `customer_key` | Customer ID, name and segment on the line |
| `dim_product` | `product_key` | Integer key for the observed product ID, name, category and subcategory |
| `dim_location` | `location_key` | Country, region, state or province, city and postal code, with a regional manager |
| `dim_date` | `order_date_key`, `ship_date_key` | Shared date lookup for order and shipment dates (YYYYMMDD) |
| `dim_shipping` | `shipping_key` | Normalized shipping mode |
| `dim_returns` | `return_key` | Order-level return flag and label |

## Ambiguous identifiers

- Of 1,862 source product IDs, 32 each appear under two names, affecting 343 lines. For example, `FUR-BO-10002213` appears on two different bookcases. The dimension keeps each distinct description. Integer keys are local to a build. To compare different workbook versions, use the four source attributes.
- Two order IDs each appear with four customer IDs. The eight affected lines keep their original assignments. Order totals count each source order ID once. Customer-level distinct order counts can overlap.
- U.S. postal codes are stored as five-character text. Padding restores 438 leading zeros. Canadian postal strings stay as supplied.
- The date dimension contains observed order and shipping dates. The sales period uses order dates, even when a shipment falls in 2027.

## Run SQL locally

The Python build creates `data/processed/superstore.db` in a temporary directory and installs it after integrity checks pass. With the SQLite shell installed, run these commands from the project root.

```bash
sqlite3 -readonly -header -column data/processed/superstore.db < sql/analysis_queries.sql
sqlite3 -readonly -header -column data/processed/superstore.db < sql/02_star_schema_reporting_queries.sql
```

For a CSV-only rebuild, start a **fresh** SQLite shell with `sqlite3 :memory:` and paste the commands below. The first CSV row supplies the column names when SQLite creates a new table.

```sql
.bail on
.mode csv
.import data/processed/superstore_cleaned.csv superstore_cleaned
.read sql/01_create_star_schema.sql
PRAGMA foreign_key_check;
.read sql/analysis_queries.sql
.read sql/02_star_schema_reporting_queries.sql
```

An empty foreign-key check indicates that all references resolve. The schema script rebuilds only the fact and dimension tables. For the supported end-to-end workflow use `python scripts/build.py`, which also checks report totals and every product mapping.

## Recreate the tables comparison

```sql
SELECT CASE WHEN discount > 0.20 THEN 'Above 20%' ELSE 'Up to 20%' END AS band,
       COUNT(*) AS lines, ROUND(SUM(sales), 2) AS sales, ROUND(SUM(profit), 2) AS profit
FROM fact_orders
JOIN dim_product USING (product_key)
WHERE sub_category = 'Tables'
GROUP BY band;
```
