# Superstore BI Data Model

This project uses a star schema to support Tableau and SQL-based BI reporting. The model transforms the cleaned order-line CSV into one central fact table surrounded by descriptive dimensions.

Source table expected by the SQL script:

- `superstore_cleaned`, loaded from `data/processed/superstore_cleaned.csv`

Build script:

- `sql/01_create_star_schema.sql`

Example reporting queries:

- `sql/02_star_schema_reporting_queries.sql`

## Model Grain

The grain of `fact_orders` is one order line from the cleaned Superstore data. This matches the `row_id` field from `superstore_cleaned.csv`.

Because one order can contain multiple products, order-level metrics such as distinct order count should use `COUNT(DISTINCT order_id)`. Line-level metrics such as returned line rate can use row counts from `fact_orders`.

## Tables

### fact_orders

Purpose: Central transaction table containing order-line measures and foreign keys to all dimensions.

Primary key:

- `order_line_key`: sourced from `row_id`

Foreign keys:

- `customer_key` to `dim_customer`
- `product_key` to `dim_product`
- `location_key` to `dim_location`
- `order_date_key` to `dim_date`
- `ship_date_key` to `dim_date`
- `shipping_key` to `dim_shipping`
- `return_key` to `dim_returns`

Measures:

- `sales`
- `quantity`
- `discount`
- `profit`
- `profit_margin`
- `shipping_days`
- `returned`

Descriptive degenerate fields retained in the fact:

- `order_id`
- `discount_bucket`

BI use cases:

- Sales, profit, quantity, and margin analysis
- Order counts and customer counts
- Discount impact analysis
- Shipping efficiency analysis
- Return rate analysis

### dim_customer

Purpose: Describes customers and customer segments.

Primary key:

- `customer_key`

Attributes:

- `customer_id`
- `customer_name`
- `segment`

BI use cases:

- Customer segment performance
- Customer count by segment
- Customer-level sales and profit drilldowns

### dim_product

Purpose: Describes product hierarchy and product names.

Primary key:

- `product_key`

Attributes:

- `product_id`
- `product_name`
- `category`
- `sub_category`

BI use cases:

- Category and sub-category profitability
- Product sales and profit rankings
- Loss-making product analysis

### dim_location

Purpose: Describes order geography and regional ownership.

Primary key:

- `location_key`

Attributes:

- `country_region`
- `region`
- `regional_manager`
- `state_province`
- `city`
- `postal_code`

BI use cases:

- Regional and manager performance
- State/province profit maps
- City and postal-code level drilldowns
- Return patterns by geography

### dim_date

Purpose: Provides reusable calendar attributes for both order dates and ship dates.

Primary key:

- `date_key`, formatted as `YYYYMMDD`

Attributes:

- `full_date`
- `year`
- `quarter`
- `month`
- `month_name`
- `year_month`
- `day_of_month`
- `day_of_week`
- `day_name`

BI use cases:

- Monthly sales and profit trends
- Year, quarter, and month filtering
- Order-date versus ship-date analysis

### dim_shipping

Purpose: Describes shipping method.

Primary key:

- `shipping_key`

Attributes:

- `ship_mode`

BI use cases:

- Average shipping days by ship mode
- Sales and profit by shipping method
- Shipping mode volume analysis

### dim_returns

Purpose: Describes whether an order line belongs to a returned order.

Primary key:

- `return_key`

Attributes:

- `returned`
- `return_status`

BI use cases:

- Returned versus not-returned performance
- Return rate analysis
- Returned sales and profit tracking

## Relationship Diagram

```text
dim_customer   dim_product   dim_location   dim_date
     |              |              |            |
     |              |              |            | order_date_key
     |              |              |            | ship_date_key
     +--------------+--------------+------------+
                    |
              fact_orders
                    |
          +---------+---------+
          |                   |
   dim_shipping         dim_returns
```

## How This Supports BI Reporting

The star schema separates numeric measures from descriptive attributes. This makes BI queries simpler, improves dashboard usability, and gives analysts consistent dimensions for slicing the same metrics.

Examples:

- Join `fact_orders` to `dim_product` to analyze profit by category and sub-category.
- Join `fact_orders` to `dim_location` to compare regions, states, and regional managers.
- Join `fact_orders` to `dim_date` on `order_date_key` to build monthly sales trends.
- Join `fact_orders` to `dim_shipping` to compare average shipping days by shipping mode.
- Join `fact_orders` to `dim_returns` to compare returned versus not-returned sales and profit.

## Loading Notes

SQLite does not read CSV files directly inside standard SQL. Load `data/processed/superstore_cleaned.csv` into a staging table named `superstore_cleaned`, then run `sql/01_create_star_schema.sql`.

Example using the SQLite command-line shell:

```sql
.mode csv
.import --skip 1 data/processed/superstore_cleaned.csv superstore_cleaned
.read sql/01_create_star_schema.sql
```

After the star schema is built, use `sql/02_star_schema_reporting_queries.sql` for sample BI queries.
